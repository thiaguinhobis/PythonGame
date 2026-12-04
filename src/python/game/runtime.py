"""Runtime: recebe o código do jogador e devolve tudo o que a interface precisa.

Fluxo (seção 11.2 do GDD):
1. ast.parse        -> erro de sintaxe traduzido
2. selos            -> recurso bloqueado vira erro narrativo
3. injeção          -> testes podem trocar valores de variáveis do topo
4. exec com rastreador, saída capturada e input() simulado
5. devolve saída, fila de ações, histórico do passo a passo, variáveis e erro
"""
import ast
import builtins
import contextlib
import io
import json
import linecache
import os
import random
import re
import shutil
import sys
import tempfile

import aio
import api
import errors
import seals
from tracer import PLAYER_FILE, StepLimit, Tracer, snapshot
from world import World

API_NAMES = ("courier", "world", "robot")
DEFAULT_MAX_STEPS = 200_000


class NeedInput(BaseException):
    """O programa chamou input() e ainda não temos a resposta."""

    def __init__(self, prompt):
        super().__init__(prompt)
        self.prompt = prompt


class ExecResult:
    def __init__(self):
        self.status = "ok"          # ok | error | need_input
        self.stdout = ""
        self.actions = []
        self.history = []
        self.history_truncated = False
        self.final_vars = {"global": []}
        self.error = None
        self.warnings = []
        self.steps = 0
        self.prompt = None
        self.world = None
        self.namespace = {}
        self.tree = None
        self.lines_hit = []
        self.probes = []
        self.files = None           # Mundo 7+: arquivos da pasta da missão depois de rodar {caminho: texto}
        self.entities = {}          # Mundo Programável: estado final dos objetos (aparência do jogador, nave)

    def to_dict(self):
        return {
            "status": self.status, "stdout": self.stdout, "actions": self.actions,
            "history": self.history, "history_truncated": self.history_truncated,
            "final_vars": self.final_vars, "error": self.error, "warnings": self.warnings,
            "steps": self.steps, "prompt": self.prompt,
            "world": self.world.summary() if self.world else None,
            "lines_hit": self.lines_hit, "probes": self.probes, "files": self.files,
            "entities": self.entities,
        }


class _Inject(ast.NodeTransformer):
    """Troca o valor da PRIMEIRA linha `nome = valor` do programa (usado pelos testes).
    As atribuições seguintes (ex.: `c1 = abs(c1)`) ficam como o jogador escreveu."""

    def __init__(self, values):
        self.values = values

    def visit_Module(self, node):
        seen = set()
        for stmt in node.body:
            if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name) and stmt.targets[0].id in self.values
                    and stmt.targets[0].id not in seen):
                seen.add(stmt.targets[0].id)
                v = self.values[stmt.targets[0].id]
                new = ast.Constant(v) if isinstance(v, (int, float, str, bool, type(None))) else \
                    ast.parse(repr(v), mode="eval").body  # listas e listas de listas
                stmt.value = ast.copy_location(new, stmt.value)
        return node


def _make_input(answers, out, echo):
    queue = list(answers)

    def input(prompt=""):  # noqa: A001 - substitui o input de verdade
        prompt = str(prompt)
        if echo:
            out.write(prompt)
        if not queue:
            raise NeedInput(prompt)
        answer = str(queue.pop(0))
        if echo:
            out.write(answer + "\n")
        return answer

    return input


# ---------------- Mundo 7+: pasta virtual da missão e módulos do jogador ----------------
# Uma linha "# ===== arquivo: ferramentas.py =====" começa outro arquivo dentro do mesmo editor.
# O que vem antes do primeiro marcador é o programa principal.
FILE_MARK = re.compile(r"^#\s*=+\s*arquivo:\s*([\w./-]+\.py)\s*=+\s*$")
MAX_FILE_CHARS = 20_000
_sandbox = {"dir": None, "home": None}


def split_modules(code):
    """Separa o código em programa principal + módulos. Mantém os números de linha do editor:
    o principal ganha linhas vazias no lugar dos módulos e cada módulo começa com linhas vazias."""
    lines = code.splitlines(True)
    marks = [(i, m.group(1)) for i, line in enumerate(lines) if (m := FILE_MARK.match(line.strip()))]
    if not marks:
        return code, {}
    main = "".join(lines[:marks[0][0]]) + "\n" * (len(lines) - marks[0][0])
    modules = {}
    for k, (i, name) in enumerate(marks):
        end = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
        modules[name] = "\n" * (i + 1) + "".join(lines[i + 1:end])
    return main, modules


def _leave_sandbox():
    old = _sandbox["dir"]
    if not old:
        return
    for name, mod in list(sys.modules.items()):
        if (getattr(mod, "__file__", None) or "").startswith(old):
            del sys.modules[name]
    if old in sys.path:
        sys.path.remove(old)
    os.chdir(_sandbox["home"])
    shutil.rmtree(old, ignore_errors=True)
    _sandbox["dir"] = None
    errors.player_dir["path"] = None


def _enter_sandbox(files, modules):
    """Cria a pasta da missão (com os arquivos dela e os módulos do jogador) e entra nela.
    Ela fica ativa até a próxima execução, para os testes chamarem funções que abrem arquivos."""
    _leave_sandbox()
    _sandbox["home"] = _sandbox["home"] or os.getcwd()
    base = tempfile.mkdtemp(prefix="missao_")
    for rel, content in {**files, **modules}.items():
        path = os.path.join(base, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(content if isinstance(content, str) else json.dumps(content, ensure_ascii=False, indent=2))
    os.chdir(base)
    sys.path.insert(0, base)
    _sandbox["dir"] = base
    errors.player_dir["path"] = base
    return base


def snapshot_files(skip=()):
    """Arquivos da pasta da missão agora (para o painel Arquivos e para os testes de arquivo)."""
    base = _sandbox["dir"]
    if not base:
        return None
    found = {}
    for root, dirs, names in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for n in sorted(names):
            rel = os.path.relpath(os.path.join(root, n), base).replace(os.sep, "/")
            if rel in skip or len(found) >= 60:
                continue
            try:
                with open(os.path.join(root, n), encoding="utf-8", errors="replace") as f:
                    text = f.read(MAX_FILE_CHARS + 1)
            except OSError:
                continue
            found[rel] = text if len(text) <= MAX_FILE_CHARS else text[:MAX_FILE_CHARS] + "\n… (cortado)"
    return found


def execute(code, scene=None, owned_seals=("badge",), inputs=(), echo=True, record=False,
            max_steps=DEFAULT_MAX_STEPS, inject=None, api_names=API_NAMES, silent=False, probes=None, files=None,
            me=None, states=None, unlocked=None):
    res = ExecResult()
    # módulos do jogador (# ===== arquivo: x.py =====) também ganham uma pasta, mesmo sem arquivos da missão
    code_main, modules = split_modules(code)
    if files is None and modules:
        files = {}
    if files is None:
        _leave_sandbox()
    linecache.cache[PLAYER_FILE] = (len(code), None, code.splitlines(True), PLAYER_FILE)

    # 1. sintaxe
    try:
        tree = ast.parse(code, PLAYER_FILE)
    except SyntaxError as e:
        res.status, res.error = "error", errors.translate(e, code)
        res.error["phase"] = "syntax"
        return res
    res.tree = tree

    # 2. selos (o personagem com o nome do jogador conta como objeto da API, como o courier)
    seals.PLAYER_NAMES.clear()
    if me:
        seals.PLAYER_NAMES.add(me)
    problem = seals.check(tree, owned_seals)
    if problem:
        res.status, res.error = "error", dict(problem, phase="seal")
        return res
    if silent:
        problem = seals.silence_check(tree)
        if problem:
            res.status, res.error = "error", dict(problem, phase="seal")
            return res
    res.warnings = seals.warnings_for(tree)

    if modules:
        tree = ast.parse(code_main, PLAYER_FILE)
        res.tree = tree

    # 3. injeção de valores (testes)
    if inject:
        tree = ast.fix_missing_locations(_Inject(inject).visit(tree))
    compiled = compile(tree, PLAYER_FILE, "exec")

    # 4. execução
    out = io.StringIO()
    tracer = Tracer(max_steps=max_steps, record=record, hidden=set(api_names) | {"input"}, out=out)
    world = World(scene, tracer=tracer)
    tracer.world = world
    res.world = world
    ns = {"__name__": "__main__", "__builtins__": builtins, "input": _make_input(inputs, out, echo)}
    # objetos do registro único (personagem com o nome do jogador, courier, pardal, help)
    names, res.entities = api.build(ns, world, api_names, me, states, unlocked)
    tracer.hidden |= names
    if "world" in api_names:
        ns["world"] = world
    if "robot" in api_names:
        ns["robot"] = world.robot
    res.namespace = ns
    random.seed(2026)  # programas determinísticos (necessário para reexecutar com input)
    if files is not None:
        _enter_sandbox(files, modules)

    with contextlib.redirect_stdout(out), aio.installed():
        tracer.start()
        try:
            exec(compiled, ns)
        except NeedInput as e:
            res.status, res.prompt = "need_input", e.prompt
        except SystemExit:
            pass
        except StepLimit as e:
            res.status, res.error = "error", errors.translate(e, code, ns)
        except Exception as e:  # erro do jogador: traduzir
            res.status, res.error = "error", errors.translate(e, code, ns)
        finally:
            tracer.stop()

    if res.error:
        res.error["phase"] = "runtime"
    elif probes and res.status == "ok":
        res.probes = _run_probes(probes, ns, code)
    if files is not None:
        res.files = snapshot_files(skip=set(modules))
    res.stdout = out.getvalue()
    res.actions = world.actions
    res.steps = tracer.steps
    res.lines_hit = sorted(tracer.lines_hit)
    res.final_vars = {"global": snapshot(ns, tracer.hidden)}
    if record:
        tracer.history.append({"line": res.error["line"] if res.error else None, "vars": res.final_vars,
                               "out": out.tell(), "act": len(world.actions), "end": True,
                               "error": bool(res.error)})
        res.history = tracer.history
        res.history_truncated = tracer.history_truncated
    return res


def _run_probes(probes, ns, code):
    """Sondas de Nym: chama as funções do jogador e mostra o que elas DEVOLVEM (repr), ou o erro traduzido."""
    found = []
    for call in probes:
        tracer = Tracer(max_steps=200_000)
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink), aio.installed():
            tracer.start()
            try:
                value = eval(compile(call, "<sonda>", "eval"), ns)
                found.append({"call": call, "value": repr(value)})
            except NameError as e:
                found.append({"call": call, "error": f"a função ainda não existe ({e})"})
            except BaseException as e:  # noqa: BLE001 - mostrar qualquer erro da função do jogador
                found.append({"call": call, "error": errors.translate(e, code, ns)["pt"] if isinstance(e, (Exception, StepLimit)) else str(e)})
            finally:
                tracer.stop()
    return found


def handle(request_json):
    """Ponto de entrada chamado pelo worker (JS) ou pelo validador. Recebe e devolve JSON."""
    req = json.loads(request_json)
    mode = req.get("mode", "run")
    common = dict(scene=req.get("scene"), owned_seals=req.get("seals", ["badge"]),
                  max_steps=req.get("max_steps", DEFAULT_MAX_STEPS), api_names=tuple(req.get("api", API_NAMES)),
                  me=req.get("player_ident") or None, states=req.get("entities"), unlocked=req.get("unlocked"),
                  silent=bool(req.get("silent", False)), files=req.get("files"))
    if mode == "test":
        import testing
        out = testing.run_tests(req["code"], req.get("tests", []), req.get("two_star", {}),
                                req.get("revealed", []), common, req.get("ritual_keywords"))
    else:
        res = execute(req["code"], inputs=req.get("inputs", []), echo=True, record=(mode == "step"),
                      probes=req.get("probes"), **common)
        out = res.to_dict()
    out["mode"] = mode
    return json.dumps(out, ensure_ascii=False, default=str)


def configure(rules_json):
    errors.configure(json.loads(rules_json))


def configure_api(registry_json):
    """Carrega o registro único da API (content/api/registry.json)."""
    api.configure(json.loads(registry_json))

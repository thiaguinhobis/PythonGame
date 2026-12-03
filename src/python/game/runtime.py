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
import random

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

    def to_dict(self):
        return {
            "status": self.status, "stdout": self.stdout, "actions": self.actions,
            "history": self.history, "history_truncated": self.history_truncated,
            "final_vars": self.final_vars, "error": self.error, "warnings": self.warnings,
            "steps": self.steps, "prompt": self.prompt,
            "world": self.world.summary() if self.world else None,
            "lines_hit": self.lines_hit, "probes": self.probes,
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


def execute(code, scene=None, owned_seals=("badge",), inputs=(), echo=True, record=False,
            max_steps=DEFAULT_MAX_STEPS, inject=None, api=API_NAMES, silent=False, probes=None):
    res = ExecResult()
    linecache.cache[PLAYER_FILE] = (len(code), None, code.splitlines(True), PLAYER_FILE)

    # 1. sintaxe
    try:
        tree = ast.parse(code, PLAYER_FILE)
    except SyntaxError as e:
        res.status, res.error = "error", errors.translate(e, code)
        res.error["phase"] = "syntax"
        return res
    res.tree = tree

    # 2. selos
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

    # 3. injeção de valores (testes)
    if inject:
        tree = ast.fix_missing_locations(_Inject(inject).visit(tree))
    compiled = compile(tree, PLAYER_FILE, "exec")

    # 4. execução
    out = io.StringIO()
    tracer = Tracer(max_steps=max_steps, record=record, hidden=set(api) | {"input"}, out=out)
    world = World(scene, tracer=tracer)
    tracer.world = world
    res.world = world
    ns = {"__name__": "__main__", "__builtins__": builtins, "input": _make_input(inputs, out, echo)}
    if "courier" in api:
        ns["courier"] = world.courier
    if "world" in api:
        ns["world"] = world
    if "robot" in api:
        ns["robot"] = world.robot
    res.namespace = ns
    random.seed(2026)  # programas determinísticos (necessário para reexecutar com input)

    with contextlib.redirect_stdout(out):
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
        with contextlib.redirect_stdout(sink):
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
                  max_steps=req.get("max_steps", DEFAULT_MAX_STEPS), api=tuple(req.get("api", API_NAMES)),
                  silent=bool(req.get("silent", False)))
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

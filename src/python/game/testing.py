"""Pip, o testador: roda o código do jogador contra os testes da missão.

Cada teste roda o programa do zero (mundo novo, respostas de input do teste).
Testes visíveis mostram o esperado; testes escondidos só dizem a situação.
"""
import ast
import contextlib
import io
import math
import re
import tokenize

import aio
import seals
from runtime import execute
from tracer import Tracer


def _norm(text):
    return "\n".join(line.rstrip() for line in str(text).strip("\n").splitlines()).strip()


def _same(a, b):
    if isinstance(a, float) or isinstance(b, float):
        try:
            return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-6)
        except (TypeError, ValueError):
            return False
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    return a == b


def _label(test):
    return test.get("label_pt") or ""


def _check_stdout(test, res):
    out = _norm(res.stdout)
    if "expect" in test:
        ok = out == _norm(test["expect"])
        want = test["expect"]
    elif "expect_regex" in test:
        ok = re.search(test["expect_regex"], out, re.M) is not None
        want = f"(padrão) {test['expect_regex']}"
    elif "expect_var_lines" in test:
        # cada variável aparece numa linha da saída (o valor muda de jogador para jogador)
        lines = [l.strip() for l in out.splitlines()]
        missing = [v for v in test["expect_var_lines"] if v not in res.namespace or str(res.namespace[v]).strip() not in lines]
        ok = not missing
        want = "uma linha com o valor de " + ", ".join(test["expect_var_lines"])
        if missing:
            return False, f"Faltou mostrar o valor de {', '.join(missing)} numa linha própria.\n\nSeu programa mostrou:\n{out or '(nada)'}"
    elif "expect_contains" in test:
        items = test["expect_contains"]
        items = items if isinstance(items, list) else [items]
        ok = all(str(i) in res.stdout for i in items)
        want = " e ".join(repr(str(i)) for i in items)
    else:
        return True, ""
    if ok:
        return True, ""
    shown = out if out else "(nada)"
    if test.get("visible", True):
        return False, f"Esperado:\n{want}\n\nSeu programa mostrou:\n{shown}"
    return False, f"Quando testamos \"{_label(test)}\", seu programa mostrou:\n{shown}\nO cliente esperava outra coisa."


def _check_same_as(test, res):
    """Desafio do Dia: a saída tem que ser igual à da solução, com as mesmas respostas do input()."""
    ref = execute(test["solution"], inputs=test.get("inputs", []), echo=False, record=False,
                  owned_seals=tuple(seals.SEALS), scene=None)
    want, out = _norm(ref.stdout), _norm(res.stdout)
    if out == want:
        return True, ""
    typed = f" (digitando {', '.join(repr(i) for i in test['inputs'])})" if test.get("inputs") else ""
    return False, f"Esperado{typed}:\n{want or '(nada)'}\n\nSeu programa mostrou:\n{out or '(nada)'}"


def _check_file(test, res):
    """Mundo 7+: o arquivo que o programa criou (ou mudou) na pasta da missão."""
    path = test["path"]
    files = res.files or {}
    if test.get("absent"):
        return path not in files, f"O arquivo {path} não deveria existir."
    if path not in files:
        return False, f"O arquivo {path} não foi criado. Arquivos na pasta: {', '.join(sorted(files)) or '(nenhum)'}."
    text = files[path]
    if "expect_json" in test:
        import json
        try:
            got = json.loads(text)
        except ValueError as e:
            return False, f"{path} não é um JSON válido ({e})."
        return _same(got, test["expect_json"]), (f"{path} tem:\n{text.strip()}\n\nEsperado:\n{json.dumps(test['expect_json'], ensure_ascii=False, indent=2)}"
                                                if test.get("visible", True) else f"{path} não tem o conteúdo esperado em \"{_label(test)}\".")
    if "expect" in test:
        if _norm(text) == _norm(test["expect"]):
            return True, ""
        return False, (f"{path} tem:\n{_norm(text) or '(vazio)'}\n\nEsperado:\n{_norm(test['expect'])}"
                       if test.get("visible", True) else f"{path} não tem o conteúdo esperado em \"{_label(test)}\".")
    if "expect_contains" in test:
        items = test["expect_contains"] if isinstance(test["expect_contains"], list) else [test["expect_contains"]]
        missing = [i for i in items if str(i) not in text]
        return not missing, f"Faltou em {path}: {', '.join(repr(m) for m in missing)}"
    return True, ""


def _check_variables(test, res):
    ns = res.namespace
    name = test["var"]
    if name not in ns:
        return False, f"A variável {name} não foi criada."
    value = ns[name]
    if "type" in test and type(value).__name__ != test["type"]:
        return False, (f"{name} deveria ser do tipo {test['type']}, mas é {type(value).__name__} "
                       f"(valor: {value!r}).")
    if "equals" in test and not _same(value, test["equals"]):
        return False, f"{name} vale {value!r}, mas deveria valer {test['equals']!r}." if test.get(
            "visible", True) else f"{name} não tem o valor esperado em \"{_label(test)}\"."
    if test.get("nonempty") and (value is None or (isinstance(value, str) and not value.strip())):
        return False, f"{name} está vazia."
    if "min" in test and not (isinstance(value, (int, float)) and value >= test["min"]):
        return False, f"{name} = {value!r} está abaixo de {test['min']} ({_label(test)})."
    if "max" in test and not (isinstance(value, (int, float)) and value <= test["max"]):
        return False, f"{name} = {value!r} está acima de {test['max']} ({_label(test)})."
    if "in" in test:
        ok = value in test["in"] or (test.get("allow_hex") and isinstance(value, str)
                                     and re.fullmatch(r"#[0-9a-fA-F]{6}", value))
        if not ok:
            return False, f"{name} = {value!r} não é um valor aceito ({_label(test)})."
    if "regex" in test and not (isinstance(value, str) and re.fullmatch(test["regex"], value)):
        return False, f"{name} = {value!r} não está no formato esperado."
    return True, ""


def _check_state(test, res):
    """Mundo Programável: confere um atributo ao vivo no fim (ex.: player.uniform_color == "purple").
    changed=True exige que o código tenha MUDADO o atributo (uma ação "set"), não só que ele já fosse assim."""
    obj, attr = test["obj"], test["attr"]
    st = (res.entities or {}).get(obj)
    if st is None:
        return False, f"O objeto {obj} não estava disponível nesta missão."
    sets = [a for a in res.actions if a.get("type") == "set" and a.get("obj") == obj and a.get("attr") == attr]
    if test.get("changed") and not sets:
        return False, test.get("fail_pt") or f"Seu código ainda não mudou {attr}. Use =, como em objeto.{attr} = ..."
    if "equals" in test and not _same(st.get(attr), test["equals"]):
        return False, test.get("fail_pt") or f"No fim, {attr} ficou {st.get(attr)!r}; o pedido era {test['equals']!r}."
    return True, ""


def _check_world(test, res):
    w = res.world
    check = test.get("check")
    c = w.courier
    if check == "all_delivered":
        if w.all_delivered():
            return True, ""
        return False, f"Entregas feitas: {len(w.delivered)} de {w.packages_total}."
    if check == "courier_at":
        want = tuple(test["args"])
        return (c.position == want, f"O entregador terminou em {c.position}, e o destino era {want}.")
    if check == "facing":
        return (c.facing == test["args"][0], f"O entregador terminou olhando para {c.facing!r}.")
    if check == "max_fuel":
        return (w.fuel_used <= test["args"][0], f"Gastou {w.fuel_used} de combustível (limite {test['args'][0]}).")
    if check == "machine_on":
        m = test["args"][0]
        return (w.machines.get(m, False), f"A máquina {m!r} não foi ligada.")
    if check == "machine_off":
        m = test["args"][0]
        return (not w.machines.get(m, False), f"A máquina {m!r} foi ligada, mas nesse caso não devia.")
    r = w.robot
    near = lambda a, b: all(abs(p - q) < 1e-6 for p, q in zip(a, b))
    if check == "robot_at":
        want = tuple(float(v) for v in test["args"])
        return near(r.position, want), f"O R-07 terminou em {r.position}, e o destino era {want}."
    if check == "robot_y":
        return abs(r.y - test["args"][0]) < 1e-6, f"O R-07 terminou na altura {r.y}, e era para parar em {test['args'][0]}."
    if check == "robot_home":
        return near(r.position, w.robot_start), f"O R-07 terminou em {r.position}, longe da base {w.robot_start}."
    if check == "marked_fruits":
        from world import FRUIT_KINDS
        fruits = {c for c, k in w.grid_cells.items() if k in FRUIT_KINDS}
        got = set(w.marked)
        if got == fruits:
            return True, ""
        miss, extra = fruits - got, got - fruits
        return False, (f"Faltou marcar {len(miss)} fruto(s)" if miss else "") + \
            (" e " if miss and extra else "") + (f"marcou {len(extra)} copa(s) sem fruto" if extra else "") + "."
    if check == "collected":
        return len(w.collected) == test["args"][0], f"O R-07 colheu {len(w.collected)} fruto(s); o esperado era {test['args'][0]}."
    if check == "collected_weight":
        total = round(sum(r._bag), 6)
        return abs(total - test["args"][0]) < 1e-6, f"A mochila do R-07 tem {total} kg; o esperado era {test['args'][0]} kg."
    if check == "guessed":
        return w.secret in w.guesses, f"O cofre não abriu: o segredo não foi chutado (chutes: {w.guesses[:12]})."
    if check == "max_guesses":
        return len(w.guesses) <= test["args"][0], f"Foram {len(w.guesses)} chutes; o limite é {test['args'][0]}."
    if check == "min_walked":
        n = sum(1 for a in w.actions if a.get("type") == "walk")
        return n >= test["args"][0], f"O entregador nadou {n} trecho(s); era para nadar pelo menos {test['args'][0]}. Você chamou a função?"
    if check == "min_actions":  # ex.: {"check": "min_actions", "args": ["turn", 8]}
        kind, need = test["args"]
        n = sum(1 for a in w.actions if a.get("type") == kind)
        return n >= need, f"Ações {kind}: {n}; era para fazer pelo menos {need}."
    if check == "delivered_count":
        return len(w.delivered) == test["args"][0], f"Entregas feitas: {len(w.delivered)}; o esperado era {test['args'][0]}."
    if check == "delivered_to":
        got = sorted(w.delivered_to)
        return got == sorted(test["args"]), f"Entregou para {got}; o esperado era {sorted(test['args'])}."
    return False, f"Verificação de mundo desconhecida: {check}"


def _check_ast(test, res, code):
    tree = res.tree
    rule = test.get("rule")
    if rule == "max_calls":
        n = seals.count_calls(tree, test["func"])
        return n <= test["max"], f"Você usou {test['func']}() {n} vezes; o limite é {test['max']}."
    if rule == "min_calls":
        n = seals.count_calls(tree, test["func"])
        return n >= test["min"], f"Era para usar {test['func']}() pelo menos {test['min']} vez(es)."
    if rule in ("uses", "not_uses"):
        found = any(type(n).__name__ == test["node"] for n in ast.walk(tree))
        if rule == "uses":
            return found, f"Era para usar {test.get('label_pt', test['node'])}."
        return not found, f"Esta missão não pode usar {test.get('label_pt', test['node'])}."
    if rule == "defines_function":
        names = {n.name for n in ast.walk(tree) if type(n).__name__ == "FunctionDef"}
        return test["name"] in names, f"Era para criar a função {test['name']}()."
    if rule == "defines_class":
        names = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
        return test["name"] in names, f"Era para criar a classe {test['name']}."
    if rule == "uses_name":
        # um nome em qualquer lugar: @property, @dataclass, super(), bag.count()...
        found = any((isinstance(n, ast.Name) and n.id == test["name"]) or (isinstance(n, ast.Attribute) and n.attr == test["name"])
                    for n in ast.walk(tree))
        return found, f"Era para usar {test['name']}."
    if rule == "has_comment":
        has = any(line.strip().startswith("#") and len(line.strip()) > 2 for line in code.splitlines())
        return has, "Faltou um comentário: uma linha começando com # explicando o código."
    if rule == "loop_else":
        found = any(type(n).__name__ in ("For", "While") and n.orelse for n in ast.walk(tree))
        return found, "Era para usar o else do loop (for ... else ou while ... else)."
    if rule == "max_lines":
        n = seals.code_lines(code)
        return n <= test["max"], f"Seu código tem {n} linhas; o limite é {test['max']}."
    return False, f"Regra de ast desconhecida: {rule}"


def _check_call(test, res):
    ns = res.namespace
    tracer = Tracer(max_steps=200_000)
    tracer.start()
    want_err = test.get("expect_error")
    try:
        # o que a função imprime durante o teste não vai para o console do jogo
        with contextlib.redirect_stdout(io.StringIO()), aio.installed():
            got = eval(compile(test["call"], "<teste>", "eval"), ns)
    except BaseException as e:  # noqa: BLE001 - qualquer erro reprova o teste (ou é o erro esperado)
        tracer.stop()
        if want_err and type(e).__name__ == want_err:
            msg = test.get("expect_message")
            if msg and msg.lower() not in str(e).lower():
                return False, f"Deu {want_err}, certo, mas a mensagem devia ter {msg!r} (veio {str(e)!r})."
            return True, ""
        if want_err:
            return False, f"Era para dar {want_err}, mas deu {type(e).__name__}: {e}"
        return False, f"Chamando {test['call']} deu erro: {type(e).__name__}: {e}"
    tracer.stop()
    if want_err:
        return False, f"Era para a função levantar {want_err} (raise), mas ela devolveu {got!r}."
    if _same(got, test["expect"]):
        return True, ""
    if test.get("visible", True):
        return False, f"{test['call']} devolveu {got!r}, mas o esperado era {test['expect']!r}."
    return False, f"Em \"{_label(test)}\", sua função devolveu {got!r}."


def _test_names(res):
    """Funções de teste do jogador: def test_...(): no nível de cima do código."""
    if res.tree is None:
        return []
    return [n.name for n in res.tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]


def _run_player_tests(ns, names):
    """Roda cada test_ do jogador; devolve [(nome, erro)] dos que falharam."""
    failures = []
    tracer = Tracer(max_steps=200_000)
    tracer.start()
    try:
        for name in names:
            try:
                with contextlib.redirect_stdout(io.StringIO()), aio.installed():
                    ns[name]()
            except BaseException as e:  # noqa: BLE001 - assert que falha, erro ou laço infinito: o teste reprova
                failures.append((name, e))
    finally:
        tracer.stop()
    return failures


def _why(e):
    if isinstance(e, AssertionError):
        return f"assert falhou{': ' + str(e) if str(e) else ''}"
    return f"{type(e).__name__}: {e}"


def _check_tests_vs(test, res):
    """Contratos: os testes do jogador rodam contra uma versão da função.
    expect "pass": todos passam (a solução do jogador, ou a solução certa escondida em "impl").
    expect "fail": pelo menos um reprova (uma versão com bug escondida em "impl", ou outra função do código em "impl_name")."""
    ns = res.namespace
    names = _test_names(res)
    need = test.get("min_tests", 1)
    if len(names) < need:
        return False, (f"Crie pelo menos {need} função(ões) de teste: def test_alguma_coisa(): com assert dentro. "
                       f"Encontrei {len(names)}.")
    func = test["func"]
    original = ns.get(func, None)
    if "impl" in test:
        box = {"__builtins__": __builtins__}
        exec(compile(test["impl"], "<versão escondida>", "exec"), box)
        version = box[func]
    elif "impl_name" in test:
        version = ns.get(test["impl_name"])
        if version is None:
            return False, f"Não achei {test['impl_name']} no código (não apague as respostas da IA)."
    else:
        version = original
        if version is None:
            return False, f"Era para criar a função {func}()."
    ns[func] = version
    try:
        failures = _run_player_tests(ns, names)
    finally:
        if original is None:
            ns.pop(func, None)
        else:
            ns[func] = original
    who = test.get("who_pt") or ("a sua solução" if "impl" not in test and "impl_name" not in test else "a versão testada")
    if test.get("expect", "pass") == "pass":
        if not failures:
            return True, ""
        name, e = failures[0]
        hint = test.get("hint_pt", "")
        return False, f"O teste {name} reprovou {who} ({_why(e)}).{(' ' + hint) if hint else ''}"
    if failures:
        return True, ""
    if test.get("visible", True):
        return False, (f"{who[:1].upper() + who[1:]} passou nos seus {len(names)} teste(s), mas ela tem um bug. "
                       f"Que caso ela erra? Escreva um teste para esse caso.")
    return False, f"Seus testes não pegaram: \"{_label(test)}\"."


def _comments(code):
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            if tok.type == tokenize.COMMENT:
                out.append(tok.string.lstrip("#").strip())
    except (tokenize.TokenError, IndentationError, SyntaxError):
        out = [line.split("#", 1)[1] for line in code.splitlines() if "#" in line]
    return out


def _check_comment_keywords(test, code):
    """Contratos: a explicação escrita nos comentários (# ...) fala de cada ponto pedido.
    groups: cada grupo é uma lista de palavras; basta uma de cada grupo (sem acento e sem maiúsculas)."""
    from ritual import fold
    lines = _comments(code)
    skip = re.compile(r"^(entrada|fazer|restricoes|resultado|passos)\s*:", re.I)
    text = fold(" ".join(l for l in lines if not skip.match(fold(l))))
    words = len(re.findall(r"\w+", text))
    if words < test.get("min_words", 0):
        return False, (f"Sua explicação nos comentários tem {words} palavra(s); escreva pelo menos {test['min_words']} "
                       f"(comece as linhas com #).")
    labels = test.get("group_labels") or []
    missing = [labels[i] if i < len(labels) else " / ".join(g) for i, g in enumerate(test["groups"])
               if not any(fold(k) in text for k in g)]
    if missing:
        return False, "Sua explicação (nos comentários #) ainda não fala de: " + "; ".join(missing) + "."
    return True, ""


def run_one(code, test, common):
    scene = common.get("scene")
    if "variant" in test and scene:
        variant = scene.get("variants", [])[test["variant"]]
        scene = {**scene, **variant}
    params = dict(common, scene=scene)
    if "files" in test:  # Mundo 7+: o teste troca os arquivos da pasta (arquivo vazio, faltando, sujo...)
        params["files"] = test["files"]
    res = execute(code, inputs=test.get("inputs", []), echo=False, record=False,
                  inject=test.get("inject"), **params)
    return res


def evaluate(code, test, res):
    kind = test.get("kind", "stdout")
    if res.status == "need_input":
        return False, (f"Seu programa pediu mais respostas de input() do que o teste digitou "
                       f"({len(test.get('inputs', []))}). Pergunta extra: {res.prompt!r}")
    if res.error and kind not in ("ast",):
        return False, f"Seu programa deu erro: {res.error['pt']}"
    if kind == "stdout":
        return _check_stdout(test, res)
    if kind == "variables":
        return _check_variables(test, res)
    if kind == "world":
        return _check_world(test, res)
    if kind == "no_print":
        return (res.stdout == "" and seals.count_calls(res.tree, "print") == 0,
                "Silêncio! Seu programa mostrou algo no console.")
    if kind == "ast":
        return _check_ast(test, res, code)
    if kind == "call":
        return _check_call(test, res)
    if kind == "same_as":
        return _check_same_as(test, res)
    if kind == "file":
        return _check_file(test, res)
    if kind == "tests_vs":
        return _check_tests_vs(test, res)
    if kind == "comment_keywords":
        return _check_comment_keywords(test, code)
    if kind == "state":
        return _check_state(test, res)
    if kind == "steps":
        return res.steps <= test["max"], f"Seu programa executou {res.steps} passos; o limite é {test['max']}."
    return False, f"Tipo de teste desconhecido: {kind}"


def _two_star(spec, code, res):
    """Critério de ⭐⭐ (eficiência). Devolve (ok, explicação)."""
    if not spec:
        return True, "sem critério de prazo"
    notes, ok = [], True
    if "max_lines" in spec:
        n = seals.code_lines(code)
        ok &= n <= spec["max_lines"]
        notes.append(f"{n}/{spec['max_lines']} linhas")
    if "max_fuel" in spec and res and res.world:
        ok &= res.world.fuel_used <= spec["max_fuel"]
        notes.append(f"⛽ {res.world.fuel_used}/{spec['max_fuel']}")
    if "max_guesses" in spec and res and res.world:
        ok &= len(res.world.guesses) <= spec["max_guesses"]
        notes.append(f"🔐 {len(res.world.guesses)}/{spec['max_guesses']} chutes")
    if "max_steps" in spec and res:
        ok &= res.steps <= spec["max_steps"]
        notes.append(f"{res.steps}/{spec['max_steps']} passos")
    for func, limit in spec.get("max_calls", {}).items():
        n = seals.count_calls(res.tree, func) if res and res.tree else 0
        ok &= n <= limit
        notes.append(f"{func}(): {n}/{limit}")
    return bool(ok), ", ".join(notes)


def run_tests(code, tests, two_star, revealed, common, ritual_keywords=None):
    import ritual
    ritual_info = None
    if ritual_keywords is not None:
        ritual_info = ritual.check(code, ritual_keywords)
        revealed = list(revealed) + ritual_info["revealed"]
    results = []
    first_res = None
    blocking = None
    for i, test in enumerate(tests):
        res = run_one(code, test, common)
        if first_res is None:
            first_res = res
        if res.error and res.error.get("phase") in ("syntax", "seal"):
            blocking = res.error
            break
        passed, message = evaluate(code, test, res)
        visible = test.get("visible", True)
        results.append({
            "index": i, "visible": visible, "passed": bool(passed),
            "label": _label(test) or (f"Teste {i + 1}" if visible else "Teste escondido"),
            "revealed": visible or test.get("revealed_by") in revealed,
            "message": "" if passed else message,
            "inputs": test.get("inputs", []) if visible else None,
            "kind": test.get("kind", "stdout"),
        })
    if blocking:
        return {"status": "error", "error": blocking, "tests": [], "stars": [False, False, False], "star_count": 0,
                "ritual": ritual_info}
    vis = [r for r in results if r["visible"]]
    hid = [r for r in results if not r["visible"]]
    s1 = all(r["passed"] for r in vis) and bool(results)
    s2_ok, s2_note = _two_star(two_star, code, first_res)
    s2 = s1 and s2_ok
    s3 = s1 and all(r["passed"] for r in hid)
    stars = [s1, s2, s3]
    return {
        "status": "tested", "tests": results, "stars": stars,
        "star_count": sum(stars) if s1 else 0, "two_star_note": s2_note,
        "stdout": first_res.stdout if first_res else "",
        "actions": first_res.actions if first_res else [],
        "entities": first_res.entities if first_res else {},
        "world": first_res.world.summary() if first_res and first_res.world else None,
        "error": None,
        "ritual": ritual_info,
    }

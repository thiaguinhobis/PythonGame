"""Tradutor de erros: transforma uma exceção do Python numa explicação do Pip.

Devolve três camadas (seção 2.6 do GDD):
1. `pt`: a explicação em português simples
2. `line`: a linha do erro, para destacar no editor
3. `original`: o traceback de verdade, em inglês, só com as linhas do jogador
"""
import ast
import builtins
import difflib
import keyword
import re
import traceback

from tracer import PLAYER_FILE

RULES = {"rules": [], "monsters": {}, "type_names": {}}

# Apelidos comuns vindos de outras linguagens
ATTR_ALIASES = {"push": "append", "length": "len(...)", "lenght": "len(...)", "size": "len(...)",
                "add": "append", "toUpperCase": "upper", "toLowerCase": "lower", "trim": "strip"}


def configure(rules):
    RULES.update(rules)


def _type_pt(name):
    return RULES["type_names"].get(name, f"um valor do tipo {name}")


def _rule(rule_id):
    for r in RULES["rules"]:
        if r["id"] == rule_id:
            return r
    return None


def _find_rule(type_names, msg):
    """Procura a regra do tipo mais específico primeiro (IndentationError antes de SyntaxError)."""
    for tname in type_names:
        for r in RULES["rules"]:
            if r["type"] == tname and r.get("match") and re.search(r["match"], msg):
                return r
    return None


class _SafeDict(dict):
    def __missing__(self, key):
        return "?"


def _fill(rule, fields):
    """Preenche os {campos} do texto da regra."""
    groups = {}
    if rule.get("match"):
        m = re.search(rule["match"], fields.get("_msg", ""))
        if m:
            groups = {k: v for k, v in m.groupdict().items() if v is not None}
    data = _SafeDict(fields)
    data.update(groups)
    for k in list(data.keys()):
        if k in ("t", "other", "a", "b") and isinstance(data[k], str):
            data[k + "_pt"] = _type_pt(data[k])
    try:
        return rule["pt"].format_map(data)
    except (ValueError, KeyError, IndexError):
        return rule["pt"]


def _line_text(source, line):
    lines = source.splitlines()
    if line and 1 <= line <= len(lines):
        return lines[line - 1]
    return ""


def _assigned_lines(source):
    """Nome -> primeira linha em que a variável é criada (para 'usou antes de criar')."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            out.setdefault(node.id, node.lineno)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            out.setdefault(node.name, node.lineno)
    return out


def _choose_syntax_rule(exc, source):
    msg = exc.msg or ""
    text = _line_text(source, exc.lineno)
    if "invalid decimal literal" in msg:
        m = re.match(r"\s*(\d+)([A-Za-z_]\w*)\s*=", text)
        if m:
            return _rule("syntax-name-starts-digit"), {"token": m.group(1) + m.group(2), "digits": m.group(1)}
    if "part of the string" in msg:
        return _rule("syntax-same-quotes"), {}
    if "forgot a comma" in msg:
        for q in ('"', "'"):
            if text.count(q) >= 4:
                return _rule("syntax-same-quotes"), {}
    if msg == "invalid syntax":
        m = re.match(r"\s*([A-Za-z_]\w*)\s+([A-Za-z_]\w*)\s*=[^=]", text + " ")
        if m and not keyword.iskeyword(m.group(1)):
            return _rule("syntax-name-space"), {"fixed": f"{m.group(1)}_{m.group(2)}"}
    return None, {}


def _choose_name_rule(exc, source, namespace):
    m = re.search(r"name '(\w+)' is not defined", str(exc))
    name = m.group(1) if m else getattr(exc, "name", "?")
    fields = {"name": name}
    low = name.lower()
    fixed = {"true": "True", "false": "False", "none": "None"}.get(low)
    if fixed and name != fixed:
        return _rule("name-bool-case"), {**fields, "fixed": fixed}
    known = set(dir(builtins)) | set(keyword.kwlist) | set(namespace or {})
    known = {k for k in known if not k.startswith("_")}
    for k in known:
        if k.lower() == low and k != name:
            return _rule("name-case"), {**fields, "fixed": k}
    assigned = _assigned_lines(source)
    if name in assigned:
        return _rule("name-before-assign"), {**fields, "assigned_line": assigned[name]}
    close = difflib.get_close_matches(name, sorted(known), n=1, cutoff=0.75)
    if close:
        return _rule("name-typo"), {**fields, "suggestion": close[0]}
    if any(ord(ch) > 127 for ch in name):
        return _rule("name-not-quoted"), fields
    return None, fields


def _choose_value_rule(exc):
    msg = str(exc)
    m = re.search(r"invalid literal for int\(\) with base 10: '(.*)'", msg)
    if m:
        v = m.group(1)
        if v.strip() == "":
            return _rule("value-int-empty"), {"v": v}
        try:
            float(v.replace(",", "."))
            return _rule("value-int-decimal"), {"v": v}
        except ValueError:
            pass
    m = re.search(r"could not convert string to float: '(.*)'", msg)
    if m and "," in m.group(1):
        v = m.group(1)
        return _rule("value-float-comma"), {"v": v, "fixed": v.replace(",", ".")}
    return None, {}


def _attr_fields(exc):
    attr = getattr(exc, "name", None)
    obj = getattr(exc, "obj", None)
    if attr is None:
        return {}
    suggestion = ATTR_ALIASES.get(attr)
    if suggestion is None and obj is not None:
        options = [a for a in dir(obj) if not a.startswith("_")]
        close = difflib.get_close_matches(attr, options, n=1, cutoff=0.6)
        suggestion = close[0] if close else None
    sentence = f"Será que quis dizer .{suggestion}?" if suggestion and not suggestion.endswith(")") else (
        f"Para o tamanho, use {suggestion}." if suggestion else "")
    return {"suggestion_sentence": sentence}


# Mundo 7+: módulos do jogador (ferramentas.py...) moram na pasta da missão; as linhas batem com as do editor
player_dir = {"path": None}


def _is_player(filename):
    base = player_dir["path"]
    return filename == PLAYER_FILE or bool(base and filename.startswith(base) and filename.endswith(".py"))


def _player_line(exc):
    """Linha do código do jogador onde o erro aconteceu (o último frame em main.py ou num módulo do jogador)."""
    line = None
    tb = exc.__traceback__
    while tb is not None:
        if _is_player(tb.tb_frame.f_code.co_filename):
            line = tb.tb_lineno
        tb = tb.tb_next
    return line


def _original(exc):
    """Traceback em inglês, só com os frames do código do jogador."""
    try:
        te = traceback.TracebackException.from_exception(exc)
        frames = [f for f in te.stack if _is_player(f.filename)]
        for f in frames:
            f.filename = f.filename.rsplit("/", 1)[-1]
        te.stack = traceback.StackSummary.from_list(frames)
        text = "".join(te.format())
        if not te.stack and not isinstance(exc, SyntaxError):
            text = text.replace("Traceback (most recent call last):\n", "")
        return text.rstrip()
    except Exception:
        return f"{type(exc).__name__}: {exc}"


def translate(exc, source, namespace=None):
    """Explica a exceção. Devolve um dict pronto para a interface."""
    tname = type(exc).__name__
    mro_names = [c.__name__ for c in type(exc).__mro__]

    # Erros do próprio mundo (bater na parede etc.) já trazem a explicação
    if hasattr(exc, "pt") and hasattr(exc, "monster"):
        line = _player_line(exc)
        return {"type": tname, "kind": getattr(exc, "kind", "world"), "line": line, "col": None,
                "pt": exc.pt, "monster": exc.monster, "rule": "world",
                "original": _original(exc)}

    if tname == "StepLimit":
        r = _rule("step-limit")
        return {"type": "InfiniteLoop", "line": exc.line, "col": None, "rule": r["id"],
                "pt": _fill(r, {"steps": f"{exc.steps:,}".replace(",", "."), "line": exc.line}),
                "monster": RULES["monsters"].get("StepLimit"),
                "original": f"InfiniteLoop: {exc}"}

    if isinstance(exc, SyntaxError):
        line, col = exc.lineno, exc.offset
    else:
        line, col = _player_line(exc), None

    msg = exc.msg if isinstance(exc, SyntaxError) else str(exc)
    fields = {"_msg": msg or "", "line": line, "type": tname}
    rule = None
    if isinstance(exc, SyntaxError) and not isinstance(exc, IndentationError):
        rule, extra = _choose_syntax_rule(exc, source)
        fields.update(extra)
    elif tname == "NameError":
        rule, extra = _choose_name_rule(exc, source, namespace)
        fields.update(extra)
    elif tname == "ValueError":
        rule, extra = _choose_value_rule(exc)
        fields.update(extra)
    elif tname == "AttributeError":
        fields.update(_attr_fields(exc))
    elif tname == "KeyError":
        fields["key"] = str(exc)
    elif tname == "TypeError":
        types_in = re.findall(r"'(\w+)'", msg)
        fields["mimic"] = ("Um deles é um texto disfarçado de número! Converta com int(...) ou float(...)."
                           if "str" in types_in else "")
    if rule is None:
        rule = _find_rule(mro_names, msg or "") or _rule("generic")
    monster = rule.get("monster") or RULES["monsters"].get(tname) or next(
        (RULES["monsters"][n] for n in mro_names if n in RULES["monsters"]), RULES["monsters"].get("default"))
    return {"type": tname, "line": line, "col": col, "rule": rule["id"],
            "pt": _fill(rule, fields), "monster": monster, "original": _original(exc)}


def timeout_error():
    r = _rule("timeout")
    return {"type": "Timeout", "line": None, "col": None, "rule": "timeout", "pt": r["pt"] if r else "Tempo esgotado.",
            "monster": RULES["monsters"].get("StepLimit"), "original": "Timeout: the program took too long"}

"""Selos de Licença: verifica, antes de rodar, se o código só usa recursos liberados.

Lê a árvore sintática (ast) do código e procura nós que exigem um selo
que o jogador ainda não comprou na lojinha da Tia Nanda.
"""
import ast

SEALS = {
    "badge": "Selo do Crachá",
    "voice": "Selo da Voz",
    "label": "Selo da Etiqueta",
    "choice": "Selo da Escolha",
    "persistence": "Selo da Persistência",
    "repetition": "Selo da Repetição",
    "box": "Selo da Caixa",
    "silence": "Selo do Silêncio",
    "dictionary": "Selo do Dicionário",
    "organization": "Selo da Organização",
    "shield": "Selo do Escudo",
    "file": "Selo do Arquivo",
    "mold": "Selo do Molde",
    "autoroute": "Selo da AutoRota",
}

# Objetos da API do mundo: chamar métodos deles não exige o Selo da Etiqueta
API_OBJECTS = {"courier", "world", "pardal", "robot", "bag"}
# Mundo Programável: o personagem com o nome do jogador (ex.: thiago) também é da API. O runtime preenche a cada execução.
PLAYER_NAMES = set()


def _is_api(name):
    return name in API_OBJECTS or name in PLAYER_NAMES

# Funções embutidas que exigem selo
CALL_SEALS = {
    "input": "voice", "int": "voice", "float": "voice", "str": "voice", "bool": "voice",
    "len": "label",
    "range": "repetition", "enumerate": "repetition", "zip": "repetition",
    "list": "box", "sum": "box", "sorted": "box", "any": "box", "all": "box", "reversed": "box",
    "dict": "dictionary",
    "tuple": "organization", "set": "organization", "map": "organization", "filter": "organization",
    "open": "file",
}
LIST_ONLY_METHODS = {"append", "insert", "pop", "sort", "reverse", "clear", "extend", "remove"}

# Tipo de nó da árvore -> (selo, nome amigável do recurso)
NODE_SEALS = {
    ast.For: ("repetition", "for"),
    ast.While: ("persistence", "while"),
    ast.Break: ("persistence", "break"),
    ast.Continue: ("persistence", "continue"),
    ast.If: ("choice", "if"),
    ast.IfExp: ("choice", "if/else numa linha"),
    ast.BoolOp: ("choice", "and/or"),
    ast.Compare: ("choice", "comparações (==, <, >...)"),
    ast.Match: ("choice", "match"),
    ast.Subscript: ("label", "colchetes [ ] (índice/fatiamento)"),
    ast.List: ("box", "listas [ ]"),
    ast.FunctionDef: ("silence", "def"),
    ast.Return: ("silence", "return"),
    ast.Dict: ("dictionary", "dicionários { }"),
    ast.Tuple: ("organization", "tuplas"),
    ast.Set: ("organization", "sets"),
    ast.Lambda: ("organization", "lambda"),
    ast.ListComp: ("organization", "list comprehension"),
    ast.SetComp: ("organization", "set comprehension"),
    ast.DictComp: ("organization", "dict comprehension"),
    ast.GeneratorExp: ("organization", "expressão geradora"),
    ast.Starred: ("organization", "* (desempacotar)"),
    ast.Try: ("shield", "try/except"),
    ast.Raise: ("shield", "raise"),
    ast.Assert: ("shield", "assert"),
    ast.Global: ("shield", "global"),
    ast.Nonlocal: ("shield", "nonlocal"),
    ast.Import: ("file", "import"),
    ast.ImportFrom: ("file", "from ... import"),
    ast.With: ("file", "with"),
    ast.ClassDef: ("mold", "class"),
    ast.Yield: ("mold", "yield"),
    ast.YieldFrom: ("mold", "yield from"),
    ast.AsyncFunctionDef: ("autoroute", "async def"),
    ast.Await: ("autoroute", "await"),
    ast.JoinedStr: ("voice", "f-strings"),
}
if hasattr(ast, "TryStar"):
    NODE_SEALS[ast.TryStar] = ("shield", "try/except*")
if hasattr(ast, "TemplateStr"):  # t-strings do Python 3.14
    NODE_SEALS[ast.TemplateStr] = ("autoroute", "t-strings")


def node_requirement(node, parent=None):
    """Qual selo este nó exige? Devolve (selo, recurso) ou None."""
    # desempacotar (for i, fruta in enumerate(...) / x, y = ...) é do Mundo 3; devolver vários valores, do Mundo 4
    if isinstance(node, ast.Tuple) and isinstance(node.ctx, ast.Store):
        return "repetition", "desempacotar (a, b = ...)"
    if isinstance(node, ast.Tuple) and isinstance(parent, ast.Return):
        return "silence", "return com vários valores"
    # "x" in texto é do Mundo 1 (Selo da Etiqueta); as outras comparações são do Mundo 2 (Selo da Escolha)
    if isinstance(node, ast.Compare) and all(isinstance(op, (ast.In, ast.NotIn)) for op in node.ops):
        return "label", "in / not in"
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return "choice", "not"
    if isinstance(node, ast.Call):
        f = node.func
        if isinstance(f, ast.Name) and f.id in CALL_SEALS:
            return CALL_SEALS[f.id], f"{f.id}()"
        if isinstance(f, ast.Attribute):
            base = f.value
            if isinstance(base, ast.Name) and _is_api(base.id):
                return None
            if f.attr in LIST_ONLY_METHODS:
                return "box", f".{f.attr}()"
            return "label", f".{f.attr}() (métodos)"
        if any(isinstance(k, ast.keyword) and k.arg is None for k in node.keywords):
            return "organization", "** (desempacotar)"
    if isinstance(node, ast.arguments) and (node.vararg or node.kwarg):
        return "organization", "*args/**kwargs"
    for cls, req in NODE_SEALS.items():
        if isinstance(node, cls):
            return req
    return None


def _decimal_comma(node, parent):
    """Detecta `height = 1,78` (vírgula no lugar do ponto)."""
    return (isinstance(node, ast.Tuple) and isinstance(parent, ast.Assign) and len(node.elts) == 2
            and all(isinstance(e, ast.Constant) and type(e.value) is int for e in node.elts))


def check(tree, owned):
    """Procura o primeiro recurso bloqueado. Devolve um dict de erro ou None."""
    owned = set(owned) | {"badge"}
    problems = []
    parents = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    for node in ast.walk(tree):
        req = node_requirement(node, parents.get(node))
        if not req:
            continue
        seal, feature = req
        if seal in owned:
            continue
        line = getattr(node, "lineno", None) or getattr(parents.get(node), "lineno", 1)
        problems.append((line, getattr(node, "col_offset", 0), seal, feature, node))
    if not problems:
        return None
    problems.sort(key=lambda p: (p[0], p[1]))
    line, col, seal, feature, node = problems[0]
    if _decimal_comma(node, parents.get(node)):
        a, b = node.elts[0].value, node.elts[1].value
        return {
            "type": "DecimalComma", "line": line, "col": col, "seal": seal,
            "monster": "📦 Pacote-Mímico",
            "pt": f"No Python, o decimal é com ponto, não com vírgula: escreva {a}.{b} em vez de {a},{b}. "
                  "Com vírgula, o Python entende dois valores separados.",
            "original": f"line {line}: {a},{b} is a tuple, not a decimal number",
        }
    return {
        "type": "SealError", "line": line, "col": col, "seal": seal,
        "monster": "🏷️ Fiscal das Licenças",
        "pt": f"Sua licença ainda não permite {feature}. Esse recurso precisa do {SEALS[seal]}. "
              "Passe na lojinha da Tia Nanda quando ele estiver à venda.",
        "original": f"SealError: '{feature}' requires the {seal} seal (line {line})",
    }


def silence_check(tree):
    """Regra de Nym: ninguém pode falar. print() e courier.say() são proibidos; a informação sai por return."""
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        spoke = (isinstance(f, ast.Name) and f.id == "print") or (
            isinstance(f, ast.Attribute) and f.attr == "say" and isinstance(f.value, ast.Name)
            and (f.value.id == "courier" or f.value.id in PLAYER_NAMES))
        if spoke:
            name = "print()" if isinstance(f, ast.Name) else f"{f.value.id}.say()"
            return {
                "type": "SilenceError", "line": node.lineno, "col": node.col_offset,
                "monster": "🤫 Guarda do Silêncio",
                "pt": f"Em Nym ninguém pode falar: {name} é proibido aqui. "
                      "Faça a função DEVOLVER o valor com return. O console de Nym mostra o que suas funções devolvem.",
                "original": f"SilenceError: {name} is not allowed in Nym (line {node.lineno})",
            }
    return None


def warnings_for(tree, api_names=None):
    """Avisos que não impedem de rodar, como `courier.walk` sem os parênteses."""
    api_names = api_names or (API_OBJECTS | PLAYER_NAMES)
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Expr):
            continue
        v = node.value
        if isinstance(v, ast.Attribute) and isinstance(v.value, ast.Name) and v.value.id in api_names:
            out.append({"line": node.lineno, "pt":
                        f"Linha {node.lineno}: você apontou para {v.value.id}.{v.attr}, mas não mandou executar. "
                        f"Faltou o (): {v.value.id}.{v.attr}()"})
        elif isinstance(v, ast.Name) and v.id in ("print", "input"):
            out.append({"line": node.lineno, "pt":
                        f"Linha {node.lineno}: {v.id} sozinho não faz nada. Faltou o (): {v.id}(...)"})
    return out


def count_calls(tree, func_name):
    return sum(1 for n in ast.walk(tree)
               if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == func_name)


def code_lines(source):
    """Linhas de código de verdade (sem linhas vazias e sem comentários)."""
    return sum(1 for ln in source.splitlines() if ln.strip() and not ln.strip().startswith("#"))

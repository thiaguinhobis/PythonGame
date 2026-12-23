# Confere todo o conteúdo do app e gera o degraus.json.
# Uso: python validar.py   (sai com código 1 se algo estiver errado)
import json
import os
import re
import sys
import tempfile
import warnings
from pathlib import Path

warnings.simplefilter("ignore", SyntaxWarning)  # o aluno pode escrever "C:\dados"

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import conteudo  # noqa: E402
from contratos import CONTRATOS, FASES  # noqa: E402
from harness import _run  # noqa: E402

erros = []

# Regra do CLAUDE.md: nenhuma missão cobra algo que ainda não foi ensinado.
# Cada recurso do Python aparece aqui com o degrau que o ensina. O validador lê o
# código (sem textos e comentários) de cada degrau, teste, mini e projeto e acusa
# qualquer recurso usado antes do degrau dele.
ENSINA = {
    # bloco 3
    "*": "3.1", "/": "3.1", "//": "3.2", "%": "3.2", "**": "3.3", "+=": "3.4", "-=": "3.4", "*=": "3.4", "/=": "3.4",
    "round": "3.5", "abs": "3.5", "min": "3.6", "max": "3.6", "import": "3.7", "math": "3.7",
    # bloco 4
    "==": "4.1", "!=": "4.1", "<": "4.1", ">": "4.1", "<=": "4.1", ">=": "4.1",
    "if": "4.2", "else": "4.3", "elif": "4.4", "and": "4.5", "or": "4.5", "not": "4.5",
    "in": "4.6", "bool": "4.8", "match": "4.10", "case": "4.10",
    # bloco 5
    "while": "5.1", "for": "5.3", "range": "5.3", "end": "5.4", "sep": "5.4", "break": "5.6", "continue": "5.7",
    # bloco 6
    "append": "6.2", "insert": "6.2", "remove": "6.3", "pop": "6.3", "del": "6.3", "index": "6.3",
    "sum": "6.5", "sorted": "6.5", "sort": "6.5", "reverse": "6.5", "split": "6.6", "join": "6.6",
    "enumerate": "6.7", "zip": "6.7", "copy": "6.8",
    # bloco 7
    "def": "7.1", "return": "7.3", "None": "7.4", "global": "7.7", "->": "7.8",
    # bloco 8
    "get": "8.2", "keys": "8.3", "values": "8.3", "items": "8.3", "set": "8.8", "&": "8.8",
    "setdefault": "8.9",
    # bloco 9
    "try": "9.2", "except": "9.2", "as": "9.3", "finally": "9.4", "raise": "9.6", "assert": "9.7",
    # bloco 10
    "class": "10.1", "pass": "10.5", "super": "10.6", "isinstance": "10.7", "property": "10.8", "@": "10.8",
    "dataclass": "10.9", "from": "10.9",
    # bloco 11
    "lambda": "11.4", "key": "11.4", "map": "11.5", "filter": "11.5", "any": "11.6", "all": "11.6",
    "yield": "11.9", "next": "11.9",
    # bloco 12
    "statistics": "12.1", "random": "12.2", "datetime": "12.3", "date": "12.3", "timedelta": "12.3",
    "Counter": "12.4", "most_common": "12.4", "defaultdict": "12.5", "deque": "12.5", "re": "12.6",
    "findall": "12.6", "search": "12.6", "fullmatch": "12.6", "sub": "12.7", "group": "12.7",
    "deepcopy": "12.8", "__name__": "12.9",
    # bloco 13
    "open": "13.1", "read": "13.1", "close": "13.1", "readline": "13.2", "readlines": "13.2", "with": "13.3",
    "write": "13.3", "file": "13.4", "FileNotFoundError": "13.5", "csv": "13.6", "reader": "13.6", "writer": "13.6",
    "writerow": "13.6", "DictReader": "13.7", "DictWriter": "13.7", "writeheader": "13.7", "json": "13.8",
    "load": "13.8", "loads": "13.8", "dump": "13.8", "dumps": "13.8",
    # bloco 14
    "bin": "14.3", "oct": "14.3", "hex": "14.3", "^": "14.5", "~": "14.5", "<<": "14.5", ">>": "14.5",
    "is": "14.7", "id": "14.7", "ord": "14.9", "chr": "14.9", "isdigit": "14.9", "isalpha": "14.9",
    "isalnum": "14.9", "isupper": "14.9", "islower": "14.9", "isspace": "14.9",
    # bloco 15
    "nonlocal": "15.6",
    # bloco 16 (Python)
    "sqlite3": "16.1", "connect": "16.1", "execute": "16.1", "fetchall": "16.1", "executemany": "16.2",
    "fetchone": "16.4", "rowcount": "16.8", "commit": "16.8", "rollback": "16.8", "IntegrityError": "16.9",
    # bloco 16 (palavras do SQL, dentro dos textos; só contam em MAIÚSCULAS)
    "SQL:CREATE": "16.1", "SQL:INSERT": "16.1", "SQL:SELECT": "16.1", "SQL:WHERE": "16.3", "SQL:AND": "16.3",
    "SQL:OR": "16.3", "SQL:ORDER": "16.4", "SQL:DESC": "16.4", "SQL:LIMIT": "16.4", "SQL:COUNT": "16.5",
    "SQL:SUM": "16.5", "SQL:AVG": "16.5", "SQL:MIN": "16.5", "SQL:MAX": "16.5", "SQL:AS": "16.5",
    "SQL:GROUP": "16.6", "SQL:HAVING": "16.6", "SQL:JOIN": "16.7", "SQL:ON": "16.7", "SQL:UPDATE": "16.8",
    "SQL:DELETE": "16.8", "SQL:PRIMARY": "16.9", "SQL:DROP": "16.9",
}
PALAVRAS_SQL = {k[4:] for k in ENSINA if k.startswith("SQL:")}


def falha(onde, msg):
    erros.append(f"{onde}: {msg}")


def rodar(codigo, entradas=(), arquivos=None):
    # cada execução numa pasta vazia, como no navegador (um banco .db não sobra de uma para outra)
    antes = os.getcwd()
    with tempfile.TemporaryDirectory() as pasta:
        os.chdir(pasta)
        try:
            r = json.loads(_run(codigo, list(entradas), json.dumps(arquivos or {})))
        finally:
            os.chdir(antes)
    saida = "".join(t for k, t in r["partes"] if k == "o")
    return saida, r["erro"]


def norm(texto):
    return "\n".join(l.rstrip() for l in texto.strip("\n").split("\n"))


def conferir_marcas(onde, texto):
    """**negrito**, ==destaque== e !!atenção!! precisam abrir e fechar fora do `código`."""
    for i, parte in enumerate(texto.split("`")):
        if i % 2 == 0:
            for m in ("**", "==", "!!"):
                if parte.count(m) % 2:
                    falha(onde, f"marca {m} sem par em: {parte[:50]!r}")
                # código fora da crase vira marca sem querer (ex.: if a == b or c == d)
                for dentro in re.findall(re.escape(m) + "(.+?)" + re.escape(m), parte):
                    if dentro != dentro.strip():
                        falha(onde, f"parece código fora da crase: {m}{dentro}{m}")
    if texto.count("`") % 2:
        falha(onde, "crase sem par")


def conferir_pergunta(onde, q):
    conferir_marcas(onde, q["explicacao"] + " " + q.get("pergunta", ""))
    if not (0 <= q["certa"] < len(q["opcoes"])):
        falha(onde, "índice da opção certa fora da lista")
    if len(set(q["opcoes"])) != len(q["opcoes"]):
        falha(onde, "opções repetidas")
    if not q["confere"]:
        return
    saida, erro = rodar(q["codigo"], q.get("entradas", []), q.get("arquivos"))
    if q.get("erro"):
        if not erro or erro["tipo"] != q["erro"]:
            falha(onde, f"esperava {q['erro']}, veio {erro and erro['tipo']}")
        return
    if erro:
        falha(onde, f"código deu erro inesperado: {erro['texto']}")
        return
    certas = [i for i, o in enumerate(q["opcoes"]) if norm(o) == norm(saida)]
    if certas != [q["certa"]]:
        falha(onde, f"saída real {saida!r} não bate só com a opção certa (bate com {certas})")


def passa(ex, codigo):
    """Devolve a lista de problemas do código num exercício (vazia = passou)."""
    probs = []
    for i, caso in enumerate(ex["casos"], 1):
        saida, erro = rodar(codigo, caso["entradas"], ex.get("arquivos"))
        if erro:
            probs.append(f"caso {i}: {erro['tipo']}")
        elif norm(saida) != norm(caso["esperado"]):
            probs.append(f"caso {i}: saída {saida!r}")
    for padrao in ex["deve"]:
        if not re.search(padrao, codigo, re.M):
            probs.append(f"falta o padrão {padrao}")
    for padrao in ex["nao"]:
        if re.search(padrao, codigo, re.M):
            probs.append(f"tem o padrão proibido {padrao}")
    return probs


def conferir_exercicio(onde, ex):
    conferir_marcas(onde, ex["enunciado"])
    for dica in ex["dicas"]:
        conferir_marcas(onde, dica)
    if len(ex["dicas"]) != 2:
        falha(onde, "precisa de exatamente 2 dicas")
    probs = passa(ex, ex["solucao"])
    if probs:
        falha(onde, "a solução não passa: " + "; ".join(probs))
    if not passa(ex, ex["inicial"]):
        falha(onde, "o código inicial já passa sozinho")


def linhas_mudadas(a, b):
    """Quantas linhas mudam de a para b, e quais linhas de a (contando de 1) não ficam iguais."""
    import difflib
    x = [l.rstrip() for l in a.strip("\n").split("\n")]
    y = [l.rstrip() for l in b.strip("\n").split("\n")]
    iguais = set()
    for bloco in difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks():
        iguais.update(range(bloco.a, bloco.a + bloco.size))
    mexidas = {i + 1 for i in range(len(x)) if i not in iguais}
    return max(len(x), len(y)) - len(iguais), mexidas


def conferir_revisao(onde, r):
    """Revise a IA: o código da IA falha (ou passa, se está certo) e a correção mínima passa."""
    for texto in [r["pedido"], r["explicacao"], r["enunciado"], *r["dicas"]]:
        conferir_marcas(onde, texto)
    n = len(r["codigo"].split("\n"))
    if any(not (1 <= l <= n) for l in r["linhas"]):
        falha(onde, f"linhas {r['linhas']} fora do código de {n} linhas")
    probs_ia = passa(r, r["codigo"])
    if not r["linhas"]:
        if probs_ia:
            falha(onde, "marcada como sem erro, mas o código da IA não passa: " + "; ".join(probs_ia))
        if r["motivos"] or r["dicas"] or r["solucao"] != r["codigo"]:
            falha(onde, "revisão sem erro não leva motivos, dicas nem solução")
        return
    if not probs_ia:
        falha(onde, "o código da IA passa em todos os casos: o erro não aparece nos testes")
    probs = passa(r, r["solucao"])
    if probs:
        falha(onde, "a correção não passa: " + "; ".join(probs))
    mudam, mexidas = linhas_mudadas(r["codigo"], r["solucao"])
    if not 1 <= mudam <= 3:
        falha(onde, f"a correção mínima muda {mudam} linhas (de 1 a 3)")
    if not set(r["linhas"]) & mexidas:
        falha(onde, f"nenhuma das linhas {r['linhas']} muda na correção (mudam {sorted(mexidas)})")
    if len(r["dicas"]) != 2:
        falha(onde, "precisa de exatamente 2 dicas")
    if not 3 <= len(r["motivos"]) <= 4 or not 0 <= r["certo"] < len(r["motivos"]) or len(set(r["motivos"])) != len(r["motivos"]):
        falha(onde, "motivos: 3 ou 4 opções diferentes, com a certa dentro da lista")


def recursos(codigo):
    """Nomes e operadores usados no código, sem contar textos e comentários."""
    import io
    import tokenize
    achados = set()
    try:
        for t in tokenize.generate_tokens(io.StringIO(codigo).readline):
            if t.type in (tokenize.NAME, tokenize.OP):
                achados.add(t.string)
            elif t.type == tokenize.STRING and "sqlite3" in codigo:  # só textos de quem usa banco
                achados.update("SQL:" + p for p in re.findall(r"\b[A-Z]+\b", t.string) if p in PALAVRAS_SQL)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass  # código quebrado de propósito (ex.: exercício de achar o erro)
    return achados


def conferir_ordem():
    pos = {d["id"]: i for i, d in enumerate(conteudo.DEGRAUS)}
    for r, deg in ENSINA.items():
        if deg not in pos:
            falha("ENSINA", f"{r!r} aponta para o degrau {deg}, que não existe")
    ultimo = {}
    for d in conteudo.DEGRAUS:
        ultimo[d["bloco"]] = d["id"]

    def checar(onde, limite, *codigos):
        for codigo in codigos:
            for r in recursos(codigo or ""):
                if r in ENSINA and ENSINA[r] in pos and pos[ENSINA[r]] > pos[limite]:
                    falha(onde, f"usa {r!r}, que só é ensinado no degrau {ENSINA[r]}")

    def so_memoria(onde, *codigos):
        """Fora dos projetos, o banco é sempre ":memory:" (o app não tem disco)."""
        for codigo in codigos:
            for arg in re.findall(r"sqlite3\.connect\(([^)]*)\)", codigo or ""):
                if arg.strip() not in ('":memory:"', "':memory:'"):
                    falha(onde, f"sqlite3.connect({arg}): fora dos projetos, use \":memory:\"")

    for d in conteudo.DEGRAUS:
        so_memoria(f"degrau {d['id']}", d["exemplo"], d["prever"]["codigo"], d["investigar"]["codigo"],
                   d["exercicio"]["solucao"], d["exercicio"]["inicial"], d["desafio"]["solucao"], d["desafio"]["inicial"])
    for m in conteudo.MINI:
        so_memoria(f"mini {m['id']}", m["solucao"], m["inicial"])
    for f in FASES:
        so_memoria(f"contrato {f['id']}", f["solucao"], f["inicial"])
    for b, qs in conteudo.TESTES.items():
        so_memoria(f"teste {b}", *(q["codigo"] for q in qs))

    for d in conteudo.DEGRAUS:
        qs = [d["prever"], d["investigar"]]
        checar(f"degrau {d['id']}", d["id"], d["exemplo"], *(q["codigo"] for q in qs),
               d["exercicio"]["solucao"], d["desafio"]["solucao"])
        if "revisar" in d:
            checar(f"degrau {d['id']} revisar", d["id"], d["revisar"]["codigo"], d["revisar"]["solucao"])
    for b, qs in conteudo.TESTES.items():
        for i, q in enumerate(qs, 1):
            checar(f"teste {b} q{i}", ultimo[b], q["codigo"])
    for m in conteudo.MINI:
        checar(f"mini {m['id']}", m["requer"], m["solucao"])
    for f in FASES:
        checar(f"contrato {f['id']}", f["requer"], f["solucao"], f["inicial"])
    for p in conteudo.PROJETOS:
        checar(f"projeto {p['id']}", ultimo[p["bloco"]], p["solucao"])


def main():
    ids = [d["id"] for d in conteudo.DEGRAUS]
    if len(ids) != len(set(ids)):
        falha("geral", "ids repetidos")
    blocos = {b["id"] for b in conteudo.BLOCOS}
    for d in conteudo.DEGRAUS:
        onde = f"degrau {d['id']}"
        if d["bloco"] not in blocos:
            falha(onde, "bloco inexistente")
        conferir_marcas(onde, d["cartao"])
        palavras = len(re.sub(r"`[^`]*`", "x", d["cartao"]).replace("**", "").replace("==", "").replace("!!", "").split())
        if palavras > 60:
            falha(onde, f"cartão com {palavras} palavras (máx. 60)")
        saida, erro = rodar(d["exemplo"], d.get("exemplo_entradas", []), d.get("exemplo_arquivos"))
        if erro and not d.get("exemplo_erro"):
            falha(onde, f"exemplo deu erro: {erro['texto']}")
        for v, seg, _ in d.get("video", []):
            if v not in (1, 2) or not isinstance(seg, int):
                falha(onde, "vídeo inválido")
        conferir_pergunta(onde + " prever", d["prever"])
        conferir_pergunta(onde + " investigar", d["investigar"])
        conferir_exercicio(onde + " exercício", d["exercicio"])
        conferir_exercicio(onde + " desafio", d["desafio"])
        if "revisar" in d:
            conferir_revisao(onde + " revisar", d["revisar"])
    for b, qs in conteudo.TESTES.items():
        if len(qs) != 5:
            falha(f"teste {b}", "precisa de 5 perguntas")
        for i, q in enumerate(qs, 1):
            conferir_pergunta(f"teste {b} q{i}", q)
            if q.get("conceito") not in {d["id"] for d in conteudo.DEGRAUS if d["bloco"] == b}:
                falha(f"teste {b} q{i}", f"conceito {q.get('conceito')!r} não é um degrau do bloco {b}")
    for p in conteudo.PROJETOS:
        for i, caso in enumerate(p["casos"], 1):
            saida, erro = rodar(p["solucao"], caso["entradas"], p.get("arquivos"))
            linhas = [l.rstrip() for l in saida.split("\n")]
            if erro:
                falha(f"projeto {p['id']}", f"solução deu {erro['texto']}")
            for e in caso["esperado"]:
                if e not in linhas:
                    falha(f"projeto {p['id']} caso {i}", f"falta a linha {e!r}")
        modelo = p["modelo_saida"].split("\n")
        if modelo != p["casos"][0]["esperado"]:
            falha(f"projeto {p['id']}", "modelo_saida diferente do caso 1")

    conferir_ordem()
    if [b["id"] for b in conteudo.BLOCOS] != list(range(len(conteudo.BLOCOS))):
        falha("geral", "os blocos precisam ser 0, 1, 2... sem buracos")
    mids = [m["id"] for m in conteudo.MINI]
    if len(mids) != len(set(mids)):
        falha("mini", "ids repetidos")
    por_id = {d["id"]: d for d in conteudo.DEGRAUS}
    for m in conteudo.MINI:
        onde = f"mini {m['id']}"
        if m["requer"] not in por_id or por_id[m["requer"]]["bloco"] != m["bloco"]:
            falha(onde, f"requer {m['requer']!r} não é um degrau do bloco {m['bloco']}")
        if m["nivel"] not in (1, 2, 3):
            falha(onde, "nível precisa ser 1, 2 ou 3")
        conferir_exercicio(onde, m)
    ordem_deg = {d["id"]: i for i, d in enumerate(conteudo.DEGRAUS)}.get
    fids = [f["id"] for f in FASES]
    if len(fids) != len(set(fids)):
        falha("contratos", "ids repetidos")
    for c in CONTRATOS:
        if [f["fase"] for f in c["fases"]] != [1, 2, 3]:
            falha(f"contrato {c['id']}", "precisa das fases 1, 2 e 3")
        if [ordem_deg(f["requer"]) for f in c["fases"]] != sorted(ordem_deg(f["requer"]) for f in c["fases"]):
            falha(f"contrato {c['id']}", "as fases precisam abrir em ordem")
    for f in FASES:
        onde = f"contrato {f['id']}"
        if f["requer"] not in por_id:
            falha(onde, f"requer {f['requer']!r} não é um degrau")
        conferir_marcas(onde, f["pedido"])
        conferir_exercicio(onde, f)  # já exige que o rascunho da IA (inicial) não passe
        if f["ia"] and len(f["inicial"].strip().split("\n")) < 3:
            falha(onde, "rascunho da IA curto demais")
    for b in blocos:
        if not any(p["bloco"] == b for p in conteudo.PROJETOS):
            falha(f"bloco {b}", "precisa de um projeto de VS Code")
        if not any(m["bloco"] == b for m in conteudo.MINI):
            falha(f"bloco {b}", "precisa de pelo menos um mini-projeto")

    if erros:
        print(f"[FALHOU] {len(erros)} problema(s):")
        for e in erros:
            print(" -", e)
        sys.exit(1)

    dados = {
        "versao": 1,
        "harness": (AQUI / "harness.py").read_text(encoding="utf-8"),
        "blocos": conteudo.BLOCOS,
        "degraus": [{**d, "video": [list(v) for v in d["video"]]} for d in conteudo.DEGRAUS],
        "testes": {str(k): v for k, v in conteudo.TESTES.items()},
        "projetos": conteudo.PROJETOS,
        "mini": conteudo.MINI,
        "contratos": CONTRATOS,
    }
    (AQUI / "degraus.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    # Também embute os dados no index.html (o app do iPhone não baixa arquivos separados).
    # "<" vira \\u003c para o texto nunca fechar a tag <script> antes da hora.
    pagina = (AQUI / "index.html").read_text(encoding="utf-8")
    abre, fecha = '<script type="application/json" id="dados">', "</script>"
    ini = pagina.index(abre) + len(abre)
    fim = pagina.index(fecha, ini)
    embutido = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (AQUI / "index.html").write_text(pagina[:ini] + embutido + pagina[fim:], encoding="utf-8")
    n = len(conteudo.DEGRAUS)
    revs = [d["revisar"] for d in conteudo.DEGRAUS if "revisar" in d]
    print(f"[OK] {n} degraus, {sum(len(q) for q in conteudo.TESTES.values())} perguntas de teste, "
          f"{len(conteudo.PROJETOS)} projetos, {len(conteudo.MINI)} mini-projetos, {len(CONTRATOS)} contratos ({len(FASES)} fases), "
          f"{len(revs)} revisões de IA ({sum(1 for r in revs if not r['linhas'])} sem erro). degraus.json gerado.")


main()

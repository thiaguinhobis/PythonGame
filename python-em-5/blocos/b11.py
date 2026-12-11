# Bloco 11: Python fluente. Compreensões, lambda e key, map/filter, any/all,
# *args/**kwargs, recursão e geradores.
from base import C, E, M, P

BLOCO = {"id": 11, "titulo": "Python fluente",
         "resumo": "O jeito Python de escrever: compreensões, funções de uma linha, ordenar por qualquer critério, recursão e geradores."}

DEGRAUS = [
    {
        "id": "11.1", "bloco": 11, "titulo": "Compreensão de lista",
        "termos": ["list comprehension", "expression", "iterable"],
        "video": [],
        "cartao": "`[expressão for item in lista]` ==cria uma lista nova numa linha==: `dobros = [x * 2 for x in nums]`. É o mesmo que o for com append, só que mais curto. Leia assim: **\"x vezes 2, para cada x em nums\"**. A lista original não muda.",
        "exemplo": C('''
litros = [1200, 950, 1300]
m3 = [l / 1000 for l in litros]
print(m3)
nomes = ["ana", "bia"]
print([n.title() for n in nomes])
print([i * i for i in range(1, 6)])
'''),
        "prever": P('''
print([len(p) for p in ["sol", "água", "ar"]])
''', ["[3, 4, 2]", "[3, 5, 2]", "9", "['sol', 'água', 'ar']"], 0,
            "Para cada palavra, ==entra na lista nova o len dela==. água tem 4 letras."),
        "investigar": P('''
v = [1, 2, 3]
r = [x * 10 for x in v]
print(v, r)
''', ["[1, 2, 3] [10, 20, 30]", "[10, 20, 30] [10, 20, 30]", "[1, 2, 3] [1, 2, 3]", "[10, 20, 30] [1, 2, 3]"], 0,
            "A compreensão **monta uma lista nova**: v continua igual."),
        "exercicio": E("Pergunte números inteiros separados por espaço. Usando compreensão, mostre a lista de inteiros e depois a lista dos quadrados.",
                       [(["1 2 3"], "[1, 2, 3]\n[1, 4, 9]"), (["5"], "[5]\n[25]")],
                       ["nums = [int(t) for t in input().split()]", "quadrados = [n * n for n in nums]"],
                       '''
nums = [int(t) for t in input("Números? ").split()]
print(nums)
print([n * n for n in nums])
''', deve=[r"\[[^\]]*\bfor\b[^\]]*\bin\b"], nao=[r"append\("]),
        "desafio": E("A lista `precos` (em reais) e a `cotacao` estão no editor. Com uma compreensão, monte os textos em dólar com 2 casas e mostre-os separados por `, `: `US$ 9.98, US$ 2.50, US$ 1.60`.",
                     [([], "US$ 9.98, US$ 2.50, US$ 1.60")],
                     ["Cada item da lista nova é uma f-string: f\"US$ {p / cotacao:.2f}\".", "\", \".join(lista)"],
                     '''
precos = [49.9, 12.5, 8.0]
cotacao = 5.0
textos = [f"US$ {p / cotacao:.2f}" for p in precos]
print(", ".join(textos))
''', inicial="precos = [49.9, 12.5, 8.0]\ncotacao = 5.0", deve=[r"\bfor \w+ in precos\]"], nao=[r"append\("]),
    },
    {
        "id": "11.2", "bloco": 11, "titulo": "Compreensão com if",
        "termos": ["filter", "conditional expression", "comprehension"],
        "video": [],
        "cartao": "Um `if` **no fim** filtra: `[x for x in nums if x > 100]`, ==só entra quem passa==. Para **trocar o valor** em vez de filtrar, a expressão condicional vai **na frente**: `[\"alto\" if x > 100 else \"ok\" for x in nums]`. Resumo: if no fim filtra; if-else na frente transforma.",
        "exemplo": C('''
leituras = [120, 95, 130, 80]
altas = [x for x in leituras if x > 100]
rotulos = ["alto" if x > 100 else "ok" for x in leituras]
print(altas)
print(rotulos)
'''),
        "prever": P('''
print([x for x in range(10) if x % 3 == 0])
''', ["[0, 3, 6, 9]", "[3, 6, 9]", "[0, 1, 2]", "[True, False, False, True]"], 0,
            "Só entram os números com resto 0 na divisão por 3. ==O 0 também passa==."),
        "investigar": P('''
print([x if x > 0 else 0 for x in [-2, 5, -1, 3]])
''', ["[0, 5, 0, 3]", "[5, 3]", "[-2, 5, -1, 3]", "Dá erro"], 0,
            "if-else na frente: ==todos entram==, mas os negativos viram 0."),
        "exercicio": E("A lista `emails` está no editor. Com uma compreensão, monte a lista dos que têm `@` e mostre-a; depois mostre `Válidos: 2`.",
                       [([], "['ana@agro.com', 'caio@rio.com']\nVálidos: 2")],
                       ["[e for e in emails if \"@\" in e]", "Válidos é o len da lista nova."],
                       '''
emails = ["ana@agro.com", "bia.agro.com", "caio@rio.com", ""]
validos = [e for e in emails if "@" in e]
print(validos)
print("Válidos:", len(validos))
''', inicial='emails = ["ana@agro.com", "bia.agro.com", "caio@rio.com", ""]', deve=[r"\bfor\b[^\]]*\bif\b"], nao=[r"append\("]),
        "desafio": E("A lista `clientes` (dicionários) está no editor. Numa compreensão só, monte a lista com os nomes **em maiúsculas** de quem tem plano `Pro` e mostre-a.",
                     [([], "['AGROVALE', 'RIO AZUL']")],
                     ["A expressão da frente é c[\"nome\"].upper(); o filtro vai no fim.", "`[c[\"nome\"].upper() for c in clientes if c[\"plano\"] == \"Pro\"]`"],
                     '''
clientes = [{"nome": "AgroVale", "plano": "Pro"}, {"nome": "Sítio Sol", "plano": "Básico"}, {"nome": "Rio Azul", "plano": "Pro"}]
print([c["nome"].upper() for c in clientes if c["plano"] == "Pro"])
''', inicial='clientes = [{"nome": "AgroVale", "plano": "Pro"}, {"nome": "Sítio Sol", "plano": "Básico"}, {"nome": "Rio Azul", "plano": "Pro"}]',
                     deve=[r"\bfor\b[^\]]*\bif\b"], nao=[r"append\("]),
    },
    {
        "id": "11.3", "bloco": 11, "titulo": "Compreensão de dicionário e de set",
        "termos": ["dict comprehension", "set comprehension", "invert"],
        "video": [],
        "cartao": "Com **chaves**, a compreensão monta um dicionário ou um set. `{nome: len(nome) for nome in nomes}` ==cria pares chave: valor==; `{c for c in cidades}` cria um set, sem repetir. Truque útil: inverter um dicionário com `{v: k for k, v in d.items()}`.",
        "exemplo": C('''
precos = {"sensor": 50.0, "cabo": 12.0}
com_aumento = {item: p * 1.5 for item, p in precos.items()}
print(com_aumento)
registros = [{"cidade": "Itu"}, {"cidade": "Sorocaba"}, {"cidade": "Itu"}]
cidades = {r["cidade"] for r in registros}
print(sorted(cidades))
'''),
        "prever": P('''
print({x: x * x for x in range(1, 4)})
''', ["{1: 1, 2: 4, 3: 9}", "[1, 4, 9]", "{1, 4, 9}", "{0: 0, 1: 1, 2: 4}"], 0,
            "Para cada x, ==a chave é x e o valor é x vezes x==. range(1, 4) vai de 1 a 3."),
        "investigar": P('''
d = {"a": 1, "b": 2}
print({v: k for k, v in d.items()})
''', ["{1: 'a', 2: 'b'}", "{'a': 1, 'b': 2}", "{'1': 'a', '2': 'b'}", "Dá erro"], 0,
            "Os papéis trocam: ==o valor vira chave e a chave vira valor==."),
        "exercicio": E("Pergunte palavras numa linha e mostre, com uma compreensão de dicionário, cada palavra com o seu tamanho.",
                       [(["sol água"], "{'sol': 3, 'água': 4}"), (["ok"], "{'ok': 2}")],
                       ["Percorra input().split().", "{p: len(p) for p in palavras}"],
                       '''
palavras = input("Palavras? ").split()
print({p: len(p) for p in palavras})
''', deve=[r"\{[^}]*:[^}]*\bfor\b"]),
        "desafio": E("O dicionário `consumo` (m³) está no editor. Numa compreensão, monte um dicionário só com os clientes acima de 300 m³, com o valor **em litros** (×1000), e mostre-o.",
                     [([], "{'AgroVale': 320000, 'Rio Azul': 480000}")],
                     ["Percorra consumo.items() e filtre com if no fim.", "{c: m * 1000 for c, m in consumo.items() if m > 300}"],
                     '''
consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}
print({c: m * 1000 for c, m in consumo.items() if m > 300})
''', inicial='consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}', deve=[r"\{[^}]*:[^}]*\bfor\b[^}]*\bif\b"]),
    },
    {
        "id": "11.4", "bloco": 11, "titulo": "lambda e ordenar por critério",
        "termos": ["lambda", "key", "sort by"],
        "video": [],
        "cartao": "`lambda x: x * 2` é uma ==função pequena, sem nome e de uma linha== (ela devolve a expressão). O uso mais comum: dizer ao sorted, max e min **o que comparar**, com `key=`: `sorted(clientes, key=lambda c: c[1])` ordena pelo segundo item. Qualquer função serve como key, até `len`. `reverse=True` inverte.",
        "exemplo": C('''
clientes = [("AgroVale", 320), ("Sítio Sol", 150), ("Rio Azul", 480)]
por_consumo = sorted(clientes, key=lambda c: c[1], reverse=True)
print(por_consumo)
print(max(clientes, key=lambda c: c[1]))
dobro = lambda x: x * 2
print(dobro(21))
'''),
        "prever": P('''
print(sorted(["banana", "kiwi", "uva"], key=len))
''', ["['uva', 'kiwi', 'banana']", "['banana', 'kiwi', 'uva']", "[3, 4, 6]", "['kiwi', 'uva', 'banana']"], 0,
            "Com key=len, ==a comparação é pelo tamanho==: 3, 4 e 6 letras."),
        "investigar": P('''
print(min(["b", "A", "c"], key=lambda s: s.lower()))
''', ["A", "b", "a", "c"], 0,
            "A comparação usa a versão minúscula, mas ==o que volta é o item original==: \"A\"."),
        "exercicio": E("A lista `chamados` está no editor. Mostre cada cliente, do que gastou **mais horas** para o que gastou menos, no formato `Rio Azul: 9h`.",
                       [([], "Rio Azul: 9h\nAgroVale: 5h\nSítio Sol: 2h")],
                       ["sorted(chamados, key=lambda c: c[\"horas\"], reverse=True)", "Depois, um for para mostrar cada um."],
                       '''
chamados = [{"cliente": "AgroVale", "horas": 5}, {"cliente": "Sítio Sol", "horas": 2}, {"cliente": "Rio Azul", "horas": 9}]
for c in sorted(chamados, key=lambda c: c["horas"], reverse=True):
    print(f"{c['cliente']}: {c['horas']}h")
''', inicial='chamados = [{"cliente": "AgroVale", "horas": 5}, {"cliente": "Sítio Sol", "horas": 2}, {"cliente": "Rio Azul", "horas": 9}]',
                       deve=[r"key\s*=\s*lambda"]),
        "desafio": E("Pergunte palavras numa linha e mostre-as ordenadas pelo tamanho e, no empate, em ordem alfabética, separadas por espaço.",
                     [(["sol ar mar água céu"], "ar céu mar sol água"), (["b a"], "a b")],
                     ["Uma key pode devolver uma tupla: as tuplas se comparam item a item, primeiro o tamanho, depois o texto.",
                      "sorted(palavras, key=lambda p: (len(p), p))"],
                     '''
palavras = input("Palavras? ").split()
print(" ".join(sorted(palavras, key=lambda p: (len(p), p))))
''', deve=[r"key\s*=\s*lambda"]),
    },
    {
        "id": "11.5", "bloco": 11, "titulo": "map e filter",
        "termos": ["map", "filter", "lazy"],
        "video": [],
        "cartao": "`map(função, lista)` ==aplica a função a cada item==; `filter(função, lista)` **deixa só os que dão True**. Os dois devolvem um objeto preguiçoso: use `list(...)` para ver. Clássico: `list(map(int, linha.split()))` converte uma linha inteira em números. A compreensão costuma ser mais legível, mas map e filter aparecem em código alheio e no PCEP.",
        "exemplo": C('''
linha = "10 20 30"
nums = list(map(int, linha.split()))
print(nums, sum(nums))
pares = list(filter(lambda x: x % 2 == 0, [1, 2, 3, 4]))
print(pares)
'''),
        "prever": P('''
print(list(map(lambda x: x + 1, [1, 2, 3])))
''', ["[2, 3, 4]", "[1, 2, 3]", "9", "[1, 2, 3, 1]"], 0,
            "map ==aplica a função a cada item== e o list mostra o resultado."),
        "investigar": P('''
print(list(filter(lambda s: len(s) > 2, ["ab", "abc", "", "abcd"])))
''', ["['abc', 'abcd']", "['ab', 'abc', 'abcd']", "[False, True, False, True]", "[3, 4]"], 0,
            "filter não muda os itens: ==só decide quem fica==."),
        "exercicio": E("Pergunte números decimais numa linha e, com `map(float, ...)`, mostre `Soma: 6.5` e `Maior: 3.5`.",
                       [(["1.5 1.5 3.5"], "Soma: 6.5\nMaior: 3.5"), (["2"], "Soma: 2.0\nMaior: 2.0")],
                       ["nums = list(map(float, input().split()))", "sum(nums) e max(nums)."],
                       '''
nums = list(map(float, input("Números? ").split()))
print("Soma:", sum(nums))
print("Maior:", max(nums))
''', deve=[r"map\(\s*float"]),
        "desafio": E("Pergunte códigos numa linha. Com `map`, deixe todos em maiúsculas; com `filter`, mantenha só os que começam com `S`. Mostre a lista.",
                     [(["s1 x2 S3 a4"], "['S1', 'S3']"), (["b1"], "[]")],
                     ["maiusculos = map(lambda c: c.upper(), codigos)", "list(filter(lambda c: c.startswith(\"S\"), maiusculos))"],
                     '''
codigos = input("Códigos? ").split()
maiusculos = map(lambda c: c.upper(), codigos)
print(list(filter(lambda c: c.startswith("S"), maiusculos)))
''', deve=[r"map\(", r"filter\("]),
    },
    {
        "id": "11.6", "bloco": 11, "titulo": "any e all",
        "termos": ["any", "all", "predicate"],
        "video": [],
        "cartao": "`any(lista)` é True se ==pelo menos um item== for verdadeiro; `all(lista)` só se **todos** forem. Junte com uma compreensão: `any(x > 500 for x in leituras)` pergunta \"alguma leitura passou de 500?\" (sem os colchetes também funciona). Lista vazia: `any` dá False e `all` dá True.",
        "exemplo": C('''
leituras = [120, 95, 620]
print(any(x > 500 for x in leituras))
print(all(x > 0 for x in leituras))
campos = ["Ana", "ana@agro.com", ""]
print(all(campos))
'''),
        "prever": P('''
print(any([0, "", None]), all([1, "a", [0]]))
''', ["False True", "True False", "False False", "True True"], 0,
            "0, \"\" e None ==são todos falsos==. Já [0] é uma lista com um item: verdadeira."),
        "investigar": P('''
print(any([]), all([]))
''', ["False True", "False False", "True True", "Dá erro"], 0,
            "Na lista vazia, **ninguém é verdadeiro** (any False) e ==ninguém quebra a regra== (all True)."),
        "exercicio": E("Pergunte leituras inteiras numa linha e mostre `Algum alerta: True` (alguma acima de 500) e `Todas válidas: True` (todas 0 ou mais).",
                       [(["120 620 95"], "Algum alerta: True\nTodas válidas: True"), (["10 -3"], "Algum alerta: False\nTodas válidas: False")],
                       ["Converta com [int(t) for t in input().split()].", "any(x > 500 for x in nums) e all(x >= 0 for x in nums)."],
                       '''
nums = [int(t) for t in input("Leituras? ").split()]
print("Algum alerta:", any(x > 500 for x in nums))
print("Todas válidas:", all(x >= 0 for x in nums))
''', deve=[r"any\(", r"all\("]),
        "desafio": E("Pergunte uma senha e mostre `Senha forte` se ela tiver 8 caracteres ou mais, algum número e alguma letra maiúscula. Senão, `Senha fraca`.",
                     [(["Agua2024"], "Senha forte"), (["agua2024"], "Senha fraca"), (["Ab1"], "Senha fraca"), (["AguaLimpa"], "Senha fraca")],
                     ["Algum número: any(c in \"0123456789\" for c in senha).", "Alguma maiúscula: any(c in \"ABCDEFGHIJKLMNOPQRSTUVWXYZ\" for c in senha)."],
                     '''
senha = input("Senha? ")
tem_numero = any(c in "0123456789" for c in senha)
tem_maiuscula = any(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for c in senha)
if len(senha) >= 8 and tem_numero and tem_maiuscula:
    print("Senha forte")
else:
    print("Senha fraca")
''', deve=[r"any\("]),
    },
    {
        "id": "11.7", "bloco": 11, "titulo": "*args e **kwargs",
        "termos": ["*args", "**kwargs", "unpacking"],
        "video": [],
        "cartao": "`def somar(*nums):` aceita ==quantos argumentos vierem==; dentro, nums é uma **tupla**. `def ficha(**dados):` aceita argumentos nomeados quaisquer; dentro, dados é um **dicionário**. Na chamada, o `*` faz o contrário: `print(*lista)` passa cada item separado.",
        "exemplo": C('''
def media(*valores):
    return sum(valores) / len(valores)

def ficha(nome, **extras):
    print("Cliente:", nome)
    for chave, valor in extras.items():
        print(f"  {chave}: {valor}")

print(media(10, 20, 30))
ficha("AgroVale", cidade="Sorocaba", sensores=12)
nums = [1, 2, 3]
print(*nums)
'''),
        "prever": P('''
def f(*a):
    return len(a)

print(f(), f(1, 2, 3))
''', ["0 3", "Dá TypeError", "1 3", "0 1"], 0,
            "Sem argumentos, ==a tupla fica vazia==. Com três, ela tem três itens."),
        "investigar": P('''
def f(**k):
    return k

print(f(a=1, b=2))
''', ["{'a': 1, 'b': 2}", "(1, 2)", "['a', 'b']", "Dá erro"], 0,
            "Os argumentos nomeados ==viram um dicionário==: o nome é a chave."),
        "exercicio": E("Escreva `maior_de(*nums)`, que devolve o maior número recebido, ou `None` se não receber nenhum. O uso está no editor.",
                       [([], "9\nNone")],
                       ["`if len(nums) == 0: return None`", "Senão, return max(nums)."],
                       '''
def maior_de(*nums):
    if len(nums) == 0:
        return None
    return max(nums)

print(maior_de(3, 9, 2))
print(maior_de())
''', inicial="# escreva maior_de aqui\n\nprint(maior_de(3, 9, 2))\nprint(maior_de())", deve=[r"def maior_de\(\s*\*\w+\s*\)"]),
        "desafio": E("Escreva `montar_url(base, **params)`, que devolve a base e, se houver parâmetros, `?` e os pares `nome=valor` ligados por `&`. O uso está no editor.",
                     [([], "api.agua.com/leituras?sensor=S1&dia=10\napi.agua.com/status")],
                     ["partes = [f\"{k}={v}\" for k, v in params.items()]", "Se a lista estiver vazia, devolva só a base; senão, base + \"?\" + \"&\".join(partes)."],
                     '''
def montar_url(base, **params):
    partes = [f"{k}={v}" for k, v in params.items()]
    if len(partes) == 0:
        return base
    return base + "?" + "&".join(partes)

print(montar_url("api.agua.com/leituras", sensor="S1", dia=10))
print(montar_url("api.agua.com/status"))
''', inicial='# escreva montar_url aqui\n\nprint(montar_url("api.agua.com/leituras", sensor="S1", dia=10))\nprint(montar_url("api.agua.com/status"))',
                     deve=[r"\*\*params"]),
    },
    {
        "id": "11.8", "bloco": 11, "titulo": "Recursão",
        "termos": ["recursion", "base case", "RecursionError"],
        "video": [],
        "cartao": "Uma função **recursiva** ==chama a si mesma com um problema menor==. Ela precisa de duas partes: o **caso base** (onde para) e o **passo** (chama a si com algo menor). Ex.: `fatorial(n)` é `n * fatorial(n - 1)`, e `fatorial(1)` é 1. !!Sem caso base, ela não para!!: RecursionError. Brilha em coisas aninhadas, como pastas dentro de pastas.",
        "exemplo": C('''
def contagem(n):
    if n == 0:
        print("Fogo!")
        return
    print(n)
    contagem(n - 1)

def fatorial(n):
    if n <= 1:
        return 1
    return n * fatorial(n - 1)

contagem(3)
print(fatorial(5))
'''),
        "prever": P('''
def soma(n):
    if n == 0:
        return 0
    return n + soma(n - 1)

print(soma(4))
''', ["10", "4", "0", "Dá RecursionError"], 0,
            "soma(4) = 4 + soma(3) = 4 + 3 + 2 + 1 + ==0, o caso base==. Total: 10."),
        "investigar": P(None, [
            "Ela se chama para sempre, até o Python parar com RecursionError",
            "Ela devolve None",
            "Ela roda uma vez só",
            "O Python descobre o caso base sozinho"], 0,
            "Cada chamada ocupa memória. Sem caso base, ==as chamadas se acumulam até o limite==, e o Python para com RecursionError.",
            confere=False, pergunta="O que acontece com uma função recursiva que não tem caso base?"),
        "exercicio": E("Escreva `potencia(base, exp)` **recursiva**, sem usar `**`: `potencia(b, 0)` é 1 e `potencia(b, e)` é `b * potencia(b, e - 1)`. Pergunte base e expoente (inteiros) e mostre o resultado.",
                       [(["2", "10"], "1024"), (["5", "0"], "1"), (["3", "3"], "27")],
                       ["Caso base: `if exp == 0: return 1`.", "Passo: return base * potencia(base, exp - 1)."],
                       '''
def potencia(base, exp):
    if exp == 0:
        return 1
    return base * potencia(base, exp - 1)

b = int(input("Base? "))
e = int(input("Expoente? "))
print(potencia(b, e))
''', deve=[r"def potencia[\s\S]*return[^\n]*potencia\("], nao=[r"\*\*", r"\bfor\b", r"\bwhile\b"]),
        "desafio": E("Escreva `somar_tudo(item)` **recursiva**: se o item for uma lista, soma `somar_tudo` de cada elemento; senão, devolve o próprio número. Com a lista aninhada do editor, mostre `15`.",
                     [([], "15")],
                     ["Caso base: se não for lista (isinstance(item, list) é False), return item.", "Passo: total = 0; for x in item: total += somar_tudo(x)."],
                     '''
def somar_tudo(item):
    if not isinstance(item, list):
        return item
    total = 0
    for x in item:
        total += somar_tudo(x)
    return total

dados = [1, [2, 3], [4, [5]]]
print(somar_tudo(dados))
''', inicial="dados = [1, [2, 3], [4, [5]]]", deve=[r"isinstance\(", r"def somar_tudo[\s\S]+somar_tudo\("]),
    },
    {
        "id": "11.9", "bloco": 11, "titulo": "Geradores: um valor por vez",
        "termos": ["generator", "yield", "next"],
        "video": [],
        "cartao": "Uma função com `yield` vira um **gerador**: ==entrega um valor, pausa e continua de onde parou== quando pedem o próximo, no for ou com `next(g)`. Ela não monta a lista inteira na memória: ótimo para arquivos grandes e sequências sem fim. A versão curta usa parênteses: `(x * 2 for x in nums)`. Quando acaba, `next` dá StopIteration.",
        "exemplo": C('''
def leituras_simuladas(n):
    for i in range(1, n + 1):
        yield i * 10

for valor in leituras_simuladas(3):
    print("Leitura:", valor)

g = leituras_simuladas(2)
print(next(g), next(g))
print(sum(x * x for x in range(4)))
'''),
        "prever": P('''
def g():
    yield "a"
    yield "b"

for x in g():
    print(x, end="")
''', ["ab", "a\nb", "Dá erro", "a"], 0,
            "O for ==pede um valor por vez== até o gerador acabar. Com end=\"\", tudo sai na mesma linha."),
        "investigar": P('''
def g():
    yield 1

it = g()
print(next(it))
print(next(it))
''', ["1 e depois StopIteration", "1\n1", "1\nNone", "Só StopIteration"], 0,
            "O primeiro next pega o 1. ==No segundo, o gerador já acabou==: StopIteration.", erro="StopIteration"),
        "exercicio": E("Escreva o gerador `pares_ate(n)`, que entrega os números pares de 0 até n. Pergunte n e mostre-os separados por espaço.",
                       [(["7"], "0 2 4 6"), (["2"], "0 2")],
                       ["for i in range(0, n + 1, 2): yield i", "print(*pares_ate(n)) mostra cada um separado por espaço."],
                       '''
def pares_ate(n):
    for i in range(0, n + 1, 2):
        yield i

n = int(input("n? "))
print(*pares_ate(n))
''', deve=[r"\byield\b"], nao=[r"append\("]),
        "desafio": E("Escreva o gerador **sem fim** `ids()`, que entrega `CH-1`, `CH-2`, `CH-3`... Pergunte quantos chamados abrir e mostre um ID por linha, pegando cada um com `next`.",
                     [(["3"], "CH-1\nCH-2\nCH-3"), (["1"], "CH-1")],
                     ["Dentro do gerador: n = 1; while True: yield f\"CH-{n}\"; n += 1.", "Fora: g = ids() e um for com print(next(g))."],
                     '''
def ids():
    n = 1
    while True:
        yield f"CH-{n}"
        n += 1

g = ids()
for i in range(int(input("Quantos? "))):
    print(next(g))
''', deve=[r"while True[\s\S]*yield", r"next\("]),
    },
]

TESTE = [
    P('print([x * 2 for x in [1, 2, 3] if x != 2])', ["[2, 6]", "[2, 4, 6]", "[1, 3]", "[4]"], 0, "O 2 é filtrado; os outros dobram.", conceito="11.2"),
    P('print(sorted([3, -5, 1], key=abs))', ["[1, 3, -5]", "[-5, 1, 3]", "[1, 3, 5]", "[3, 1, -5]"], 0, "Compara pelo valor absoluto: 1, 3, 5.", conceito="11.4"),
    P('print(all([1, 2, 0]), any([0, 0, 3]))', ["False True", "True True", "False False", "True False"], 0, "O 0 quebra o all; o 3 basta para o any.", conceito="11.6"),
    P('def f(*a):\n    return sum(a)\n\nprint(f(1, 2, 3))', ["6", "(1, 2, 3)", "Dá TypeError", "3"], 0, "a é a tupla (1, 2, 3).", conceito="11.7"),
    P('def g():\n    for i in range(3):\n        yield i\n\nprint(list(g()))', ["[0, 1, 2]", "[1, 2, 3]", "[3]", "<generator>"], 0, "list pede todos os valores do gerador.", conceito="11.9"),
]

PROJETO = {
    "id": "p11", "bloco": 11, "pasta": "projeto-11-painel", "arquivo": "painel.py",
    "titulo": "Painel de clientes em Python fluente",
    "resumo": "Um painel de consumo escrito do jeito Python: compreensões, ordenação por critério e checagens com any/all.",
    "conceitos": ["compreensões", "sorted com key", "any/all", "funções pequenas"],
    "pedido": [
        "Leia linhas `cliente;cidade;consumo` até `fim` e guarde como lista de dicionários (consumo inteiro).",
        "Mostre `Top 3:` e os 3 maiores consumos (`1. Rio Azul - 480 m³`); depois `Por cidade:` e o total de cada cidade em ordem alfabética (`Itu: 630 m³`), montado com uma compreensão de dicionário.",
        "Por fim, `Algum acima de 400: True` e `Todos acima de 100: False`. Sem linhas, mostre só `Sem dados`.",
    ],
    "modelo_saida": C('''
Top 3:
1. Rio Azul - 480 m³
2. AgroVale - 320 m³
3. Sítio Sol - 150 m³
Por cidade:
Itu: 630 m³
Sorocaba: 410 m³
Algum acima de 400: True
Todos acima de 100: False
'''),
    "inicial": C('''
# Projeto 11: Painel de clientes em Python fluente
# Mapa 5Qs
# ENTRADA: linhas "cliente;cidade;consumo" até fim
# FAZER: ranking, total por cidade e duas checagens
# RESTRIÇÕES: use compreensões, sorted com key e any/all
# RESULTADO: o painel do LEIAME.md
# PASSOS:
# 1. ler as linhas numa lista de dicionários
# 2. ranking = sorted(clientes, key=lambda c: ..., reverse=True)[:3]
# 3. cidades = {c["cidade"] for c in clientes}, depois um dicionário de totais
# 4. any(...) e all(...)

'''),
    "solucao": C('''
clientes = []
while True:
    linha = input("cliente;cidade;consumo (ou fim)? ")
    if linha == "fim":
        break
    nome, cidade, consumo = linha.split(";")
    clientes.append({"nome": nome, "cidade": cidade, "consumo": int(consumo)})

if len(clientes) == 0:
    print("Sem dados")
else:
    print("Top 3:")
    ranking = sorted(clientes, key=lambda c: c["consumo"], reverse=True)[:3]
    for i, c in enumerate(ranking, 1):
        print(f"{i}. {c['nome']} - {c['consumo']} m³")
    cidades = {c["cidade"] for c in clientes}
    totais = {cid: sum(c["consumo"] for c in clientes if c["cidade"] == cid) for cid in cidades}
    print("Por cidade:")
    for cid in sorted(totais):
        print(f"{cid}: {totais[cid]} m³")
    print("Algum acima de 400:", any(c["consumo"] > 400 for c in clientes))
    print("Todos acima de 100:", all(c["consumo"] > 100 for c in clientes))
'''),
    "casos": [
        {"entradas": ["AgroVale;Sorocaba;320", "Sítio Sol;Itu;150", "Rio Azul;Itu;480", "Lago;Sorocaba;90", "fim"],
         "esperado": ["Top 3:", "1. Rio Azul - 480 m³", "2. AgroVale - 320 m³", "3. Sítio Sol - 150 m³", "Por cidade:",
                      "Itu: 630 m³", "Sorocaba: 410 m³", "Algum acima de 400: True", "Todos acima de 100: False"]},
        {"entradas": ["fim"], "esperado": ["Sem dados"]},
    ],
}

MINI = [
    M("m11-1", 11, 1, "Relatório em poucas linhas", "O mesmo relatório que levaria 20 linhas de for, escrito com compreensões.", "11.3", E(
        "A lista `leituras` (sensor, valor) está no editor. Usando só compreensões (nenhum append), mostre: a lista dos valores, `Acima de 100: ['S2', 'S3']` (sensores), `Sensores: ['S1', 'S2', 'S3']` (sem repetir, em ordem) e o dicionário `Maior por sensor: {'S1': 95, 'S2': 130, 'S3': 101}`.",
        [([], "[95, 130, 101, 80]\nAcima de 100: ['S2', 'S3']\nSensores: ['S1', 'S2', 'S3']\nMaior por sensor: {'S1': 95, 'S2': 130, 'S3': 101}")],
        ["Sem repetir: sorted({s for s, v in leituras}).",
         "Maior por sensor: `{s: max(v2 for s2, v2 in leituras if s2 == s) for s in sensores}`."],
        '''
leituras = [("S1", 95), ("S2", 130), ("S3", 101), ("S1", 80)]
print([v for s, v in leituras])
print("Acima de 100:", [s for s, v in leituras if v > 100])
sensores = sorted({s for s, v in leituras})
print("Sensores:", sensores)
print("Maior por sensor:", {s: max(v2 for s2, v2 in leituras if s2 == s) for s in sensores})
''', inicial='leituras = [("S1", 95), ("S2", 130), ("S3", 101), ("S1", 80)]', nao=[r"append\("])),
    M("m11-2", 11, 2, "Ranking de atendimento", "Ordenar a equipe por vários critérios e checar metas com any e all.", "11.6", E(
        "Leia linhas `atendente nota chamados` até `fim` (nota decimal, chamados inteiro). Mostre o ranking pela nota (maior primeiro; no empate, quem atendeu mais chamados) como `1. Bia (4.8, 30 chamados)`. Depois, `Meta de nota (4.5) batida por todos: False` e `Alguém com 40+ chamados: True`.",
        [(["Ana 4.6 25", "Bia 4.8 30", "Caio 4.6 41", "Duda 4.2 12", "fim"],
          "1. Bia (4.8, 30 chamados)\n2. Caio (4.6, 41 chamados)\n3. Ana (4.6, 25 chamados)\n4. Duda (4.2, 12 chamados)\nMeta de nota (4.5) batida por todos: False\nAlguém com 40+ chamados: True"),
         (["Ana 5.0 10", "fim"], "1. Ana (5.0, 10 chamados)\nMeta de nota (4.5) batida por todos: True\nAlguém com 40+ chamados: False")],
        ["Guarde tuplas (nome, nota, chamados) e ordene com key=lambda a: (a[1], a[2]) e reverse=True.",
         "all(a[1] >= 4.5 for a in equipe) e any(a[2] >= 40 for a in equipe)."],
        '''
equipe = []
while True:
    linha = input("atendente nota chamados (ou fim)? ")
    if linha == "fim":
        break
    nome, nota, chamados = linha.split()
    equipe.append((nome, float(nota), int(chamados)))
ranking = sorted(equipe, key=lambda a: (a[1], a[2]), reverse=True)
for i, a in enumerate(ranking, 1):
    print(f"{i}. {a[0]} ({a[1]}, {a[2]} chamados)")
print("Meta de nota (4.5) batida por todos:", all(a[1] >= 4.5 for a in equipe))
print("Alguém com 40+ chamados:", any(a[2] >= 40 for a in equipe))
''', deve=[r"key\s*=\s*lambda", r"any\(", r"all\("])),
    M("m11-3", 11, 3, "Leitor preguiçoso", "Um gerador que limpa os dados enquanto lê, sem guardar lixo na memória.", "11.9", E(
        "Leia linhas até `fim` numa lista. Escreva o gerador `validas(linhas)`, que entrega só os valores que viram float e não são negativos (ignore o resto em silêncio). Com ele, mostre `Válidas: 3`, `Soma: 315.5` e `Maior: 130.0`. Sem válidas, `Nenhuma leitura válida`.",
        [(["120", "abc", "-4", "65.5", "", "130", "fim"], "Válidas: 3\nSoma: 315.5\nMaior: 130.0"),
         (["x", "fim"], "Nenhuma leitura válida")],
        ["Dentro do gerador: for linha in linhas: try: v = float(linha) except ValueError: continue; if v >= 0: yield v.",
         "valores = list(validas(linhas)) e depois len, sum e max."],
        '''
def validas(linhas):
    for linha in linhas:
        try:
            v = float(linha)
        except ValueError:
            continue
        if v >= 0:
            yield v

linhas = []
while True:
    linha = input("Leitura (ou fim)? ")
    if linha == "fim":
        break
    linhas.append(linha)
valores = list(validas(linhas))
if len(valores) == 0:
    print("Nenhuma leitura válida")
else:
    print("Válidas:", len(valores))
    print("Soma:", sum(valores))
    print("Maior:", max(valores))
''', deve=[r"\byield\b", r"def validas"])),
]

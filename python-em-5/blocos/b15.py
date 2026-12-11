# Bloco 15: Ferramentas profissionais. Testes no estilo pytest, TDD, PEP 8 e
# refatoração, busca e Big-O, ordenação, closures, decorators, revisar código
# de IA e APIs com JSON (simuladas).
from base import C, E, M, P

BLOCO = {"id": 15, "titulo": "Ferramentas profissionais",
         "resumo": "O que separa quem programa de quem trabalha com programação: testes, estilo, algoritmos, decorators, revisão de código de IA e APIs."}

API_FAKE = '''import json

BANCO = {
    "/sensores/S1": {"codigo": "S1", "cliente": "AgroVale", "vazao": 120},
    "/sensores/S2": {"codigo": "S2", "cliente": "Rio Azul", "vazao": 95},
}

def api_get(caminho):
    """Finge ser uma API web: devolve (status, corpo em JSON)."""
    if caminho in BANCO:
        return 200, json.dumps(BANCO[caminho])
    return 404, json.dumps({"erro": "não encontrado"})'''

TESTES_TDD = '''def test_ate_10():
    assert tarifa(0) == 0
    assert tarifa(10) == 35

def test_faixa_2():
    assert tarifa(12) == 45

def test_negativo():
    try:
        tarifa(-1)
        assert False, "devia dar ValueError"
    except ValueError:
        pass

test_ate_10()
test_faixa_2()
test_negativo()
print("Todos os testes passaram")'''

DEGRAUS = [
    {
        "id": "15.1", "bloco": 15, "titulo": "Testes no estilo pytest",
        "termos": ["unit test", "pytest", "edge case"],
        "video": [],
        "cartao": "No trabalho, os testes ficam em funções `test_algo()` com asserts dentro. No PC, o **pytest** ==acha e roda todas sozinho== e mostra quais falharam. Um bom conjunto tem **um caso normal, um de borda** (vazio, zero, limite) **e um de erro**. Aqui no app, chamamos as funções de teste nós mesmos.",
        "exemplo": C('''
def media(valores):
    if len(valores) == 0:
        return 0
    return sum(valores) / len(valores)

def test_media_normal():
    assert media([10, 20]) == 15

def test_media_vazia():
    assert media([]) == 0

def test_media_um_valor():
    assert media([7]) == 7

for teste in [test_media_normal, test_media_vazia, test_media_um_valor]:
    teste()
    print("ok:", teste.__name__)
'''),
        "prever": P('''
def dobro(x):
    return x + x

def test_dobro():
    assert dobro(3) == 6
    assert dobro(-1) == -2
    assert dobro(0) == 1

test_dobro()
print("passou")
''', ["Dá AssertionError", "passou", "6\n-2\n1", "Nada aparece"], 0,
            "dobro(0) é 0, não 1: ==o terceiro assert falha== e o print nunca roda. (Aqui o teste é que estava errado!)", erro="AssertionError"),
        "investigar": P(None, [
            "Uma lista normal, uma lista vazia e uma lista com números negativos",
            "Três listas normais de tamanhos diferentes",
            "Só uma lista grande, com mil números",
            "Nenhum: se a função roda, ela está certa"], 0,
            "Bugs moram ==nas bordas==: lista vazia, um item, negativos, empates. Três casos normais testam a mesma coisa três vezes.",
            confere=False, pergunta="Qual é o melhor conjunto de testes para uma função `maior(lista)`?"),
        "exercicio": E("A função `faixa(litros)` está no editor. Escreva 3 funções de teste: `test_baixo`, `test_limite` (100 e 500 são `normal`) e `test_alto`. Chame as 3 e mostre `3 testes passaram`.",
                       [([], "3 testes passaram")],
                       ["Cada teste é um def test_nome(): com asserts dentro.", "`assert faixa(100) == \"normal\"` vai no test_limite."],
                       '''
def faixa(litros):
    if litros < 100:
        return "baixo"
    if litros <= 500:
        return "normal"
    return "alto"

def test_baixo():
    assert faixa(0) == "baixo"
    assert faixa(99) == "baixo"

def test_limite():
    assert faixa(100) == "normal"
    assert faixa(500) == "normal"

def test_alto():
    assert faixa(501) == "alto"

test_baixo()
test_limite()
test_alto()
print("3 testes passaram")
''', inicial='def faixa(litros):\n    if litros < 100:\n        return "baixo"\n    if litros <= 500:\n        return "normal"\n    return "alto"',
                       deve=[r"def test_baixo\(", r"def test_limite\(", r"def test_alto\(", r"faixa\(100\)", r"faixa\(500\)"]),
        "desafio": E("Erros também se testam. A função `sacar(saldo, valor)` está no editor. Escreva `test_saque_normal` e `test_saque_maior_que_saldo`, que confirma o **ValueError** (com try/except e `assert False` se não der erro). Chame os dois e mostre `Testes ok`.",
                     [([], "Testes ok")],
                     ["try: sacar(10, 50) e logo depois assert False, \"devia dar erro\".", "except ValueError: pass. Se o erro vier, o teste passa."],
                     '''
def sacar(saldo, valor):
    if valor > saldo:
        raise ValueError("saldo insuficiente")
    return saldo - valor

def test_saque_normal():
    assert sacar(100, 30) == 70

def test_saque_maior_que_saldo():
    try:
        sacar(10, 50)
        assert False, "devia dar ValueError"
    except ValueError:
        pass

test_saque_normal()
test_saque_maior_que_saldo()
print("Testes ok")
''', inicial='def sacar(saldo, valor):\n    if valor > saldo:\n        raise ValueError("saldo insuficiente")\n    return saldo - valor',
                     deve=[r"def test_saque_maior_que_saldo\(", r"except ValueError", r"assert False"]),
    },
    {
        "id": "15.2", "bloco": 15, "titulo": "TDD: o teste vem primeiro",
        "termos": ["TDD", "red green refactor", "spec"],
        "video": [],
        "cartao": "No TDD, ==você escreve o teste antes do código==. O ciclo tem três cores: **vermelho** (o teste falha, porque a função ainda não existe), **verde** (o código mínimo que faz passar) e **refatorar** (melhorar sem quebrar os testes). A vantagem: você decide **o que** a função deve fazer antes de pensar em **como**.",
        "exemplo": C('''
# 1. Vermelho: o teste antes (rodando agora, daria NameError)
def test_codigo_cliente():
    assert codigo_cliente("AgroVale Ltda") == "AGROVALE-LTDA"
    assert codigo_cliente("  rio azul ") == "RIO-AZUL"

# 2. Verde: o código mínimo que passa
def codigo_cliente(nome):
    return "-".join(nome.split()).upper()

# 3. Refatorar: os testes garantem que nada quebrou
test_codigo_cliente()
print("verde!")
'''),
        "prever": P(None, ["Que ele falhe", "Que ele passe", "Que dê SyntaxError", "Nada: o teste vem no fim"], 0,
                    "Na fase vermelha, ==a falha prova que o teste funciona==: ele pega a ausência do código. Teste que nunca falhou pode não testar nada.",
                    confere=False, pergunta="No TDD, o que você espera ver na primeira vez que roda um teste novo?"),
        "investigar": P('''
def dobro(x):
    return 4

assert dobro(2) == 4
print("passou", dobro(3))
''', ["passou 4", "Dá AssertionError", "passou 6", "passou 8"], 0,
            "O teste passou, mas a função está errada: ==um caso só não basta==. É por isso que o TDD acrescenta testes até o código ser forçado a ficar certo."),
        "exercicio": E("Os testes já estão no editor (fase vermelha). Escreva `tarifa(m3)` acima deles para ficar verde: os primeiros 10 m³ custam R$ 3,50 cada; cada m³ acima de 10 custa R$ 5,00; negativo dá `ValueError`.",
                       [([], "Todos os testes passaram")],
                       ["if m3 < 0: raise ValueError(...). Até 10: return m3 * 3.5.", "Acima de 10: return 10 * 3.5 + (m3 - 10) * 5."],
                       '''
def tarifa(m3):
    if m3 < 0:
        raise ValueError("consumo negativo")
    if m3 <= 10:
        return m3 * 3.5
    return 10 * 3.5 + (m3 - 10) * 5

''' + TESTES_TDD, inicial="# escreva tarifa(m3) aqui\n\n" + TESTES_TDD, deve=[r"def tarifa\(", r"def test_ate_10\(", r"def test_negativo\("]),
        "desafio": E("Os testes de `formatar_telefone(digitos)` estão no editor. Faça todos passarem: 11 dígitos viram `(15) 99999-0000`, 10 dígitos viram `(15) 3000-1234`, e qualquer outro tamanho dá `ValueError`.",
                     [([], "Todos os testes passaram")],
                     ["Use fatias: digitos[:2] é o DDD e digitos[-4:] são os 4 últimos.", "O meio é digitos[2:-4]. if len(digitos) not in (10, 11): raise ValueError(...)."],
                     '''
def formatar_telefone(digitos):
    if len(digitos) not in (10, 11):
        raise ValueError("telefone precisa de 10 ou 11 dígitos")
    return f"({digitos[:2]}) {digitos[2:-4]}-{digitos[-4:]}"

def test_celular():
    assert formatar_telefone("15999990000") == "(15) 99999-0000"

def test_fixo():
    assert formatar_telefone("1530001234") == "(15) 3000-1234"

def test_tamanho_errado():
    try:
        formatar_telefone("123")
        assert False, "devia dar ValueError"
    except ValueError:
        pass

test_celular()
test_fixo()
test_tamanho_errado()
print("Todos os testes passaram")
''', inicial='# escreva formatar_telefone(digitos) aqui\n\ndef test_celular():\n    assert formatar_telefone("15999990000") == "(15) 99999-0000"\n\ndef test_fixo():\n    assert formatar_telefone("1530001234") == "(15) 3000-1234"\n\ndef test_tamanho_errado():\n    try:\n        formatar_telefone("123")\n        assert False, "devia dar ValueError"\n    except ValueError:\n        pass\n\ntest_celular()\ntest_fixo()\ntest_tamanho_errado()\nprint("Todos os testes passaram")',
                     deve=[r"def formatar_telefone\(", r"def test_fixo\("]),
    },
    {
        "id": "15.3", "bloco": 15, "titulo": "PEP 8 e refatoração",
        "termos": ["PEP 8", "refactoring", "linter"],
        "video": [],
        "cartao": "A **PEP 8** é o guia de estilo oficial: `nomes_em_snake_case` para variáveis e funções, `ClassesAssim`, `CONSTANTES_EM_MAIUSCULAS`, 4 espaços, linhas até 79 caracteres. **Refatorar** é ==melhorar o código sem mudar o que ele faz==: nomes claros, sem repetição, funções pequenas. Os testes provam que nada quebrou. No PC, o **ruff** confere o estilo sozinho.",
        "exemplo": C('''
# Antes: funciona, mas ninguém entende
def f(l):
    t = 0
    for i in l:
        if i > 500:
            t += 1
    return t

# Depois: mesmo resultado, fácil de ler
LIMITE_ALERTA = 500

def contar_alertas(leituras):
    return len([v for v in leituras if v > LIMITE_ALERTA])

dados = [120, 620, 510, 90]
print(f(dados), contar_alertas(dados))
'''),
        "prever": P(None, ["calcular_media", "CalcularMedia", "calcularMedia", "CALCULAR_MEDIA"], 0,
                    "Funções e variáveis: ==snake_case==, tudo minúsculo com sublinhado. CamelCase é para classes; MAIÚSCULAS, para constantes.",
                    confere=False, pergunta="Qual nome de **função** segue a PEP 8?"),
        "investigar": P(None, [
            "Melhorar a estrutura do código sem mudar o que ele faz",
            "Acrescentar funcionalidades novas",
            "Reescrever tudo do zero em outra linguagem",
            "Corrigir bugs que o cliente achou"], 0,
            "Refatorar ==não muda o comportamento==, só a forma. Por isso os testes devem passar antes e depois.",
            confere=False, pergunta="O que é refatorar?"),
        "exercicio": E("O código no editor funciona, mas repete o laço e usa nomes ruins. Refatore: crie `media(valores)`, use nomes claros (`leituras_a`, `leituras_b`) e mantenha a mesma saída.",
                       [([], "Média A: 115.0\nMédia B: 110.0")],
                       ["Uma função media(valores) com return sum(valores) / len(valores).", "Troque x1 e x2 por nomes que digam o que são."],
                       '''
def media(valores):
    return sum(valores) / len(valores)

leituras_a = [120, 95, 130]
leituras_b = [80, 140]
print("Média A:", media(leituras_a))
print("Média B:", media(leituras_b))
''', inicial='x1 = [120, 95, 130]\nx2 = [80, 140]\nt1 = 0\nfor i in x1:\n    t1 = t1 + i\nprint("Média A:", t1 / len(x1))\nt2 = 0\nfor i in x2:\n    t2 = t2 + i\nprint("Média B:", t2 / len(x2))',
                       deve=[r"def media\(", r"leituras_a", r"leituras_b"], nao=[r"\bx1\b", r"\bx2\b", r"\bt1\b", r"\bt2\b"]),
        "desafio": E("O código no editor tem **números mágicos** (3.5, 10, 5.0). Refatore com as constantes `PRECO_FAIXA_1`, `LIMITE_FAIXA_1` e `PRECO_FAIXA_2` no topo e uma função `calcular_conta(m3)`. A saída continua a mesma.",
                     [(["12"], "Conta: R$ 45.00"), (["8"], "Conta: R$ 28.00")],
                     ["As constantes ficam no começo do arquivo, em MAIÚSCULAS.", "Dentro da função, use só os nomes; nenhum número solto."],
                     '''
PRECO_FAIXA_1 = 3.5
LIMITE_FAIXA_1 = 10
PRECO_FAIXA_2 = 5.0


def calcular_conta(m3):
    if m3 <= LIMITE_FAIXA_1:
        return m3 * PRECO_FAIXA_1
    return LIMITE_FAIXA_1 * PRECO_FAIXA_1 + (m3 - LIMITE_FAIXA_1) * PRECO_FAIXA_2


m3 = float(input("m³? "))
print(f"Conta: R$ {calcular_conta(m3):.2f}")
''', inicial='m = float(input("m³? "))\nif m <= 10:\n    c = m * 3.5\nelse:\n    c = 10 * 3.5 + (m - 10) * 5.0\nprint(f"Conta: R$ {c:.2f}")',
                     deve=[r"PRECO_FAIXA_1\s*=", r"LIMITE_FAIXA_1\s*=", r"PRECO_FAIXA_2\s*=", r"def calcular_conta\("],
                     nao=[r"def calcular_conta[\s\S]*\b(3\.5|5\.0|10)\b"]),
    },
    {
        "id": "15.4", "bloco": 15, "titulo": "Busca linear, busca binária e Big-O",
        "termos": ["linear search", "binary search", "Big-O"],
        "video": [],
        "cartao": "A **busca linear** olha um por um: no pior caso, n passos, ou ==O(n)==. A **busca binária**, numa lista **ordenada**, olha o meio e descarta metade a cada passo: cerca de log₂(n) passos, ou ==O(log n)==. Com 1 milhão de itens: 1.000.000 passos contra 20. Big-O diz **como o trabalho cresce**. `x in lista` é linear; `x in set` é quase instantâneo.",
        "exemplo": C('''
def busca_linear(lista, alvo):
    passos = 0
    for i, v in enumerate(lista):
        passos += 1
        if v == alvo:
            return i, passos
    return -1, passos

def busca_binaria(lista, alvo):
    ini, fim, passos = 0, len(lista) - 1, 0
    while ini <= fim:
        passos += 1
        meio = (ini + fim) // 2
        if lista[meio] == alvo:
            return meio, passos
        if lista[meio] < alvo:
            ini = meio + 1
        else:
            fim = meio - 1
    return -1, passos

numeros = list(range(1, 1001))
print(busca_linear(numeros, 700))
print(busca_binaria(numeros, 700))
'''),
        "prever": P('''
import math
print(math.ceil(math.log2(1000)))
''', ["10", "1000", "500", "3"], 0,
            "2 elevado a 10 é 1024: ==10 divisões ao meio bastam== para 1000 itens."),
        "investigar": P(None, ["A lista precisa estar ordenada", "A lista precisa ter tamanho par", "Os itens precisam ser números", "A lista precisa ser pequena"], 0,
                        "A binária decide para que lado ir comparando com o meio: ==sem ordem, descartar metade não faz sentido==.",
                        confere=False, pergunta="Qual é a condição para usar a busca binária?"),
        "exercicio": E("Escreva `busca_linear(lista, alvo)` que devolve a posição e o número de passos (ou -1). Com a lista do editor, pergunte o alvo e mostre `Achou na posição 3 em 4 passos` ou `Não achou (6 passos)`.",
                       [(["140"], "Achou na posição 3 em 4 passos"), (["7"], "Não achou (6 passos)"), (["120"], "Achou na posição 0 em 1 passos")],
                       ["`for i, v in enumerate(lista):` com `passos += 1` e, se `v == alvo`, `return i, passos`.", "Depois do for: return -1, passos."],
                       '''
def busca_linear(lista, alvo):
    passos = 0
    for i, v in enumerate(lista):
        passos += 1
        if v == alvo:
            return i, passos
    return -1, passos

leituras = [120, 95, 130, 140, 101, 88]
pos, passos = busca_linear(leituras, int(input("Alvo? ")))
if pos >= 0:
    print(f"Achou na posição {pos} em {passos} passos")
else:
    print(f"Não achou ({passos} passos)")
''', inicial="leituras = [120, 95, 130, 140, 101, 88]", deve=[r"def busca_linear\("], nao=[r"\.index\(", r"\bin leituras\b"]),
        "desafio": E("Escreva `busca_binaria(lista, alvo)` que devolve a posição (ou -1) e os passos. A lista ordenada de 1 a 1000 está no editor. Pergunte o alvo e mostre `Posição 699, 9 passos`.",
                     [(["700"], "Posição 699, 9 passos"), (["1"], "Posição 0, 9 passos"), (["5000"], "Posição -1, 10 passos")],
                     ["ini = 0, fim = len(lista) - 1 e, enquanto ini <= fim, compare com lista[meio].", "Se lista[meio] < alvo: ini = meio + 1; senão: fim = meio - 1."],
                     '''
def busca_binaria(lista, alvo):
    ini, fim, passos = 0, len(lista) - 1, 0
    while ini <= fim:
        passos += 1
        meio = (ini + fim) // 2
        if lista[meio] == alvo:
            return meio, passos
        if lista[meio] < alvo:
            ini = meio + 1
        else:
            fim = meio - 1
    return -1, passos

numeros = list(range(1, 1001))
pos, passos = busca_binaria(numeros, int(input("Alvo? ")))
print(f"Posição {pos}, {passos} passos")
''', inicial="numeros = list(range(1, 1001))", deve=[r"def busca_binaria\(", r"//\s*2"], nao=[r"\.index\("]),
    },
    {
        "id": "15.5", "bloco": 15, "titulo": "Algoritmos de ordenação",
        "termos": ["sorting algorithm", "stable sort", "O(n²)"],
        "video": [],
        "cartao": "`sorted` e `.sort()` usam o **Timsort**: O(n log n) e ==estável== (empates mantêm a ordem original). Entender um algoritmo simples ajuda em entrevistas: o **selection sort** acha o menor e põe na frente, e repete com o resto; são O(n²) comparações. **Na vida real, use sorted**; escreva o seu só para aprender.",
        "exemplo": C('''
def selection_sort(lista):
    itens = lista[:]
    for i in range(len(itens)):
        menor = i
        for j in range(i + 1, len(itens)):
            if itens[j] < itens[menor]:
                menor = j
        itens[i], itens[menor] = itens[menor], itens[i]
        print("passo", i + 1, itens)
    return itens

print(selection_sort([40, 10, 30, 20]))
'''),
        "prever": P('''
pares = [("b", 1), ("a", 1), ("c", 0)]
print(sorted(pares, key=lambda p: p[1]))
''', ["[('c', 0), ('b', 1), ('a', 1)]", "[('c', 0), ('a', 1), ('b', 1)]", "[('a', 1), ('b', 1), ('c', 0)]", "Dá erro"], 0,
            "Ordena pelo número. b e a empatam em 1: ==o sorted é estável e mantém b antes de a==, como estavam."),
        "investigar": P('''
l = [4, 3, 2, 1]
for j in range(len(l) - 1):
    if l[j] > l[j + 1]:
        l[j], l[j + 1] = l[j + 1], l[j]
print(l)
''', ["[3, 2, 1, 4]", "[1, 2, 3, 4]", "[3, 4, 2, 1]", "[4, 3, 2, 1]"], 0,
            "Uma passada do **bubble sort** ==empurra o maior para o fim==, como uma bolha. Precisa de várias passadas para ordenar tudo."),
        "exercicio": E("Escreva `ordenar(lista)` com o selection sort (sem `sorted` nem `.sort`), devolvendo uma lista nova. Pergunte números inteiros numa linha e mostre a lista ordenada.",
                       [(["5 3 9 1"], "[1, 3, 5, 9]"), (["2 2 1"], "[1, 2, 2]"), (["7"], "[7]")],
                       ["Copie com itens = lista[:]; para cada i, ache o índice do menor de i em diante.", "Troque com itens[i], itens[menor] = itens[menor], itens[i]."],
                       '''
def ordenar(lista):
    itens = lista[:]
    for i in range(len(itens)):
        menor = i
        for j in range(i + 1, len(itens)):
            if itens[j] < itens[menor]:
                menor = j
        itens[i], itens[menor] = itens[menor], itens[i]
    return itens

print(ordenar([int(t) for t in input("Números? ").split()]))
''', deve=[r"def ordenar\("], nao=[r"sorted\(", r"\.sort\("]),
        "desafio": E("Escreva o **bubble sort** completo, contando as trocas: repita passadas até uma passada não trocar nada. Pergunte números numa linha e mostre `Ordenada: [1, 2, 3]` e `Trocas: 3`.",
                     [(["3 2 1"], "Ordenada: [1, 2, 3]\nTrocas: 3"), (["1 2 3"], "Ordenada: [1, 2, 3]\nTrocas: 0"), (["2 1 3"], "Ordenada: [1, 2, 3]\nTrocas: 1")],
                     ["Uma flag trocou = False no começo de cada passada; while True e break quando não trocar.", "Cada troca: l[j], l[j + 1] = l[j + 1], l[j] e trocas += 1."],
                     '''
l = [int(t) for t in input("Números? ").split()]
trocas = 0
while True:
    trocou = False
    for j in range(len(l) - 1):
        if l[j] > l[j + 1]:
            l[j], l[j + 1] = l[j + 1], l[j]
            trocas += 1
            trocou = True
    if not trocou:
        break
print("Ordenada:", l)
print("Trocas:", trocas)
''', nao=[r"sorted\(", r"\.sort\("]),
    },
    {
        "id": "15.6", "bloco": 15, "titulo": "Closures: funções que lembram",
        "termos": ["closure", "nonlocal", "factory"],
        "video": [],
        "cartao": "Uma função pode **criar e devolver outra função**. A de dentro ==lembra das variáveis de fora==, mesmo depois que a de fora terminou: isso é um **closure**. Serve para fábricas de funções configuradas: `aumento_10 = fazer_aumento(10)`. Para **mudar** uma variável de fora lá dentro, use `nonlocal`.",
        "exemplo": C('''
def fazer_aumento(pct):
    def aplicar(valor):
        return round(valor * (1 + pct / 100), 2)
    return aplicar

aumento_10 = fazer_aumento(10)
aumento_25 = fazer_aumento(25)
print(aumento_10(200), aumento_25(200))

def contador():
    n = 0
    def proximo():
        nonlocal n
        n += 1
        return n
    return proximo

c = contador()
print(c(), c(), c())
'''),
        "prever": P('''
def mult(n):
    return lambda x: x * n

dobro = mult(2)
triplo = mult(3)
print(dobro(5) + triplo(5))
''', ["25", "10", "15", "Dá erro"], 0,
            "Cada lambda ==guardou o seu n==: 2 × 5 + 3 × 5 = 25."),
        "investigar": P('''
def contador():
    n = 0
    def proximo():
        n += 1
        return n
    return proximo

print(contador()())
''', ["Dá UnboundLocalError", "1", "0", "None"], 0,
            "O += faz o Python achar que n é local da função de dentro, ==e ela ainda não tem valor==. A solução é o nonlocal.", erro="UnboundLocalError"),
        "exercicio": E("Escreva `fazer_saudacao(saudacao)`, que devolve uma função que recebe um nome e devolve `Bom dia, Ana!`. Crie `bom_dia` e `boa_noite`, pergunte um nome e mostre as duas saudações.",
                       [(["Ana"], "Bom dia, Ana!\nBoa noite, Ana!")],
                       ["Dentro: def saudar(nome): return f\"{saudacao}, {nome}!\" e depois return saudar.", "bom_dia = fazer_saudacao(\"Bom dia\")"],
                       '''
def fazer_saudacao(saudacao):
    def saudar(nome):
        return f"{saudacao}, {nome}!"
    return saudar

bom_dia = fazer_saudacao("Bom dia")
boa_noite = fazer_saudacao("Boa noite")
nome = input("Nome? ")
print(bom_dia(nome))
print(boa_noite(nome))
''', deve=[r"def fazer_saudacao\([\s\S]*\n\s+def \w+\("]),
        "desafio": E("Escreva `fazer_acumulador()`, que devolve uma função: cada chamada soma o valor recebido a um total guardado (com `nonlocal`) e devolve o total. Leia números até `fim` e mostre `Total até agora: 30.0` a cada um.",
                     [(["10", "20", "fim"], "Total até agora: 10.0\nTotal até agora: 30.0"), (["fim"], "")],
                     ["Dentro: total = 0 e def somar(valor): nonlocal total; total += valor; return total.", "acumular = fazer_acumulador() antes do laço."],
                     '''
def fazer_acumulador():
    total = 0
    def somar(valor):
        nonlocal total
        total += valor
        return total
    return somar

acumular = fazer_acumulador()
while True:
    t = input("Valor (ou fim)? ")
    if t == "fim":
        break
    print("Total até agora:", acumular(float(t)))
''', deve=[r"nonlocal\s+total"], nao=[r"\bglobal\b"]),
    },
    {
        "id": "15.7", "bloco": 15, "titulo": "Decorators",
        "termos": ["decorator", "wrapper", "memoization"],
        "video": [],
        "cartao": "Um **decorator** é uma função que ==recebe uma função e devolve outra, embrulhada==, que faz algo antes ou depois (log, tempo, cache, permissão) sem mexer no código original. `@registrar` em cima de `def somar` é o mesmo que `somar = registrar(somar)`. O embrulho usa `*args, **kwargs` para aceitar qualquer argumento. Você já usou: `@property` e `@dataclass`.",
        "exemplo": C('''
def registrar(func):
    def embrulho(*args, **kwargs):
        print(f"chamando {func.__name__}{args}")
        resultado = func(*args, **kwargs)
        print(f"{func.__name__} devolveu {resultado}")
        return resultado
    return embrulho

@registrar
def somar(a, b):
    return a + b

somar(2, 3)
'''),
        "prever": P('''
def gritar(func):
    def embrulho(texto):
        return func(texto).upper() + "!"
    return embrulho

@gritar
def saudar(nome):
    return "oi " + nome

print(saudar("ana"))
''', ["OI ANA!", "oi ana", "oi ana!", "OI ANA"], 0,
            "saudar agora ==é o embrulho==: chama a original e depois põe em maiúsculas com !."),
        "investigar": P('''
def d(func):
    print("decorando")
    return func

@d
def f():
    print("rodando")

print("antes")
f()
''', ["decorando\nantes\nrodando", "antes\ndecorando\nrodando", "antes\nrodando", "decorando\nrodando\nantes"], 0,
            "O decorator ==roda quando a função é definida==, não quando é chamada."),
        "exercicio": E("Escreva o decorator `so_positivos`: se algum argumento for negativo, o embrulho devolve `Erro: valor negativo` sem chamar a função. Aplique em `area(largura, altura)` e mostre `area(3, 4)` e `area(3, -4)`.",
                       [([], "12\nErro: valor negativo")],
                       ["def embrulho(*args): if any(a < 0 for a in args): return \"Erro: valor negativo\".", "Senão, return func(*args). Ponha @so_positivos em cima de def area."],
                       '''
def so_positivos(func):
    def embrulho(*args):
        if any(a < 0 for a in args):
            return "Erro: valor negativo"
        return func(*args)
    return embrulho

@so_positivos
def area(largura, altura):
    return largura * altura

print(area(3, 4))
print(area(3, -4))
''', deve=[r"@so_positivos\s*\n\s*def area"]),
        "desafio": E("Escreva o decorator `com_cache`, que guarda num dicionário os resultados já calculados (a chave é o argumento) e conta quantos cálculos de verdade aconteceram. Aplique no `fib` recursivo do editor e mostre `fib(30) = 832040` e `Cálculos feitos: 31`.",
                     [([], "fib(30) = 832040\nCálculos feitos: 31")],
                     ["Dentro do decorator: cache = {} e contagem = [0]. No embrulho(n): if n not in cache: contagem[0] += 1; cache[n] = func(n).",
                      "Sem o cache, fib(30) faria mais de 1 milhão de chamadas: o navegador travaria."],
                     '''
calculos = [0]

def com_cache(func):
    cache = {}
    def embrulho(n):
        if n not in cache:
            calculos[0] += 1
            cache[n] = func(n)
        return cache[n]
    return embrulho

@com_cache
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print("fib(30) =", fib(30))
print("Cálculos feitos:", calculos[0])
''', inicial="# escreva o decorator com_cache aqui\n\n@com_cache\ndef fib(n):\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)",
                     deve=[r"def com_cache\(", r"@com_cache\s*\n\s*def fib"]),
    },
    {
        "id": "15.8", "bloco": 15, "titulo": "Revisar código escrito por IA",
        "termos": ["code review", "edge cases", "security"],
        "video": [],
        "cartao": "Código de IA ==parece certo e às vezes não é==. Checklist: **1)** roda? **2)** faz o que foi pedido? **3)** bordas: vazio, zero, negativo, limite. **4)** erros claros. **5)** nomes simples. **6)** segurança: nada de `eval` com entrada do usuário nem senha no código. Teste **antes** de confiar: é o trabalho de avaliar código em projetos de IA.",
        "exemplo": C('''
# Código gerado por IA: "devolve a porcentagem de leituras em alerta"
def pct_alertas(leituras, limite):
    alertas = [v for v in leituras if v > limite]
    return len(alertas) / len(leituras) * 100

print(pct_alertas([120, 620], 500))
try:
    print(pct_alertas([], 500))
except ZeroDivisionError:
    print("Bug achado: lista vazia derruba a função")
'''),
        "prever": P('''
def ultimo(lista):
    return lista[len(lista)]

print(ultimo([1, 2, 3]))
''', ["Dá IndexError", "3", "2", "None"], 0,
            "As posições vão de 0 a len - 1: ==lista[len(lista)] passa do fim==. O certo é lista[-1].", erro="IndexError"),
        "investigar": P(None, [
            "eval executa qualquer código que a pessoa digitar",
            "eval é lento demais",
            "eval não funciona com números decimais",
            "Não há problema: é a solução mais curta"], 0,
            "Quem digita `__import__(\"os\").remove(...)` ==roda código no seu computador==. Nunca passe entrada do usuário para eval.",
            confere=False, pergunta="Uma IA escreveu `resultado = eval(input(\"Conta: \"))` para uma calculadora. Qual é o problema principal?"),
        "exercicio": E("Uma IA escreveu `media_sem_extremos(valores)`, que devia tirar **um** menor e **um** maior e fazer a média do resto; com menos de 3 valores, devolve a média simples. Os testes do editor mostram os bugs. Conserte a função até mostrar `Testes ok`.",
                       [([], "Testes ok")],
                       ["Copie a lista e use remove(min(...)) e remove(max(...)): remove tira só a primeira ocorrência.", "Antes disso, if len(valores) < 3: return sum(valores) / len(valores)."],
                       '''
def media_sem_extremos(valores):
    if len(valores) < 3:
        return sum(valores) / len(valores)
    resto = valores[:]
    resto.remove(min(resto))
    resto.remove(max(resto))
    return sum(resto) / len(resto)

assert media_sem_extremos([1, 5, 9]) == 5
assert media_sem_extremos([2, 2, 8, 8]) == 5
assert media_sem_extremos([4, 6]) == 5
print("Testes ok")
''', inicial='# Código da IA (com bugs)\ndef media_sem_extremos(valores):\n    resto = [v for v in valores if v != min(valores) and v != max(valores)]\n    return sum(resto) / len(resto)\n\nassert media_sem_extremos([1, 5, 9]) == 5\nassert media_sem_extremos([2, 2, 8, 8]) == 5\nassert media_sem_extremos([4, 6]) == 5\nprint("Testes ok")',
                       deve=[r"assert media_sem_extremos\(\[2, 2, 8, 8\]\) == 5", r"assert media_sem_extremos\(\[4, 6\]\) == 5"]),
        "desafio": E("Outra função de IA: `contar_palavras(texto)` devia contar as palavras **sem diferenciar maiúsculas** e ignorando `.,!?`, mas falha com espaços duplos e pontuação. Conserte até os testes do editor passarem.",
                     [([], "Testes ok")],
                     ["Troque cada sinal por espaço com replace, use lower() e split() sem argumento (ele junta espaços repetidos).", "Conte com um dicionário e get."],
                     '''
def contar_palavras(texto):
    for sinal in ".,!?":
        texto = texto.replace(sinal, " ")
    contagem = {}
    for p in texto.lower().split():
        contagem[p] = contagem.get(p, 0) + 1
    return contagem

assert contar_palavras("Água  água") == {"água": 2}
assert contar_palavras("Oi, oi! Tchau.") == {"oi": 2, "tchau": 1}
assert contar_palavras("Sol") == {"sol": 1}
print("Testes ok")
''', inicial='# Código da IA (com bugs)\ndef contar_palavras(texto):\n    contagem = {}\n    for p in texto.split(" "):\n        contagem[p] = contagem.get(p, 0) + 1\n    return contagem\n\nassert contar_palavras("Água  água") == {"água": 2}\nassert contar_palavras("Oi, oi! Tchau.") == {"oi": 2, "tchau": 1}\nassert contar_palavras("Sol") == {"sol": 1}\nprint("Testes ok")',
                     deve=[r"assert contar_palavras\(\"Oi, oi! Tchau\.\"\)"]),
    },
    {
        "id": "15.9", "bloco": 15, "titulo": "APIs e JSON (simulado)",
        "termos": ["API", "HTTP status", "requests"],
        "video": [(1, 13847, "Pypi and Pip")],
        "cartao": "Uma API web responde com um **código de status** e um corpo, quase sempre JSON. ==200 é ok==, 404 é não encontrado, 401/403 é sem permissão e 500/503 é erro do servidor (tente de novo mais tarde). No PC: `pip install requests` e `requests.get(url).json()`. Aqui, uma função finge ser a API para treinar o principal: **checar o status antes de ler**.",
        "exemplo": C(API_FAKE + '''

for caminho in ["/sensores/S1", "/sensores/S9"]:
    status, corpo = api_get(caminho)
    dados = json.loads(corpo)
    if status == 200:
        print(f"{dados['codigo']}: {dados['vazao']} L/h")
    else:
        print(f"{caminho}: erro {status} ({dados['erro']})")
'''),
        "prever": P('''
import json
status, corpo = 404, '{"erro": "sensor não existe"}'
if status != 200:
    print(json.loads(corpo)["erro"])
''', ["sensor não existe", "404", "{'erro': 'sensor não existe'}", "Nada aparece"], 0,
            "O status não é 200, então ==o corpo traz a explicação do erro==, também em JSON."),
        "investigar": P(None, [
            "Esperar um pouco e tentar de novo, com um limite de tentativas",
            "Tentar de novo sem parar até funcionar",
            "Desistir e mostrar os dados da última vez sem avisar",
            "Trocar a URL"], 0,
            "503 é ==problema temporário do servidor==. Tentar de novo algumas vezes, com espera, é o padrão; para sempre trava o seu programa.",
            confere=False, pergunta="A API respondeu 503 (serviço indisponível). O que um bom programa faz?"),
        "exercicio": E("A API de mentira está no editor. Pergunte o código de um sensor, chame `api_get(\"/sensores/\" + codigo)` e mostre `S1: 120 L/h (AgroVale)` ou, se o status for 404, `Sensor não encontrado: S9`.",
                       [(["S1"], "S1: 120 L/h (AgroVale)"), (["S9"], "Sensor não encontrado: S9")],
                       ["`status, corpo = api_get(...)` e depois `if status == 200:`.", "dados = json.loads(corpo) e use dados[\"vazao\"] e dados[\"cliente\"]."],
                       API_FAKE + '''

codigo = input("Sensor? ")
status, corpo = api_get("/sensores/" + codigo)
if status == 200:
    dados = json.loads(corpo)
    print(f"{dados['codigo']}: {dados['vazao']} L/h ({dados['cliente']})")
else:
    print("Sensor não encontrado:", codigo)
''', inicial=API_FAKE, deve=[r"api_get\(", r"status\s*==\s*200|status\s*!=\s*200", r"json\.loads\("]),
        "desafio": E("A `api_instavel()` do editor responde 503 duas vezes antes de dar 200. Escreva `buscar_com_retry(func, tentativas=3)`, que chama a função até vir 200, mostrando `Tentativa 1: 503`, e devolve os dados (ou `None` se acabarem as tentativas). Mostre `Dados: {'ok': True}`.",
                     [([], "Tentativa 1: 503\nTentativa 2: 503\nTentativa 3: 200\nDados: {'ok': True}")],
                     ["for i in range(1, tentativas + 1): status, corpo = func(); print(f\"Tentativa {i}: {status}\").", "Se `status == 200`, `return json.loads(corpo)`. Depois do for: `return None`."],
                     '''
import json

respostas = [(503, ""), (503, ""), (200, '{"ok": true}')]

def api_instavel():
    return respostas.pop(0)

def buscar_com_retry(func, tentativas=3):
    for i in range(1, tentativas + 1):
        status, corpo = func()
        print(f"Tentativa {i}: {status}")
        if status == 200:
            return json.loads(corpo)
    return None

print("Dados:", buscar_com_retry(api_instavel))
''', inicial='import json\n\nrespostas = [(503, ""), (503, ""), (200, \'{"ok": true}\')]\n\ndef api_instavel():\n    return respostas.pop(0)',
                     deve=[r"def buscar_com_retry\(\s*func\s*,\s*tentativas\s*=\s*3\s*\)"]),
    },
]

TESTE = [
    P('def test_x():\n    assert 1 + 1 == 2\n\ntest_x()\nprint("ok")', ["ok", "Dá AssertionError", "True", "Nada aparece"], 0, "O assert é verdadeiro e fica em silêncio.", conceito="15.1"),
    P('import math\nprint(math.ceil(math.log2(64)))', ["6", "64", "32", "8"], 0, "2 elevado a 6 é 64.", conceito="15.4"),
    P('print(sorted([(2, "b"), (1, "x"), (2, "a")], key=lambda p: p[0]))', ["[(1, 'x'), (2, 'b'), (2, 'a')]", "[(1, 'x'), (2, 'a'), (2, 'b')]", "[(2, 'b'), (2, 'a'), (1, 'x')]", "Dá erro"], 0, "Estável: b continua antes de a.", conceito="15.5"),
    P('def f():\n    x = 1\n    def g():\n        return x + 1\n    return g\n\nprint(f()())', ["2", "1", "Dá NameError", "None"], 0, "g lembra do x de f.", conceito="15.6"),
    P('def d(func):\n    def e():\n        return func() * 10\n    return e\n\n@d\ndef um():\n    return 1\n\nprint(um())', ["10", "1", "Dá TypeError", "None"], 0, "um agora é o embrulho.", conceito="15.7"),
]

TESTE_TARIFAS = '''# Testes do projeto no formato do pytest.
# No PC:  pip install pytest   e depois   pytest
from tarifas import calcular_tarifa, formatar_reais


def test_ate_10():
    assert calcular_tarifa(0) == 0
    assert calcular_tarifa(10) == 35


def test_faixas():
    assert calcular_tarifa(12) == 45
    assert calcular_tarifa(25) == 124


def test_negativo():
    try:
        calcular_tarifa(-1)
        assert False, "devia dar ValueError"
    except ValueError:
        pass


def test_formatar():
    assert formatar_reais(45) == "R$ 45,00"
    assert formatar_reais(1234.5) == "R$ 1.234,50"
'''

PROJETO = {
    "id": "p15", "bloco": 15, "pasta": "projeto-15-tarifas", "arquivo": "tarifas.py",
    "titulo": "Calculadora de tarifas testada (projeto de portfólio)",
    "resumo": "Um módulo pequeno com cara de profissional: funções puras, testes no formato do pytest, ambiente virtual e histórico no Git.",
    "conceitos": ["funções testáveis", "pytest", "venv", "Git"],
    "arquivos": {"test_tarifas.py": TESTE_TARIFAS},
    "pedido": [
        "Escreva `calcular_tarifa(m3)`: os primeiros 10 m³ custam R$ 3,50; do 11º ao 20º, R$ 5,00; acima de 20, R$ 7,80; consumo negativo dá `ValueError`. E `formatar_reais(valor)`, que devolve no formato brasileiro: `R$ 1.234,50`.",
        "No `main()`, leia consumos até `fim` e mostre `12 m³: R$ 45,00`; valor inválido ou negativo mostra `Valor inválido: abc`. No fim, `Total: R$ 169,00`. Proteja com `if __name__ == \"__main__\":` (o arquivo de testes importa as funções).",
        "Siga a seção \"Para ir além\" do LEIAME: venv, pytest com o `test_tarifas.py` que veio no kit e o primeiro commit no Git.",
    ],
    "modelo_saida": C('''
12 m³: R$ 45,00
Valor inválido: abc
25 m³: R$ 124,00
Total: R$ 169,00
'''),
    "extra": C('''
1. Crie e ative um ambiente virtual (cada projeto com as suas bibliotecas):
```
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```
2. Instale o pytest e rode os testes do kit (ele acha o `test_tarifas.py` sozinho):
```
pip install pytest
pytest
```
3. Guarde o projeto no Git, com um `.gitignore` para não subir o ambiente virtual:
```
git init
".venv/" | Out-File -Encoding utf8 .gitignore
git add .
git commit -m "Calculadora de tarifas com testes"
```
4. No GitHub, crie um repositório vazio e siga os comandos que ele mostra para o `git push`. Escreva o README em inglês: é o seu portfólio.
'''),
    "inicial": C('''
# Projeto 15: Calculadora de tarifas testada
# Mapa 5Qs
# ENTRADA: consumos em m³ até fim
# FAZER: calcular a tarifa por faixas e formatar em reais
# RESTRIÇÕES: negativo ou texto inválido é recusado; funções testáveis (sem input dentro delas)
# RESULTADO: as linhas do LEIAME.md, e o pytest passando
# PASSOS:
# 1. def calcular_tarifa(m3): faixas 10 / 20 / acima
# 2. def formatar_reais(valor): f"{valor:,.2f}" e depois troque , e . de lugar
# 3. def main(): o laço de leitura, com try/except
# 4. if __name__ == "__main__": main()

'''),
    "solucao": C('''
FAIXA_1, PRECO_1 = 10, 3.50
FAIXA_2, PRECO_2 = 20, 5.00
PRECO_3 = 7.80


def calcular_tarifa(m3):
    """Tarifa progressiva por faixas de consumo."""
    if m3 < 0:
        raise ValueError("consumo negativo")
    if m3 <= FAIXA_1:
        return m3 * PRECO_1
    if m3 <= FAIXA_2:
        return FAIXA_1 * PRECO_1 + (m3 - FAIXA_1) * PRECO_2
    return FAIXA_1 * PRECO_1 + (FAIXA_2 - FAIXA_1) * PRECO_2 + (m3 - FAIXA_2) * PRECO_3


def formatar_reais(valor):
    """1234.5 -> 'R$ 1.234,50'"""
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "_").replace(".", ",").replace("_", ".")


def main():
    total = 0
    while True:
        t = input("Consumo em m³ (ou fim)? ")
        if t == "fim":
            break
        try:
            m3 = float(t)
            valor = calcular_tarifa(m3)
        except ValueError:
            print("Valor inválido:", t)
            continue
        total += valor
        print(f"{t} m³: {formatar_reais(valor)}")
    print("Total:", formatar_reais(total))


if __name__ == "__main__":
    main()
'''),
    "casos": [
        {"entradas": ["12", "abc", "25", "fim"], "esperado": ["12 m³: R$ 45,00", "Valor inválido: abc", "25 m³: R$ 124,00", "Total: R$ 169,00"]},
        {"entradas": ["-3", "300", "fim"], "esperado": ["Valor inválido: -3", "300 m³: R$ 2.269,00", "Total: R$ 2.269,00"]},
    ],
}

MINI = [
    M("m15-1", 15, 1, "TDD do classificador de chamados", "Os testes chegam primeiro; o código vem para deixá-los verdes.", "15.2", E(
        "Os testes de `prioridade(texto)` estão no editor: `alta` se o texto tiver `vazamento` ou `urgente`, `media` se tiver `senha` ou `acesso`, `baixa` no resto, sem diferenciar maiúsculas. Faça os testes passarem. Depois, leia chamados até `fim` e mostre `[alta] Vazamento na rua 3`.",
        [(["Vazamento na rua 3", "Esqueci a SENHA", "Dúvida no boleto", "fim"], "Testes ok\n[alta] Vazamento na rua 3\n[media] Esqueci a SENHA\n[baixa] Dúvida no boleto")],
        ["t = texto.lower(); depois any(p in t for p in [\"vazamento\", \"urgente\"]).", "Os testes rodam primeiro e só depois vem o laço de leitura."],
        '''
def prioridade(texto):
    t = texto.lower()
    if any(p in t for p in ["vazamento", "urgente"]):
        return "alta"
    if any(p in t for p in ["senha", "acesso"]):
        return "media"
    return "baixa"

def test_prioridade():
    assert prioridade("VAZAMENTO no setor 2") == "alta"
    assert prioridade("urgente: sem água") == "alta"
    assert prioridade("Perdi o acesso") == "media"
    assert prioridade("Quero mudar de plano") == "baixa"

test_prioridade()
print("Testes ok")
while True:
    chamado = input("Chamado (ou fim)? ")
    if chamado == "fim":
        break
    print(f"[{prioridade(chamado)}] {chamado}")
''', inicial='# escreva prioridade(texto) aqui\n\ndef test_prioridade():\n    assert prioridade("VAZAMENTO no setor 2") == "alta"\n    assert prioridade("urgente: sem água") == "alta"\n    assert prioridade("Perdi o acesso") == "media"\n    assert prioridade("Quero mudar de plano") == "baixa"\n\ntest_prioridade()\nprint("Testes ok")',
        deve=[r"def prioridade\(", r"def test_prioridade\("])),
    M("m15-2", 15, 2, "Duelo de algoritmos", "Medir, em vez de achar: quantos passos cada busca gasta conforme a lista cresce.", "15.5", E(
        "Pergunte tamanhos de lista numa linha (ex.: `10 1000 1000000`). Para cada tamanho n, procure o **último** número da lista `range(n)` com a busca linear e com a binária, contando os passos, e mostre `n=1000: linear 1000, binária 10`. Não monte a lista de verdade: as funções recebem só n e o alvo.",
        [(["10 1000 1000000"], "n=10: linear 10, binária 4\nn=1000: linear 1000, binária 10\nn=1000000: linear 1000000, binária 20")],
        ["Linear: o alvo é n - 1, então são exatamente n passos (mas escreva o laço contando).", "Binária: o mesmo algoritmo do 15.4, comparando o próprio índice do meio com o alvo."],
        '''
def passos_linear(n, alvo):
    passos = 0
    for v in range(n):
        passos += 1
        if v == alvo:
            break
    return passos

def passos_binaria(n, alvo):
    ini, fim, passos = 0, n - 1, 0
    while ini <= fim:
        passos += 1
        meio = (ini + fim) // 2
        if meio == alvo:
            break
        if meio < alvo:
            ini = meio + 1
        else:
            fim = meio - 1
    return passos

for n in [int(t) for t in input("Tamanhos? ").split()]:
    print(f"n={n}: linear {passos_linear(n, n - 1)}, binária {passos_binaria(n, n - 1)}")
''', deve=[r"def passos_linear\(", r"def passos_binaria\("])),
    M("m15-3", 15, 3, "Coletor de API paginada", "APIs de verdade entregam os dados em páginas e às vezes falham: o coletor junta tudo e insiste com educação.", "15.9", E(
        "A `api_pagina(n)` do editor devolve `(status, corpo)`; o corpo tem `dados` (leituras) e `proxima` (número da próxima página ou `null`). A página 2 falha com 503 na primeira vez. Junte todas as páginas, tentando cada uma até 3 vezes (mostre `Página 2: 503, tentando de novo`), e mostre `Leituras: 5` e `Total por cliente: AgroVale=215, Rio Azul=480`.",
        [([], "Página 2: 503, tentando de novo\nLeituras: 5\nTotal por cliente: AgroVale=215, Rio Azul=480")],
        ["pagina = 1; while pagina is not None: tente até 3 vezes; quando vier 200, junte dados e faça pagina = corpo[\"proxima\"].",
         "Some por cliente num dicionário e mostre em ordem alfabética."],
        '''
import json

PAGINAS = {
    1: {"dados": [{"cliente": "AgroVale", "valor": 120}, {"cliente": "Rio Azul", "valor": 300}], "proxima": 2},
    2: {"dados": [{"cliente": "AgroVale", "valor": 95}, {"cliente": "Rio Azul", "valor": 180}], "proxima": 3},
    3: {"dados": [{"cliente": "AgroVale", "valor": 0}], "proxima": None},
}
falhas = {2: 1}

def api_pagina(n):
    if falhas.get(n, 0) > 0:
        falhas[n] -= 1
        return 503, ""
    return 200, json.dumps(PAGINAS[n])

leituras = []
pagina = 1
while pagina is not None:
    for tentativa in range(3):
        status, corpo = api_pagina(pagina)
        if status == 200:
            break
        print(f"Página {pagina}: {status}, tentando de novo")
    resposta = json.loads(corpo)
    for item in resposta["dados"]:
        leituras.append(item)
    pagina = resposta["proxima"]
totais = {}
for l in leituras:
    totais[l["cliente"]] = totais.get(l["cliente"], 0) + l["valor"]
print("Leituras:", len(leituras))
print("Total por cliente:", ", ".join(f"{c}={totais[c]}" for c in sorted(totais)))
''', inicial='import json\n\nPAGINAS = {\n    1: {"dados": [{"cliente": "AgroVale", "valor": 120}, {"cliente": "Rio Azul", "valor": 300}], "proxima": 2},\n    2: {"dados": [{"cliente": "AgroVale", "valor": 95}, {"cliente": "Rio Azul", "valor": 180}], "proxima": 3},\n    3: {"dados": [{"cliente": "AgroVale", "valor": 0}], "proxima": None},\n}\nfalhas = {2: 1}\n\ndef api_pagina(n):\n    if falhas.get(n, 0) > 0:\n        falhas[n] -= 1\n        return 503, ""\n    return 200, json.dumps(PAGINAS[n])',
        deve=[r"api_pagina\(", r"json\.loads\("])),
]

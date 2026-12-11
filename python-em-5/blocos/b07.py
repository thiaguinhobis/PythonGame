# Bloco 7: Funções. def, parâmetros, return × print, None, padrão e nomeados,
# vários retornos, escopo, docstring e type hints, decomposição.
from base import C, E, M, P

BLOCO = {"id": 7, "titulo": "Funções",
         "resumo": "Dar nome a um bloco de passos: def, parâmetros, return, escopo, documentação e decomposição."}

DEGRAUS = [
    {
        "id": "7.1", "bloco": 7, "titulo": "Criar e chamar uma função",
        "termos": ["function", "define", "call"],
        "video": [(1, 9031, "Functions")],
        "cartao": "Uma ==função é um bloco de código com nome==, criado com `def`: `def saudar():`, com as linhas de dentro recuadas. **Criar não executa**: o bloco só roda quando você chama, `saudar()`. Chame quantas vezes quiser: escreva uma vez, use sempre.",
        "exemplo": C('''
def cabecalho():
    print("=" * 20)
    print("RELATÓRIO DE CONSUMO")
    print("=" * 20)

cabecalho()
print("Cliente: AgroVale")
'''),
        "prever": P('''
def oi():
    print("oi")

print("antes")
oi()
oi()
''', ["antes\noi\noi", "oi\nantes\noi\noi", "antes\noi", "oi\noi\nantes"], 0,
            "O def só ==ensina o Python o que fazer==. O print(\"antes\") roda primeiro; depois cada oi() roda o bloco."),
        "investigar": P('''
def f():
    print("A")

print("B")
''', ["A\nB", "B", "A", "Dá erro"], 1,
            "A função foi criada, mas **ninguém chamou** f(). Por isso o A nunca aparece."),
        "exercicio": E("Crie a função `linha()` que mostra `----------` (10 hífens). Depois use a função para mostrar: uma linha, `Resumo do dia` e outra linha.",
                       [([], "----------\nResumo do dia\n----------")],
                       ["def linha(): e, recuado, print(\"-\" * 10).", "Fora da função: linha(), print(\"Resumo do dia\") e linha() de novo."],
                       '''
def linha():
    print("-" * 10)

linha()
print("Resumo do dia")
linha()
''', deve=[r"def linha\(\):", r"(?s)def linha.*\blinha\(\).*\blinha\(\)"]),
        "desafio": E("Crie a função `menu()` que mostra 3 linhas: `1. Consumo`, `2. Segunda via` e `3. Atendente`. Pergunte quantas vezes mostrar o menu e chame a função dentro de um for.",
                     [(["2"], "1. Consumo\n2. Segunda via\n3. Atendente\n1. Consumo\n2. Segunda via\n3. Atendente"),
                      (["1"], "1. Consumo\n2. Segunda via\n3. Atendente")],
                     ["Os 3 prints ficam dentro do def menu():.", "for i in range(vezes): menu()"],
                     '''
def menu():
    print("1. Consumo")
    print("2. Segunda via")
    print("3. Atendente")

vezes = int(input("Quantas vezes? "))
for i in range(vezes):
    menu()
''', deve=[r"def menu\(\):"]),
    },
    {
        "id": "7.2", "bloco": 7, "titulo": "Parâmetros: a função recebe valores",
        "termos": ["parameter", "argument", "positional"],
        "video": [(1, 9321, "Parameters")],
        "cartao": "Funções podem receber valores: `def saudar(nome):`. `nome` é o ==parâmetro==, uma variável que **só existe dentro da função**. Na chamada `saudar(\"Ana\")`, o valor passado é o argumento. Com vários, separe por vírgula, e ==a ordem importa==.",
        "exemplo": C('''
def alerta(sensor, leitura):
    print(f"Sensor {sensor}: {leitura} L/h")

alerta("S1", 130)
alerta("S7", 95)
'''),
        "prever": P('''
def dobro(n):
    print(n * 2)

dobro(4)
dobro("ab")
''', ["8\nabab", "8\nDá erro", "8\nab2", "4\nab"], 0,
            "Na primeira chamada n vale 4; na segunda, \"ab\". ==O mesmo código funciona com valores diferentes.=="),
        "investigar": P('''
def f(a, b):
    print(a - b)

f(10, 3)
f(3, 10)
''', ["7\n-7", "7\n7", "-7\n7", "Dá erro"], 0,
            "O primeiro argumento vai para a, o segundo para b. **Trocar a ordem troca o resultado.**"),
        "exercicio": E("Crie `def recibo(cliente, valor):` que mostra `Cliente: Ana | Valor: R$ 50.00` (valor com 2 casas). Pergunte o cliente e o valor (com ponto) e chame a função.",
                       [(["Ana", "50"], "Cliente: Ana | Valor: R$ 50.00"), (["AgroVale", "1234.5"], "Cliente: AgroVale | Valor: R$ 1234.50")],
                       ["Dentro da função, um print com f-string usando os dois parâmetros.",
                        "Fora: leia cliente e valor (float) e chame recibo(cliente, valor)."],
                       '''
def recibo(cliente, valor):
    print(f"Cliente: {cliente} | Valor: R$ {valor:.2f}")

cliente = input("Cliente? ")
valor = float(input("Valor? "))
recibo(cliente, valor)
''', deve=[r"def recibo\(\s*\w+\s*,\s*\w+\s*\)"]),
        "desafio": E("Crie `def barra(rotulo, n):` que mostra o rótulo e n caracteres `#`: `Seg ####`. Use a função para mostrar `Seg` com 4, `Ter` com 7 e `Qua` com 2.",
                     [([], "Seg ####\nTer #######\nQua ##")],
                     ["Texto vezes número repete: \"#\" * n.", "print(rotulo, \"#\" * n) dentro da função; três chamadas fora."],
                     '''
def barra(rotulo, n):
    print(rotulo, "#" * n)

barra("Seg", 4)
barra("Ter", 7)
barra("Qua", 2)
''', deve=[r"def barra\("]),
    },
    {
        "id": "7.3", "bloco": 7, "titulo": "return: devolver o resultado",
        "termos": ["return value", "output", "reuse"],
        "video": [(1, 9885, "Return Statement")],
        "cartao": "`return` ==devolve um valor para quem chamou== e encerra a função. Aí dá para guardar, somar, comparar: `total = calcular(10)`. !!print só mostra; return entrega!!. **Funções úteis quase sempre usam return**, e quem chamou decide se mostra.",
        "exemplo": C('''
def em_litros(m3):
    return m3 * 1000

consumo = em_litros(18)
print(consumo)
print(em_litros(2) + em_litros(3))
'''),
        "prever": P('''
def soma(a, b):
    return a + b

x = soma(2, 3)
print(x * 10)
''', ["50", "5", "2310", "Dá erro"], 0,
            "soma(2, 3) ==vira o valor 5==, que fica em x. Depois 5 * 10 = 50."),
        "investigar": P('''
def f():
    return 1
    print("depois")

print(f())
''', ["1", "depois\n1", "1\ndepois", "Nada aparece"], 0,
            "O return ==encerra a função na hora==. A linha depois dele nunca roda."),
        "exercicio": E("Crie `def media(a, b, c):` que **devolve** a média dos três, sem mostrar nada. Pergunte 3 notas (com ponto) e mostre `Média: 7.0` (1 casa), usando o valor devolvido.",
                       [(["6", "7", "8"], "Média: 7.0"), (["10", "9.5", "9"], "Média: 9.5")],
                       ["Dentro da função: return (a + b + c) / 3.", "Fora: m = media(n1, n2, n3) e o print com :.1f."],
                       '''
def media(a, b, c):
    return (a + b + c) / 3

n1 = float(input("Nota 1? "))
n2 = float(input("Nota 2? "))
n3 = float(input("Nota 3? "))
print(f"Média: {media(n1, n2, n3):.1f}")
''', deve=[r"def media\(", r"\breturn\b"]),
        "desafio": E("Crie `def tarifa(consumo):` que devolve o valor da conta: até 10 m³ o m³ custa R$ 3.00; acima disso, R$ 4.50 (para todo o consumo). Pergunte dois consumos (inteiros) e mostre `Total: R$ 91.50` com a soma das duas contas.",
                     [(["8", "15"], "Total: R$ 91.50"), (["10", "10"], "Total: R$ 60.00")],
                     ["Um if dentro da função, com um return em cada caminho.", "print(f\"Total: R$ {tarifa(a) + tarifa(b):.2f}\")"],
                     '''
def tarifa(consumo):
    if consumo <= 10:
        return consumo * 3.00
    return consumo * 4.50

a = int(input("Consumo 1? "))
b = int(input("Consumo 2? "))
print(f"Total: R$ {tarifa(a) + tarifa(b):.2f}")
''', deve=[r"\breturn\b"]),
    },
    {
        "id": "7.4", "bloco": 7, "titulo": "None: quando a função não devolve nada",
        "termos": ["None", "no return", "bug"],
        "video": [(1, 9885, "Return Statement")],
        "cartao": "Uma função sem `return` ==devolve None==, o valor que significa \"nada\". Por isso `x = print(\"oi\")` deixa x valendo None. !!Erro clássico!!: a função mostra o resultado com print, mas quem chamou tenta usar o valor e recebe None.",
        "exemplo": C('''
def mostra_dobro(n):
    print(n * 2)

r = mostra_dobro(5)
print(r)
print(type(r))
'''),
        "prever": P('''
def f(x):
    x * 2

print(f(3))
''', ["6", "None", "3", "Dá erro"], 1,
            "A conta é feita e ==jogada fora==: sem return, a função devolve None."),
        "investigar": P('''
def area(lado):
    print(lado * lado)

total = area(3) + 1
''', ["10", "Mostra 9 e depois dá TypeError", "Dá NameError", "9"], 1,
            "A função mostra 9, mas devolve None. **None + 1 não existe**: TypeError.", erro="TypeError"),
        "exercicio": E("O código no editor tem um bug: `desconto` mostra o valor em vez de devolver, e o total quebra. Conserte para mostrar `Total: R$ 90.00`.",
                       [([], "Total: R$ 90.00")],
                       ["Quem chama precisa receber o valor: troque o print por return.", "def desconto(valor): return valor * 0.9"],
                       '''
def desconto(valor):
    return valor * 0.9

total = desconto(100)
print(f"Total: R$ {total:.2f}")
''', inicial='''
def desconto(valor):
    print(valor * 0.9)

total = desconto(100)
print(f"Total: R$ {total:.2f}")
''', deve=[r"\breturn\b"]),
        "desafio": E("Crie `def maior_leitura(leituras):` que devolve o maior valor da lista **sem usar max()**, e devolve `None` quando a lista está vazia. Mostre o resultado para `[12, 40, 7]` e para `[]`.",
                     [([], "40\nNone")],
                     ["Primeiro: `if len(leituras) == 0: return None`.", "Depois, maior = leituras[0] e um for que atualiza quando acha um maior."],
                     '''
def maior_leitura(leituras):
    if len(leituras) == 0:
        return None
    maior = leituras[0]
    for l in leituras:
        if l > maior:
            maior = l
    return maior

print(maior_leitura([12, 40, 7]))
print(maior_leitura([]))
''', deve=[r"return None"], nao=[r"max\("]),
    },
    {
        "id": "7.5", "bloco": 7, "titulo": "Valor padrão e argumento nomeado",
        "termos": ["default value", "keyword argument", "readability"],
        "video": [(1, 9564, "Keyword Arguments")],
        "cartao": "Um parâmetro pode ter ==valor padrão==: `def saudar(nome, idioma=\"pt\"):`. Se a chamada não passar nada, vale o padrão. E dá para ==chamar pelo nome==: `saudar(\"Ana\", idioma=\"en\")`. **Nomeados deixam a chamada clara** e podem vir em qualquer ordem, mas sempre depois dos normais.",
        "exemplo": C('''
def preco_final(valor, desconto=0, frete=15):
    return valor - desconto + frete

print(preco_final(100))
print(preco_final(100, frete=0))
print(preco_final(valor=200, desconto=20))
'''),
        "prever": P('''
def f(a, b=10):
    return a + b

print(f(1), f(1, 2))
''', ["11 3", "11 12", "1 3", "Dá erro"], 0,
            "Na primeira chamada b usa o padrão (10). Na segunda, ==o 2 substitui o padrão==."),
        "investigar": P('''
def g(x, y):
    print(x, y)

g(y=1, x=2)
''', ["2 1", "1 2", "Dá erro", "x y"], 0,
            "Pelo nome, ==a ordem da chamada não importa==: x recebe 2 e y recebe 1."),
        "exercicio": E("Crie `def formatar(valor, moeda=\"R$\"):` que devolve o texto `R$ 10.00` (2 casas). Mostre o resultado de `formatar(10)`, de `formatar(5.5, \"US$\")` e de `formatar(moeda=\"€\", valor=3)`.",
                       [([], "R$ 10.00\nUS$ 5.50\n€ 3.00")],
                       ["return f\"{moeda} {valor:.2f}\"", "Três prints, cada um com uma das chamadas do enunciado."],
                       '''
def formatar(valor, moeda="R$"):
    return f"{moeda} {valor:.2f}"

print(formatar(10))
print(formatar(5.5, "US$"))
print(formatar(moeda="€", valor=3))
''', deve=[r"moeda\s*=\s*[\"']R\$[\"']", r"\breturn\b"]),
        "desafio": E("Crie `def aviso(cliente, dias=7, urgente=False):` que devolve `Aviso para Ana: vence em 7 dias` e, com urgente True, acrescenta ` (URGENTE)` no fim. Pergunte o cliente e os dias e mostre o aviso normal e depois o urgente (com `urgente=True`).",
                     [(["Ana", "3"], "Aviso para Ana: vence em 3 dias\nAviso para Ana: vence em 3 dias (URGENTE)")],
                     ["Monte o texto numa variável e, if urgente:, acrescente com +=.", "aviso(cliente, dias) e aviso(cliente, dias, urgente=True)."],
                     '''
def aviso(cliente, dias=7, urgente=False):
    texto = f"Aviso para {cliente}: vence em {dias} dias"
    if urgente:
        texto += " (URGENTE)"
    return texto

cliente = input("Cliente? ")
dias = int(input("Dias? "))
print(aviso(cliente, dias))
print(aviso(cliente, dias, urgente=True))
''', deve=[r"urgente\s*=\s*True"]),
    },
    {
        "id": "7.6", "bloco": 7, "titulo": "Devolver vários valores",
        "termos": ["multiple return", "unpacking", "tuple"],
        "video": [(1, 8134, "Unpacking")],
        "cartao": "`return menor, maior` ==devolve os dois de uma vez== (eles viajam juntos numa tupla, que você conhece melhor no bloco 8). Quem chama ==desempacota== em duas variáveis: `menor, maior = extremos(lista)`. !!A quantidade de variáveis precisa bater com a de valores!!.",
        "exemplo": C('''
def extremos(leituras):
    return min(leituras), max(leituras)

menor, maior = extremos([120, 85, 210])
print("Menor:", menor)
print("Maior:", maior)
'''),
        "prever": P('''
def f():
    return 1, 2

a, b = f()
print(b, a)
''', ["2 1", "1 2", "(1, 2)", "Dá erro"], 0,
            "O primeiro valor vai para a e o segundo para b. ==O print mostra b primeiro==."),
        "investigar": P('''
def f():
    return 1, 2

print(f())
''', ["(1, 2)", "1 2", "[1, 2]", "Dá erro"], 0,
            "Sem desempacotar, você vê ==a tupla inteira==, entre parênteses."),
        "exercicio": E("Crie `def horas_minutos(total):` que devolve as horas e os minutos de um total de minutos. Pergunte os minutos e mostre `2 h 15 min` (para 135).",
                       [(["135"], "2 h 15 min"), (["59"], "0 h 59 min")],
                       ["return total // 60, total % 60", "h, m = horas_minutos(minutos) e depois o print."],
                       '''
def horas_minutos(total):
    return total // 60, total % 60

minutos = int(input("Minutos? "))
h, m = horas_minutos(minutos)
print(f"{h} h {m} min")
''', deve=[r"return\s+.+,", r"\w+\s*,\s*\w+\s*=\s*horas_minutos\("]),
        "desafio": E("Crie `def estatisticas(lista):` que devolve a soma, a média e a quantidade. Pergunte uma linha de leituras separadas por espaço e mostre `Soma: 60 | Média: 20.0 | Qtd: 3`.",
                     [(["10 20 30"], "Soma: 60 | Média: 20.0 | Qtd: 3"), (["5 6"], "Soma: 11 | Média: 5.5 | Qtd: 2")],
                     ["Converta cada pedaço do split com int() e monte a lista.", "soma, media, qtd = estatisticas(leituras)"],
                     '''
def estatisticas(lista):
    return sum(lista), sum(lista) / len(lista), len(lista)

leituras = []
for p in input("Leituras? ").split():
    leituras.append(int(p))
soma, media, qtd = estatisticas(leituras)
print(f"Soma: {soma} | Média: {media:.1f} | Qtd: {qtd}")
''', deve=[r"return\s+.+,"]),
    },
    {
        "id": "7.7", "bloco": 7, "titulo": "Escopo: o que fica dentro da função",
        "termos": ["scope", "local variable", "global"],
        "video": [(1, 10135, "Creating a Reusable Function")],
        "cartao": "Variáveis criadas dentro da função ==são locais==: **nascem e morrem lá dentro**, e fora ninguém as vê. A função consegue ler uma variável de fora, mas mudar exige `global`, !!o que quase sempre é má ideia!!. O jeito profissional: o valor entra por parâmetro e sai por return.",
        "exemplo": C('''
taxa = 4.5

def valor(consumo):
    total = consumo * taxa
    return total

print(valor(10))
print(taxa)
'''),
        "prever": P('''
def f():
    x = 5

f()
print(x)
''', ["5", "Dá NameError", "None", "0"], 1,
            "x foi criado dentro de f e ==morreu quando a função terminou==. Fora, ele não existe.", erro="NameError"),
        "investigar": P('''
x = 1

def muda():
    x = 99

muda()
print(x)
''', ["1", "99", "Dá erro", "None"], 0,
            "O x = 99 cria **outro x, local**, que some no fim da função. O x de fora continua 1."),
        "exercicio": E("O código no editor tenta mudar o contador de fora dentro da função e quebra. Reescreva do jeito profissional: `def registrar(contador):` recebe o valor e devolve ele + 1. Chame 3 vezes e mostre `Registros: 3`.",
                       [([], "Registros: 3")],
                       ["A função não mexe em nada de fora: return contador + 1.", "Fora: contador = registrar(contador), três vezes."],
                       '''
def registrar(contador):
    return contador + 1

contador = 0
contador = registrar(contador)
contador = registrar(contador)
contador = registrar(contador)
print("Registros:", contador)
''', inicial='''
contador = 0

def registrar():
    contador += 1

registrar()
registrar()
registrar()
print("Registros:", contador)
''', deve=[r"def registrar\(\s*\w+\s*\)", r"\breturn\b"], nao=[r"\bglobal\b"]),
        "desafio": E("Sem `global`, crie `def aplicar_reajuste(precos, pct):` que devolve uma **lista nova** com cada preço aumentado pct por cento (arredondado a 2 casas), sem mudar a original. Mostre a original `[10.0, 20.0]` e a nova `[11.0, 22.0]` (para 10%).",
                     [([], "[10.0, 20.0]\n[11.0, 22.0]")],
                     ["Crie nova = [] dentro da função e dê append em round(p * (1 + pct / 100), 2).", "Devolva a lista nova; a original não é tocada."],
                     '''
def aplicar_reajuste(precos, pct):
    nova = []
    for p in precos:
        nova.append(round(p * (1 + pct / 100), 2))
    return nova

precos = [10.0, 20.0]
novos = aplicar_reajuste(precos, 10)
print(precos)
print(novos)
''', deve=[r"\breturn\b"], nao=[r"\bglobal\b"]),
    },
    {
        "id": "7.8", "bloco": 7, "titulo": "Documentar: docstring e tipos",
        "termos": ["docstring", "type hint", "annotation"],
        "video": [],
        "cartao": "Profissionais documentam funções. A ==docstring== é um texto entre três aspas logo na primeira linha: diz o que a função faz. As ==dicas de tipo== mostram o que entra e o que sai: `def litros(m3: float) -> float:`. **O Python não confere os tipos**, mas o VS Code e os colegas agradecem.",
        "exemplo": C('''
def litros(m3: float) -> float:
    """Converte metros cúbicos em litros."""
    return m3 * 1000

print(litros(2.5))
print(litros.__doc__)
'''),
        "prever": P('''
def f(n: int) -> int:
    return n * 2

print(f("a"))
''', ["aa", "Dá TypeError", "2", "None"], 0,
            "As dicas de tipo ==são só informação==: o Python roda com \"a\" mesmo assim. Quem avisa é o editor, não o Python."),
        "investigar": P(None, [
            "Diz que a função devolve um texto",
            "Converte o retorno em texto",
            "Obriga o parâmetro a ser texto",
            "Mostra o retorno na tela"], 0,
            "A seta indica ==o tipo do que sai==. Os tipos depois dos dois-pontos indicam o que entra.",
            confere=False, pergunta="Em `def nome(cliente: list) -> str:`, o que o `-> str` diz?"),
        "exercicio": E("Crie `def iniciais(nome: str) -> str:` com uma docstring, que devolve as iniciais em maiúsculo: `Ana Souza` vira `AS`. Pergunte o nome e mostre o resultado.",
                       [(["Ana Souza"], "AS"), (["maria da silva"], "MDS")],
                       ["Percorra nome.split() e junte a primeira letra de cada parte.", "resultado += parte[0].upper(); no fim, return resultado."],
                       '''
def iniciais(nome: str) -> str:
    """Devolve as iniciais do nome, em maiúsculo."""
    resultado = ""
    for parte in nome.split():
        resultado += parte[0].upper()
    return resultado

print(iniciais(input("Nome? ")))
''', deve=[r"->\s*str", r'"""']),
        "desafio": E("Crie `def classificar(nivel: int) -> str:` com docstring, que devolve `Normal` (70 ou mais), `Atenção` (30 a 69) ou `Crítico`. Pergunte 3 níveis numa linha (`80 45 10`) e mostre a classificação de cada um, separadas por `, `.",
                     [(["80 45 10"], "Normal, Atenção, Crítico"), (["70 30 29"], "Normal, Atenção, Crítico")],
                     ["Monte uma lista com classificar(int(p)) para cada pedaço do split.", "\", \".join(resultados)"],
                     '''
def classificar(nivel: int) -> str:
    """Classifica o nível do reservatório, em %."""
    if nivel >= 70:
        return "Normal"
    if nivel >= 30:
        return "Atenção"
    return "Crítico"

resultados = []
for p in input("Níveis? ").split():
    resultados.append(classificar(int(p)))
print(", ".join(resultados))
''', deve=[r"->\s*str", r'"""']),
    },
    {
        "id": "7.9", "bloco": 7, "titulo": "Decompor: funções que usam funções",
        "termos": ["decomposition", "main function", "single responsibility"],
        "video": [(1, 10135, "Creating a Reusable Function")],
        "cartao": "Programa grande se resolve ==quebrando em funções pequenas==, cada uma com uma tarefa: ler, calcular, mostrar. Uma `main()` chama as outras na ordem. **Cada função cabe na cabeça e pode ser testada sozinha.** É a decomposição, o primeiro pilar da lógica.",
        "exemplo": C('''
def ler_consumo():
    return int(input("Consumo (m³)? "))

def calcular(consumo):
    return consumo * 4.5

def mostrar(valor):
    print(f"Valor: R$ {valor:.2f}")

def main():
    mostrar(calcular(ler_consumo()))

main()
'''),
        "exemplo_entradas": ["12"],
        "prever": P('''
def a():
    return 2

def b():
    return a() * 3

print(b() + a())
''', ["8", "6", "5", "Dá erro"], 0,
            "b() chama a() (2) e devolve 6. Depois ==6 + a()== = 6 + 2 = 8."),
        "investigar": P(None, [
            "Cada parte fica fácil de entender, testar e reaproveitar",
            "O programa roda mais rápido",
            "O Python exige no máximo 10 linhas por função",
            "Para usar menos variáveis"], 0,
            "Decompor é sobre ==pensar e manter==, não sobre velocidade. Um bug numa função pequena é muito mais fácil de achar.",
            confere=False, pergunta="Por que dividir um programa em funções pequenas?"),
        "exercicio": E("Complete as 3 funções do editor (`ler_leituras`, `media` e `relatorio`). A `main()` já usa as três. Para a entrada `10 20 30`, a saída é `Média: 20.0 | Situação: normal` (a situação é alta acima de 100).",
                       [(["10 20 30"], "Média: 20.0 | Situação: normal"), (["150 90"], "Média: 120.0 | Situação: alta")],
                       ["ler_leituras: leia a linha, converta cada pedaço com int() e devolva a lista.",
                        "relatorio(m): escolha a situação com uma expressão condicional e devolva a f-string."],
                       '''
def ler_leituras():
    leituras = []
    for p in input("Leituras? ").split():
        leituras.append(int(p))
    return leituras

def media(leituras):
    return sum(leituras) / len(leituras)

def relatorio(m):
    situacao = "alta" if m > 100 else "normal"
    return f"Média: {m:.1f} | Situação: {situacao}"

def main():
    print(relatorio(media(ler_leituras())))

main()
''', inicial='''
def ler_leituras():
    # leia uma linha e devolva a lista de inteiros
    return []

def media(leituras):
    # devolva a média
    return 0

def relatorio(m):
    # devolva o texto "Média: X | Situação: Y"
    return ""

def main():
    print(relatorio(media(ler_leituras())))

main()
''', deve=[r"def ler_leituras", r"def media", r"def relatorio"]),
        "desafio": E("Monte do zero, com funções: `ler_clientes()` pergunta nomes até `fim` e devolve a lista; `formatar(lista)` devolve os nomes em ordem alfabética, com `.title()`, separados por `, `; e `main()` mostra `Clientes (3): Ana, Bia, Caio`.",
                     [(["bia", "ana", "caio", "fim"], "Clientes (3): Ana, Bia, Caio"), (["fim"], "Clientes (0):")],
                     ["formatar: percorra sorted(lista) e dê append em nome.title() numa lista nova; devolva o join.",
                      "main: clientes = ler_clientes() e print(f\"Clientes ({len(clientes)}): {formatar(clientes)}\")."],
                     '''
def ler_clientes():
    clientes = []
    while True:
        nome = input("Cliente (ou fim)? ")
        if nome == "fim":
            break
        clientes.append(nome)
    return clientes

def formatar(lista):
    nomes = []
    for nome in sorted(lista):
        nomes.append(nome.title())
    return ", ".join(nomes)

def main():
    clientes = ler_clientes()
    print(f"Clientes ({len(clientes)}): {formatar(clientes)}")

main()
''', deve=[r"def ler_clientes", r"def formatar", r"def main"]),
    },
]

TESTE = [
    P('def f(x):\n    return x + 1\n\nprint(f(f(1)))', ["3", "2", "1", "Dá erro"], 0, "f(1) é 2; f(2) é 3.", conceito="7.3"),
    P('def f():\n    print("a")\n\nprint(f())', ["a\nNone", "a", "None", "a\na"], 0, "Mostra a; depois o retorno, que é None.", conceito="7.4"),
    P('def f(a, b=2):\n    return a * b\n\nprint(f(3), f(3, b=3))', ["6 9", "6 6", "5 6", "Dá erro"], 0, "Padrão 2 na primeira; 3 na segunda.", conceito="7.5"),
    P('def f():\n    return 3, 4\n\na, b = f()\nprint(a + b)', ["7", "34", "(3, 4)", "Dá erro"], 0, "a = 3, b = 4.", conceito="7.6"),
    P('x = 5\n\ndef f():\n    x = 1\n    return x\n\nprint(f(), x)', ["1 5", "1 1", "5 5", "Dá erro"], 0, "O x de dentro é outro, local.", conceito="7.7"),
]

PROJETO = {
    "id": "p7", "bloco": 7, "pasta": "projeto-7-sensores", "arquivo": "sensores.py",
    "titulo": "Biblioteca de funções de sensores",
    "resumo": "Um arquivo de funções pequenas e documentadas para analisar leituras, do jeito que um time de dados organiza código.",
    "conceitos": ["def e return", "parâmetro com valor padrão", "docstring e tipos", "main()"],
    "pedido": [
        "Crie as funções, cada uma com docstring e tipos: media(leituras), variacao(leituras) (maior menos menor), acima(leituras, limite=100) (devolve a lista dos que passam do limite) e situacao(leitura) (`crítica` acima de 150, `alta` acima de 100, senão `normal`).",
        "A main() pergunta uma linha de leituras separadas por espaço e o limite, e mostra o relatório abaixo usando as funções.",
        "Em `Acima de 100`, mostre os valores separados por `, ` (ou `nenhuma`).",
    ],
    "modelo_saida": C('''
=== SENSOR ===
Leituras: 4
Média: 127.5
Variação: 125
Acima de 100: 120, 210
Última: 95 (normal)
'''),
    "inicial": C('''
# Projeto 7: Biblioteca de funções de sensores
# Mapa 5Qs
# ENTRADA: uma linha de leituras e o limite
# FAZER: analisar as leituras com funções pequenas
# RESTRIÇÕES: cada função faz uma coisa, tem docstring e tipos
# RESULTADO: o relatório do LEIAME.md
# PASSOS:
# 1. def media(leituras: list) -> float:  """..."""  return ...
# 2. def variacao, def acima (com limite=100), def situacao
# 3. def main(): ler, chamar as funções e mostrar
# 4. no fim do arquivo: main()

'''),
    "solucao": C('''
def media(leituras: list) -> float:
    """Média das leituras."""
    return sum(leituras) / len(leituras)


def variacao(leituras: list) -> int:
    """Diferença entre a maior e a menor leitura."""
    return max(leituras) - min(leituras)


def acima(leituras: list, limite: int = 100) -> list:
    """Leituras que passam do limite."""
    resultado = []
    for l in leituras:
        if l > limite:
            resultado.append(l)
    return resultado


def situacao(leitura: int) -> str:
    """Classifica uma leitura."""
    if leitura > 150:
        return "crítica"
    if leitura > 100:
        return "alta"
    return "normal"


def main():
    leituras = []
    for p in input("Leituras? ").split():
        leituras.append(int(p))
    limite = int(input("Limite? "))
    altas = []
    for l in acima(leituras, limite):
        altas.append(str(l))
    print("=== SENSOR ===")
    print("Leituras:", len(leituras))
    print("Média:", media(leituras))
    print("Variação:", variacao(leituras))
    print(f"Acima de {limite}:", ", ".join(altas) if len(altas) > 0 else "nenhuma")
    print(f"Última: {leituras[-1]} ({situacao(leituras[-1])})")


main()
'''),
    "casos": [
        {"entradas": ["120 85 210 95", "100"],
         "esperado": ["=== SENSOR ===", "Leituras: 4", "Média: 127.5", "Variação: 125", "Acima de 100: 120, 210", "Última: 95 (normal)"]},
        {"entradas": ["50 60", "55"], "esperado": ["Leituras: 2", "Média: 55.0", "Variação: 10", "Acima de 55: 60", "Última: 60 (normal)"]},
        {"entradas": ["300", "500"], "esperado": ["Acima de 500: nenhuma", "Última: 300 (crítica)"]},
    ],
}

MINI = [
    M("m7-1", 7, 1, "Conversor de moedas em funções", "O conversor do bloco 3, agora organizado em funções que você pode reaproveitar.", "7.3", E(
        "Crie `para_dolar(reais, cotacao)` e `para_reais(dolares, cotacao)`, as duas com return. Pergunte a direção (`1` real→dólar, `2` dólar→real), o valor e a cotação (com ponto) e mostre `US$ 18.18` ou `R$ 55.00`, com 2 casas.",
        [(["1", "100", "5.5"], "US$ 18.18"), (["2", "10", "5.5"], "R$ 55.00")],
        ["Cada função tem uma linha só: return reais / cotacao (ou dolares * cotacao).",
         "Fora das funções, um if na direção escolhe qual chamar."],
        '''
def para_dolar(reais, cotacao):
    return reais / cotacao

def para_reais(dolares, cotacao):
    return dolares * cotacao

direcao = input("1 real→dólar, 2 dólar→real: ")
valor = float(input("Valor? "))
cotacao = float(input("Cotação? "))
if direcao == "1":
    print(f"US$ {para_dolar(valor, cotacao):.2f}")
else:
    print(f"R$ {para_reais(valor, cotacao):.2f}")
''', deve=[r"def para_dolar\(", r"def para_reais\(", r"\breturn\b"])),
    M("m7-2", 7, 2, "Validador de código de cliente", "A função que impede código errado de entrar no sistema.", "7.6", E(
        "Crie `def validar(codigo):` que devolve dois valores: se é válido e o motivo. O formato certo é `AB-1234`: 7 caracteres, 2 letras maiúsculas, um hífen e 4 dígitos. Confira nesta ordem e devolva o primeiro problema: `tamanho`, `letras`, `hífen` ou `números`. Pergunte códigos até `fim` e mostre `AB-1234: válido` ou `ab-1234: inválido (letras)`.",
        [(["AB-1234", "ab-1234", "AB1234", "AB_1234", "AB-12X4", "fim"],
          "AB-1234: válido\nab-1234: inválido (letras)\nAB1234: inválido (tamanho)\nAB_1234: inválido (hífen)\nAB-12X4: inválido (números)"),
         (["fim"], "")],
        ["Dentro da função, um if para cada regra, cada um com return False, \"motivo\". No fim, return True, \"\".",
         "Para as letras: confira codigo[0] e codigo[1] in \"ABCDEFGHIJKLMNOPQRSTUVWXYZ\". Para os números, um for em codigo[3:]."],
        '''
LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def validar(codigo):
    if len(codigo) != 7:
        return False, "tamanho"
    if codigo[0] not in LETRAS or codigo[1] not in LETRAS:
        return False, "letras"
    if codigo[2] != "-":
        return False, "hífen"
    for c in codigo[3:]:
        if c not in "0123456789":
            return False, "números"
    return True, ""

while True:
    codigo = input("Código (ou fim)? ")
    if codigo == "fim":
        break
    ok, motivo = validar(codigo)
    if ok:
        print(f"{codigo}: válido")
    else:
        print(f"{codigo}: inválido ({motivo})")
''', deve=[r"def validar\(", r"return\s+False\s*,"])),
    M("m7-3", 7, 3, "Mini-app de tarefas", "Um aplicativo de terminal de verdade: menu, funções e uma lista que guarda o estado.", "7.9", E(
        "Crie as funções `adicionar(tarefas)`, `listar(tarefas)`, `concluir(tarefas)` e `main()`. O menu repete até `0`: `1` pergunta a tarefa e mostra `Tarefa adicionada`; `2` mostra as tarefas numeradas (`1. Ligar`) ou `Nenhuma tarefa`; `3` pergunta o número e mostra `Concluída: Ligar` (e tira da lista) ou `Número inválido`. Com `0`, mostre `Até logo`.",
        [(["1", "Ligar", "1", "Enviar relatório", "2", "3", "1", "2", "3", "5", "0"],
          "Tarefa adicionada\nTarefa adicionada\n1. Ligar\n2. Enviar relatório\nConcluída: Ligar\n1. Enviar relatório\nNúmero inválido\nAté logo"),
         (["2", "0"], "Nenhuma tarefa\nAté logo")],
        ["A lista é criada na main() e passada para as outras funções: como listas mudam, o append feito dentro da função aparece fora.",
         "concluir: n = int(input()); if 1 <= n <= len(tarefas): print(\"Concluída:\", tarefas.pop(n - 1))."],
        '''
def adicionar(tarefas):
    tarefas.append(input("Tarefa? "))
    print("Tarefa adicionada")

def listar(tarefas):
    if len(tarefas) == 0:
        print("Nenhuma tarefa")
    for n, t in enumerate(tarefas, 1):
        print(f"{n}. {t}")

def concluir(tarefas):
    n = int(input("Número? "))
    if 1 <= n <= len(tarefas):
        print("Concluída:", tarefas.pop(n - 1))
    else:
        print("Número inválido")

def main():
    tarefas = []
    while True:
        opcao = input("1 adicionar, 2 listar, 3 concluir, 0 sair: ")
        if opcao == "0":
            break
        elif opcao == "1":
            adicionar(tarefas)
        elif opcao == "2":
            listar(tarefas)
        elif opcao == "3":
            concluir(tarefas)
    print("Até logo")

main()
''', deve=[r"def adicionar\(", r"def listar\(", r"def concluir\(", r"def main\("])),
]

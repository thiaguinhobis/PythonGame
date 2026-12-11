# Bloco 6: Listas. Criar, índice, mudar, remover, percorrer, funções de lista,
# split/join, enumerate/zip, cópia × apelido e lista de listas.
from base import C, E, M, P

BLOCO = {"id": 6, "titulo": "Listas",
         "resumo": "Guardar muitos valores numa variável só: criar, mudar, remover, percorrer, ordenar e montar tabelas."}

DEGRAUS = [
    {
        "id": "6.1", "bloco": 6, "titulo": "Listas: vários valores numa variável",
        "termos": ["list", "index", "length"],
        "video": [(1, 6950, "Lists")],
        "cartao": "Uma ==lista guarda vários valores em ordem==, entre colchetes: `leituras = [120, 85, 210]`. O índice funciona como no texto: `leituras[0]` é o primeiro e `leituras[-1]` o último. `len(leituras)` diz quantos itens tem. **Uma lista pode guardar textos, números ou o que você quiser.**",
        "exemplo": C('''
clientes = ["AgroVale", "Sítio Sol", "Fazenda Rio"]
print(clientes)
print(clientes[0])
print(clientes[-1])
print(len(clientes))
'''),
        "prever": P('''
l = [10, 20, 30, 40]
print(l[1], l[-2])
''', ["20 30", "10 30", "20 40", "10 40"], 0,
            "O índice 1 é o ==segundo item== (20). O -2 é o penúltimo (30)."),
        "investigar": P('''
nomes = ["Ana", "Bia"]
print(nomes[2])
''', ["Bia", "Dá IndexError", "Ana", "Nada aparece"], 1,
            "Com 2 itens, os índices são 0 e 1. ==Pedir o 2 dá IndexError==, como no texto.", erro="IndexError"),
        "exercicio": E("A lista de cidades já está no editor. Mostre `Primeira: Sorocaba`, `Última: Itu` e `Total: 4`, usando índices e len, sem escrever os nomes no print.",
                       [([], "Primeira: Sorocaba\nÚltima: Itu\nTotal: 4")],
                       ["cidades[0] é a primeira; cidades[-1] é a última.", "print(\"Total:\", len(cidades))"],
                       '''
cidades = ["Sorocaba", "Votorantim", "Salto", "Itu"]
print("Primeira:", cidades[0])
print("Última:", cidades[-1])
print("Total:", len(cidades))
''', inicial='cidades = ["Sorocaba", "Votorantim", "Salto", "Itu"]', deve=[r"\[\s*-1\s*\]|\[\s*3\s*\]", r"len\("],
                       nao=[r"print\(.*[\"'](Sorocaba|Itu)[\"']"]),
        "desafio": E("Pergunte 3 nomes de clientes, guarde numa lista com `[a, b, c]` e mostre a lista inteira e depois `O do meio é: Bia`.",
                     [(["Ana", "Bia", "Caio"], "['Ana', 'Bia', 'Caio']\nO do meio é: Bia")],
                     ["Leia os 3 nomes em variáveis e monte a lista com colchetes.", "clientes = [a, b, c]; o do meio é clientes[1]."],
                     '''
a = input("Cliente 1? ")
b = input("Cliente 2? ")
c = input("Cliente 3? ")
clientes = [a, b, c]
print(clientes)
print("O do meio é:", clientes[1])
'''),
    },
    {
        "id": "6.2", "bloco": 6, "titulo": "Mudar e adicionar",
        "termos": ["mutable", "append", "insert"],
        "video": [(1, 7560, "List Methods")],
        "cartao": "Listas ==podem mudar== (textos não). `l[0] = 99` troca o primeiro item. `l.append(x)` **coloca x no fim**. `l.insert(0, x)` coloca x na posição 0 e empurra o resto. Um padrão comum: começar com a lista vazia `[]` e ir dando append.",
        "exemplo": C('''
leituras = []
leituras.append(120)
leituras.append(85)
leituras.insert(0, 50)
leituras[1] = 121
print(leituras)
'''),
        "prever": P('''
l = [1, 2]
l.append(3)
l[0] = 9
print(l)
''', ["[9, 2, 3]", "[1, 2, 3, 9]", "[9, 1, 2, 3]", "[1, 9, 3]"], 0,
            "O append põe o 3 no fim: [1, 2, 3]. Depois ==o índice 0 é trocado== por 9."),
        "investigar": P('''
l = ["b", "c"]
l.insert(0, "a")
print(len(l), l[0])
''', ["3 a", "2 a", "3 b", "Dá erro"], 0,
            "O insert ==não apaga nada==: empurra os outros. Fica ['a', 'b', 'c'], com 3 itens."),
        "exercicio": E("Pergunte 3 leituras (inteiros), uma de cada vez, e guarde cada uma com append numa lista que começa vazia. No fim, mostre a lista.",
                       [(["10", "20", "30"], "[10, 20, 30]"), (["5", "5", "1"], "[5, 5, 1]")],
                       ["leituras = [] antes do laço. Dentro: leituras.append(int(input())).", "Um for i in range(3): resolve as 3 leituras."],
                       '''
leituras = []
for i in range(3):
    leituras.append(int(input("Leitura? ")))
print(leituras)
''', deve=[r"append\(", r"=\s*\[\s*\]"]),
        "desafio": E("Pergunte nomes de clientes até a pessoa digitar `fim` e guarde todos numa lista. Mostre a lista e `Total: 2 clientes`.",
                     [(["Ana", "Bia", "fim"], "['Ana', 'Bia']\nTotal: 2 clientes"), (["fim"], "[]\nTotal: 0 clientes")],
                     ["while True: com input. Se for fim, break. Senão, append.", "No fim, len(clientes) dá o total."],
                     '''
clientes = []
while True:
    nome = input("Cliente (ou fim)? ")
    if nome == "fim":
        break
    clientes.append(nome)
print(clientes)
print(f"Total: {len(clientes)} clientes")
''', deve=[r"append\("]),
    },
    {
        "id": "6.3", "bloco": 6, "titulo": "Remover e procurar",
        "termos": ["remove", "pop", "membership"],
        "video": [(1, 7560, "List Methods")],
        "cartao": "`l.remove(x)` tira ==o primeiro x que encontrar==. `l.pop()` tira **o último** e devolve ele; `l.pop(0)` tira o primeiro. `del l[1]` apaga a posição 1. `x in l` diz se x está na lista e `l.index(x)` diz a posição. !!remove e index dão erro se x não existir!!.",
        "exemplo": C('''
fila = ["Ana", "Bia", "Caio", "Davi"]
atendido = fila.pop(0)
print("Atendendo", atendido)
fila.remove("Caio")
print(fila)
print("Davi" in fila, fila.index("Davi"))
'''),
        "prever": P('''
l = [5, 7, 5, 9]
l.remove(5)
print(l)
''', ["[7, 5, 9]", "[7, 9]", "[5, 7, 9]", "[5, 7, 5]"], 0,
            "remove tira só ==o primeiro 5 que encontra==. O segundo fica."),
        "investigar": P('''
l = ["a", "b"]
l.remove("z")
''', ["['a', 'b']", "Dá ValueError", "Dá IndexError", "[]"], 1,
            "\"z\" não está na lista: **ValueError**. Por isso, antes de remover, confira com `if x in l:`.", erro="ValueError"),
        "exercicio": E("A lista de sensores está no editor. Pergunte qual sensor desligar. Se ele estiver na lista, remova e mostre a lista; senão, mostre `Sensor não encontrado`.",
                       [(["S2"], "['S1', 'S3', 'S4']"), (["S9"], "Sensor não encontrado")],
                       ["Confira com if sensor in sensores: antes de remover.", "Dentro do if: sensores.remove(sensor) e print(sensores)."],
                       '''
sensores = ["S1", "S2", "S3", "S4"]
sensor = input("Desligar qual? ")
if sensor in sensores:
    sensores.remove(sensor)
    print(sensores)
else:
    print("Sensor não encontrado")
''', inicial='sensores = ["S1", "S2", "S3", "S4"]', deve=[r"\bin\b", r"remove\("]),
        "desafio": E("A fila de atendimento está no editor. Pergunte quantos atendimentos fazer. Para cada um, tire o primeiro da fila com `pop(0)` e mostre `Atendendo Ana`. Se a fila acabar, mostre `Fila vazia` e pare. No fim, mostre `Restam: 1`.",
                     [(["2"], "Atendendo Ana\nAtendendo Bia\nRestam: 1"), (["5"], "Atendendo Ana\nAtendendo Bia\nAtendendo Caio\nFila vazia\nRestam: 0")],
                     ["for i in range(n): e, dentro, primeiro confira se a fila está vazia (`len(fila) == 0`).",
                      "Vazia: mostre e break. Senão: print(\"Atendendo\", fila.pop(0))."],
                     '''
fila = ["Ana", "Bia", "Caio"]
n = int(input("Quantos atendimentos? "))
for i in range(n):
    if len(fila) == 0:
        print("Fila vazia")
        break
    print("Atendendo", fila.pop(0))
print("Restam:", len(fila))
''', inicial='fila = ["Ana", "Bia", "Caio"]', deve=[r"pop\(\s*0\s*\)"]),
    },
    {
        "id": "6.4", "bloco": 6, "titulo": "Percorrer uma lista",
        "termos": ["iterate", "filter", "build a list"],
        "video": [(1, 6950, "Lists")],
        "cartao": "`for item in lista:` ==passa por cada item, em ordem==. É assim que você soma, conta ou filtra: **crie uma lista vazia e dê append só nos itens que interessam**. É o mesmo for do texto, só que agora cada volta recebe um item inteiro.",
        "exemplo": C('''
leituras = [120, 85, 210, 95]
altas = []
for l in leituras:
    if l > 100:
        altas.append(l)
print("Altas:", altas)
'''),
        "prever": P('''
total = 0
for n in [3, 4, 5]:
    total += n
print(total)
''', ["12", "345", "3", "Dá erro"], 0,
            "Cada volta recebe um número da lista: 3 + 4 + 5 = **12**."),
        "investigar": P('''
for nome in ["ana", "bia"]:
    print(nome.upper())
''', ["ANA\nBIA", "['ANA', 'BIA']", "ana\nbia", "Dá erro"], 0,
            "Cada item é um texto, então ==os métodos de texto funcionam nele==. Um print por volta."),
        "exercicio": E("A lista `consumos` está no editor. Mostre quantos passaram de 300 e a lista deles: `Acima de 300: 3` e `[320, 480, 610]`.",
                       [([], "Acima de 300: 3\n[320, 480, 610]")],
                       ["Crie altos = [] e, num for, dê append nos que passam de 300.", "No fim: print(\"Acima de 300:\", len(altos)) e print(altos)."],
                       '''
consumos = [320, 150, 480, 90, 610]
altos = []
for c in consumos:
    if c > 300:
        altos.append(c)
print("Acima de 300:", len(altos))
print(altos)
''', inicial="consumos = [320, 150, 480, 90, 610]", deve=[r"for \w+ in consumos", r"append\("]),
        "desafio": E("Pergunte 4 preços (com ponto), guarde numa lista e depois mostre cada um com 10% de aumento, com 2 casas, um por linha: `R$ 11.00`.",
                     [(["10", "20", "5.5", "100"], "R$ 11.00\nR$ 22.00\nR$ 6.05\nR$ 110.00")],
                     ["Primeiro um laço para ler e dar append. Depois outro for para mostrar.", "print(f\"R$ {preco * 1.1:.2f}\")"],
                     '''
precos = []
for i in range(4):
    precos.append(float(input("Preço? ")))
for preco in precos:
    print(f"R$ {preco * 1.1:.2f}")
''', deve=[r"append\("]),
    },
    {
        "id": "6.5", "bloco": 6, "titulo": "Somar, ordenar e contar",
        "termos": ["sum", "sort", "sorted"],
        "video": [(1, 7560, "List Methods")],
        "cartao": "`sum(l)`, `max(l)` e `min(l)` ==funcionam direto na lista==. `sorted(l)` devolve **uma cópia ordenada** e não mexe em l. `l.sort()` ordena **a própria lista**. Para ordem decrescente: `sorted(l, reverse=True)`. E `l.count(x)` conta quantas vezes x aparece.",
        "exemplo": C('''
leituras = [120, 85, 210, 95]
print(sum(leituras), max(leituras), min(leituras))
print(sorted(leituras))
print(sorted(leituras, reverse=True))
print(leituras)
'''),
        "prever": P('''
l = [3, 1, 2]
l.sort()
print(l, sum(l))
''', ["[1, 2, 3] 6", "[3, 1, 2] 6", "[1, 2, 3] 123", "None 6"], 0,
            "`.sort()` ==muda a própria lista==. A soma não depende da ordem: 6."),
        "investigar": P('''
l = [3, 1, 2]
nova = sorted(l)
print(l)
''', ["[3, 1, 2]", "[1, 2, 3]", "None", "Dá erro"], 0,
            "`sorted` devolve **outra lista** (que ficou em nova). A original continua igual."),
        "exercicio": E("Pergunte quantas leituras e depois cada uma (inteiros). Mostre `Média: 20.0` (1 casa), `Maior: 30` e `Menor: 10`, usando sum, len, max e min na lista.",
                       [(["3", "10", "20", "30"], "Média: 20.0\nMaior: 30\nMenor: 10"), (["2", "7", "8"], "Média: 7.5\nMaior: 8\nMenor: 7")],
                       ["Monte a lista com append e depois use as funções nela.", "Média: sum(leituras) / len(leituras), com :.1f."],
                       '''
n = int(input("Quantas? "))
leituras = []
for i in range(n):
    leituras.append(int(input("Leitura? ")))
print(f"Média: {sum(leituras) / len(leituras):.1f}")
print("Maior:", max(leituras))
print("Menor:", min(leituras))
''', deve=[r"sum\(", r"len\("]),
        "desafio": E("Ranking: pergunte 5 consumos (inteiros) e mostre os 3 maiores, do maior para o menor, um por linha.",
                     [(["50", "300", "120", "80", "200"], "300\n200\n120"), (["1", "2", "3", "4", "5"], "5\n4\n3")],
                     ["sorted(consumos, reverse=True) dá a lista do maior para o menor.", "Mostre os índices 0, 1 e 2 dessa lista ordenada (for i in range(3))."],
                     '''
consumos = []
for i in range(5):
    consumos.append(int(input("Consumo? ")))
ordem = sorted(consumos, reverse=True)
for i in range(3):
    print(ordem[i])
''', deve=[r"sorted\(|\.sort\("]),
    },
    {
        "id": "6.6", "bloco": 6, "titulo": "Texto vira lista e lista vira texto",
        "termos": ["split", "join", "slice"],
        "video": [(1, 7560, "List Methods")],
        "cartao": "`\"a,b,c\".split(\",\")` ==quebra o texto numa lista==: ['a', 'b', 'c']. Sem nada dentro, `split()` quebra nos espaços. O contrário é `\", \".join(lista)`: **junta uma lista de textos** com o separador. E o fatiamento do texto também vale para listas: `l[:3]` são os 3 primeiros.",
        "exemplo": C('''
linha = "AgroVale;Sorocaba;12"
partes = linha.split(";")
print(partes)
print(partes[1])
print(" | ".join(partes))
print(partes[:2])
'''),
        "prever": P('''
print("10 20 30".split())
''', ["['10', '20', '30']", "[10, 20, 30]", "10 20 30", "['10 20 30']"], 0,
            "O split quebra nos espaços, mas ==os pedaços continuam sendo texto== (com aspas). Para somar, converta com int()."),
        "investigar": P('''
print("-".join(["a", "b", "c"]))
''', ["a-b-c", "-a-b-c-", "abc", "['a', 'b', 'c']"], 0,
            "O separador vai **só entre** os itens, nunca nas pontas."),
        "exercicio": E("Pergunte uma linha com leituras separadas por espaço (ex.: `10 20 30`) e mostre `Soma: 60`. Lembre: o split devolve textos.",
                       [(["10 20 30"], "Soma: 60"), (["5"], "Soma: 5"), (["1 2 3 4"], "Soma: 10")],
                       ["Percorra linha.split() e converta cada pedaço com int() antes de somar.", "for p in linha.split(): total += int(p)"],
                       '''
linha = input("Leituras? ")
total = 0
for p in linha.split():
    total += int(p)
print("Soma:", total)
''', deve=[r"split\("]),
        "desafio": E("Pergunte uma linha no formato `cliente,cidade,sensores`. Mostre `Cliente: AgroVale`, `Cidade: Sorocaba`, `Sensores: 12` e, por fim, a linha refeita com ` | ` entre os campos: `AgroVale | Sorocaba | 12`.",
                     [(["AgroVale,Sorocaba,12"], "Cliente: AgroVale\nCidade: Sorocaba\nSensores: 12\nAgroVale | Sorocaba | 12"),
                      (["Sítio Sol,Itu,3"], "Cliente: Sítio Sol\nCidade: Itu\nSensores: 3\nSítio Sol | Itu | 3")],
                     ["campos = linha.split(\",\") e depois campos[0], campos[1] e campos[2].", "\" | \".join(campos) monta a última linha."],
                     '''
linha = input("Linha? ")
campos = linha.split(",")
print("Cliente:", campos[0])
print("Cidade:", campos[1])
print("Sensores:", campos[2])
print(" | ".join(campos))
''', deve=[r"split\(", r"join\("]),
    },
    {
        "id": "6.7", "bloco": 6, "titulo": "enumerate e zip",
        "termos": ["enumerate", "zip", "pair"],
        "video": [(1, 6950, "Lists")],
        "cartao": "`for i, item in enumerate(lista):` dá ==a posição e o item ao mesmo tempo== (para começar do 1, use `enumerate(lista, 1)`). `for a, b in zip(nomes, valores):` **anda em duas listas juntas**, par a par. Os dois evitam ficar fazendo conta com índice.",
        "exemplo": C('''
clientes = ["AgroVale", "Sítio Sol"]
consumos = [320, 150]
for i, c in enumerate(clientes, 1):
    print(i, c)
for c, v in zip(clientes, consumos):
    print(f"{c}: {v} m³")
'''),
        "prever": P('''
for i, x in enumerate(["a", "b"]):
    print(i, x)
''', ["0 a\n1 b", "1 a\n2 b", "a 0\nb 1", "0\n1"], 0,
            "Sem o segundo número, ==o enumerate começa do 0==. Cada volta entrega (posição, item)."),
        "investigar": P('''
for a, b in zip([1, 2, 3], ["x", "y"]):
    print(a, b)
''', ["1 x\n2 y", "1 x\n2 y\n3", "Dá erro", "1 x\n2 y\n3 None"], 0,
            "O zip ==para na lista mais curta==. O 3 não tem par, então fica de fora."),
        "exercicio": E("A lista `tarefas` está no editor. Mostre cada tarefa numerada a partir de 1: `1. Ligar para cliente`.",
                       [([], "1. Ligar para cliente\n2. Abrir chamado\n3. Enviar relatório")],
                       ["for n, tarefa in enumerate(tarefas, 1):", "print(f\"{n}. {tarefa}\")"],
                       '''
tarefas = ["Ligar para cliente", "Abrir chamado", "Enviar relatório"]
for n, tarefa in enumerate(tarefas, 1):
    print(f"{n}. {tarefa}")
''', inicial='tarefas = ["Ligar para cliente", "Abrir chamado", "Enviar relatório"]', deve=[r"enumerate\("]),
        "desafio": E("As listas `sensores` e `leituras` estão no editor. Usando zip, mostre `S1: 95 ok`, `S2: 130 ALERTA`, `S3: 101 ALERTA` (ALERTA quando passa de 100).",
                     [([], "S1: 95 ok\nS2: 130 ALERTA\nS3: 101 ALERTA")],
                     ["for s, v in zip(sensores, leituras):", "A palavra pode vir de uma expressão condicional dentro da f-string."],
                     '''
sensores = ["S1", "S2", "S3"]
leituras = [95, 130, 101]
for s, v in zip(sensores, leituras):
    print(f"{s}: {v} {'ALERTA' if v > 100 else 'ok'}")
''', inicial='sensores = ["S1", "S2", "S3"]\nleituras = [95, 130, 101]', deve=[r"zip\("]),
    },
    {
        "id": "6.8", "bloco": 6, "titulo": "Cópia ou apelido?",
        "termos": ["alias", "copy", "reference"],
        "video": [(1, 7560, "List Methods")],
        "cartao": "`b = a` ==não copia a lista==: cria **outro nome para a mesma lista**. Mexeu em b, mudou a também! Para copiar de verdade, use `b = a.copy()` ou `b = a[:]`. !!Isso vale para listas, que mudam!!; com números e textos não acontece.",
        "exemplo": C('''
a = [1, 2, 3]
b = a
c = a.copy()
b.append(4)
print(a)
print(c)
'''),
        "prever": P('''
x = [1, 2]
y = x
y.append(3)
print(x)
''', ["[1, 2, 3]", "[1, 2]", "[3]", "Dá erro"], 0,
            "x e y são ==dois nomes para a mesma lista==. O append por y aparece em x."),
        "investigar": P('''
x = [1, 2]
y = x[:]
y.append(3)
print(x, y)
''', ["[1, 2] [1, 2, 3]", "[1, 2, 3] [1, 2, 3]", "[1, 2] [1, 2]", "[1, 2, 3] [1, 2]"], 0,
            "`x[:]` fatia a lista inteira e ==cria uma lista nova==. Agora são duas listas independentes."),
        "exercicio": E("A lista `original` está no editor. Crie uma cópia, ordene só a cópia com `.sort()` e mostre `Original: [30, 10, 20]` e `Ordenada: [10, 20, 30]`.",
                       [([], "Original: [30, 10, 20]\nOrdenada: [10, 20, 30]")],
                       ["Sem copiar, o .sort() ordenaria a original também.", "copia = original.copy(); copia.sort()"],
                       '''
original = [30, 10, 20]
copia = original.copy()
copia.sort()
print("Original:", original)
print("Ordenada:", copia)
''', inicial="original = [30, 10, 20]", deve=[r"copy\(\)|\[\s*:\s*\]", r"\.sort\(\)"], nao=[r"sorted\("]),
        "desafio": E("O `estoque` está no editor. Guarde um backup com copy() e depois venda 1 unidade de cada item que tiver mais de 0 (percorra com `range(len(estoque))`). Mostre `Antes: [5, 0, 12]` e `Depois: [4, 0, 11]`.",
                     [([], "Antes: [5, 0, 12]\nDepois: [4, 0, 11]")],
                     ["backup = estoque.copy() antes de mexer.", "for i in range(len(estoque)): if estoque[i] > 0: estoque[i] -= 1"],
                     '''
estoque = [5, 0, 12]
backup = estoque.copy()
for i in range(len(estoque)):
    if estoque[i] > 0:
        estoque[i] -= 1
print("Antes:", backup)
print("Depois:", estoque)
''', inicial="estoque = [5, 0, 12]", deve=[r"copy\(\)"]),
    },
    {
        "id": "6.9", "bloco": 6, "titulo": "Lista de listas: uma tabela",
        "termos": ["nested list", "table", "matrix"],
        "video": [(1, 7305, "2D Lists")],
        "cartao": "Uma lista pode guardar outras listas: ==é uma tabela==. Em `tabela = [[\"Ana\", 320], [\"Bia\", 150]]`, `tabela[1]` é a linha inteira e `tabela[1][0]` é **a coluna 0 da linha 1**: \"Bia\". Para percorrer, desempacote: `for nome, valor in tabela:`.",
        "exemplo": C('''
tabela = [["AgroVale", 320], ["Sítio Sol", 150], ["Rio Azul", 480]]
print(tabela[2][0])
for cliente, consumo in tabela:
    print(f"{cliente}: {consumo}")
'''),
        "prever": P('''
m = [[1, 2], [3, 4]]
print(m[1][0] + m[0][1])
''', ["5", "3", "4", "7"], 0,
            "m[1][0] é a linha 1, coluna 0: 3. m[0][1] é a linha 0, coluna 1: 2. **3 + 2 = 5.**"),
        "investigar": P('''
t = [["a", 1], ["b", 2]]
t[0][1] = 9
print(t)
''', ["[['a', 9], ['b', 2]]", "[['a', 1], ['b', 9]]", "[[9, 1], ['b', 2]]", "Dá erro"], 0,
            "Primeiro escolhe a linha (0), depois a coluna (1). ==Só aquele valor muda.=="),
        "exercicio": E("A tabela `chamados` (nome, quantidade) está no editor. Mostre `Total de chamados: 9` e `Mais chamados: Bia`.",
                       [([], "Total de chamados: 9\nMais chamados: Bia")],
                       ["for nome, qtd in chamados: some o total e guarde o maior que já viu (e o nome dele).",
                        "maior = 0 e quem = \"\" antes; se qtd > maior, atualize os dois."],
                       '''
chamados = [["Ana", 3], ["Bia", 5], ["Caio", 1]]
total = 0
maior = 0
quem = ""
for nome, qtd in chamados:
    total += qtd
    if qtd > maior:
        maior = qtd
        quem = nome
print("Total de chamados:", total)
print("Mais chamados:", quem)
''', inicial='chamados = [["Ana", 3], ["Bia", 5], ["Caio", 1]]', deve=[r"for .+ in chamados"]),
        "desafio": E("Pergunte 3 clientes, cada um com nome e consumo (inteiro). Guarde numa lista de listas e mostre do maior para o menor consumo: `Rio Azul: 480`. Truque: listas se comparam pelo primeiro item, então guarde `[consumo, nome]`.",
                     [(["AgroVale", "320", "Sítio Sol", "150", "Rio Azul", "480"], "Rio Azul: 480\nAgroVale: 320\nSítio Sol: 150")],
                     ["tabela.append([consumo, nome]) para cada cliente.", "for consumo, nome in sorted(tabela, reverse=True): print(...)"],
                     '''
tabela = []
for i in range(3):
    nome = input("Cliente? ")
    consumo = int(input("Consumo? "))
    tabela.append([consumo, nome])
for consumo, nome in sorted(tabela, reverse=True):
    print(f"{nome}: {consumo}")
''', deve=[r"append\(\s*\["]),
    },
]

TESTE = [
    P('l = [4, 8, 15]\nprint(l[-1] + l[0])', ["19", "12", "23", "Dá erro"], 0, "O último (15) mais o primeiro (4).", conceito="6.1"),
    P('l = [1, 2, 3]\nl.pop()\nl.append(9)\nprint(l)', ["[1, 2, 9]", "[1, 2, 3, 9]", "[2, 3, 9]", "[9, 1, 2]"], 0, "pop tira o 3; append põe o 9 no fim.", conceito="6.3"),
    P('print(sorted([3, 1, 2], reverse=True))', ["[3, 2, 1]", "[1, 2, 3]", "[2, 1, 3]", "None"], 0, "Do maior para o menor.", conceito="6.5"),
    P('print(len("a b c".split()))', ["3", "5", "1", "Dá erro"], 0, "O split dá ['a', 'b', 'c'].", conceito="6.6"),
    P('a = [1]\nb = a\nb.append(2)\nprint(len(a))', ["2", "1", "0", "Dá erro"], 0, "a e b são a mesma lista.", conceito="6.8"),
]

PROJETO = {
    "id": "p6", "bloco": 6, "pasta": "projeto-6-chamados", "arquivo": "chamados.py",
    "titulo": "Relatório de chamados",
    "resumo": "Junta os chamados do dia, digitados como uma planilha, e monta o relatório que você mandaria para o gestor.",
    "conceitos": ["listas", "split e join", "sum, max e sorted", "lista de listas"],
    "pedido": [
        "Pergunte chamados até a pessoa digitar `fim`. Cada chamado vem numa linha `cliente;categoria;horas` (horas com ponto).",
        "Mostre o relatório abaixo: total de chamados, soma das horas, média por chamado (1 casa), o chamado mais demorado e os clientes, sem repetir e em ordem alfabética, separados por vírgula.",
        "Sem nenhum chamado, mostre só `Nenhum chamado hoje`.",
    ],
    "modelo_saida": C('''
=== RELATÓRIO DE CHAMADOS ===
Total: 4
Horas: 9.5
Média por chamado: 2.4 h
Mais demorado: AgroVale (4.0 h)
Clientes: AgroVale, Rio Azul, Sítio Sol
'''),
    "inicial": C('''
# Projeto 6: Relatório de chamados
# Mapa 5Qs
# ENTRADA: linhas "cliente;categoria;horas" até digitar fim
# FAZER: resumir os chamados do dia
# RESTRIÇÕES: clientes sem repetir e em ordem; sem chamados, mensagem própria
# RESULTADO: o relatório do LEIAME.md
# PASSOS:
# 1. listas vazias: horas e chamados (cada chamado = [horas, cliente])
# 2. while True: ler a linha; fim -> break; senão split(";") e append
# 3. clientes únicos: percorra e dê append só se ainda não estiver na lista
# 4. o mais demorado: max() da lista de [horas, cliente]
# 5. mostrar com f-strings e ", ".join(sorted(clientes))

'''),
    "solucao": C('''
chamados = []
horas = []
clientes = []
while True:
    linha = input("Chamado (cliente;categoria;horas) ou fim? ")
    if linha == "fim":
        break
    partes = linha.split(";")
    cliente = partes[0]
    h = float(partes[2])
    chamados.append([h, cliente])
    horas.append(h)
    if cliente not in clientes:
        clientes.append(cliente)
if len(chamados) == 0:
    print("Nenhum chamado hoje")
else:
    maior = max(chamados)
    print("=== RELATÓRIO DE CHAMADOS ===")
    print("Total:", len(chamados))
    print("Horas:", sum(horas))
    print(f"Média por chamado: {sum(horas) / len(horas):.1f} h")
    print(f"Mais demorado: {maior[1]} ({maior[0]} h)")
    print("Clientes:", ", ".join(sorted(clientes)))
'''),
    "casos": [
        {"entradas": ["AgroVale;vazamento;4", "Sítio Sol;leitura;1.5", "Rio Azul;vazamento;2", "AgroVale;leitura;2", "fim"],
         "esperado": ["=== RELATÓRIO DE CHAMADOS ===", "Total: 4", "Horas: 9.5", "Média por chamado: 2.4 h", "Mais demorado: AgroVale (4.0 h)",
                      "Clientes: AgroVale, Rio Azul, Sítio Sol"]},
        {"entradas": ["fim"], "esperado": ["Nenhum chamado hoje"]},
    ],
}

MINI = [
    M("m6-1", 6, 1, "Lista do almoxarifado", "Anote os itens que faltam e veja a lista pronta para mandar.", "6.4", E(
        "Pergunte itens até a pessoa digitar `fim`, guardando numa lista. Depois mostre `Itens: 3` e cada item numa linha começando com `- `.",
        [(["luva", "cabo", "sensor", "fim"], "Itens: 3\n- luva\n- cabo\n- sensor"), (["fim"], "Itens: 0")],
        ["while True com break no fim e append nos outros.", "Depois: print(\"Itens:\", len(itens)) e for item in itens: print(\"-\", item)."],
        '''
itens = []
while True:
    item = input("Item (ou fim)? ")
    if item == "fim":
        break
    itens.append(item)
print("Itens:", len(itens))
for item in itens:
    print("-", item)
''')),
    M("m6-2", 6, 2, "Inventário: cadastrar, listar e remover", "Um mini-sistema de estoque com menu, do jeito que um sistema de verdade começa.", "6.5", E(
        "Repita o menu até a opção `0`: `1` pergunta um item e mostra `Adicionado: luva`; `2` pergunta um item e mostra `Removido: luva` ou `Item não existe`; `3` mostra os itens em ordem alfabética, um por linha com `- `, ou `Inventário vazio`. Com `0`, mostre `Até logo`.",
        [(["1", "sensor", "1", "cabo", "3", "2", "cabo", "2", "luva", "3", "0"],
          "Adicionado: sensor\nAdicionado: cabo\n- cabo\n- sensor\nRemovido: cabo\nItem não existe\n- sensor\nAté logo"),
         (["3", "0"], "Inventário vazio\nAté logo")],
        ["while True com o input da opção. Cada opção é um if/elif; a 0 faz break.",
         "Na opção 3: `if len(itens) == 0:` mostra vazio; senão, `for item in sorted(itens):`."],
        '''
itens = []
while True:
    opcao = input("1 adicionar, 2 remover, 3 listar, 0 sair: ")
    if opcao == "0":
        break
    elif opcao == "1":
        item = input("Item? ")
        itens.append(item)
        print("Adicionado:", item)
    elif opcao == "2":
        item = input("Item? ")
        if item in itens:
            itens.remove(item)
            print("Removido:", item)
        else:
            print("Item não existe")
    elif opcao == "3":
        if len(itens) == 0:
            print("Inventário vazio")
        for item in sorted(itens):
            print("-", item)
print("Até logo")
''', deve=[r"append\(", r"remove\("])),
    M("m6-3", 6, 3, "Chamados por cliente", "Filtrar uma tabela de chamados, como um relatório de CRM.", "6.9", E(
        "A tabela `chamados` (cliente, status) está no editor. Pergunte um cliente e mostre `Abertos: 2` e `Fechados: 0` dele. Por fim, mostre os clientes que têm algum chamado aberto, sem repetir, em ordem alfabética e separados por vírgula: `Com chamado aberto: AgroVale, Rio Azul, Sítio Sol`.",
        [(["AgroVale"], "Abertos: 2\nFechados: 0\nCom chamado aberto: AgroVale, Rio Azul, Sítio Sol"),
         (["Sítio Sol"], "Abertos: 1\nFechados: 1\nCom chamado aberto: AgroVale, Rio Azul, Sítio Sol"),
         (["Lago Verde"], "Abertos: 0\nFechados: 0\nCom chamado aberto: AgroVale, Rio Azul, Sítio Sol")],
        ["for cliente, status in chamados: conte os do cliente pedido e, nos abertos, junte o cliente numa lista se ainda não estiver nela.",
         "No fim: \", \".join(sorted(abertos))."],
        '''
chamados = [["AgroVale", "aberto"], ["Sítio Sol", "fechado"], ["AgroVale", "aberto"],
            ["Rio Azul", "aberto"], ["Sítio Sol", "aberto"]]
pedido = input("Cliente? ")
abertos = 0
fechados = 0
com_aberto = []
for cliente, status in chamados:
    if cliente == pedido:
        if status == "aberto":
            abertos += 1
        else:
            fechados += 1
    if status == "aberto" and cliente not in com_aberto:
        com_aberto.append(cliente)
print("Abertos:", abertos)
print("Fechados:", fechados)
print("Com chamado aberto:", ", ".join(sorted(com_aberto)))
''', inicial='chamados = [["AgroVale", "aberto"], ["Sítio Sol", "fechado"], ["AgroVale", "aberto"],\n            ["Rio Azul", "aberto"], ["Sítio Sol", "aberto"]]', deve=[r"join\("])),
]

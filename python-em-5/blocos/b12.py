# Bloco 12: Módulos e biblioteca padrão. import/from/as, random, datetime,
# Counter, defaultdict/deque, re, copy e if __name__ == "__main__".
from base import C, E, M, P

BLOCO = {"id": 12, "titulo": "Módulos e biblioteca padrão",
         "resumo": "As pilhas incluídas: sorteios, datas, contagens, filas, busca de padrões em texto e como organizar o seu próprio módulo."}

DEGRAUS = [
    {
        "id": "12.1", "bloco": 12, "titulo": "import, from e as",
        "termos": ["module", "import", "alias"],
        "video": [(1, 11973, "Modules")],
        "cartao": "Três jeitos de importar. `import math`: usa com ponto, `math.sqrt(16)`. `from math import sqrt, pi`: ==traz só as peças== e usa direto, `sqrt(16)`. `import statistics as st`: apelido, `st.mean(...)`. O jeito com ponto deixa claro de onde cada coisa vem. !!Não chame seu arquivo de math.py ou random.py!!: o Python importa o seu no lugar.",
        "exemplo": C('''
import math
from math import sqrt, pi
import statistics as st

print(math.ceil(2.1), sqrt(81), round(pi, 2))
print(st.median([30, 10, 20]))
'''),
        "prever": P('''
from math import floor
print(floor(7.9))
''', ["7", "8", "7.9", "Dá NameError"], 0,
            "Com from, ==a função vem direto, sem o math. na frente==. floor arredonda para baixo."),
        "investigar": P('''
import math as m
print(math.pi)
''', ["Dá NameError", "3.141592653589793", "m", "Dá ImportError"], 0,
            "Com o apelido, ==só o nome m existe== no programa. math sozinho não foi criado.", erro="NameError"),
        "exercicio": E("Usando `from math import sqrt`, pergunte a área de um terreno quadrado (m², decimal) e mostre o lado com 2 casas: `Lado: 12.00 m`.",
                       [(["144"], "Lado: 12.00 m"), (["2"], "Lado: 1.41 m")],
                       ["O lado de um quadrado é a raiz quadrada da área.", "print(f\"Lado: {sqrt(area):.2f} m\")"],
                       '''
from math import sqrt

area = float(input("Área? "))
print(f"Lado: {sqrt(area):.2f} m")
''', deve=[r"from math import\s+sqrt"], nao=[r"math\.sqrt"]),
        "desafio": E("Com `import math as m`, pergunte as posições de dois sensores (`x1 y1 x2 y2`, numa linha, decimais) e mostre a distância entre eles: `Distância: 5.00 m`.",
                     [(["0 0 3 4"], "Distância: 5.00 m"), (["1 1 1 1"], "Distância: 0.00 m")],
                     ["Distância = raiz de (x2 - x1)² + (y2 - y1)².", "`m.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)`"],
                     '''
import math as m

x1, y1, x2, y2 = [float(t) for t in input("x1 y1 x2 y2? ").split()]
print(f"Distância: {m.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2):.2f} m")
''', deve=[r"import math as m\b", r"\bm\.\w+\("]),
    },
    {
        "id": "12.2", "bloco": 12, "titulo": "random: sorteios e simulações",
        "termos": ["random", "randint", "simulation"],
        "video": [(1, 12982, "Random Values")],
        "cartao": "`import random`. `random.randint(1, 6)` sorteia um inteiro **de 1 a 6, os dois inclusos**. `random.choice(lista)` sorteia um item; `random.shuffle(lista)` embaralha a própria lista; `random.random()` dá um float entre 0 e 1. Serve para simulações e dados de teste. ==Cada execução dá um resultado==, então aqui os exercícios conferem regras, não números exatos.",
        "exemplo": C('''
import random

dado = random.randint(1, 6)
print("Dado:", dado)
print("Sorteado:", random.choice(["AgroVale", "Rio Azul", "Sítio Sol"]))
leituras = [random.randint(80, 140) for i in range(5)]
print(leituras)
'''),
        "prever": P('''
import random
x = random.randint(1, 3)
print(x in [1, 2, 3])
''', ["True", "False", "Às vezes True, às vezes False", "1"], 0,
            "O sorteio muda, mas ==sempre cai entre 1 e 3, inclusive==. A pergunta sempre dá True."),
        "investigar": P('''
import random
nums = [1, 2, 3, 4]
random.shuffle(nums)
print(sorted(nums), len(nums))
''', ["[1, 2, 3, 4] 4", "[4, 3, 2, 1] 4", "Muda a cada execução", "None 4"], 0,
            "O shuffle muda **a ordem**, mas ==os itens são os mesmos==. Ordenados, voltam a ser 1, 2, 3, 4."),
        "exercicio": E("Simule 10 leituras de sensor com `random.randint(80, 140)` numa lista. Mostre `10 leituras` e `Todas na faixa: True` (conferindo de verdade, com all).",
                       [([], "10 leituras\nTodas na faixa: True")],
                       ["leituras = [random.randint(80, 140) for i in range(10)]", "all(80 <= x <= 140 for x in leituras)"],
                       '''
import random

leituras = [random.randint(80, 140) for i in range(10)]
print(len(leituras), "leituras")
print("Todas na faixa:", all(80 <= x <= 140 for x in leituras))
''', deve=[r"random\.randint\(\s*80\s*,\s*140\s*\)", r"all\("]),
        "desafio": E("Simule 1000 lançamentos de um dado e mostre quais faces apareceram, sem repetir e em ordem: `Faces vistas: [1, 2, 3, 4, 5, 6]`. Depois, `Lançamentos: 1000`.",
                     [([], "Faces vistas: [1, 2, 3, 4, 5, 6]\nLançamentos: 1000")],
                     ["Guarde os lançamentos numa lista com uma compreensão.", "sorted(set(lancamentos)) tira as repetições e ordena."],
                     '''
import random

lancamentos = [random.randint(1, 6) for i in range(1000)]
print("Faces vistas:", sorted(set(lancamentos)))
print("Lançamentos:", len(lancamentos))
''', deve=[r"random\.randint\(\s*1\s*,\s*6\s*\)"]),
    },
    {
        "id": "12.3", "bloco": 12, "titulo": "datetime: datas e prazos",
        "termos": ["date", "timedelta", "strftime"],
        "video": [],
        "cartao": "`from datetime import date, timedelta`. `date(2026, 3, 10)` cria uma data (ano, mês, dia). Para ==somar dias==: `d + timedelta(days=30)`. Diferença: `(d2 - d1).days`. Formato brasileiro: `d.strftime(\"%d/%m/%Y\")`. `d.weekday()` dá o dia da semana, **0 é segunda**. `date.today()` é hoje. Datas que não existem dão ValueError.",
        "exemplo": C('''
from datetime import date, timedelta

instalacao = date(2026, 3, 10)
proxima = instalacao + timedelta(days=90)
print(proxima)
print(proxima.strftime("%d/%m/%Y"))
print((date(2026, 12, 25) - instalacao).days, "dias")
'''),
        "prever": P('''
from datetime import date, timedelta
print(date(2026, 1, 31) + timedelta(days=1))
''', ["2026-02-01", "2026-01-32", "01/02/2026", "Dá ValueError"], 0,
            "O datetime ==sabe virar o mês sozinho==. Sem strftime, a data aparece no formato ano-mês-dia."),
        "investigar": P('''
from datetime import date
print(date(2026, 2, 30))
''', ["Dá ValueError", "2026-03-02", "2026-02-28", "None"], 0,
            "Fevereiro não tem dia 30: **a data é recusada** com ValueError.", erro="ValueError"),
        "exercicio": E("Pergunte o dia, o mês e o ano da leitura (inteiros) e mostre a próxima, 30 dias depois: `Próxima leitura: 09/04/2026`.",
                       [(["10", "3", "2026"], "Próxima leitura: 09/04/2026"), (["15", "12", "2026"], "Próxima leitura: 14/01/2027")],
                       ["d = date(ano, mes, dia) e proxima = d + timedelta(days=30).", "proxima.strftime(\"%d/%m/%Y\")"],
                       '''
from datetime import date, timedelta

dia = int(input("Dia? "))
mes = int(input("Mês? "))
ano = int(input("Ano? "))
proxima = date(ano, mes, dia) + timedelta(days=30)
print("Próxima leitura:", proxima.strftime("%d/%m/%Y"))
''', deve=[r"timedelta\(\s*days\s*=\s*30\s*\)", r"strftime\("]),
        "desafio": E("Pergunte duas datas no formato `dd/mm/aaaa` e mostre `Dias entre as datas: 290` (sempre positivo).",
                     [(["10/03/2026", "25/12/2026"], "Dias entre as datas: 290"), (["25/12/2026", "10/03/2026"], "Dias entre as datas: 290")],
                     ["Escreva uma função que recebe o texto, faz split(\"/\") e devolve date(ano, mes, dia).", "abs((d2 - d1).days)"],
                     '''
from datetime import date

def ler_data(texto):
    dia, mes, ano = texto.split("/")
    return date(int(ano), int(mes), int(dia))

d1 = ler_data(input("Data 1? "))
d2 = ler_data(input("Data 2? "))
print("Dias entre as datas:", abs((d2 - d1).days))
''', deve=[r"\.days\b"]),
    },
    {
        "id": "12.4", "bloco": 12, "titulo": "Counter: contar sem esforço",
        "termos": ["Counter", "most_common", "collections"],
        "video": [],
        "cartao": "`from collections import Counter`. `Counter(lista)` ==conta tudo de uma vez==: é o contador do degrau 8.4 pronto. `c.most_common(2)` devolve os 2 mais frequentes como lista de tuplas `(item, vezes)`. `c[\"x\"]` dá **0** para o que não apareceu, sem KeyError. Funciona com qualquer sequência, até texto.",
        "exemplo": C('''
from collections import Counter

chamados = ["vazamento", "senha", "vazamento", "leitura", "vazamento", "senha"]
c = Counter(chamados)
print(c.most_common(2))
print(c["vazamento"], c["acesso"])
print(Counter("arara"))
'''),
        "prever": P('''
from collections import Counter
print(Counter([1, 1, 2]).most_common(1))
''', ["[(1, 2)]", "[1]", "(1, 2)", "[(2, 1)]"], 0,
            "O mais comum é o 1, que aparece 2 vezes: ==a tupla é (item, vezes)==, dentro de uma lista."),
        "investigar": P('''
from collections import Counter
c = Counter("banana")
print(c["n"], c["z"])
''', ["2 0", "2 Dá KeyError", "Dá KeyError", "2 None"], 0,
            "O z não aparece, mas ==o Counter responde 0 em vez de dar erro=="),
        "exercicio": E("Pergunte palavras numa linha e mostre as 2 mais comuns no formato `água: 3`.",
                       [(["água sol água ar sol água"], "água: 3\nsol: 2"), (["b a b"], "b: 2\na: 1")],
                       ["c = Counter(input().split())", "for palavra, n in c.most_common(2): print(f\"{palavra}: {n}\")"],
                       '''
from collections import Counter

c = Counter(input("Palavras? ").split())
for palavra, n in c.most_common(2):
    print(f"{palavra}: {n}")
''', deve=[r"Counter\(", r"most_common\("]),
        "desafio": E("A lista `erros` está no editor. Mostre `Tipos: 3`, depois cada tipo do mais comum para o menos comum (`timeout: 3`) e, no fim, `disco: 0` (consultando o Counter).",
                     [([], "Tipos: 3\ntimeout: 3\nsenha: 2\nsensor: 1\ndisco: 0")],
                     ["len(c) é o número de tipos diferentes.", "most_common() sem número devolve todos, em ordem."],
                     '''
from collections import Counter

erros = ["timeout", "senha", "timeout", "sensor", "timeout", "senha"]
c = Counter(erros)
print("Tipos:", len(c))
for tipo, n in c.most_common():
    print(f"{tipo}: {n}")
print("disco:", c["disco"])
''', inicial='erros = ["timeout", "senha", "timeout", "sensor", "timeout", "senha"]', deve=[r"Counter\(", r"most_common\("]),
    },
    {
        "id": "12.5", "bloco": 12, "titulo": "defaultdict e deque",
        "termos": ["defaultdict", "deque", "queue"],
        "video": [],
        "cartao": "`defaultdict(list)` é um dicionário que ==cria o valor padrão sozinho==: `grupos[chave].append(x)` funciona até na primeira vez (o setdefault do 8.9, sem esforço). `defaultdict(int)` começa contagens no 0. `deque` é uma **fila rápida nas duas pontas**: `append` entra no fim, `popleft()` sai do começo. Com `maxlen=3`, guarda só os 3 últimos.",
        "exemplo": C('''
from collections import defaultdict, deque

grupos = defaultdict(list)
for cliente, tipo in [("Ana", "vazamento"), ("Bia", "senha"), ("Caio", "vazamento")]:
    grupos[tipo].append(cliente)
print(dict(grupos))

ultimas = deque(maxlen=3)
for leitura in [10, 20, 30, 40, 50]:
    ultimas.append(leitura)
print(list(ultimas))
fila = deque(["CH-1", "CH-2"])
print(fila.popleft(), list(fila))
'''),
        "prever": P('''
from collections import defaultdict
d = defaultdict(int)
for c in "aba":
    d[c] += 1
print(dict(d))
''', ["{'a': 2, 'b': 1}", "Dá KeyError", "{'a': 1, 'b': 1}", "{'aba': 1}"], 0,
            "Na primeira vez, ==a chave nasce valendo 0== e o += 1 funciona."),
        "investigar": P('''
from collections import deque
q = deque(maxlen=2)
q.append(1)
q.append(2)
q.append(3)
print(list(q))
''', ["[2, 3]", "[1, 2]", "[1, 2, 3]", "Dá erro"], 0,
            "Cheia, a deque ==empurra o mais antigo para fora== quando chega um novo."),
        "exercicio": E("Leia linhas `sensor valor` (ex.: `S1 95`) até `fim` e agrupe os valores (inteiros) por sensor com `defaultdict(list)`. Mostre cada sensor em ordem: `S1: [95, 102]`.",
                       [(["S2 130", "S1 95", "S1 102", "fim"], "S1: [95, 102]\nS2: [130]"), (["fim"], "")],
                       ["grupos = defaultdict(list) e, para cada linha, grupos[sensor].append(int(valor)).", "for sensor in sorted(grupos): ..."],
                       '''
from collections import defaultdict

grupos = defaultdict(list)
while True:
    linha = input("sensor valor (ou fim)? ")
    if linha == "fim":
        break
    sensor, valor = linha.split()
    grupos[sensor].append(int(valor))
for sensor in sorted(grupos):
    print(f"{sensor}: {grupos[sensor]}")
''', deve=[r"defaultdict\(\s*list\s*\)"], nao=[r"setdefault\("]),
        "desafio": E("Pergunte leituras numa linha (decimais). Para cada uma, mostre a **média móvel** das 3 últimas (ou das que houver), usando `deque(maxlen=3)`: `Média móvel: 15.0`.",
                     [(["10 20 30 40"], "Média móvel: 10.0\nMédia móvel: 15.0\nMédia móvel: 20.0\nMédia móvel: 30.0")],
                     ["janela = deque(maxlen=3); para cada leitura, janela.append(valor).", "A média é sum(janela) / len(janela)."],
                     '''
from collections import deque

janela = deque(maxlen=3)
for valor in map(float, input("Leituras? ").split()):
    janela.append(valor)
    print("Média móvel:", sum(janela) / len(janela))
''', deve=[r"deque\(\s*maxlen\s*=\s*3\s*\)"]),
    },
    {
        "id": "12.6", "bloco": 12, "titulo": "re: achar padrões em texto",
        "termos": ["regex", "findall", "pattern"],
        "video": [],
        "cartao": "`import re` busca **padrões**. `re.findall(r\"\\d+\", texto)` ==acha todos os números==; `re.search(padrão, texto)` devolve o primeiro achado ou None. Peças: `\\d` dígito, `\\w` letra ou número, `\\s` espaço, `.` qualquer caractere, `+` um ou mais, `[A-Z]` uma maiúscula, `{4}` exatamente 4. O `r` antes das aspas protege as barras.",
        "exemplo": C(r'''
import re

msg = "Sensor S12 marcou 130 L/h às 14h, S7 marcou 95"
print(re.findall(r"\d+", msg))
print(re.findall(r"S\d+", msg))
print(re.search(r"vazamento", msg))
'''),
        "prever": P(r'''
import re
print(re.findall(r"\d+", "a1b22c333"))
''', ["['1', '22', '333']", "[1, 22, 333]", "['1', '2', '2', '3', '3', '3']", "['122333']"], 0,
            "\\d+ pega ==um ou mais dígitos seguidos==, e o resultado vem como **textos**."),
        "investigar": P(r'''
import re
print(len(re.findall(r"[A-Z]{2}-\d{4}", "AB-1234, x-12, CD-9876")))
''', ["2", "3", "1", "0"], 0,
            "O padrão é ==2 maiúsculas, hífen, 4 dígitos==. \"x-12\" não serve."),
        "exercicio": E("Pergunte uma mensagem e mostre a lista dos e-mails que aparecem nela, com o padrão `[\\w.]+@\\w+\\.\\w+`.",
                       [(["Falar com ana@agro.com ou bia@rio.com"], "['ana@agro.com', 'bia@rio.com']"), (["sem contato"], "[]")],
                       ["re.findall(r\"[\\w.]+@\\w+\\.\\w+\", msg)", "Não esqueça o import re e o r antes das aspas."],
                       r'''
import re

msg = input("Mensagem? ")
print(re.findall(r"[\w.]+@\w+\.\w+", msg))
''', deve=[r"re\.findall\("]),
        "desafio": E("Pergunte um código de sensor e mostre `Código válido` se for **exatamente** `S` seguido de 1 a 3 dígitos; senão, `Código inválido`. Use `re.fullmatch`, que só aceita se o texto inteiro casar.",
                     [(["S12"], "Código válido"), (["S1234"], "Código inválido"), (["s12"], "Código inválido"), (["S12a"], "Código inválido")],
                     ["De 1 a 3 dígitos: \\d{1,3}.", "if re.fullmatch(r\"S\\d{1,3}\", codigo):"],
                     r'''
import re

codigo = input("Código? ")
if re.fullmatch(r"S\d{1,3}", codigo):
    print("Código válido")
else:
    print("Código inválido")
''', deve=[r"re\.fullmatch\("]),
    },
    {
        "id": "12.7", "bloco": 12, "titulo": "re: grupos e substituição",
        "termos": ["group", "sub", "capture"],
        "video": [],
        "cartao": "**Parênteses criam grupos**: com `m = re.search(r\"(\\d+) L/h\", texto)`, o `m.group(1)` ==dá só o pedaço do primeiro grupo==. Com grupos, `findall` devolve tuplas. `re.sub(padrão, novo, texto)` **troca** tudo que casar: ótimo para limpar dados. `\\D` é \"qualquer coisa que não é dígito\". !!Confira se m não é None antes de usar!!.",
        "exemplo": C(r'''
import re

texto = "Leitura: 130 L/h em 10/03/2026"
m = re.search(r"(\d+)/(\d+)/(\d+)", texto)
if m:
    print("Dia", m.group(1), "mês", m.group(2), "ano", m.group(3))
print(re.sub(r"\d", "#", "Tel 15 99999-0000"))
'''),
        "prever": P(r'''
import re
m = re.search(r"(\w+)@(\w+)", "ana@agro")
print(m.group(2))
''', ["agro", "ana", "ana@agro", "@"], 0,
            "O grupo 1 é o que vem antes do @; ==o grupo 2, o que vem depois=="),
        "investigar": P(r'''
import re
m = re.search(r"\d+", "sem números")
print(m.group())
''', ["Dá AttributeError", "None", "''", "sem números"], 0,
            "Nada casou: **m é None**, e None não tem group. Por isso ==sempre confira com if m:==", erro="AttributeError"),
        "exercicio": E("Pergunte um telefone em qualquer formato e mostre só os dígitos, usando `re.sub`.",
                       [(["(15) 99999-0000"], "15999990000"), (["15 3000.1234"], "1530001234")],
                       ["\\D casa qualquer caractere que não é dígito.", "re.sub(r\"\\D\", \"\", tel)"],
                       r'''
import re

tel = input("Telefone? ")
print(re.sub(r"\D", "", tel))
''', deve=[r"re\.sub\("]),
        "desafio": E("Pergunte uma linha com pares como `S1=95; S2=130; X=9`. Com `re.findall` e dois grupos, mostre cada sensor válido (`S` + dígitos) como `S1: 95` e, no fim, `Total: 225`.",
                     [(["S1=95; S2=130; X=9"], "S1: 95\nS2: 130\nTotal: 225"), (["nada"], "Total: 0")],
                     ["Com dois grupos, findall devolve tuplas: re.findall(r\"(S\\d+)=(\\d+)\", linha).", "for sensor, valor in pares: ... e some int(valor)."],
                     r'''
import re

pares = re.findall(r"(S\d+)=(\d+)", input("Linha? "))
total = 0
for sensor, valor in pares:
    print(f"{sensor}: {valor}")
    total += int(valor)
print("Total:", total)
''', deve=[r"re\.findall\(", r"\(S"]),
    },
    {
        "id": "12.8", "bloco": 12, "titulo": "copy: cópia rasa e cópia funda",
        "termos": ["shallow copy", "deepcopy", "nested"],
        "video": [],
        "cartao": "Lembra do 6.8? `b = a` não copia. `a.copy()` ou `copy.copy(a)` fazem uma **cópia rasa**: o recipiente é novo, mas ==listas e dicionários lá dentro continuam compartilhados==. Para copiar tudo, camada por camada, use `copy.deepcopy(a)`. Use antes de mexer em dados aninhados que você não quer estragar.",
        "exemplo": C('''
import copy

original = {"cliente": "AgroVale", "sensores": ["S1", "S2"]}
raso = copy.copy(original)
fundo = copy.deepcopy(original)
raso["sensores"].append("S3")
print(original["sensores"])
print(fundo["sensores"])
'''),
        "prever": P('''
import copy
a = [[1], [2]]
b = copy.deepcopy(a)
b[0].append(9)
print(a)
''', ["[[1], [2]]", "[[1, 9], [2]]", "[[1], [2], 9]", "Dá erro"], 0,
            "Com deepcopy, ==até as listas de dentro são novas==: a fica intacta."),
        "investigar": P('''
a = [[1], [2]]
b = a.copy()
b[0].append(9)
b.append([3])
print(a)
''', ["[[1, 9], [2]]", "[[1], [2]]", "[[1, 9], [2], [3]]", "[[1], [2], [3]]"], 0,
            "A lista de fora é nova (o [3] não aparece em a), mas ==a lista de dentro é a mesma==: o 9 aparece."),
        "exercicio": E("O código no editor estraga o `modelo` ao montar o cadastro de cada cliente. Conserte com `copy.deepcopy` para que cada um tenha a sua lista e o modelo continue vazio.",
                       [([], "{'plano': 'Básico', 'sensores': ['S1']}\n{'plano': 'Básico', 'sensores': ['S2']}\n{'plano': 'Básico', 'sensores': []}")],
                       ["O .copy() é raso: a lista sensores é a mesma para todos.", "import copy no topo e ana = copy.deepcopy(modelo)."],
                       '''
import copy

modelo = {"plano": "Básico", "sensores": []}
ana = copy.deepcopy(modelo)
ana["sensores"].append("S1")
bia = copy.deepcopy(modelo)
bia["sensores"].append("S2")
print(ana)
print(bia)
print(modelo)
''', inicial='modelo = {"plano": "Básico", "sensores": []}\nana = modelo.copy()\nana["sensores"].append("S1")\nbia = modelo.copy()\nbia["sensores"].append("S2")\nprint(ana)\nprint(bia)\nprint(modelo)',
                       deve=[r"copy\.deepcopy\("]),
        "desafio": E("O dicionário `tarifas` (cidade: faixas em R$/m³) está no editor. Pergunte um aumento em % (inteiro), monte um **cenário** com deepcopy e aumente todas as faixas dele (2 casas, com round). Mostre `Original:` e `Cenário:` com os dicionários.",
                     [(["10"], "Original: {'Itu': [4.0, 6.0], 'Sorocaba': [3.5, 5.5]}\nCenário: {'Itu': [4.4, 6.6], 'Sorocaba': [3.85, 6.05]}")],
                     ["cenario = copy.deepcopy(tarifas); for cidade in cenario: troque cada faixa.", "cenario[cidade] = [round(v * (1 + p / 100), 2) for v in cenario[cidade]]"],
                     '''
import copy

tarifas = {"Itu": [4.0, 6.0], "Sorocaba": [3.5, 5.5]}
p = int(input("Aumento %? "))
cenario = copy.deepcopy(tarifas)
for cidade in cenario:
    faixas = cenario[cidade]
    for i in range(len(faixas)):
        faixas[i] = round(faixas[i] * (1 + p / 100), 2)
print("Original:", tarifas)
print("Cenário:", cenario)
''', inicial='tarifas = {"Itu": [4.0, 6.0], "Sorocaba": [3.5, 5.5]}', deve=[r"copy\.deepcopy\("]),
    },
    {
        "id": "12.9", "bloco": 12, "titulo": "Seu próprio módulo e o __main__",
        "termos": ["__name__", "main", "script"],
        "video": [(1, 12612, "Packages")],
        "cartao": "Todo arquivo .py é um módulo: outro arquivo pode fazer `import conversor` e usar as funções dele. O problema: ==ao importar, o código solto do arquivo também roda==. A solução: ponha o programa numa função `main()` e chame só dentro de `if __name__ == \"__main__\":`. `__name__` vale `\"__main__\"` quando você roda o arquivo direto, e o nome do módulo quando ele é importado.",
        "exemplo": C('''
def converter(m3):
    return m3 * 1000

def main():
    print("Teste rápido:", converter(2.5), "litros")

print("__name__ aqui vale:", __name__)
if __name__ == "__main__":
    main()
'''),
        "prever": P('''
def main():
    print("rodou")

if __name__ == "__main__":
    main()
print("fim")
''', ["rodou\nfim", "fim", "rodou", "fim\nrodou"], 0,
            "Rodando o arquivo direto, ==__name__ vale \"__main__\"== e o main() roda."),
        "investigar": P(None, [
            "As funções ficam disponíveis, mas o main() não roda",
            "O main() roda logo na importação",
            "Dá erro, porque o módulo tem main()",
            "Nada do arquivo fica disponível"], 0,
            "Importado, ==o __name__ do arquivo vale \"conversor\"==, não \"__main__\": o if é falso e só as definições acontecem.",
            confere=False, pergunta="Outro arquivo faz `import conversor`. O que acontece com o `main()` protegido pelo `if __name__ == \"__main__\":`?"),
        "exercicio": E("O código no editor funciona, mas está solto. Organize: coloque as 3 últimas linhas numa função `main()` e chame-a protegida por `if __name__ == \"__main__\":`. A saída continua a mesma.",
                       [(["2.5"], "2500.0 litros")],
                       ["def main(): e as linhas soltas indentadas dentro.", "No fim: `if __name__ == \"__main__\":` e, dentro, `main()`."],
                       '''
def para_litros(m3):
    return m3 * 1000

def main():
    m3 = float(input("m³? "))
    litros = para_litros(m3)
    print(litros, "litros")

if __name__ == "__main__":
    main()
''', inicial='def para_litros(m3):\n    return m3 * 1000\n\nm3 = float(input("m³? "))\nlitros = para_litros(m3)\nprint(litros, "litros")',
                       deve=[r"def main\(\)", r"if __name__ == [\"']__main__[\"']\s*:\s*\n\s+main\(\)"]),
        "desafio": E("Escreva um módulo completo: `c_para_f(c)`, `testar()` (com pelo menos 2 asserts, mostrando `Testes ok`) e `main()` (pergunta a temperatura em °C e mostra `77.0 °F`). No bloco `__main__`, chame `testar()` e depois `main()`.",
                     [(["25"], "Testes ok\n77.0 °F"), (["-40"], "Testes ok\n-40.0 °F")],
                     ["F = C * 9 / 5 + 32. Bons testes: 0 vira 32 e 100 vira 212.", "`if __name__ == \"__main__\":` e, dentro, `testar()` e `main()`."],
                     '''
def c_para_f(c):
    return c * 9 / 5 + 32

def testar():
    assert c_para_f(0) == 32
    assert c_para_f(100) == 212
    print("Testes ok")

def main():
    c = float(input("°C? "))
    print(c_para_f(c), "°F")

if __name__ == "__main__":
    testar()
    main()
''', deve=[r"def testar\(\)", r"def main\(\)", r"(assert[\s\S]*){2}", r"__name__ == [\"']__main__[\"']"]),
    },
]

TESTE = [
    P('from math import ceil\nprint(ceil(4.1))', ["5", "4", "4.1", "Dá NameError"], 0, "ceil arredonda para cima.", conceito="12.1"),
    P('from datetime import date, timedelta\nprint(date(2026, 12, 31) + timedelta(days=1))', ["2027-01-01", "2026-12-32", "2026-01-01", "Dá ValueError"], 0, "Vira o ano sozinho.", conceito="12.3"),
    P('from collections import Counter\nprint(Counter("aab")["a"])', ["2", "1", "3", "Dá KeyError"], 0, "O a aparece duas vezes.", conceito="12.4"),
    P('import re\nprint(re.findall(r"\\d", "a1b2"))', ["['1', '2']", "[1, 2]", "['12']", "['a', 'b']"], 0, "\\d pega um dígito por vez.", conceito="12.6"),
    P('import copy\na = [[0]]\nb = copy.deepcopy(a)\nb[0][0] = 5\nprint(a[0][0])', ["0", "5", "Dá erro", "[0]"], 0, "A cópia funda não mexe no original.", conceito="12.8"),
]

PROJETO = {
    "id": "p12", "bloco": 12, "pasta": "projeto-12-logs", "arquivo": "analisar_logs.py",
    "titulo": "Analisador de logs dos sensores",
    "resumo": "Lê linhas de log, separa as partes com expressões regulares e resume tudo com Counter e datetime: a tarefa de todo suporte técnico.",
    "conceitos": ["re com grupos", "Counter", "datetime", "if __name__"],
    "pedido": [
        "Leia linhas de log até `fim`, no formato `AAAA-MM-DD HH:MM NIVEL SENSOR mensagem` (NIVEL é INFO, AVISO ou ERRO; SENSOR é S + dígitos). Linhas fora do formato são ignoradas.",
        "Mostre `Linhas válidas: 4 | ignoradas: 1` e `Por nível: ERRO 2, INFO 1, AVISO 1` (do mais comum para o menos comum).",
        "Mostre `Sensor com mais erros: S12 (2)` (ou `Nenhum erro`) e `Período: 10/03/2026 a 12/03/2026 (2 dias)`. Sem linhas válidas, mostre só `Nenhuma linha válida`. Organize com `main()` e `if __name__ == \"__main__\":`.",
    ],
    "modelo_saida": C('''
Linhas válidas: 4 | ignoradas: 1
Por nível: ERRO 2, INFO 1, AVISO 1
Sensor com mais erros: S12 (2)
Período: 10/03/2026 a 12/03/2026 (2 dias)
'''),
    "inicial": C(r'''
# Projeto 12: Analisador de logs dos sensores
# Mapa 5Qs
# ENTRADA: linhas "AAAA-MM-DD HH:MM NIVEL SENSOR mensagem" até fim
# FAZER: separar as partes, contar níveis e erros por sensor, achar o período
# RESTRIÇÕES: linha fora do formato é ignorada (e contada)
# RESULTADO: o resumo do LEIAME.md
# PASSOS:
# 1. PADRAO = r"(\d{4})-(\d{2})-(\d{2}) \d{2}:\d{2} (INFO|AVISO|ERRO) (S\d+) .*"
# 2. para cada linha, re.fullmatch(PADRAO, linha); sem match, ignorada += 1
# 3. guarde as datas (date), um Counter de níveis e um Counter de sensores com ERRO
# 4. min(datas), max(datas) e (fim - inicio).days
# 5. tudo dentro de main(), chamado no if __name__ == "__main__":

'''),
    "solucao": C(r'''
import re
from collections import Counter
from datetime import date

PADRAO = r"(\d{4})-(\d{2})-(\d{2}) \d{2}:\d{2} (INFO|AVISO|ERRO) (S\d+) .*"


def main():
    niveis = Counter()
    erros = Counter()
    datas = []
    ignoradas = 0
    while True:
        linha = input("Log (ou fim)? ")
        if linha == "fim":
            break
        m = re.fullmatch(PADRAO, linha)
        if not m:
            ignoradas += 1
            continue
        datas.append(date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        nivel = m.group(4)
        sensor = m.group(5)
        niveis[nivel] += 1
        if nivel == "ERRO":
            erros[sensor] += 1

    if len(datas) == 0:
        print("Nenhuma linha válida")
        return
    print(f"Linhas válidas: {len(datas)} | ignoradas: {ignoradas}")
    print("Por nível:", ", ".join(f"{n} {q}" for n, q in niveis.most_common()))
    if len(erros) > 0:
        sensor, qtd = erros.most_common(1)[0]
        print(f"Sensor com mais erros: {sensor} ({qtd})")
    else:
        print("Nenhum erro")
    inicio = min(datas)
    fim = max(datas)
    print(f"Período: {inicio.strftime('%d/%m/%Y')} a {fim.strftime('%d/%m/%Y')} ({(fim - inicio).days} dias)")


if __name__ == "__main__":
    main()
'''),
    "casos": [
        {"entradas": ["2026-03-10 14:05 ERRO S12 vazão alta", "2026-03-11 08:00 INFO S7 ligado", "linha quebrada",
                      "2026-03-12 09:30 ERRO S12 sem sinal", "2026-03-10 10:00 AVISO S7 bateria fraca", "fim"],
         "esperado": ["Linhas válidas: 4 | ignoradas: 1", "Por nível: ERRO 2, INFO 1, AVISO 1", "Sensor com mais erros: S12 (2)",
                      "Período: 10/03/2026 a 12/03/2026 (2 dias)"]},
        {"entradas": ["2026-05-01 10:00 INFO S1 ok", "fim"],
         "esperado": ["Linhas válidas: 1 | ignoradas: 0", "Por nível: INFO 1", "Nenhum erro", "Período: 01/05/2026 a 01/05/2026 (0 dias)"]},
        {"entradas": ["oi", "fim"], "esperado": ["Nenhuma linha válida"]},
    ],
}

MINI = [
    M("m12-1", 12, 1, "Agenda de manutenção", "As próximas visitas técnicas, com data e dia da semana, a partir da instalação.", "12.3", E(
        "Pergunte a data de instalação (`dd/mm/aaaa`) e o intervalo entre manutenções em dias. Mostre as 3 próximas manutenções no formato `1ª manutenção: 08/06/2026 (segunda)`. Use a lista de dias da semana do editor (o `weekday()` 0 é segunda).",
        [(["10/03/2026", "90"], "1ª manutenção: 08/06/2026 (segunda)\n2ª manutenção: 06/09/2026 (domingo)\n3ª manutenção: 05/12/2026 (sábado)"),
         (["01/01/2027", "7"], "1ª manutenção: 08/01/2027 (sexta)\n2ª manutenção: 15/01/2027 (sexta)\n3ª manutenção: 22/01/2027 (sexta)")],
        ["d = instalacao + timedelta(days=intervalo * i), para i de 1 a 3.", "DIAS[d.weekday()] dá o nome do dia."],
        '''
from datetime import date, timedelta

DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
dia, mes, ano = input("Instalação (dd/mm/aaaa)? ").split("/")
instalacao = date(int(ano), int(mes), int(dia))
intervalo = int(input("Intervalo em dias? "))
for i in range(1, 4):
    d = instalacao + timedelta(days=intervalo * i)
    print(f"{i}ª manutenção: {d.strftime('%d/%m/%Y')} ({DIAS[d.weekday()]})")
''', inicial='DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]', deve=[r"timedelta\(", r"weekday\(\)"])),
    M("m12-2", 12, 2, "Central de chamados", "Counter para o ranking, defaultdict para agrupar e deque para os últimos chamados.", "12.5", E(
        "Leia chamados `cliente;categoria` até `fim`. Mostre `Top categorias:` com as 2 mais comuns (`vazamento: 3`), depois `Clientes por categoria:` com cada categoria em ordem alfabética e os clientes sem repetir, em ordem (`vazamento: Ana, Caio`), e `Últimos 3: Bia, Ana, Caio` (do mais recente para o mais antigo).",
        [(["Ana;vazamento", "Bia;senha", "Caio;vazamento", "Ana;vazamento", "Bia;leitura", "fim"],
          "Top categorias:\nvazamento: 3\nsenha: 1\nClientes por categoria:\nleitura: Bia\nsenha: Bia\nvazamento: Ana, Caio\nÚltimos 3: Bia, Ana, Caio")],
        ["Counter das categorias, defaultdict(set) para os clientes e deque(maxlen=3) para os últimos.",
         "Do mais recente: ordem = list(ultimos) e depois ordem.reverse()."],
        '''
from collections import Counter, defaultdict, deque

categorias = Counter()
clientes = defaultdict(set)
ultimos = deque(maxlen=3)
while True:
    linha = input("cliente;categoria (ou fim)? ")
    if linha == "fim":
        break
    cliente, categoria = linha.split(";")
    categorias[categoria] += 1
    clientes[categoria].add(cliente)
    ultimos.append(cliente)
print("Top categorias:")
for cat, n in categorias.most_common(2):
    print(f"{cat}: {n}")
print("Clientes por categoria:")
for cat in sorted(clientes):
    print(f"{cat}: {', '.join(sorted(clientes[cat]))}")
ordem = list(ultimos)
ordem.reverse()
print("Últimos 3:", ", ".join(ordem))
''', deve=[r"Counter\(", r"defaultdict\(", r"deque\("])),
    M("m12-3", 12, 3, "Extrator de contatos", "Tirar e-mails, telefones e códigos de sensor de mensagens bagunçadas, como num atendimento de verdade.", "12.7", E(
        "Leia mensagens até `fim`. Junte e mostre, sem repetir e em ordem: `E-mails: ana@agro.com, bia@rio.com`, `Telefones: 15999990000` (só dígitos, a partir de padrões como `(15) 99999-0000`) e `Sensores: S12, S7`. Se não houver algum tipo, mostre `nenhum`.",
        [(["Oi, sou ana@agro.com, tel (15) 99999-0000", "O S12 parou. bia@rio.com", "S7 e S12 ok, ana@agro.com", "fim"],
          "E-mails: ana@agro.com, bia@rio.com\nTelefones: 15999990000\nSensores: S12, S7"),
         (["sem nada aqui", "fim"], "E-mails: nenhum\nTelefones: nenhum\nSensores: nenhum")],
        ["Telefone: re.findall(r\"\\(\\d{2}\\) \\d{4,5}-\\d{4}\", msg) e depois re.sub(r\"\\D\", \"\", tel).",
         "Use sets para não repetir e uma função mostrar(rotulo, conjunto) para o \"nenhum\"."],
        r'''
import re

emails = set()
telefones = set()
sensores = set()
while True:
    msg = input("Mensagem (ou fim)? ")
    if msg == "fim":
        break
    for e in re.findall(r"[\w.]+@\w+\.\w+", msg):
        emails.add(e)
    for tel in re.findall(r"\(\d{2}\) \d{4,5}-\d{4}", msg):
        telefones.add(re.sub(r"\D", "", tel))
    for s in re.findall(r"S\d+", msg):
        sensores.add(s)


def mostrar(rotulo, conjunto):
    if len(conjunto) == 0:
        print(rotulo, "nenhum")
    else:
        print(rotulo, ", ".join(sorted(conjunto)))


mostrar("E-mails:", emails)
mostrar("Telefones:", telefones)
mostrar("Sensores:", sensores)
''', deve=[r"re\.findall\(", r"re\.sub\("])),
]

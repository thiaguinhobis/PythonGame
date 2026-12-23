# "Contratos": problemas reais de vagas de Python, em forma de pedido de cliente.
# Cada contrato tem 3 fases; cada fase abre quando o degrau "requer" estiver feito,
# então nada cobra o que ainda não foi ensinado (o validador confere).
# A partir da fase 2, a "IA do escritório" entrega uma primeira versão com defeito
# (ia=True): o aluno revisa e conserta antes de entregar, como nas vagas.
from base import E


def F(fase, requer, pedido, ex, ia=False):
    return {"fase": fase, "requer": requer, "pedido": pedido, "ia": ia, **ex}


CLIENTES_CSV = "nome,email,sensores\n agrovale ,TI@AgroVale.com, 12\nRIO AZUL,,5\nsítio sol,contato@sitiosol.com,3 \n"

BANCO_CLIENTES = '''
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (nome TEXT, cidade TEXT, plano TEXT)")
con.executemany("INSERT INTO clientes VALUES (?, ?, ?)", [
    ("AgroVale", "Sorocaba", "Pro"),
    ("Rio Azul", "Itu", "Básico"),
    ("Fazenda Sol", "Sorocaba", "Básico"),
    ("Sítio Bom", "Salto", "Pro"),
])
'''

BANCO_CHAMADOS = '''
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE chamados (cliente TEXT, plano TEXT, horas INTEGER)")
con.executemany("INSERT INTO chamados VALUES (?, ?, ?)", [
    ("AgroVale", "Pro", 2),
    ("AgroVale", "Pro", 4),
    ("Sítio Bom", "Pro", 3),
    ("Rio Azul", "Básico", 5),
    ("Fazenda Sol", "Básico", 2),
    ("Lago Verde", "Enterprise", 8),
])
min_chamados = int(input("Mínimo de chamados? "))
'''

BANCO_JOIN = '''
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (id INTEGER, nome TEXT, cidade TEXT)")
con.executemany("INSERT INTO clientes VALUES (?, ?, ?)", [(1, "AgroVale", "Sorocaba"), (2, "Rio Azul", "Itu"), (3, "Fazenda Sol", "Sorocaba")])
con.execute("CREATE TABLE leituras (sensor TEXT, cliente_id INTEGER, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", 1, 120), ("S2", 2, 95), ("S3", 2, 300), ("S4", 1, 80), ("S5", 3, 235)])
minimo = int(input("Mínimo de litros? "))
'''

CONTRATOS = [
    # ------------------------------------------------------------------ 1
    {"id": "c1", "titulo": "Limpe a planilha de clientes", "cliente": "Time de CS",
     "resumo": "Dados de cliente chegam sujos: espaços, maiúsculas, repetidos e campos vazios. Limpar é metade do trabalho de dados.",
     "fases": [
        F(1, "6.6", "Oi! A lista de clientes veio colada de um e-mail, toda bagunçada: espaço sobrando e maiúsculas trocadas. Consegue deixar apresentável, em ordem alfabética e numerada?",
          E("Pergunte os nomes numa linha, **separados por vírgula**. Mostre cada nome limpo (sem espaços nas pontas e com `title()`), em ordem alfabética e numerado: `1. Agrovale`.",
            [(["  agrovale, RIO AZUL ,sítio sol"], "1. Agrovale\n2. Rio Azul\n3. Sítio Sol"), (["beta,alfa"], "1. Alfa\n2. Beta")],
            ["split(\",\") separa pela vírgula; depois, strip() e title() em cada nome, guardando numa lista nova.",
             "Ordene a lista e use um contador (ou range com len) para numerar a partir de 1."],
            '''
nomes = input("Clientes? ").split(",")
limpos = []
for n in nomes:
    limpos.append(n.strip().title())
limpos.sort()
for i in range(len(limpos)):
    print(f"{i + 1}. {limpos[i]}")
''', inicial="# limpe e numere os clientes")),
        F(2, "8.4", "Achamos cadastros duplicados no sistema, e alguns clientes recebem a fatura duas vezes. Mostre quem aparece mais de uma vez, ignorando espaços e maiúsculas. A IA do escritório já começou.",
          E("Pergunte os nomes separados por vírgula. Mostre cada cliente (limpo) que aparece **mais de uma vez**, com quantas vezes: `Agrovale: 2`. Sem repetidos, mostre `Sem duplicados`. Revise o código da IA antes de entregar.",
            [(["AgroVale, agrovale ,Rio Azul"], "Agrovale: 2"), (["a,b"], "Sem duplicados"), (["Sol,sol ,SOL,Lua"], "Sol: 3")],
            ["Rode com AgroVale, agrovale ,Rio Azul. A IA conta os dois como clientes diferentes: por quê?",
             "A chave do dicionário precisa ser o nome já limpo, não o texto cru."],
            '''
contagem = {}
for n in input("Clientes? ").split(","):
    limpo = n.strip().title()
    contagem[limpo] = contagem.get(limpo, 0) + 1
duplicados = 0
for nome, vezes in contagem.items():
    if vezes > 1:
        print(f"{nome}: {vezes}")
        duplicados += 1
if duplicados == 0:
    print("Sem duplicados")
''', inicial='''
contagem = {}
for n in input("Clientes? ").split(","):
    limpo = n.strip().title()
    contagem[n] = contagem.get(n, 0) + 1
duplicados = 0
for nome, vezes in contagem.items():
    if vezes > 1:
        print(f"{nome}: {vezes}")
        duplicados += 1
if duplicados == 0:
    print("Sem duplicados")
'''), ia=True),
        F(3, "13.7", "Vamos importar a planilha de clientes no sistema novo. Antes, ela precisa estar limpa: nome padronizado, e-mail em minúsculas, sensores como número. Quem não tem e-mail fica de fora. A IA fez uma versão.",
          E("Leia `clientes.csv`. Para cada linha com e-mail, mostre `Agrovale <ti@agrovale.com> - 12 sensores`; pule as sem e-mail. No fim: `Válidos: 2 | Descartados: 1`.",
            [([], "Agrovale <ti@agrovale.com> - 12 sensores\nSítio Sol <contato@sitiosol.com> - 3 sensores\nVálidos: 2 | Descartados: 1")],
            ["Rode o código da IA: o cliente sem e-mail aparece na lista?",
             "Depois de contar o descartado, a volta precisa pular o resto: qual palavra faz isso?"],
            '''
import csv

validos = 0
descartados = 0
with open("clientes.csv", newline="", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        email = linha["email"].strip().lower()
        if not email:
            descartados += 1
            continue
        nome = linha["nome"].strip().title()
        sensores = int(linha["sensores"].strip())
        print(f"{nome} <{email}> - {sensores} sensores")
        validos += 1
print(f"Válidos: {validos} | Descartados: {descartados}")
''', inicial='''
import csv

validos = 0
descartados = 0
with open("clientes.csv", newline="", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        email = linha["email"].strip().lower()
        if not email:
            descartados += 1
        nome = linha["nome"].strip().title()
        sensores = int(linha["sensores"].strip())
        print(f"{nome} <{email}> - {sensores} sensores")
        validos += 1
print(f"Válidos: {validos} | Descartados: {descartados}")
''', arquivos={"clientes.csv": CLIENTES_CSV}), ia=True),
    ]},

    # ------------------------------------------------------------------ 2
    {"id": "c2", "titulo": "Mensagens em português", "cliente": "Suporte",
     "resumo": "Texto real tem acento, maiúscula e dado pessoal. Classificar, normalizar e anonimizar são pedidos comuns em vagas de IA para quem fala português.",
     "fases": [
        F(1, "4.6", "Chegam muitas mensagens no WhatsApp do suporte. Queremos uma triagem automática: vazamento é urgente, assunto de fatura é médio, o resto é normal.",
          E("Pergunte a mensagem. Sem diferenciar maiúsculas: com `vazamento` ou `vazando`, mostre `Prioridade: alta`; com `fatura` ou `cobrança`, `Prioridade: média`; senão, `Prioridade: normal`.",
            [(["Tem um VAZAMENTO no setor 2"], "Prioridade: alta"), (["Minha fatura veio errada"], "Prioridade: média"),
             (["Bom dia, tudo certo?"], "Prioridade: normal"), (["Está vazando aqui"], "Prioridade: alta")],
            ["Deixe a mensagem toda em minúsculas logo no input, com lower().",
             "Use in para procurar cada palavra, juntando as duas de cada nível com or."],
            '''
msg = input("Mensagem? ").lower()
if "vazamento" in msg or "vazando" in msg:
    print("Prioridade: alta")
elif "fatura" in msg or "cobrança" in msg:
    print("Prioridade: média")
else:
    print("Prioridade: normal")
''', inicial="# triagem da mensagem")),
        F(2, "8.2", "A busca do sistema não acha \"nao\" quando o cliente escreveu \"não\". Precisamos tirar os acentos antes de buscar. A IA começou, mas quebra.",
          E("Pergunte um texto e mostre-o sem acentos nas letras minúsculas (á, à, ã, â, é, ê, í, ó, ô, õ, ú e ç): `Ação não é fácil` vira `Acao nao e facil`.",
            [(["Ação não é fácil"], "Acao nao e facil"), (["Ótimo, você já viu?"], "Ótimo, voce ja viu?")],
            ["Rode o código da IA e leia o tipo do erro: em qual letra ele quebra?",
             "Letra sem acento não está no dicionário. Qual método de dicionário devolve um valor padrão?"],
            '''
trocas = {"á": "a", "à": "a", "ã": "a", "â": "a", "é": "e", "ê": "e", "í": "i",
          "ó": "o", "ô": "o", "õ": "o", "ú": "u", "ç": "c"}
limpo = ""
for c in input("Texto? "):
    limpo += trocas.get(c, c)
print(limpo)
''', inicial='''
trocas = {"á": "a", "à": "a", "ã": "a", "â": "a", "é": "e", "ê": "e", "í": "i",
          "ó": "o", "ô": "o", "õ": "o", "ú": "u", "ç": "c"}
limpo = ""
for c in input("Texto? "):
    limpo += trocas[c]
print(limpo)
''', deve=[r"\.get\("]), ia=True),
        F(3, "12.7", "Vamos mandar as mensagens para uma IA externa resumir. Pela LGPD, antes tem que trocar e-mail e telefone por marcadores. A IA do escritório fez, mas vazou um pedaço do e-mail no teste.",
          E("Pergunte a mensagem. Troque cada e-mail por `[EMAIL]` e cada telefone (com hífen, como `(15) 99999-0000`) por `[TELEFONE]` e mostre o resultado.",
            [(["Falar com ana.souza@agro.com ou (15) 99999-0000"], "Falar com [EMAIL] ou [TELEFONE]"),
             (["Me liga: 15 3000-1234"], "Me liga: [TELEFONE]")],
            ["Rode o código da IA com ana.souza@agro.com: o que sobrou antes do [EMAIL]?",
             "O padrão de e-mail do degrau 12.6 aceita ponto antes do @: [\\w.]+"],
            r'''
import re

msg = input("Mensagem? ")
msg = re.sub(r"[\w.]+@\w+\.\w+", "[EMAIL]", msg)
msg = re.sub(r"\(?\d\d\)? ?\d+-\d+", "[TELEFONE]", msg)
print(msg)
''', inicial=r'''
import re

msg = input("Mensagem? ")
msg = re.sub(r"\w+@\w+\.\w+", "[EMAIL]", msg)
msg = re.sub(r"\(?\d\d\)? ?\d+-\d+", "[TELEFONE]", msg)
print(msg)
'''), ia=True),
    ]},

    # ------------------------------------------------------------------ 3
    {"id": "c3", "titulo": "Função sob encomenda, com testes", "cliente": "Time de produto",
     "resumo": "O time escreve os testes (a especificação) e você entrega a função que os deixa verdes. É o dia a dia com testes automáticos.",
     "fases": [
        F(1, "9.7", "O financeiro precisa da multa por atraso: R$ 2 por dia, no máximo R$ 30. Eles já escreveram os testes; falta a função.",
          E("Escreva `multa(dias)` **acima dos testes** do editor, sem mudar os asserts, para mostrar `Testes ok`.",
            [([], "Testes ok")],
            ["R$ 2 por dia é dias * 2. O teto de 30 é o menor entre a conta e 30.",
             "min(a, b) devolve o menor dos dois."],
            '''
def multa(dias):
    return min(dias * 2, 30)


assert multa(0) == 0
assert multa(5) == 10
assert multa(20) == 30
print("Testes ok")
''', inicial='''
# escreva a função multa(dias) aqui


assert multa(0) == 0
assert multa(5) == 10
assert multa(20) == 30
print("Testes ok")
''', deve=[r"def multa", r"assert multa\(0\) == 0", r"assert multa\(5\) == 10", r"assert multa\(20\) == 30"])),
        F(2, "10.2", "O hidrômetro às vezes manda leitura menor que a anterior (sensor reiniciou). A classe deve recusar essas leituras. A IA escreveu, mas um teste falha.",
          E("Conserte a classe `Hidrometro` da IA, **sem mudar os testes**, para mostrar `Testes ok`. Leitura menor que a **última** registrada é recusada.",
            [([], "Testes ok")],
            ["Rode e veja qual assert falha. Com 100, 130 e depois 110, o 110 deveria entrar?",
             "Para comparar com a última leitura, o índice é -1."],
            '''
class Hidrometro:
    def __init__(self):
        self.leituras = []

    def registrar(self, valor):
        if self.leituras and valor < self.leituras[-1]:
            return False
        self.leituras.append(valor)
        return True

    def consumo(self):
        if len(self.leituras) < 2:
            return 0
        return self.leituras[-1] - self.leituras[0]


h = Hidrometro()
assert h.consumo() == 0
assert h.registrar(100)
assert h.registrar(130)
assert not h.registrar(110)
assert h.consumo() == 30
print("Testes ok")
''', inicial='''
class Hidrometro:
    def __init__(self):
        self.leituras = []

    def registrar(self, valor):
        if self.leituras and valor < self.leituras[0]:
            return False
        self.leituras.append(valor)
        return True

    def consumo(self):
        if len(self.leituras) < 2:
            return 0
        return self.leituras[-1] - self.leituras[0]


h = Hidrometro()
assert h.consumo() == 0
assert h.registrar(100)
assert h.registrar(130)
assert not h.registrar(110)
assert h.consumo() == 30
print("Testes ok")
''', deve=[r"assert not h\.registrar\(110\)", r"assert h\.consumo\(\) == 30"]), ia=True),
        F(3, "15.2", "Desconto por fidelidade: até 1 ano, nada; de 2 a 4 anos, 5%; 5 anos ou mais, 10%. Valor negativo é erro. A IA escreveu a função; os testes do time dizem que não está pronta.",
          E("Conserte `preco_final(valor, anos)`, **sem mudar os testes**, para mostrar `Todos os testes passaram`.",
            [([], "Todos os testes passaram")],
            ["Rode e veja qual teste falha. Com 2 anos de casa, o cliente tem desconto?",
             "Compare cada if com a regra: \"de 2 a 4 anos\" inclui o 2."],
            '''
def preco_final(valor, anos):
    if valor < 0:
        raise ValueError("valor negativo")
    if anos >= 5:
        return valor * 0.9
    if anos >= 2:
        return valor * 0.95
    return valor


def test_sem_desconto():
    assert preco_final(100, 0) == 100
    assert preco_final(100, 1) == 100


def test_faixas():
    assert preco_final(100, 2) == 95
    assert preco_final(100, 5) == 90


def test_negativo():
    try:
        preco_final(-1, 3)
        assert False, "devia dar ValueError"
    except ValueError:
        pass


test_sem_desconto()
test_faixas()
test_negativo()
print("Todos os testes passaram")
''', inicial='''
def preco_final(valor, anos):
    if valor < 0:
        raise ValueError("valor negativo")
    if anos >= 5:
        return valor * 0.9
    if anos > 2:
        return valor * 0.95
    return valor


def test_sem_desconto():
    assert preco_final(100, 0) == 100
    assert preco_final(100, 1) == 100


def test_faixas():
    assert preco_final(100, 2) == 95
    assert preco_final(100, 5) == 90


def test_negativo():
    try:
        preco_final(-1, 3)
        assert False, "devia dar ValueError"
    except ValueError:
        pass


test_sem_desconto()
test_faixas()
test_negativo()
print("Todos os testes passaram")
''', deve=[r"assert preco_final\(100, 2\) == 95", r"assert preco_final\(100, 5\) == 90", r"test_negativo\(\)"]), ia=True),
    ]},

    # ------------------------------------------------------------------ 4
    {"id": "c4", "titulo": "Converta arquivos: CSV e JSON", "cliente": "Integrações",
     "resumo": "Um sistema exporta CSV, o outro só lê JSON. Converter formatos é tarefa de toda semana em Ops e Suporte técnico.",
     "fases": [
        F(1, "13.6", "O sistema antigo exporta os sensores em CSV com ponto e vírgula. Para a integração, precisamos de uma lista de dicionários, com a vazão como número.",
          E("Leia `sensores.csv` (`codigo;cidade;vazao`, com cabeçalho) e mostre a lista de dicionários e depois `Total: 2`.",
            [([], "[{'codigo': 'S1', 'cidade': 'Itu', 'vazao': 120}, {'codigo': 'S2', 'cidade': 'Salto', 'vazao': 95}]\nTotal: 2")],
            ["Use csv.reader com delimiter=\";\" e pule o cabeçalho com next().",
             "Para cada linha, monte {\"codigo\": ..., \"cidade\": ..., \"vazao\": int(...)} e guarde numa lista."],
            '''
import csv

with open("sensores.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f, delimiter=";")
    next(leitor)
    sensores = [{"codigo": c, "cidade": cid, "vazao": int(v)} for c, cid, v in leitor]
print(sensores)
print("Total:", len(sensores))
''', inicial="import csv\n\n# leia sensores.csv", arquivos={"sensores.csv": "codigo;cidade;vazao\nS1;Itu;120\nS2;Salto;95\n"})),
        F(2, "13.8", "A API manda as leituras em JSON, mas o financeiro só abre planilha. Converta para CSV. A IA do escritório tentou.",
          E("Leia `leituras.json`, grave `leituras.csv` com o cabeçalho `sensor,valor` e uma linha por leitura, e mostre o arquivo gravado.",
            [([], "sensor,valor\nS1,120\nS2,95\nS3,300")],
            ["Rode o código da IA e leia o erro. O que é cada item ao percorrer o dicionário inteiro?",
             "As leituras estão dentro da chave \"leituras\": percorra dados[\"leituras\"]."],
            '''
import csv
import json

with open("leituras.json", encoding="utf-8") as f:
    dados = json.load(f)
with open("leituras.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sensor", "valor"])
    for leitura in dados["leituras"]:
        w.writerow([leitura["sensor"], leitura["valor"]])
with open("leituras.csv", encoding="utf-8") as f:
    print(f.read().strip())
''', inicial='''
import csv
import json

with open("leituras.json", encoding="utf-8") as f:
    dados = json.load(f)
with open("leituras.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sensor", "valor"])
    for leitura in dados:
        w.writerow([leitura["sensor"], leitura["valor"]])
with open("leituras.csv", encoding="utf-8") as f:
    print(f.read().strip())
''', arquivos={"leituras.json": '{"cliente": "AgroVale", "leituras": [{"sensor": "S1", "valor": 120}, {"sensor": "S2", "valor": 95}, {"sensor": "S3", "valor": 300}]}\n'}), ia=True),
        F(3, "13.9", "O sistema novo quer o total faturado por cliente em JSON. A IA fez o script, mas o total da AgroVale saiu baixo demais.",
          E("Leia `faturas.csv` (`cliente,valor`), some o valor (decimal) por cliente, grave em `resumo.json` com `json.dump` e mostre o arquivo.",
            [([], '{"AgroVale": 350.5, "Rio Azul": 480.5}')],
            ["Rode e compare: a AgroVale tem duas faturas. Quanto deu?",
             "A linha do dicionário troca o valor em vez de somar. Use get(cliente, 0) + valor."],
            '''
import csv
import json

totais = {}
with open("faturas.csv", newline="", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        totais[linha["cliente"]] = totais.get(linha["cliente"], 0) + float(linha["valor"])
with open("resumo.json", "w", encoding="utf-8") as f:
    json.dump(totais, f)
with open("resumo.json", encoding="utf-8") as f:
    print(f.read())
''', inicial='''
import csv
import json

totais = {}
with open("faturas.csv", newline="", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        totais[linha["cliente"]] = float(linha["valor"])
with open("resumo.json", "w", encoding="utf-8") as f:
    json.dump(totais, f)
with open("resumo.json", encoding="utf-8") as f:
    print(f.read())
''', arquivos={"faturas.csv": "cliente,valor\nAgroVale,320.5\nRio Azul,480.5\nAgroVale,30\n"}), ia=True),
    ]},

    # ------------------------------------------------------------------ 5
    {"id": "c5", "titulo": "Consuma a API dos sensores", "cliente": "Plataforma IoT",
     "resumo": "Toda integração conversa com uma API: status, JSON, erro e tentativa de novo. Aqui a API é de teste, para treinar a lógica sem internet.",
     "fases": [
        F(1, "9.3", "Um cliente pediu para consultar um sensor pelo código. A API de teste já está no editor: ela devolve o status (200 ou 404) e os dados.",
          E("Pergunte o código, chame `api_get(codigo)` e mostre `AgroVale: 120 L/h`. Se o status não for 200, mostre `Erro 404: sensor não encontrado` (com a mensagem que a API mandou).",
            [(["S1"], "AgroVale: 120 L/h"), (["S9"], "Erro 404: sensor não encontrado")],
            ["status, dados = api_get(...) recebe os dois valores de uma vez.",
             "Com status 200, use dados[\"cliente\"] e dados[\"vazao\"]; senão, dados[\"erro\"]."],
            '''
def api_get(codigo):
    """API de teste: devolve (status, dados)."""
    banco = {"S1": {"cliente": "AgroVale", "vazao": 120}, "S2": {"cliente": "Rio Azul", "vazao": 95}}
    if codigo in banco:
        return 200, banco[codigo]
    return 404, {"erro": "sensor não encontrado"}


status, dados = api_get(input("Sensor? "))
if status == 200:
    print(f"{dados['cliente']}: {dados['vazao']} L/h")
else:
    print(f"Erro {status}: {dados['erro']}")
''', inicial='''
def api_get(codigo):
    """API de teste: devolve (status, dados)."""
    banco = {"S1": {"cliente": "AgroVale", "vazao": 120}, "S2": {"cliente": "Rio Azul", "vazao": 95}}
    if codigo in banco:
        return 200, banco[codigo]
    return 404, {"erro": "sensor não encontrado"}


# pergunte o código e use a API aqui
''')),
        F(2, "13.8", "O painel precisa de alertas: sensores acima de um limite e a média de todos. A rota /leituras devolve texto JSON. A média que a IA calculou não bate com a planilha.",
          E("Pergunte o limite (inteiro). Mostre `Alerta: S3 (300 L/h)` para cada sensor acima dele e, no fim, a média de **todos** os sensores: `Média: 171.7 L/h`.",
            [(["100"], "Alerta: S1 (120 L/h)\nAlerta: S3 (300 L/h)\nMédia: 171.7 L/h"), (["200"], "Alerta: S3 (300 L/h)\nMédia: 171.7 L/h")],
            ["Rode com 200: a média mudou junto com o limite? Deveria?",
             "A média é a soma de todos dividida pela quantidade de todos: len(leituras)."],
            '''
import json


def api_get(caminho):
    """API de teste: devolve (status, corpo em texto JSON)."""
    if caminho == "/leituras":
        return 200, json.dumps([{"sensor": "S1", "vazao": 120}, {"sensor": "S2", "vazao": 95}, {"sensor": "S3", "vazao": 300}])
    return 404, json.dumps({"erro": "rota não existe"})


limite = int(input("Limite? "))
status, corpo = api_get("/leituras")
leituras = json.loads(corpo)
alertas = 0
for leitura in leituras:
    if leitura["vazao"] > limite:
        print(f"Alerta: {leitura['sensor']} ({leitura['vazao']} L/h)")
        alertas += 1
total = sum(leitura["vazao"] for leitura in leituras)
print(f"Média: {total / len(leituras):.1f} L/h")
''', inicial='''
import json


def api_get(caminho):
    """API de teste: devolve (status, corpo em texto JSON)."""
    if caminho == "/leituras":
        return 200, json.dumps([{"sensor": "S1", "vazao": 120}, {"sensor": "S2", "vazao": 95}, {"sensor": "S3", "vazao": 300}])
    return 404, json.dumps({"erro": "rota não existe"})


limite = int(input("Limite? "))
status, corpo = api_get("/leituras")
leituras = json.loads(corpo)
alertas = 0
for leitura in leituras:
    if leitura["vazao"] > limite:
        print(f"Alerta: {leitura['sensor']} ({leitura['vazao']} L/h)")
        alertas += 1
total = sum(leitura["vazao"] for leitura in leituras)
print(f"Média: {total / alertas:.1f} L/h")
'''), ia=True),
        F(3, "15.9", "A API de produção às vezes responde 503 (servidor ocupado). O certo é tentar de novo, até 3 vezes. A IA fez o laço, mas no teste ela mostrou o sensor três vezes.",
          E("Pergunte quantas falhas seguidas a API terá. Tente até 3 vezes: em cada erro, `Tentativa 1: erro 503, tentando de novo`; no sucesso, `Tentativa 2: S1 = 120 L/h` e pare. Sem sucesso, `Desisti depois de 3 tentativas`.",
            [(["0"], "Tentativa 1: S1 = 120 L/h"),
             (["2"], "Tentativa 1: erro 503, tentando de novo\nTentativa 2: erro 503, tentando de novo\nTentativa 3: S1 = 120 L/h"),
             (["5"], "Tentativa 1: erro 503, tentando de novo\nTentativa 2: erro 503, tentando de novo\nTentativa 3: erro 503, tentando de novo\nDesisti depois de 3 tentativas")],
            ["Rode com 0: quantas vezes o sensor apareceu? Depois do sucesso, o laço precisa parar.",
             "Qual palavra sai do laço? Com ela, o else do for só roda quando não houve sucesso."],
            '''
import json


class ApiInstavel:
    """API de teste: as primeiras chamadas falham com 503 (servidor ocupado)."""
    def __init__(self, falhas):
        self.falhas = falhas

    def get(self, caminho):
        if self.falhas > 0:
            self.falhas -= 1
            return 503, json.dumps({"erro": "ocupado"})
        return 200, json.dumps({"sensor": "S1", "vazao": 120})


api = ApiInstavel(int(input("Falhas seguidas? ")))
for tentativa in range(1, 4):
    status, corpo = api.get("/sensores/S1")
    if status == 200:
        dados = json.loads(corpo)
        print(f"Tentativa {tentativa}: {dados['sensor']} = {dados['vazao']} L/h")
        break
    print(f"Tentativa {tentativa}: erro {status}, tentando de novo")
else:
    print("Desisti depois de 3 tentativas")
''', inicial='''
import json


class ApiInstavel:
    """API de teste: as primeiras chamadas falham com 503 (servidor ocupado)."""
    def __init__(self, falhas):
        self.falhas = falhas

    def get(self, caminho):
        if self.falhas > 0:
            self.falhas -= 1
            return 503, json.dumps({"erro": "ocupado"})
        return 200, json.dumps({"sensor": "S1", "vazao": 120})


api = ApiInstavel(int(input("Falhas seguidas? ")))
for tentativa in range(1, 4):
    status, corpo = api.get("/sensores/S1")
    if status == 200:
        dados = json.loads(corpo)
        print(f"Tentativa {tentativa}: {dados['sensor']} = {dados['vazao']} L/h")
    else:
        print(f"Tentativa {tentativa}: erro {status}, tentando de novo")
else:
    print("Desisti depois de 3 tentativas")
'''), ia=True),
    ]},

    # ------------------------------------------------------------------ 6
    {"id": "c6", "titulo": "Automatize o relatório", "cliente": "Operações",
     "resumo": "Datas, contagens e relatórios que alguém fazia à mão toda semana. Automatizar isso é o primeiro projeto de muita gente em Ops.",
     "fases": [
        F(1, "12.3", "Cada sensor instalado precisa de visita técnica a cada 90 dias. Hoje alguém conta no calendário. Dá para gerar as datas?",
          E("Pergunte a data da instalação no formato `dd/mm/aaaa` e mostre as 3 próximas visitas, a cada 90 dias: `Visita 1: 08/06/2026`.",
            [(["10/03/2026"], "Visita 1: 08/06/2026\nVisita 2: 06/09/2026\nVisita 3: 05/12/2026"),
             (["01/12/2026"], "Visita 1: 01/03/2027\nVisita 2: 30/05/2027\nVisita 3: 28/08/2027")],
            ["split(\"/\") separa dia, mês e ano; converta cada um com int().",
             "A visita i é inicio + timedelta(days=90 * i). Formate com strftime(\"%d/%m/%Y\")."],
            '''
from datetime import date, timedelta

dia, mes, ano = [int(p) for p in input("Instalação (dd/mm/aaaa)? ").split("/")]
inicio = date(ano, mes, dia)
for i in range(1, 4):
    visita = inicio + timedelta(days=90 * i)
    print(f"Visita {i}: {visita.strftime('%d/%m/%Y')}")
''', inicial="from datetime import date, timedelta\n\n# gere as 3 visitas")),
        F(2, "12.4", "Na reunião de segunda, a gestora quer saber os assuntos que mais geram chamado e o cliente que mais abre. A IA fez o script, mas ele quebra com o formato do nosso log.",
          E("Leia linhas `cliente;assunto` até `fim`. Mostre `Assuntos mais comuns:` e os 2 primeiros (`- vazamento: 3`), e depois `Cliente com mais chamados: AgroVale (3)`. Um `Counter()` vazio aceita `+= 1` em qualquer chave.",
            [(["AgroVale;vazamento", "Rio Azul;fatura", "AgroVale;fatura", "Sítio Sol;vazamento", "AgroVale;vazamento", "fim"],
              "Assuntos mais comuns:\n- vazamento: 3\n- fatura: 2\nCliente com mais chamados: AgroVale (3)")],
            ["Rode e leia o erro: em que caractere o log separa cliente e assunto?",
             "O split precisa usar o mesmo separador do log."],
            '''
from collections import Counter

assuntos = Counter()
clientes = Counter()
while True:
    linha = input("cliente;assunto (ou fim)? ")
    if linha == "fim":
        break
    cliente, assunto = linha.split(";")
    clientes[cliente] += 1
    assuntos[assunto] += 1
print("Assuntos mais comuns:")
for assunto, n in assuntos.most_common(2):
    print(f"- {assunto}: {n}")
cliente, n = clientes.most_common(1)[0]
print(f"Cliente com mais chamados: {cliente} ({n})")
''', inicial='''
from collections import Counter

assuntos = Counter()
clientes = Counter()
while True:
    linha = input("cliente;assunto (ou fim)? ")
    if linha == "fim":
        break
    cliente, assunto = linha.split(",")
    clientes[cliente] += 1
    assuntos[assunto] += 1
print("Assuntos mais comuns:")
for assunto, n in assuntos.most_common(2):
    print(f"- {assunto}: {n}")
cliente, n = clientes.most_common(1)[0]
print(f"Cliente com mais chamados: {cliente} ({n})")
'''), ia=True),
        F(3, "13.9", "O relatório mensal de consumo sai de uma planilha com datas no formato 2026-01-05. A IA fez, mas juntou dezembro de 2025 com... algo estranho. Confira antes de mandar para o cliente.",
          E("Leia `leituras.csv` (`data,sensor,litros`), some os litros por mês (`aaaa-mm`), grave `relatorio.txt` com uma linha por mês em ordem (`2026-01: 215 L`) e mostre o arquivo.",
            [([], "2025-12: 50 L\n2026-01: 215 L\n2026-02: 380 L")],
            ["Rode: o mês saiu com o ano? Sem o ano, janeiro de 2025 e de 2026 virariam um só.",
             "O mês com ano são os 7 primeiros caracteres da data: [:7]."],
            '''
import csv

por_mes = {}
with open("leituras.csv", newline="", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        mes = linha["data"][:7]
        por_mes[mes] = por_mes.get(mes, 0) + int(linha["litros"])
with open("relatorio.txt", "w", encoding="utf-8") as f:
    for mes in sorted(por_mes):
        print(f"{mes}: {por_mes[mes]} L", file=f)
with open("relatorio.txt", encoding="utf-8") as f:
    print(f.read().strip())
''', inicial='''
import csv

por_mes = {}
with open("leituras.csv", newline="", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        mes = linha["data"][5:7]
        por_mes[mes] = por_mes.get(mes, 0) + int(linha["litros"])
with open("relatorio.txt", "w", encoding="utf-8") as f:
    for mes in sorted(por_mes):
        print(f"{mes}: {por_mes[mes]} L", file=f)
with open("relatorio.txt", encoding="utf-8") as f:
    print(f.read().strip())
''', arquivos={"leituras.csv": "data,sensor,litros\n2025-12-28,S1,50\n2026-01-05,S1,120\n2026-01-20,S2,95\n2026-02-03,S1,300\n2026-02-15,S2,80\n"}), ia=True),
    ]},

    # ------------------------------------------------------------------ 7
    {"id": "c7", "titulo": "Consulte o banco", "cliente": "Dados",
     "resumo": "Perguntas de negócio respondidas com SQL: filtro, grupo e junção de tabelas. Aparece em quase toda vaga de Data/Ops Analyst Jr.",
     "fases": [
        F(1, "16.3", "O comercial vai visitar uma cidade e quer saber quais clientes ficam lá e o plano de cada um. O banco já está montado no editor.",
          E("Pergunte a cidade e mostre os clientes dela como `AgroVale (Pro)`, usando `WHERE` com `?`. No fim, `Clientes: 2`.",
            [(["Sorocaba"], "AgroVale (Pro)\nFazenda Sol (Básico)\nClientes: 2"), (["Lagoa"], "Clientes: 0")],
            ["SELECT nome, plano FROM clientes WHERE cidade = ?",
             "Passe a cidade numa tupla de um item: (cidade,). Depois, fetchall() e len()."],
            BANCO_CLIENTES + '''
cidade = input("Cidade? ")
linhas = con.execute("SELECT nome, plano FROM clientes WHERE cidade = ?", (cidade,)).fetchall()
for nome, plano in linhas:
    print(f"{nome} ({plano})")
print("Clientes:", len(linhas))
''', inicial=BANCO_CLIENTES + "\n# pergunte a cidade e faça a consulta", deve=[r"\?"])),
        F(2, "16.6", "A diretoria quer ver o esforço de suporte por plano: quantos chamados e a média de horas, só dos planos com um mínimo de chamados. A IA escreveu a consulta, mas os números vieram por cliente.",
          E("Pergunte o mínimo de chamados. Mostre, por **plano** e em ordem alfabética, só os planos com pelo menos esse mínimo: `Básico | chamados: 2 | média: 3.5 h`.",
            [(["2"], "Básico | chamados: 2 | média: 3.5 h\nPro | chamados: 3 | média: 3.0 h"),
             (["1"], "Básico | chamados: 2 | média: 3.5 h\nEnterprise | chamados: 1 | média: 8.0 h\nPro | chamados: 3 | média: 3.0 h")],
            ["Rode: quantas linhas saíram, e de quê? O pedido é um total por plano.",
             "O GROUP BY decide o que vira uma linha do resultado."],
            BANCO_CHAMADOS + '''
consulta = """
SELECT plano, COUNT(*), AVG(horas) FROM chamados
GROUP BY plano HAVING COUNT(*) >= ? ORDER BY plano
"""
for plano, n, media in con.execute(consulta, (min_chamados,)).fetchall():
    print(f"{plano} | chamados: {n} | média: {media:.1f} h")
''', inicial=BANCO_CHAMADOS + '''
consulta = """
SELECT plano, COUNT(*), AVG(horas) FROM chamados
GROUP BY cliente HAVING COUNT(*) >= ? ORDER BY plano
"""
for plano, n, media in con.execute(consulta, (min_chamados,)).fetchall():
    print(f"{plano} | chamados: {n} | média: {media:.1f} h")
''', deve=[r"GROUP BY plano"]), ia=True),
        F(3, "16.7", "Queremos o consumo total por cidade, do maior para o menor, só das cidades acima de um mínimo. A IA juntou as tabelas, mas os totais vieram inflados.",
          E("Pergunte o mínimo de litros. Juntando `leituras` e `clientes`, mostre o total por cidade, do maior para o menor, só com total de pelo menos o mínimo: `Sorocaba: 435 L`.",
            [(["0"], "Sorocaba: 435 L\nItu: 395 L"), (["400"], "Sorocaba: 435 L")],
            ["Rode com 0: os totais batem com a soma da tabela leituras (830 L ao todo)?",
             "JOIN sem ON combina cada leitura com todos os clientes. Ligue leituras.cliente_id a clientes.id."],
            BANCO_JOIN + '''
consulta = """
SELECT clientes.cidade, SUM(leituras.litros) FROM leituras
JOIN clientes ON leituras.cliente_id = clientes.id
GROUP BY clientes.cidade HAVING SUM(leituras.litros) >= ?
ORDER BY SUM(leituras.litros) DESC
"""
for cidade, total in con.execute(consulta, (minimo,)).fetchall():
    print(f"{cidade}: {total} L")
''', inicial=BANCO_JOIN + '''
consulta = """
SELECT clientes.cidade, SUM(leituras.litros) FROM leituras
JOIN clientes
GROUP BY clientes.cidade HAVING SUM(leituras.litros) >= ?
ORDER BY SUM(leituras.litros) DESC
"""
for cidade, total in con.execute(consulta, (minimo,)).fetchall():
    print(f"{cidade}: {total} L")
''', deve=[r"ON\s+(leituras\.cliente_id\s*=\s*clientes\.id|clientes\.id\s*=\s*leituras\.cliente_id)"]), ia=True),
    ]},
]

# cada fase ganha id, número do contrato, bloco e título, e o formato que a tela do mini usa
for _c in CONTRATOS:
    for _f in _c["fases"]:
        _f["id"] = f"{_c['id']}-{_f['fase']}"
        _f["contrato"] = _c["id"]
        _f["bloco"] = int(_f["requer"].split(".")[0])
        _f["nivel"] = _f["fase"]
        _f["titulo"] = f"{_c['titulo']} · fase {_f['fase']}"
        _f["resumo"] = _f["pedido"]

FASES = [f for c in CONTRATOS for f in c["fases"]]

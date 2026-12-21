# Bloco 16: Bancos de dados com SQL. sqlite3 (já vem com o Python), CREATE,
# INSERT com ?, SELECT com WHERE, ORDER BY e LIMIT, contas (COUNT, SUM, AVG),
# GROUP BY, JOIN, UPDATE/DELETE com commit e o fluxo CSV -> banco -> relatório.
# No app, o sqlite3 roda no navegador (SQLite de verdade, via sql.js); no PC,
# o mesmo código roda com o sqlite3 do Python.
from base import C, E, M, P

BLOCO = {"id": 16, "titulo": "Bancos de dados com SQL",
         "resumo": "Guardar e consultar dados como as empresas fazem: tabelas, SQL, filtros, rankings, totais por grupo e junção de tabelas, tudo pelo Python."}

ABRIR = '''import sqlite3

con = sqlite3.connect(":memory:")'''

LEITURAS = ABRIR + '''
con.execute("CREATE TABLE leituras (sensor TEXT, cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [
    ("S1", "AgroVale", 120),
    ("S2", "Rio Azul", 95),
    ("S3", "Rio Azul", 300),
    ("S4", "AgroVale", 80),
    ("S5", "Fazenda Sol", 235),
])'''

DUAS_TABELAS = ABRIR + '''
con.execute("CREATE TABLE clientes (id INTEGER, nome TEXT, cidade TEXT)")
con.executemany("INSERT INTO clientes VALUES (?, ?, ?)", [
    (1, "AgroVale", "Sorocaba"),
    (2, "Rio Azul", "Itu"),
    (3, "Fazenda Sol", "Sorocaba"),
])
con.execute("CREATE TABLE leituras (sensor TEXT, cliente_id INTEGER, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [
    ("S1", 1, 120),
    ("S2", 2, 95),
    ("S3", 2, 300),
    ("S4", 1, 80),
    ("S5", 3, 235),
    ("S6", 9, 50),
])'''

DEGRAUS = [
    {
        "id": "16.1", "bloco": 16, "titulo": "Banco de dados, tabela e SQL",
        "termos": ["database", "table", "row", "column", "query"],
        "video": [],
        "cartao": "Um **banco de dados** guarda tabelas: ==linhas são registros, colunas são campos==. Com ele se fala em **SQL**, que no Python vai dentro de um texto. O Python já traz o SQLite: `sqlite3.connect(\":memory:\")` abre um banco, `con.execute(\"...\")` manda um comando e `.fetchall()` traz as linhas como **lista de tuplas**.",
        "exemplo": C(ABRIR + '''
con.execute("CREATE TABLE clientes (nome TEXT, cidade TEXT)")
con.execute("INSERT INTO clientes VALUES ('AgroVale', 'Sorocaba')")
con.execute("INSERT INTO clientes VALUES ('Rio Azul', 'Itu')")
linhas = con.execute("SELECT * FROM clientes").fetchall()
print(linhas)
for nome, cidade in linhas:
    print(nome, "fica em", cidade)
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (sensor TEXT, litros INTEGER)")
con.execute("INSERT INTO t VALUES ('S1', 120)")
print(con.execute("SELECT * FROM t").fetchall())
''', ["[('S1', 120)]", "S1 120", "('S1', 120)", "Dá erro"], 0,
            "`fetchall()` devolve ==uma lista de tuplas==, uma tupla por linha, mesmo quando só existe uma linha."),
        "investigar": P(None, [
            "Para o Python é só um texto; quem entende o SQL é o SQLite",
            "Porque SQL é um tipo de comentário",
            "Porque as aspas traduzem o SQL para Python",
            "Não precisa de aspas"], 0,
            "O Python não lê SQL: ele ==entrega o texto ao SQLite==, que executa. Por isso um erro no SQL só aparece quando a linha roda.",
            confere=False, pergunta="Por que o comando `SELECT * FROM clientes` vai entre aspas no código Python?"),
        "exercicio": E("Crie a tabela `sensores` com as colunas `codigo` e `cliente` (as duas TEXT), grave `S1` da `AgroVale` e `S2` da `Rio Azul` e mostre cada linha no formato `S1 -> AgroVale`.",
                       [([], "S1 -> AgroVale\nS2 -> Rio Azul")],
                       ["CREATE TABLE sensores (codigo TEXT, cliente TEXT) e depois um INSERT INTO para cada sensor, com os textos entre aspas simples.",
                        "Depois do SELECT * FROM sensores, use for codigo, cliente in linhas: e uma f-string."],
                       ABRIR + '''
con.execute("CREATE TABLE sensores (codigo TEXT, cliente TEXT)")
con.execute("INSERT INTO sensores VALUES ('S1', 'AgroVale')")
con.execute("INSERT INTO sensores VALUES ('S2', 'Rio Azul')")
for codigo, cliente in con.execute("SELECT * FROM sensores").fetchall():
    print(f"{codigo} -> {cliente}")
''', inicial=ABRIR, deve=[r"CREATE TABLE", r"INSERT INTO", r"SELECT"]),
        "desafio": E("Crie a tabela `metas` (cliente TEXT, litros INTEGER) com AgroVale 200, Rio Azul 350 e Fazenda Sol 50. Mostre cada meta como `AgroVale: 200 L` e, no fim, `Total: 600 L`, somando no Python.",
                     [([], "AgroVale: 200 L\nRio Azul: 350 L\nFazenda Sol: 50 L\nTotal: 600 L")],
                     ["Três INSERT INTO metas VALUES (...). Números vão sem aspas.",
                      "Comece total = 0 e some litros dentro do for que mostra as linhas."],
                     ABRIR + '''
con.execute("CREATE TABLE metas (cliente TEXT, litros INTEGER)")
con.execute("INSERT INTO metas VALUES ('AgroVale', 200)")
con.execute("INSERT INTO metas VALUES ('Rio Azul', 350)")
con.execute("INSERT INTO metas VALUES ('Fazenda Sol', 50)")
total = 0
for cliente, litros in con.execute("SELECT * FROM metas").fetchall():
    print(f"{cliente}: {litros} L")
    total += litros
print(f"Total: {total} L")
''', inicial=ABRIR, deve=[r"CREATE TABLE metas", r"SELECT"]),
    },
    {
        "id": "16.2", "bloco": 16, "titulo": "Gravar valores com ? (e por que nunca f-string)",
        "termos": ["parameter", "placeholder", "SQL injection"],
        "video": [],
        "cartao": "Para gravar valores de variáveis, ==nunca monte o SQL com f-string==: um texto malicioso vira comando (é a **injeção de SQL**). Ponha um `?` no lugar de cada valor e passe uma tupla: `con.execute(\"INSERT INTO t VALUES (?, ?)\", (nome, litros))`. Para várias linhas, `executemany(sql, lista_de_tuplas)`. !!Um valor só ainda precisa de tupla!!: `(nome,)`.",
        "exemplo": C(ABRIR + '''
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
sensor, litros = "S1", 120
con.execute("INSERT INTO leituras VALUES (?, ?)", (sensor, litros))
novas = [("S2", 95), ("S3", 300)]
con.executemany("INSERT INTO leituras VALUES (?, ?)", novas)
for sensor, litros in con.execute("SELECT * FROM leituras"):
    print(sensor, litros)
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (nome TEXT)")
con.execute("INSERT INTO t VALUES (?)", ("AgroVale"))
print(con.execute("SELECT * FROM t").fetchall())
''', ["Dá ProgrammingError", "[('AgroVale',)]", "[('A',)]", "Dá NameError"], 0,
            "`(\"AgroVale\")` sem vírgula é só um texto entre parênteses: o SQLite vê ==8 letras para 1 interrogação==. Com a vírgula, `(\"AgroVale\",)`, vira uma tupla de 1 item.",
            erro="ProgrammingError"),
        "investigar": P(None, [
            "Passar o nome com ? e uma tupla",
            "Montar o comando com f-string",
            "Pôr o nome entre aspas simples dentro da f-string",
            "Mostrar o nome com print antes de gravar"], 0,
            "Com `?`, o SQLite trata o que veio ==sempre como dado, nunca como comando==. Aspas na f-string não protegem: o próprio texto pode fechar as aspas.",
            confere=False, pergunta="Um usuário digita como nome: `x'); DROP TABLE clientes; --`. O que protege o banco?"),
        "exercicio": E("Leia leituras no formato `S1 120` até `fim` e grave cada uma na tabela `leituras` usando `?`. No fim, mostre cada linha como `S1: 120 L` e a quantidade: `3 leituras gravadas`.",
                       [(["S1 120", "S2 95", "S3 300", "fim"], "S1: 120 L\nS2: 95 L\nS3: 300 L\n3 leituras gravadas"),
                        (["S7 40", "S8 15", "fim"], "S7: 40 L\nS8: 15 L\n2 leituras gravadas")],
                       ["sensor, litros = texto.split() e depois int(litros). O INSERT leva (?, ?) e a tupla (sensor, litros).",
                        "Guarde o fetchall() numa variável: o for mostra as linhas e len() dá a quantidade."],
                       ABRIR + '''
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
while True:
    texto = input("Leitura (ou fim)? ")
    if texto == "fim":
        break
    sensor, litros = texto.split()
    con.execute("INSERT INTO leituras VALUES (?, ?)", (sensor, int(litros)))
linhas = con.execute("SELECT * FROM leituras").fetchall()
for sensor, litros in linhas:
    print(f"{sensor}: {litros} L")
print(f"{len(linhas)} leituras gravadas")
''', inicial=ABRIR + '\ncon.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")',
                       deve=[r"\?"], nao=[r"f[\"']INSERT"]),
        "desafio": E("A lista `CLIENTES` do editor tem tuplas (nome, cidade). Grave todas com **um** `executemany`. Depois pergunte o nome e a cidade de um cliente novo e grave com `execute`. Mostre todos numerados: `1. AgroVale (Sorocaba)`.",
                     [(["Fazenda Sol", "Tatuí"], "1. AgroVale (Sorocaba)\n2. Rio Azul (Itu)\n3. Fazenda Sol (Tatuí)")],
                     ["con.executemany(\"INSERT INTO clientes VALUES (?, ?)\", CLIENTES) grava a lista de uma vez.",
                      "Para numerar, enumerate(linhas, 1) no for."],
                     ABRIR + '''
CLIENTES = [("AgroVale", "Sorocaba"), ("Rio Azul", "Itu")]
con.execute("CREATE TABLE clientes (nome TEXT, cidade TEXT)")
con.executemany("INSERT INTO clientes VALUES (?, ?)", CLIENTES)
nome = input("Nome? ")
cidade = input("Cidade? ")
con.execute("INSERT INTO clientes VALUES (?, ?)", (nome, cidade))
for n, (nome, cidade) in enumerate(con.execute("SELECT * FROM clientes").fetchall(), 1):
    print(f"{n}. {nome} ({cidade})")
''', inicial=ABRIR + '\nCLIENTES = [("AgroVale", "Sorocaba"), ("Rio Azul", "Itu")]\ncon.execute("CREATE TABLE clientes (nome TEXT, cidade TEXT)")',
                     deve=[r"executemany\(", r"\?"], nao=[r"f[\"']INSERT"]),
    },
    {
        "id": "16.3", "bloco": 16, "titulo": "Escolher colunas e filtrar com WHERE",
        "termos": ["SELECT", "WHERE", "filter", "condition"],
        "video": [],
        "cartao": "`SELECT sensor, litros FROM leituras` traz ==só as colunas pedidas==, na ordem pedida. `WHERE` filtra as linhas: `WHERE litros > 100` ou `WHERE cliente = ?`. No SQL, **igual é um sinal só** e as condições se juntam com `AND` e `OR`. Com `?`, você nem precisa de aspas no texto.",
        "exemplo": C(LEITURAS + '''
print(con.execute("SELECT sensor, litros FROM leituras WHERE cliente = ?", ("Rio Azul",)).fetchall())
grandes = con.execute("SELECT sensor FROM leituras WHERE litros >= ? AND cliente = ?", (100, "AgroVale"))
for (sensor,) in grandes:
    print("AgroVale gastou muito no", sensor)
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO t VALUES (?, ?)", [("S1", 120), ("S2", 95), ("S3", 300)])
print(con.execute("SELECT litros FROM t WHERE litros > 100").fetchall())
''', ["[(120,), (300,)]", "[120, 300]", "[(95,), (120,), (300,)]", "[('S1', 120), ('S3', 300)]"], 0,
            "Cada linha continua sendo uma tupla, ==mesmo com uma coluna só==: por isso a vírgula em `(120,)`."),
        "investigar": P(ABRIR + '''
con.execute("CREATE TABLE t (cliente TEXT)")
con.execute("INSERT INTO t VALUES (?)", ("AgroVale",))
print(len(con.execute("SELECT * FROM t WHERE cliente = ?", ("agrovale",)).fetchall()))
''', ["0", "1", "Dá erro", "agrovale"], 0,
            "O `=` do SQLite compara o texto letra por letra: ==maiúsculas contam==. AgroVale e agrovale são textos diferentes."),
        "exercicio": E("Pergunte um cliente e mostre os sensores dele com **mais de 100 L**, como `S3: 300 L`. Se não houver nenhum, mostre `Nada acima de 100 L`.",
                       [(["Rio Azul"], "S3: 300 L"), (["AgroVale"], "S1: 120 L"), (["Ninguém"], "Nada acima de 100 L")],
                       ["WHERE cliente = ? AND litros > 100, com a tupla (cliente,).",
                        "Lista vazia é falsa: if not linhas: mostra o aviso."],
                       LEITURAS + '''
cliente = input("Cliente? ")
linhas = con.execute("SELECT sensor, litros FROM leituras WHERE cliente = ? AND litros > 100", (cliente,)).fetchall()
if not linhas:
    print("Nada acima de 100 L")
for sensor, litros in linhas:
    print(f"{sensor}: {litros} L")
''', inicial=LEITURAS, deve=[r"WHERE", r"\?"]),
        "desafio": E("Pergunte um mínimo e um máximo de litros e mostre os sensores dentro da faixa (os limites contam), como `S1 (AgroVale): 120 L`. No fim, `Na faixa: 2`.",
                     [(["90", "200"], "S1 (AgroVale): 120 L\nS2 (Rio Azul): 95 L\nNa faixa: 2"),
                      (["235", "300"], "S3 (Rio Azul): 300 L\nS5 (Fazenda Sol): 235 L\nNa faixa: 2"),
                      (["500", "900"], "Na faixa: 0")],
                     ["WHERE litros >= ? AND litros <= ?, com os dois números convertidos com int().",
                      "SELECT sensor, cliente, litros traz as três colunas na ordem que você vai mostrar."],
                     LEITURAS + '''
minimo = int(input("Mínimo? "))
maximo = int(input("Máximo? "))
linhas = con.execute("SELECT sensor, cliente, litros FROM leituras WHERE litros >= ? AND litros <= ?", (minimo, maximo)).fetchall()
for sensor, cliente, litros in linhas:
    print(f"{sensor} ({cliente}): {litros} L")
print("Na faixa:", len(linhas))
''', inicial=LEITURAS, deve=[r"WHERE", r"\?"]),
    },
    {
        "id": "16.4", "bloco": 16, "titulo": "Ordenar, limitar e buscar uma linha",
        "termos": ["ORDER BY", "DESC", "LIMIT", "ranking"],
        "video": [],
        "cartao": "`ORDER BY litros` ordena do menor para o maior; `ORDER BY litros DESC`, do maior para o menor. `LIMIT 3` corta nas 3 primeiras: ==juntos, fazem um ranking==. Quando você espera uma linha só, `fetchone()` devolve **uma tupla, ou None** se nada foi achado.",
        "exemplo": C(LEITURAS + '''
print(con.execute("SELECT sensor, litros FROM leituras ORDER BY litros DESC LIMIT 2").fetchall())
linha = con.execute("SELECT cliente, litros FROM leituras WHERE sensor = ?", ("S4",)).fetchone()
print(linha)
if con.execute("SELECT * FROM leituras WHERE sensor = ?", ("S9",)).fetchone() is None:
    print("S9 não existe")
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO t VALUES (?, ?)", [("S1", 120), ("S2", 95), ("S3", 300)])
print(con.execute("SELECT * FROM t ORDER BY litros DESC LIMIT 1").fetchone())
''', ["('S3', 300)", "[('S3', 300)]", "('S2', 95)", "300"], 0,
            "DESC põe o maior primeiro, LIMIT 1 deixa uma linha e `fetchone()` traz ==a tupla, sem a lista em volta==."),
        "investigar": P(ABRIR + '''
con.execute("CREATE TABLE t (sensor TEXT)")
con.execute("INSERT INTO t VALUES (?)", ("S1",))
print(con.execute("SELECT * FROM t WHERE sensor = ?", ("S9",)).fetchone())
''', ["None", "[]", "()", "Dá erro"], 0,
            "Sem linha para devolver, `fetchone()` dá ==None, e não erro==. Por isso a busca se confere com `if linha is None`."),
        "exercicio": E("Mostre o ranking dos 3 maiores consumos da tabela, assim: `1º S3 - 300 L`.",
                       [([], "1º S3 - 300 L\n2º S5 - 235 L\n3º S1 - 120 L")],
                       ["ORDER BY litros DESC LIMIT 3 faz o ranking inteiro no SQL.",
                        "for posicao, (sensor, litros) in enumerate(linhas, 1): e f\"{posicao}º ...\"."],
                       LEITURAS + '''
linhas = con.execute("SELECT sensor, litros FROM leituras ORDER BY litros DESC LIMIT 3").fetchall()
for posicao, (sensor, litros) in enumerate(linhas, 1):
    print(f"{posicao}º {sensor} - {litros} L")
''', inicial=LEITURAS, deve=[r"ORDER BY", r"LIMIT"]),
        "desafio": E("Pergunte códigos de sensor até `fim`. Para cada um, mostre `S2: Rio Azul, 95 L` ou, se não existir, `S9: não encontrado`. Use `fetchone()`.",
                     [(["S2", "S9", "S5", "fim"], "S2: Rio Azul, 95 L\nS9: não encontrado\nS5: Fazenda Sol, 235 L")],
                     ["linha = con.execute(\"SELECT cliente, litros FROM leituras WHERE sensor = ?\", (codigo,)).fetchone()",
                      "if linha is None: avisa; senão, cliente, litros = linha."],
                     LEITURAS + '''
while True:
    codigo = input("Sensor (ou fim)? ")
    if codigo == "fim":
        break
    linha = con.execute("SELECT cliente, litros FROM leituras WHERE sensor = ?", (codigo,)).fetchone()
    if linha is None:
        print(f"{codigo}: não encontrado")
    else:
        cliente, litros = linha
        print(f"{codigo}: {cliente}, {litros} L")
''', inicial=LEITURAS, deve=[r"fetchone\("]),
    },
    {
        "id": "16.5", "bloco": 16, "titulo": "Contas no banco: COUNT, SUM e AVG",
        "termos": ["aggregate", "COUNT", "SUM", "AVG"],
        "video": [],
        "cartao": "O SQL também ==calcula sobre várias linhas==: `COUNT(*)` conta, `SUM(litros)` soma, `AVG(litros)` tira a média, `MIN` e `MAX` acham os extremos. O resultado é **uma linha só**, então use `fetchone()`. Com `WHERE`, a conta vale só para as linhas filtradas. !!Sem nenhuma linha, SUM e AVG dão None!!.",
        "exemplo": C(LEITURAS + '''
n, total, media = con.execute("SELECT COUNT(*), SUM(litros), AVG(litros) FROM leituras").fetchone()
print(n, total, media)
menor, maior = con.execute("SELECT MIN(litros), MAX(litros) FROM leituras").fetchone()
print(f"De {menor} a {maior} L")
(media_rio,) = con.execute("SELECT AVG(litros) AS media FROM leituras WHERE cliente = ?", ("Rio Azul",)).fetchone()
print(f"Média do Rio Azul: {media_rio:.1f} L")
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (litros INTEGER)")
con.executemany("INSERT INTO t VALUES (?)", [(120,), (95,), (300,)])
print(con.execute("SELECT COUNT(*), SUM(litros) FROM t").fetchone())
''', ["(3, 515)", "[(3, 515)]", "3 515", "(515, 3)"], 0,
            "As duas contas vêm ==numa tupla só, na ordem do SELECT==: primeiro COUNT, depois SUM."),
        "investigar": P(ABRIR + '''
con.execute("CREATE TABLE t (cliente TEXT, litros INTEGER)")
con.execute("INSERT INTO t VALUES (?, ?)", ("AgroVale", 120))
print(con.execute("SELECT SUM(litros) FROM t WHERE cliente = ?", ("Ninguém",)).fetchone())
''', ["(None,)", "(0,)", "None", "Dá erro"], 0,
            "Sem linhas, SUM devolve NULL, que no Python vira None. A linha existe: é ==uma tupla com None dentro==. Para mostrar 0, use `total or 0`."),
        "exercicio": E("Mostre o resumo da tabela com uma consulta só: `Leituras: 5`, `Total: 830 L`, `Média: 166.0 L`, `Maior: 300 L` e `Menor: 80 L` (uma informação por linha).",
                       [([], "Leituras: 5\nTotal: 830 L\nMédia: 166.0 L\nMaior: 300 L\nMenor: 80 L")],
                       ["SELECT COUNT(*), SUM(litros), AVG(litros), MAX(litros), MIN(litros) FROM leituras, e desempacote o fetchone() em 5 variáveis.",
                        "A média sai com f\"{media:.1f}\"."],
                       LEITURAS + '''
n, total, media, maior, menor = con.execute(
    "SELECT COUNT(*), SUM(litros), AVG(litros), MAX(litros), MIN(litros) FROM leituras").fetchone()
print("Leituras:", n)
print(f"Total: {total} L")
print(f"Média: {media:.1f} L")
print(f"Maior: {maior} L")
print(f"Menor: {menor} L")
''', inicial=LEITURAS, deve=[r"COUNT", r"SUM", r"AVG"]),
        "desafio": E("Pergunte um cliente e mostre `Rio Azul: 2 leitura(s), 395 L no total`. Um cliente sem leituras mostra `Ninguém: 0 leitura(s), 0 L no total`.",
                     [(["Rio Azul"], "Rio Azul: 2 leitura(s), 395 L no total"), (["Ninguém"], "Ninguém: 0 leitura(s), 0 L no total")],
                     ["SELECT COUNT(*), SUM(litros) ... WHERE cliente = ?. COUNT dá 0 sozinho; SUM dá None.",
                      "total = total or 0 troca o None por 0."],
                     LEITURAS + '''
cliente = input("Cliente? ")
n, total = con.execute("SELECT COUNT(*), SUM(litros) FROM leituras WHERE cliente = ?", (cliente,)).fetchone()
total = total or 0
print(f"{cliente}: {n} leitura(s), {total} L no total")
''', inicial=LEITURAS, deve=[r"COUNT", r"SUM", r"\?"]),
    },
    {
        "id": "16.6", "bloco": 16, "titulo": "Totais por grupo: GROUP BY",
        "termos": ["GROUP BY", "HAVING", "pivot table"],
        "video": [],
        "cartao": "`GROUP BY cliente` junta as linhas ==de cada cliente num grupo só==, e as contas valem por grupo: é a **tabela dinâmica** do Excel numa linha de SQL. No SELECT, peça a coluna do grupo e as contas. `HAVING` filtra **depois** de agrupar, por exemplo `HAVING SUM(litros) > 200`.",
        "exemplo": C(LEITURAS + '''
for cliente, n, total in con.execute(
        "SELECT cliente, COUNT(*), SUM(litros) FROM leituras GROUP BY cliente ORDER BY cliente"):
    print(f"{cliente}: {n} leitura(s), {total} L")
print(con.execute("SELECT cliente FROM leituras GROUP BY cliente HAVING SUM(litros) > 300").fetchall())
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO t VALUES (?, ?)", [("A", 10), ("B", 5), ("A", 20)])
print(con.execute("SELECT cliente, SUM(litros) FROM t GROUP BY cliente ORDER BY cliente").fetchall())
''', ["[('A', 30), ('B', 5)]", "[('A', 10), ('B', 5), ('A', 20)]", "[('A', 30)]", "[(35,)]"], 0,
            "As duas linhas do A viram ==um grupo só, com a soma 30==. O B fica sozinho no grupo dele."),
        "investigar": P(None, [
            "HAVING SUM(litros) > 200, depois do GROUP BY",
            "WHERE SUM(litros) > 200, antes do GROUP BY",
            "ORDER BY SUM(litros) > 200",
            "LIMIT 200"], 0,
            "WHERE filtra ==linha por linha, antes== de agrupar, quando o total ainda não existe. HAVING filtra os grupos prontos.",
            confere=False, pergunta="Para mostrar só os clientes que gastaram mais de 200 L no total, onde vai a condição?"),
        "exercicio": E("Mostre, por cliente e em ordem alfabética, a quantidade de leituras e o total: `AgroVale | leituras: 2 | total: 200 L`.",
                       [([], "AgroVale | leituras: 2 | total: 200 L\nFazenda Sol | leituras: 1 | total: 235 L\nRio Azul | leituras: 2 | total: 395 L")],
                       ["SELECT cliente, COUNT(*), SUM(litros) FROM leituras GROUP BY cliente ORDER BY cliente",
                        "O for desempacota três valores: cliente, n, total."],
                       LEITURAS + '''
linhas = con.execute("SELECT cliente, COUNT(*), SUM(litros) FROM leituras GROUP BY cliente ORDER BY cliente").fetchall()
for cliente, n, total in linhas:
    print(f"{cliente} | leituras: {n} | total: {total} L")
''', inicial=LEITURAS, deve=[r"GROUP BY"]),
        "desafio": E("Pergunte um valor e mostre só os clientes com **média** acima dele, da maior média para a menor: `Fazenda Sol: média 235.0 L`. Se nenhum passar, `Nenhum cliente acima de 300 L`.",
                     [(["150"], "Fazenda Sol: média 235.0 L\nRio Azul: média 197.5 L"),
                      (["90"], "Fazenda Sol: média 235.0 L\nRio Azul: média 197.5 L\nAgroVale: média 100.0 L"),
                      (["300"], "Nenhum cliente acima de 300 L")],
                     ["GROUP BY cliente HAVING AVG(litros) > ? ORDER BY AVG(litros) DESC",
                      "A média sai com f\"{media:.1f}\"; o valor digitado vira número com float()."],
                     LEITURAS + '''
limite = float(input("Média mínima? "))
linhas = con.execute(
    "SELECT cliente, AVG(litros) FROM leituras GROUP BY cliente HAVING AVG(litros) > ? ORDER BY AVG(litros) DESC",
    (limite,)).fetchall()
if not linhas:
    print(f"Nenhum cliente acima de {limite:.0f} L")
for cliente, media in linhas:
    print(f"{cliente}: média {media:.1f} L")
''', inicial=LEITURAS, deve=[r"GROUP BY", r"HAVING"]),
    },
    {
        "id": "16.7", "bloco": 16, "titulo": "Juntar tabelas com JOIN",
        "termos": ["JOIN", "foreign key", "relational"],
        "video": [],
        "cartao": "Bancos guardam cada coisa ==numa tabela só==: clientes numa, leituras noutra, ligadas por um código. `JOIN` junta as duas na consulta: `FROM leituras JOIN clientes ON leituras.cliente_id = clientes.id`. Use `tabela.coluna` quando o nome existe nas duas. !!Linha sem par na outra tabela some do resultado!!.",
        "exemplo": C(DUAS_TABELAS + '''
consulta = """
SELECT clientes.nome, leituras.sensor, leituras.litros
FROM leituras JOIN clientes ON leituras.cliente_id = clientes.id
ORDER BY leituras.sensor
"""
for nome, sensor, litros in con.execute(consulta):
    print(sensor, nome, litros)
print("O S6 (cliente 9) sumiu: não existe cliente 9.")
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE a (codigo TEXT)")
con.execute("CREATE TABLE b (codigo TEXT, litros INTEGER)")
con.executemany("INSERT INTO a VALUES (?)", [("S1",), ("S2",)])
con.executemany("INSERT INTO b VALUES (?, ?)", [("S1", 10), ("S2", 20), ("S9", 30)])
print(con.execute("SELECT COUNT(*) FROM b JOIN a ON b.codigo = a.codigo").fetchone()[0])
''', ["2", "3", "5", "Dá erro"], 0,
            "O S9 não tem par na tabela a, então ==fica de fora do JOIN==. Sobram S1 e S2."),
        "investigar": P(ABRIR + '''
con.execute("CREATE TABLE a (codigo TEXT)")
con.execute("CREATE TABLE b (codigo TEXT)")
print(con.execute("SELECT codigo FROM a JOIN b ON a.codigo = b.codigo").fetchall())
''', ["Dá OperationalError", "[]", "Mostra duas colunas codigo", "Dá NameError"], 0,
            "As duas tabelas têm `codigo`, e o SQLite não sabe ==de qual delas você quer== (ambiguous column name). Escreva `a.codigo`.",
            erro="OperationalError"),
        "exercicio": E("Com as tabelas `clientes (id, nome, cidade)` e `leituras (sensor, cliente_id, litros)` do editor, mostre o total de cada cliente em ordem alfabética: `AgroVale: 200 L`.",
                       [([], "AgroVale: 200 L\nFazenda Sol: 235 L\nRio Azul: 395 L")],
                       ["FROM leituras JOIN clientes ON leituras.cliente_id = clientes.id",
                        "Depois do JOIN, é um GROUP BY clientes.nome ORDER BY clientes.nome com SUM(leituras.litros)."],
                       DUAS_TABELAS + '''
consulta = """
SELECT clientes.nome, SUM(leituras.litros)
FROM leituras JOIN clientes ON leituras.cliente_id = clientes.id
GROUP BY clientes.nome
ORDER BY clientes.nome
"""
for nome, total in con.execute(consulta):
    print(f"{nome}: {total} L")
''', inicial=DUAS_TABELAS, deve=[r"JOIN", r"ON"]),
        "desafio": E("Pergunte uma cidade e mostre as leituras dos clientes de lá, em ordem de sensor: `AgroVale - S1: 120 L`. Se não houver nenhuma, `Nenhuma leitura em Tatuí`.",
                     [(["Sorocaba"], "AgroVale - S1: 120 L\nAgroVale - S4: 80 L\nFazenda Sol - S5: 235 L"),
                      (["Itu"], "Rio Azul - S2: 95 L\nRio Azul - S3: 300 L"),
                      (["Tatuí"], "Nenhuma leitura em Tatuí")],
                     ["O JOIN é o mesmo do exercício; o filtro é WHERE clientes.cidade = ?.",
                      "ORDER BY leituras.sensor no fim da consulta."],
                     DUAS_TABELAS + '''
cidade = input("Cidade? ")
consulta = """
SELECT clientes.nome, leituras.sensor, leituras.litros
FROM leituras JOIN clientes ON leituras.cliente_id = clientes.id
WHERE clientes.cidade = ?
ORDER BY leituras.sensor
"""
linhas = con.execute(consulta, (cidade,)).fetchall()
if not linhas:
    print("Nenhuma leitura em", cidade)
for nome, sensor, litros in linhas:
    print(f"{nome} - {sensor}: {litros} L")
''', inicial=DUAS_TABELAS, deve=[r"JOIN", r"\?"]),
    },
    {
        "id": "16.8", "bloco": 16, "titulo": "Mudar e apagar: UPDATE, DELETE e commit",
        "termos": ["UPDATE", "DELETE", "commit", "transaction"],
        "video": [],
        "cartao": "`UPDATE leituras SET litros = ? WHERE sensor = ?` muda linhas e `DELETE FROM leituras WHERE litros < 0` apaga. !!Sem WHERE, muda ou apaga a tabela inteira!!. `cur.rowcount` diz quantas linhas mudaram. As mudanças ficam pendentes até `con.commit()`: ==sem commit, fechar o programa desfaz tudo==.",
        "exemplo": C(LEITURAS + '''
cur = con.execute("UPDATE leituras SET litros = ? WHERE sensor = ?", (100, "S2"))
print("Corrigidas:", cur.rowcount)
cur = con.execute("DELETE FROM leituras WHERE cliente = ?", ("AgroVale",))
print("Apagadas:", cur.rowcount)
con.commit()
print(con.execute("SELECT sensor, litros FROM leituras").fetchall())
'''),
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (sensor TEXT)")
con.executemany("INSERT INTO t VALUES (?)", [("S1",), ("S2",), ("S3",)])
cur = con.execute("DELETE FROM t")
print(cur.rowcount)
print(con.execute("SELECT COUNT(*) FROM t").fetchone()[0])
''', ["3\n0", "0\n3", "1\n2", "Dá erro"], 0,
            "Sem WHERE, o DELETE ==apaga todas as linhas== (rowcount 3) e a tabela fica vazia. O SQLite não pergunta se você tem certeza."),
        "investigar": P(ABRIR + '''
con.execute("CREATE TABLE t (sensor TEXT)")
con.execute("INSERT INTO t VALUES (?)", ("S1",))
con.commit()
con.execute("INSERT INTO t VALUES (?)", ("S2",))
con.rollback()
print(con.execute("SELECT COUNT(*) FROM t").fetchone()[0])
''', ["1", "2", "0", "Dá erro"], 0,
            "`rollback()` desfaz o que veio ==depois do último commit==: o S2 some, o S1 fica. É o que acontece se o programa fecha sem commit."),
        "exercicio": E("O sensor S2 foi lido errado: pergunte o valor certo e corrija com UPDATE. Depois apague as leituras negativas com DELETE e faça o commit. Mostre `S2 corrigido: 1 linha`, `Negativas apagadas: 2` e as leituras que sobraram, como `S1: 120 L`.",
                       [(["95"], "S2 corrigido: 1 linha\nNegativas apagadas: 2\nS1: 120 L\nS2: 95 L\nS4: 80 L")],
                       ["cur = con.execute(\"UPDATE leituras SET litros = ? WHERE sensor = ?\", (novo, \"S2\")) e depois cur.rowcount.",
                        "DELETE FROM leituras WHERE litros < 0 apaga as duas negativas; não esqueça con.commit()."],
                       ABRIR + '''
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 9999), ("S3", -5), ("S4", 80), ("S5", -1)])
novo = int(input("Valor certo do S2? "))
cur = con.execute("UPDATE leituras SET litros = ? WHERE sensor = ?", (novo, "S2"))
print(f"S2 corrigido: {cur.rowcount} linha")
cur = con.execute("DELETE FROM leituras WHERE litros < 0")
print("Negativas apagadas:", cur.rowcount)
con.commit()
for sensor, litros in con.execute("SELECT * FROM leituras"):
    print(f"{sensor}: {litros} L")
''', inicial=ABRIR + '\ncon.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")\ncon.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 9999), ("S3", -5), ("S4", 80), ("S5", -1)])',
                       deve=[r"UPDATE", r"DELETE", r"commit\("]),
        "desafio": E("Leia comandos até `fim`: `zerar S1` (UPDATE para 0) e `apagar S3` (DELETE). Para cada um, mostre `zerar S1: 1 linha(s)` (0 se o sensor não existir). No fim, faça o commit e mostre `Total final: 410 L`.",
                     [(["zerar S1", "apagar S3", "apagar S9", "fim"], "zerar S1: 1 linha(s)\napagar S3: 1 linha(s)\napagar S9: 0 linha(s)\nTotal final: 410 L")],
                     ["acao, sensor = comando.split(); um if para zerar e outro para apagar, cada um com seu execute.",
                      "SELECT SUM(litros) no fim, com fetchone()[0]."],
                     LEITURAS + '''
while True:
    comando = input("Comando (ou fim)? ")
    if comando == "fim":
        break
    acao, sensor = comando.split()
    if acao == "zerar":
        cur = con.execute("UPDATE leituras SET litros = 0 WHERE sensor = ?", (sensor,))
    else:
        cur = con.execute("DELETE FROM leituras WHERE sensor = ?", (sensor,))
    print(f"{comando}: {cur.rowcount} linha(s)")
con.commit()
total = con.execute("SELECT SUM(litros) FROM leituras").fetchone()[0]
print(f"Total final: {total} L")
''', inicial=LEITURAS, deve=[r"UPDATE", r"DELETE", r"rowcount", r"commit\("]),
    },
    {
        "id": "16.9", "bloco": 16, "titulo": "Do CSV para o banco (e de volta)",
        "termos": ["import", "primary key", "data pipeline"],
        "video": [],
        "cartao": "Um fluxo comum nas vagas: ==ler um CSV, limpar, gravar no banco e consultar==. Uma coluna `PRIMARY KEY` não aceita repetidos: gravar o mesmo código duas vezes dá `sqlite3.IntegrityError`, que se pega com try/except. Para importar, `csv.DictReader` e um INSERT com `?` dentro do for bastam.",
        "exemplo": C('''
import csv
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (codigo TEXT PRIMARY KEY, nome TEXT, cidade TEXT)")
repetidos = 0
with open("clientes.csv", encoding="utf-8") as arquivo:
    for linha in csv.DictReader(arquivo):
        try:
            con.execute("INSERT INTO clientes VALUES (?, ?, ?)", (linha["codigo"], linha["nome"], linha["cidade"]))
        except sqlite3.IntegrityError:
            repetidos += 1
con.commit()
print(con.execute("SELECT * FROM clientes").fetchall())
print("Repetidos pulados:", repetidos)
'''),
        "exemplo_arquivos": {"clientes.csv": "codigo,nome,cidade\nC1,AgroVale,Sorocaba\nC2,Rio Azul,Itu\nC1,AgroVale,Sorocaba\n"},
        "prever": P(ABRIR + '''
con.execute("CREATE TABLE t (codigo TEXT PRIMARY KEY)")
con.execute("INSERT INTO t VALUES (?)", ("C1",))
con.execute("INSERT INTO t VALUES (?)", ("C1",))
print("gravou as duas")
''', ["Dá IntegrityError", "gravou as duas", "Grava uma e mostra gravou as duas", "Dá ValueError"], 0,
            "PRIMARY KEY é ==a identidade da linha==: o segundo C1 quebra a regra e o SQLite recusa com IntegrityError.",
            erro="IntegrityError"),
        "investigar": P(ABRIR + '''
con.execute("CREATE TABLE t (codigo TEXT PRIMARY KEY)")
for codigo in ["C1", "C2", "C1", "C3", "C2"]:
    try:
        con.execute("INSERT INTO t VALUES (?)", (codigo,))
    except sqlite3.IntegrityError:
        print("repetido:", codigo)
print(con.execute("SELECT COUNT(*) FROM t").fetchone()[0])
''', ["repetido: C1\nrepetido: C2\n3", "repetido: C1\nrepetido: C2\n5", "3", "Dá IntegrityError"], 0,
            "Cada repetido cai no except e ==o laço continua==. Ficam 3 códigos únicos na tabela."),
        "exercicio": E("Importe o `leituras.csv` para a tabela `leituras` (sensor TEXT PRIMARY KEY, cliente TEXT, litros INTEGER): tire os espaços dos textos, pule a linha sem litros e conte os repetidos com try/except. Mostre `Importadas: 3`, `Sem litros: 1`, `Repetidas: 1` e o total por cliente em ordem alfabética: `AgroVale: 200 L`.",
                       [([], "Importadas: 3\nSem litros: 1\nRepetidas: 1\nAgroVale: 200 L\nRio Azul: 300 L")],
                       ["Para cada linha do DictReader: litros = linha[\"litros\"].strip(); se for vazio, conte e continue.",
                        "O INSERT vai no try; except sqlite3.IntegrityError conta o repetido. O total é um GROUP BY cliente."],
                       '''
import csv
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT PRIMARY KEY, cliente TEXT, litros INTEGER)")
importadas = sem_litros = repetidas = 0
with open("leituras.csv", encoding="utf-8") as arquivo:
    for linha in csv.DictReader(arquivo):
        litros = linha["litros"].strip()
        if litros == "":
            sem_litros += 1
            continue
        try:
            con.execute("INSERT INTO leituras VALUES (?, ?, ?)",
                        (linha["sensor"].strip(), linha["cliente"].strip(), int(litros)))
            importadas += 1
        except sqlite3.IntegrityError:
            repetidas += 1
con.commit()
print("Importadas:", importadas)
print("Sem litros:", sem_litros)
print("Repetidas:", repetidas)
for cliente, total in con.execute("SELECT cliente, SUM(litros) FROM leituras GROUP BY cliente ORDER BY cliente"):
    print(f"{cliente}: {total} L")
''', inicial='import csv\nimport sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE leituras (sensor TEXT PRIMARY KEY, cliente TEXT, litros INTEGER)")',
                       deve=[r"PRIMARY KEY", r"IntegrityError", r"GROUP BY"],
                       arquivos={"leituras.csv": "sensor,cliente,litros\nS1, AgroVale ,120\nS2,Rio Azul,\nS3,Rio Azul,300\nS1,AgroVale,120\nS4,AgroVale,80\n"}),
        "desafio": E("Agora o caminho de volta: grave o `resumo.csv` com o cabeçalho `cliente,total` e uma linha por cliente (GROUP BY, em ordem alfabética). Depois abra o arquivo e mostre o conteúdo dele.",
                     [([], "cliente,total\nAgroVale,200\nFazenda Sol,235\nRio Azul,395")],
                     ["with open(\"resumo.csv\", \"w\", newline=\"\", encoding=\"utf-8\") as f: e escritor = csv.writer(f).",
                      "writerow([\"cliente\", \"total\"]) e depois um writerow por linha da consulta. Para mostrar, abra de novo e print(f.read())."],
                     LEITURAS + '''
import csv

linhas = con.execute("SELECT cliente, SUM(litros) FROM leituras GROUP BY cliente ORDER BY cliente").fetchall()
with open("resumo.csv", "w", newline="", encoding="utf-8") as f:
    escritor = csv.writer(f)
    escritor.writerow(["cliente", "total"])
    for linha in linhas:
        escritor.writerow(linha)
with open("resumo.csv", encoding="utf-8") as f:
    print(f.read())
''', inicial=LEITURAS, deve=[r"GROUP BY", r"writerow"]),
    },
]

TESTE = [
    P(ABRIR + '\ncon.execute("CREATE TABLE t (sensor TEXT)")\ncon.execute("INSERT INTO t VALUES (?)", ("S1"))\nprint("gravou")',
      ["Dá ProgrammingError", "gravou", "Dá NameError", "Nada aparece"], 0,
      "Sem vírgula, `(\"S1\")` é um texto de 2 letras: 2 valores para 1 interrogação.", erro="ProgrammingError", conceito="16.2"),
    P(ABRIR + '\ncon.execute("CREATE TABLE t (litros INTEGER)")\ncon.executemany("INSERT INTO t VALUES (?)", [(50,), (100,), (150,)])\nprint(len(con.execute("SELECT * FROM t WHERE litros >= 100").fetchall()))',
      ["2", "1", "3", "[(100,), (150,)]"], 0, "100 e 150 passam no >=.", conceito="16.3"),
    P(ABRIR + '\ncon.execute("CREATE TABLE t (s TEXT, litros INTEGER)")\ncon.executemany("INSERT INTO t VALUES (?, ?)", [("A", 5), ("B", 9), ("C", 7)])\nprint(con.execute("SELECT s FROM t ORDER BY litros DESC LIMIT 2").fetchall())',
      ["[('B',), ('C',)]", "[('A',), ('C',)]", "[('B',)]", "[('C',), ('B',)]"], 0, "Do maior para o menor, os 2 primeiros.", conceito="16.4"),
    P(ABRIR + '\ncon.execute("CREATE TABLE t (c TEXT)")\ncon.executemany("INSERT INTO t VALUES (?)", [("x",), ("y",), ("x",)])\nprint(con.execute("SELECT c, COUNT(*) FROM t GROUP BY c ORDER BY c").fetchall())',
      ["[('x', 2), ('y', 1)]", "[('x', 1), ('y', 1), ('x', 1)]", "[(3,)]", "[('x', 2)]"], 0, "Um grupo por valor de c.", conceito="16.6"),
    P(ABRIR + '\ncon.execute("CREATE TABLE t (s TEXT, litros INTEGER)")\ncon.execute("INSERT INTO t VALUES (?, ?)", ("S1", 10))\ncur = con.execute("UPDATE t SET litros = 0 WHERE s = ?", ("S9",))\nprint(cur.rowcount)',
      ["0", "1", "Dá erro", "None"], 0, "Nenhuma linha tem S9: nada muda, e não é erro.", conceito="16.8"),
]

LEITURAS_CSV = '''data,sensor,cliente,litros
2026-12-01,S1,AgroVale,120.5
2026-12-01,S2,Rio Azul,95
2026-12-01,S3,Rio Azul,abc
2026-12-02,S1,AgroVale,130
2026-12-02,S2, Rio Azul ,-4
2026-12-02,S4,Fazenda Sol,235
2026-12-03,S3,Rio Azul,300
'''

PROJETO = {
    "id": "p16", "bloco": 16, "pasta": "projeto-16-banco-sensores", "arquivo": "sensores.py",
    "titulo": "Banco de leituras dos sensores (projeto de portfólio)",
    "resumo": "O fluxo de um analista de dados júnior: importar um CSV sujo para um banco SQLite de verdade e responder perguntas com SQL.",
    "conceitos": ["sqlite3", "importar CSV", "GROUP BY", "consultas com ?"],
    "arquivos": {"leituras.csv": LEITURAS_CSV},
    "pedido": [
        "Crie o banco `sensores.db` com a tabela `leituras (data, sensor, cliente, litros REAL)`. Comece com `DROP TABLE IF EXISTS leituras`, para o programa poder rodar de novo sem duplicar nada.",
        "Importe o `leituras.csv`: tire os espaços, recuse litros que não são número ou são negativos e mostre `Importadas: 5, recusadas: 2`. Faça o commit.",
        "Depois, leia comandos até `fim`: `resumo` (total e leituras por cliente), `cliente Rio Azul` (total e média), `top` (os 3 sensores que mais gastaram). Outro texto mostra `Comando desconhecido: xyz`.",
        "Use `?` em toda consulta que recebe um valor digitado.",
    ],
    "modelo_saida": C('''
Importadas: 5, recusadas: 2
AgroVale: 250.5 L em 2 leitura(s)
Fazenda Sol: 235.0 L em 1 leitura(s)
Rio Azul: 395.0 L em 2 leitura(s)
1. S3: 300.0 L
2. S1: 250.5 L
3. S4: 235.0 L
Rio Azul: total 395.0 L, média 197.5 L
'''),
    "extra": C('''
1. Rode o programa duas vezes: o `sensores.db` é recriado e os números não dobram (é o `DROP TABLE IF EXISTS`).
2. Olhe dentro do banco: no VS Code, instale a extensão **SQLite Viewer** e clique no `sensores.db`.
3. Treine SQL direto no banco, sem input. Crie um arquivo `consultas.py` com perguntas novas, por exemplo o total por dia:
```
SELECT data, SUM(litros) FROM leituras GROUP BY data ORDER BY data
```
4. Guarde no Git sem o banco (ele é gerado pelo programa):
```
git init
"sensores.db`n.venv/" | Out-File -Encoding utf8 .gitignore
git add .
git commit -m "Banco de leituras com SQLite"
```
5. No README em inglês, explique o fluxo (CSV -> limpeza -> SQLite -> relatórios): é exatamente o que vagas de Data/Ops Analyst pedem.
'''),
    "inicial": C('''
# Projeto 16: Banco de leituras dos sensores
# Mapa 5Qs
# ENTRADA: leituras.csv e comandos digitados até fim
# FAZER: importar o CSV para o SQLite e responder consultas
# RESTRIÇÕES: recusar litros inválidos ou negativos; consultas com ?; poder rodar de novo
# RESULTADO: as linhas do LEIAME.md
# PASSOS:
# 1. con = sqlite3.connect("sensores.db"); DROP TABLE IF EXISTS; CREATE TABLE
# 2. Ler o CSV com DictReader, limpar e gravar (contando importadas e recusadas); commit
# 3. Funções resumo(con), cliente(con, nome), top(con)
# 4. Laço de comandos até fim; no fim, con.close()

'''),
    "solucao": C('''
import csv
import sqlite3


def importar(con, caminho):
    con.execute("DROP TABLE IF EXISTS leituras")
    con.execute("CREATE TABLE leituras (data TEXT, sensor TEXT, cliente TEXT, litros REAL)")
    importadas = recusadas = 0
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            try:
                litros = float(linha["litros"].strip())
            except ValueError:
                recusadas += 1
                continue
            if litros < 0:
                recusadas += 1
                continue
            con.execute("INSERT INTO leituras VALUES (?, ?, ?, ?)",
                        (linha["data"].strip(), linha["sensor"].strip(), linha["cliente"].strip(), litros))
            importadas += 1
    con.commit()
    return importadas, recusadas


def resumo(con):
    consulta = "SELECT cliente, SUM(litros), COUNT(*) FROM leituras GROUP BY cliente ORDER BY cliente"
    for cliente, total, n in con.execute(consulta):
        print(f"{cliente}: {total:.1f} L em {n} leitura(s)")


def cliente(con, nome):
    n, total, media = con.execute(
        "SELECT COUNT(*), SUM(litros), AVG(litros) FROM leituras WHERE cliente = ?", (nome,)).fetchone()
    if n == 0:
        print("Sem leituras para", nome)
    else:
        print(f"{nome}: total {total:.1f} L, média {media:.1f} L")


def top(con):
    consulta = "SELECT sensor, SUM(litros) AS total FROM leituras GROUP BY sensor ORDER BY total DESC LIMIT 3"
    for posicao, (sensor, total) in enumerate(con.execute(consulta), 1):
        print(f"{posicao}. {sensor}: {total:.1f} L")


def main():
    con = sqlite3.connect("sensores.db")
    importadas, recusadas = importar(con, "leituras.csv")
    print(f"Importadas: {importadas}, recusadas: {recusadas}")
    while True:
        comando = input("Comando (resumo, cliente NOME, top ou fim)? ").strip()
        if comando == "fim":
            break
        if comando == "resumo":
            resumo(con)
        elif comando == "top":
            top(con)
        elif comando.startswith("cliente "):
            cliente(con, comando[len("cliente "):])
        else:
            print("Comando desconhecido:", comando)
    con.close()


if __name__ == "__main__":
    main()
'''),
    "casos": [
        {"entradas": ["resumo", "top", "cliente Rio Azul", "fim"], "esperado": [
            "Importadas: 5, recusadas: 2", "AgroVale: 250.5 L em 2 leitura(s)", "Fazenda Sol: 235.0 L em 1 leitura(s)",
            "Rio Azul: 395.0 L em 2 leitura(s)", "1. S3: 300.0 L", "2. S1: 250.5 L", "3. S4: 235.0 L",
            "Rio Azul: total 395.0 L, média 197.5 L"]},
        {"entradas": ["cliente Ninguém", "xyz", "fim"], "esperado": [
            "Importadas: 5, recusadas: 2", "Sem leituras para Ninguém", "Comando desconhecido: xyz"]},
    ],
}

VAGAS_CSV = '''id,titulo,idioma,salario_usd
1,Technical Support Engineer,inglês,2500
2,Data Analyst Jr,inglês,1800
3,AI Code Reviewer,português,3000
4,Customer Success,espanhol,2000
2,Data Analyst Jr,inglês,1800
5,Python Trainer,português,
'''

CONSUMO = ABRIR + '''
con.execute("CREATE TABLE consumo (mes TEXT, cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO consumo VALUES (?, ?, ?)", [
    ("2026-10", "AgroVale", 120), ("2026-10", "Rio Azul", 300),
    ("2026-11", "AgroVale", 150), ("2026-11", "Rio Azul", 90), ("2026-11", "Fazenda Sol", 200),
    ("2026-12", "Rio Azul", 310),
])'''

MINI = [
    M("m16-1", 16, 1, "Fila de chamados do suporte", "Todo time de suporte tem uma fila de chamados num banco. Aqui você monta a sua.", "16.4", E(
        "Leia chamados no formato `cliente;assunto` até `fim` e grave na tabela `chamados` com `?`. Depois mostre `Chamados: 3` e a fila em ordem alfabética de cliente: `AgroVale: Sensor offline`.",
        [(["Rio Azul;Fatura errada", "AgroVale;Sensor offline", "Fazenda Sol;Esqueci a senha", "fim"],
          "Chamados: 3\nAgroVale: Sensor offline\nFazenda Sol: Esqueci a senha\nRio Azul: Fatura errada")],
        ["cliente, assunto = texto.split(\";\") e um INSERT com (?, ?).", "SELECT * FROM chamados ORDER BY cliente; a quantidade é o len() da lista."],
        ABRIR + '''
con.execute("CREATE TABLE chamados (cliente TEXT, assunto TEXT)")
while True:
    texto = input("Chamado (ou fim)? ")
    if texto == "fim":
        break
    cliente, assunto = texto.split(";")
    con.execute("INSERT INTO chamados VALUES (?, ?)", (cliente, assunto))
fila = con.execute("SELECT cliente, assunto FROM chamados ORDER BY cliente").fetchall()
print("Chamados:", len(fila))
for cliente, assunto in fila:
    print(f"{cliente}: {assunto}")
''', inicial=ABRIR, deve=[r"\?", r"ORDER BY"], nao=[r"f[\"']INSERT"])),
    M("m16-2", 16, 2, "Relatório mensal de consumo", "O relatório que o gerente pede todo começo de mês, saindo direto do banco.", "16.6", E(
        "A tabela `consumo (mes, cliente, litros)` está no editor. Para cada mês, em ordem, mostre o total e o cliente que mais gastou: `2026-10: 420 L (maior: Rio Azul, 300 L)`. No fim, `Mês com mais consumo: 2026-11`.",
        [([], "2026-10: 420 L (maior: Rio Azul, 300 L)\n2026-11: 440 L (maior: Fazenda Sol, 200 L)\n2026-12: 310 L (maior: Rio Azul, 310 L)\nMês com mais consumo: 2026-11")],
        ["Uma consulta com GROUP BY mes ORDER BY mes dá os totais. Para o maior de cada mês: WHERE mes = ? ORDER BY litros DESC LIMIT 1.",
         "Guarde o mês campeão enquanto percorre os totais (ou faça outra consulta com ORDER BY SUM(litros) DESC LIMIT 1)."],
        CONSUMO + '''
campeao, maior_total = None, 0
for mes, total in con.execute("SELECT mes, SUM(litros) FROM consumo GROUP BY mes ORDER BY mes").fetchall():
    cliente, litros = con.execute(
        "SELECT cliente, litros FROM consumo WHERE mes = ? ORDER BY litros DESC LIMIT 1", (mes,)).fetchone()
    print(f"{mes}: {total} L (maior: {cliente}, {litros} L)")
    if total > maior_total:
        campeao, maior_total = mes, total
print("Mês com mais consumo:", campeao)
''', inicial=CONSUMO, deve=[r"GROUP BY", r"LIMIT 1"])),
    M("m16-3", 16, 3, "Caçador de vagas", "As vagas que você quer, filtradas como um analista faria: CSV sujo, banco, consulta com filtro e ranking.", "16.9", E(
        "Importe o `vagas.csv` para a tabela `vagas` (id INTEGER PRIMARY KEY, titulo, idioma, salario_usd INTEGER), pulando repetidas e vagas sem salário, e mostre `Importadas: 4 (repetidas: 1, sem salário: 1)`. Depois pergunte o idioma e o salário mínimo e mostre as vagas, da que paga mais para a que paga menos: `US$ 2500 - Technical Support Engineer`. No fim, `Vagas: 1`.",
        [(["inglês", "2000"], "Importadas: 4 (repetidas: 1, sem salário: 1)\nUS$ 2500 - Technical Support Engineer\nVagas: 1"),
         (["inglês", "0"], "Importadas: 4 (repetidas: 1, sem salário: 1)\nUS$ 2500 - Technical Support Engineer\nUS$ 1800 - Data Analyst Jr\nVagas: 2"),
         (["alemão", "0"], "Importadas: 4 (repetidas: 1, sem salário: 1)\nVagas: 0")],
        ["Mesmo esquema do 16.9: strip(), if vazio: conta e continue, INSERT no try com except sqlite3.IntegrityError.",
         "WHERE idioma = ? AND salario_usd >= ? ORDER BY salario_usd DESC."],
        '''
import csv
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE vagas (id INTEGER PRIMARY KEY, titulo TEXT, idioma TEXT, salario_usd INTEGER)")
importadas = repetidas = sem_salario = 0
with open("vagas.csv", encoding="utf-8") as arquivo:
    for linha in csv.DictReader(arquivo):
        salario = linha["salario_usd"].strip()
        if salario == "":
            sem_salario += 1
            continue
        try:
            con.execute("INSERT INTO vagas VALUES (?, ?, ?, ?)",
                        (int(linha["id"]), linha["titulo"].strip(), linha["idioma"].strip(), int(salario)))
            importadas += 1
        except sqlite3.IntegrityError:
            repetidas += 1
con.commit()
print(f"Importadas: {importadas} (repetidas: {repetidas}, sem salário: {sem_salario})")
idioma = input("Idioma? ")
minimo = int(input("Salário mínimo em dólar? "))
achadas = con.execute(
    "SELECT titulo, salario_usd FROM vagas WHERE idioma = ? AND salario_usd >= ? ORDER BY salario_usd DESC",
    (idioma, minimo)).fetchall()
for titulo, salario in achadas:
    print(f"US$ {salario} - {titulo}")
print("Vagas:", len(achadas))
''', inicial='import csv\nimport sqlite3\n\ncon = sqlite3.connect(":memory:")',
        deve=[r"PRIMARY KEY", r"IntegrityError", r"\?"], arquivos={"vagas.csv": VAGAS_CSV})),
]

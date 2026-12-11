# Bloco 13: Arquivos e dados. Ler, percorrer, escrever, acrescentar, tratar arquivo
# que falta, CSV (reader/writer e Dict), JSON e uma automação completa.
# Os arquivos são "de mentira" (ficam na memória): cada exercício diz quais existem.
from base import C, E, M, P

BLOCO = {"id": 13, "titulo": "Arquivos e dados",
         "resumo": "Ler e gravar arquivos de texto, planilhas CSV e JSON: a base de toda automação de escritório e de análise de dados."}

LEITURAS_TXT = "120\n95\n130\n"
CLIENTES_CSV = 'nome,cidade,consumo\nAgroVale,Sorocaba,320\n"Sítio Sol, Ltda",Itu,150\nRio Azul,Itu,480\n'
CONFIG_JSON = '{"empresa": "Demo", "limite": 500, "alertas": true, "sensores": ["S1", "S2"]}'

DEGRAUS = [
    {
        "id": "13.1", "bloco": 13, "titulo": "Abrir e ler um arquivo",
        "termos": ["file", "open", "read"],
        "video": [(1, 13477, "Directories")],
        "cartao": "`f = open(\"leituras.txt\")` abre o arquivo para **ler** (o modo padrão, \"r\"). `f.read()` ==devolve o arquivo inteiro como um texto só==, e `f.close()` fecha. O nome é procurado na pasta onde o programa roda. No PC, use `encoding=\"utf-8\"` por causa dos acentos. Aqui no app, os arquivos são de mentira e aparecem embaixo do código, mas o código é o mesmo.",
        "exemplo": C('''
f = open("leituras.txt", encoding="utf-8")
texto = f.read()
f.close()
print(texto)
print("Caracteres:", len(texto))
print("Linhas:", texto.count("\\n"))
'''),
        "exemplo_arquivos": {"leituras.txt": LEITURAS_TXT},
        "prever": P('''
f = open("oi.txt")
t = f.read()
f.close()
print(t.split())
''', ["['Olá', 'mundo']", "Olá mundo", "['Olá\\nmundo']", "Dá FileNotFoundError"], 0,
            "O read traz tudo num texto só, com os \\n. O split() ==quebra nos espaços e nas quebras de linha==.", arquivos={"oi.txt": "Olá\nmundo\n"}),
        "investigar": P('''
f = open("nao_existe.txt")
print(f.read())
''', ["Dá FileNotFoundError", "Mostra um texto vazio", "Cria o arquivo", "None"], 0,
            "Ler um arquivo que não existe ==é erro==: FileNotFoundError. O modo de leitura nunca cria arquivo.", erro="FileNotFoundError"),
        "exercicio": E("O arquivo `cliente.txt` tem o nome de um cliente. Leia e mostre `Cliente: AgroVale` (sem a quebra de linha do fim).",
                       [([], "Cliente: AgroVale")],
                       ["f = open(\"cliente.txt\"), nome = f.read() e f.close().", "O strip() tira o \\n do fim."],
                       '''
f = open("cliente.txt", encoding="utf-8")
nome = f.read().strip()
f.close()
print("Cliente:", nome)
''', deve=[r"open\(", r"\.read\("], nao=[r"AgroVale"], arquivos={"cliente.txt": "AgroVale\n"}),
        "desafio": E("O arquivo `leituras.txt` tem uma leitura por linha. Leia tudo e mostre `Total: 345` e `Média: 115.0`.",
                     [([], "Total: 345\nMédia: 115.0")],
                     ["texto.split() quebra nas linhas e dá uma lista de textos.", "nums = [int(t) for t in texto.split()]"],
                     '''
f = open("leituras.txt", encoding="utf-8")
nums = [int(t) for t in f.read().split()]
f.close()
print("Total:", sum(nums))
print("Média:", sum(nums) / len(nums))
''', deve=[r"open\("], arquivos={"leituras.txt": LEITURAS_TXT}),
    },
    {
        "id": "13.2", "bloco": 13, "titulo": "Linha por linha",
        "termos": ["line", "iterate", "readlines"],
        "video": [],
        "cartao": "`for linha in f:` percorre o arquivo ==uma linha por vez==, sem carregar tudo na memória. Cada linha vem com o `\\n` do fim: **use sempre** `linha.strip()`. `f.readlines()` devolve a lista de linhas, e `f.readline()` lê só a próxima (bom para pular o cabeçalho).",
        "exemplo": C('''
f = open("leituras.txt")
for linha in f:
    sensor, valor = linha.strip().split(";")
    print(f"{sensor} → {valor} L/h")
f.close()
'''),
        "exemplo_arquivos": {"leituras.txt": "S1;120\nS2;95\nS3;130\n"},
        "prever": P('''
f = open("a.txt")
print(f.readlines())
f.close()
''', ["['x\\n', 'y\\n']", "['x', 'y']", "x\ny", "['xy']"], 0,
            "readlines devolve a lista de linhas, ==cada uma com o seu \\n==.", arquivos={"a.txt": "x\ny\n"}),
        "investigar": P('''
f = open("a.txt")
for linha in f:
    print(linha)
f.close()
''', ["x\n\ny", "x\ny", "xy", "['x', 'y']"], 0,
            "A linha já traz um \\n, e o print ==põe outro==: aparece uma linha em branco entre elas. Por isso o strip().", arquivos={"a.txt": "x\ny\n"}),
        "exercicio": E("O arquivo `clientes.txt` tem um cliente por linha, com algumas linhas em branco. Mostre os clientes numerados, pulando as linhas vazias: `1. AgroVale`.",
                       [([], "1. AgroVale\n2. Rio Azul\n3. Sítio Sol")],
                       ["Percorra com for linha in f: e use nome = linha.strip().", "Só conte e mostre se nome não for vazio (if nome:)."],
                       '''
f = open("clientes.txt", encoding="utf-8")
n = 0
for linha in f:
    nome = linha.strip()
    if nome:
        n += 1
        print(f"{n}. {nome}")
f.close()
''', deve=[r"for \w+ in f\b"], arquivos={"clientes.txt": "AgroVale\n\nRio Azul\nSítio Sol\n\n"}),
        "desafio": E("O arquivo `leituras.txt` começa com um cabeçalho (`sensor;valor`). Pule-o com `readline()` e mostre os sensores acima de 100 (`S1: 120`) e, no fim, `Acima de 100: 2`.",
                     [([], "S1: 120\nS3: 130\nAcima de 100: 2")],
                     ["f.readline() logo depois de abrir consome a primeira linha.", "No for, sensor, valor = linha.strip().split(\";\")."],
                     '''
f = open("leituras.txt", encoding="utf-8")
f.readline()
n = 0
for linha in f:
    sensor, valor = linha.strip().split(";")
    if int(valor) > 100:
        print(f"{sensor}: {valor}")
        n += 1
f.close()
print("Acima de 100:", n)
''', deve=[r"readline\(\)"], arquivos={"leituras.txt": "sensor;valor\nS1;120\nS2;95\nS3;130\n"}),
    },
    {
        "id": "13.3", "bloco": 13, "titulo": "Escrever e o with",
        "termos": ["write", "with", "context manager"],
        "video": [],
        "cartao": "`open(\"relatorio.txt\", \"w\")` abre para **escrever**. !!Se o arquivo já existe, ele é apagado!!. `f.write(texto)` grava, **sem pôr \\n sozinho**. O jeito certo de abrir é `with open(...) as f:`: ==o arquivo fecha sozinho no fim do bloco==, mesmo se der erro. Daqui para a frente, sempre with.",
        "exemplo": C('''
with open("relatorio.txt", "w", encoding="utf-8") as f:
    f.write("Relatório do dia\\n")
    f.write("Total: 345 L\\n")

with open("relatorio.txt", encoding="utf-8") as f:
    print(f.read())
'''),
        "prever": P('''
with open("t.txt", "w") as f:
    f.write("a")
    f.write("b")
with open("t.txt") as f:
    print(f.read())
''', ["ab", "a\nb", "b", "a b"], 0,
            "write ==não pula linha sozinho==: as duas letras ficam grudadas."),
        "investigar": P('''
with open("log.txt", "w") as f:
    f.write("novo\\n")
with open("log.txt") as f:
    print(f.read())
''', ["novo", "antigo\nnovo", "antigo", "Dá erro"], 0,
            "O modo \"w\" ==começa o arquivo do zero==: o que havia antes some.", arquivos={"log.txt": "antigo\n"}),
        "exercicio": E("Pergunte 3 tarefas e grave cada uma numa linha do arquivo `tarefas.txt`. Depois, abra de novo, mostre o conteúdo e `3 tarefas salvas`.",
                       [(["ligar para AgroVale", "trocar sensor S7", "enviar relatório"], "ligar para AgroVale\ntrocar sensor S7\nenviar relatório\n3 tarefas salvas")],
                       ["with open(\"tarefas.txt\", \"w\") as f: e, dentro de um for de 3 voltas, f.write(tarefa + \"\\n\").",
                        "Num segundo with, leia com f.read() e mostre."],
                       '''
with open("tarefas.txt", "w", encoding="utf-8") as f:
    for i in range(3):
        f.write(input("Tarefa? ") + "\\n")
with open("tarefas.txt", encoding="utf-8") as f:
    print(f.read().strip())
print("3 tarefas salvas")
''', deve=[r"with open\(", r"[\"']w[\"']", r"\.write\("]),
        "desafio": E("Leia `leituras.txt` (uma leitura por linha) e grave em `alertas.txt` só as acima de 100, no formato `ALERTA: 130`. Depois mostre o conteúdo de `alertas.txt`.",
                     [([], "ALERTA: 120\nALERTA: 130")],
                     ["Leia a lista primeiro; depois abra alertas.txt com \"w\" e grave uma linha por alerta.", "f.write(f\"ALERTA: {v}\\n\")"],
                     '''
with open("leituras.txt", encoding="utf-8") as f:
    valores = [int(l) for l in f.read().split()]
with open("alertas.txt", "w", encoding="utf-8") as f:
    for v in valores:
        if v > 100:
            f.write(f"ALERTA: {v}\\n")
with open("alertas.txt", encoding="utf-8") as f:
    print(f.read())
''', deve=[r"with open\(\s*[\"']alertas\.txt[\"']\s*,\s*[\"']w[\"']"], arquivos={"leituras.txt": LEITURAS_TXT}),
    },
    {
        "id": "13.4", "bloco": 13, "titulo": "Acrescentar e print para arquivo",
        "termos": ["append mode", "log", "print file"],
        "video": [],
        "cartao": "O modo `\"a\"` (append) ==acrescenta no fim, sem apagar==: ideal para logs e históricos. `print(..., file=f)` escreve no arquivo **do mesmo jeito que o print** (com espaços e \\n automáticos). Resumo dos modos: `\"r\"` ler, `\"w\"` escrever do zero, `\"a\"` acrescentar.",
        "exemplo": C('''
with open("log.txt", "a", encoding="utf-8") as f:
    print("09:15", "S12", "vazão alta", file=f)
    print("09:20", "S12", "normalizou", file=f)
with open("log.txt", encoding="utf-8") as f:
    print(f.read())
'''),
        "exemplo_arquivos": {"log.txt": "08:00 sistema ligado\n"},
        "prever": P('''
with open("n.txt", "a") as f:
    f.write("2\\n")
with open("n.txt") as f:
    print(f.read())
''', ["1\n2", "2", "21", "1"], 0,
            "O \"a\" ==mantém o que havia== e escreve depois.", arquivos={"n.txt": "1\n"}),
        "investigar": P('''
with open("x.txt", "w") as f:
    print("a", "b", sep=";", file=f)
with open("x.txt") as f:
    print(f.read())
''', ["a;b", "a b", "ab", "a\nb"], 0,
            "Com file=, o print ==funciona igual, até o sep==. Só o destino muda."),
        "exercicio": E("O arquivo `log.txt` já tem um evento. Pergunte eventos até `fim` e acrescente cada um com `print(\"-\", evento, file=f)`. Depois mostre o log inteiro e `Linhas no log: 3`.",
                       [(["S7 sem sinal", "S7 voltou", "fim"], "- sistema ligado\n- S7 sem sinal\n- S7 voltou\nLinhas no log: 3")],
                       ["Abra com \"a\" antes do laço e use print(\"-\", evento, file=f) dentro dele.", "Para contar: len(f.readlines()) num with de leitura."],
                       '''
with open("log.txt", "a", encoding="utf-8") as f:
    while True:
        evento = input("Evento (ou fim)? ")
        if evento == "fim":
            break
        print("-", evento, file=f)
with open("log.txt", encoding="utf-8") as f:
    linhas = f.readlines()
print("".join(linhas).strip())
print("Linhas no log:", len(linhas))
''', deve=[r"[\"']a[\"']", r"file\s*=\s*f"], arquivos={"log.txt": "- sistema ligado\n"}),
        "desafio": E("O arquivo `execucoes.txt` guarda quantas vezes o programa já rodou. Leia o número, some 1, grave de volta e mostre `Esta é a execução 4`.",
                     [([], "Esta é a execução 4")],
                     ["Leia com int(f.read()).", "Grave com \"w\" e str(n) (o write só aceita texto)."],
                     '''
with open("execucoes.txt", encoding="utf-8") as f:
    n = int(f.read()) + 1
with open("execucoes.txt", "w", encoding="utf-8") as f:
    f.write(str(n))
print(f"Esta é a execução {n}")
''', deve=[r"[\"']w[\"']"], arquivos={"execucoes.txt": "3\n"}),
    },
    {
        "id": "13.5", "bloco": 13, "titulo": "Quando o arquivo falta ou vem com defeito",
        "termos": ["FileNotFoundError", "fallback", "robust"],
        "video": [],
        "cartao": "Abrir para leitura um arquivo que não existe dá ==FileNotFoundError==. Trate com try/except e um **plano B**: usar um valor padrão, criar o arquivo ou avisar com clareza. E arquivo que existe pode vir com **linhas com defeito**: um try por linha, para uma linha ruim não derrubar o resto.",
        "exemplo": C('''
def ler_limite(nome):
    try:
        with open(nome) as f:
            return int(f.read())
    except FileNotFoundError:
        print(f"Aviso: {nome} não existe, usando o padrão")
        return 500

print("Limite:", ler_limite("limite.txt"))
'''),
        "prever": P('''
try:
    with open("dados.txt") as f:
        print(f.read())
except FileNotFoundError:
    print("sem arquivo")
''', ["sem arquivo", "Dá FileNotFoundError", "Mostra vazio", "None"], 0,
            "O arquivo não está na lista: ==o except entra em cena== e o programa segue."),
        "investigar": P('''
total = 0
with open("v.txt") as f:
    for linha in f:
        try:
            total += int(linha)
        except ValueError:
            pass
print(total)
''', ["30", "Dá ValueError", "10", "0"], 0,
            "A linha \"abc\" falha, ==mas só ela==: o try está dentro do for. 10 + 20 = 30.", arquivos={"v.txt": "10\nabc\n20\n"}),
        "exercicio": E("Pergunte o nome de um arquivo. Se ele existir, mostre quantas linhas tem (`3 linhas`); senão, mostre `Arquivo não encontrado: x.txt`.",
                       [(["dados.txt"], "3 linhas"), (["outro.txt"], "Arquivo não encontrado: outro.txt")],
                       ["try: with open(nome) as f: e conte com len(f.readlines()).", "except FileNotFoundError: mostre a mensagem com o nome."],
                       '''
nome = input("Arquivo? ")
try:
    with open(nome, encoding="utf-8") as f:
        print(len(f.readlines()), "linhas")
except FileNotFoundError:
    print("Arquivo não encontrado:", nome)
''', deve=[r"except FileNotFoundError"], arquivos={"dados.txt": "a\nb\nc\n"}),
        "desafio": E("`leituras.txt` tem linhas com defeito. Some as válidas e, para cada linha ruim, mostre `Linha 2 ignorada: abc`. No fim, `Soma: 345`.",
                     [([], "Linha 2 ignorada: abc\nLinha 4 ignorada: 12,5\nSoma: 345")],
                     ["for n, linha in enumerate(f, 1): dá o número de cada linha.", "Dentro, try: soma += int(linha) e except ValueError: mostra linha.strip()."],
                     '''
soma = 0
with open("leituras.txt", encoding="utf-8") as f:
    for n, linha in enumerate(f, 1):
        try:
            soma += int(linha)
        except ValueError:
            print(f"Linha {n} ignorada: {linha.strip()}")
print("Soma:", soma)
''', deve=[r"except ValueError"], arquivos={"leituras.txt": "120\nabc\n95\n12,5\n130\n"}),
    },
    {
        "id": "13.6", "bloco": 13, "titulo": "CSV: a planilha em texto",
        "termos": ["CSV", "csv.reader", "csv.writer"],
        "video": [(1, 14134, "Automation")],
        "cartao": "CSV é uma planilha em texto: uma linha por registro, colunas separadas por vírgula. Com `import csv`, `csv.reader(f)` ==entrega cada linha já como lista== e cuida até de vírgula dentro de aspas. `csv.writer(f).writerow(lista)` grava. Abra com `newline=\"\"`. Planilha brasileira costuma usar ponto e vírgula: `delimiter=\";\"`.",
        "exemplo": C('''
import csv

with open("clientes.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f)
    cabecalho = next(leitor)
    for linha in leitor:
        print(linha[0], "→", linha[2], "m³")
print("Colunas:", cabecalho)
'''),
        "exemplo_arquivos": {"clientes.csv": CLIENTES_CSV},
        "prever": P('''
import csv
with open("x.csv", newline="") as f:
    for linha in csv.reader(f):
        print(linha)
''', ["['a', 'b,c', 'd']", "['a', '\"b', 'c\"', 'd']", "a,\"b,c\",d", "['a', 'b', 'c', 'd']"], 0,
            "As aspas protegem a vírgula: ==\"b,c\" é uma coluna só==. É por isso que se usa o csv, e não o split.", arquivos={"x.csv": 'a,"b,c",d\n'}),
        "investigar": P('''
import csv
with open("s.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["S1", 120])
    w.writerow(["S2", 95])
with open("s.csv") as f:
    print(f.read())
''', ["S1,120\nS2,95", "['S1', 120]\n['S2', 95]", "S1 120\nS2 95", "S1,120,S2,95"], 0,
            "O writer ==põe as vírgulas e a quebra de linha== por você, e transforma o número em texto."),
        "exercicio": E("`consumo.csv` usa `;` como separador e tem cabeçalho. Mostre `Total: 950 m³` e `Maior: Rio Azul (480 m³)`.",
                       [([], "Total: 950 m³\nMaior: Rio Azul (480 m³)")],
                       ["csv.reader(f, delimiter=\";\") e next(leitor) para pular o cabeçalho.", "Guarde as linhas numa lista com o consumo em int e use max com key."],
                       '''
import csv

with open("consumo.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f, delimiter=";")
    next(leitor)
    dados = [(cliente, int(m3)) for cliente, m3 in leitor]
print(f"Total: {sum(m3 for c, m3 in dados)} m³")
maior = max(dados, key=lambda d: d[1])
print(f"Maior: {maior[0]} ({maior[1]} m³)")
''', deve=[r"csv\.reader\(", r"delimiter\s*=\s*[\"'];[\"']"], arquivos={"consumo.csv": "cliente;consumo\nAgroVale;320\nRio Azul;480\nSítio Sol;150\n"}),
        "desafio": E("Leia `clientes.csv` e grave `alto_consumo.csv` com o mesmo cabeçalho e só os clientes acima de 300 m³, usando `csv.writer`. Depois mostre o arquivo novo.",
                     [([], "nome,cidade,consumo\nAgroVale,Sorocaba,320\nRio Azul,Itu,480")],
                     ["Leia com reader: cabecalho = next(leitor) e o resto numa lista.", "Grave com writer.writerow(cabecalho) e depois as linhas com int(linha[2]) > 300."],
                     '''
import csv

with open("clientes.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f)
    cabecalho = next(leitor)
    linhas = list(leitor)
with open("alto_consumo.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(cabecalho)
    for linha in linhas:
        if int(linha[2]) > 300:
            w.writerow(linha)
with open("alto_consumo.csv", encoding="utf-8") as f:
    print(f.read())
''', deve=[r"csv\.writer\(", r"writerow\("], arquivos={"clientes.csv": CLIENTES_CSV}),
    },
    {
        "id": "13.7", "bloco": 13, "titulo": "DictReader e DictWriter",
        "termos": ["DictReader", "DictWriter", "header"],
        "video": [],
        "cartao": "`csv.DictReader(f)` usa a primeira linha como cabeçalho e ==entrega cada linha como dicionário==: `linha[\"consumo\"]`. É mais legível e não quebra se as colunas mudarem de ordem. `csv.DictWriter(f, fieldnames=[...])` grava dicionários; chame `writeheader()` antes. !!Tudo que vem do CSV é texto!!: converta com int ou float.",
        "exemplo": C('''
import csv

with open("clientes.csv", newline="", encoding="utf-8") as f:
    clientes = list(csv.DictReader(f))
print(clientes[0])
total = sum(int(c["consumo"]) for c in clientes)
print("Total:", total)
'''),
        "exemplo_arquivos": {"clientes.csv": CLIENTES_CSV},
        "prever": P('''
import csv
with open("t.csv", newline="") as f:
    for linha in csv.DictReader(f):
        print(linha["v"] + linha["v"])
''', ["11", "2", "Dá TypeError", "{'v': '1'}"], 0,
            "O valor veio do arquivo: ==é o texto \"1\"==. Texto mais texto gruda: \"11\".", arquivos={"t.csv": "n,v\nx,1\n"}),
        "investigar": P('''
import csv
with open("n.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["nome", "nota"])
    w.writeheader()
    w.writerow({"nome": "Ana", "nota": 9})
with open("n.csv") as f:
    print(f.read())
''', ["nome,nota\nAna,9", "Ana,9", "{'nome': 'Ana', 'nota': 9}", "nome,nota"], 0,
            "O writeheader ==grava a linha de títulos==; o writerow pega cada valor pelo nome da coluna."),
        "exercicio": E("`equipe.csv` tem `atendente,chamados,nota`. Mostre a melhor nota (`Melhor nota: Bia (4.8)`) e `Total de chamados: 96`.",
                       [([], "Melhor nota: Bia (4.8)\nTotal de chamados: 96")],
                       ["equipe = list(csv.DictReader(f)).", "max(equipe, key=lambda a: float(a[\"nota\"])) e sum(int(a[\"chamados\"]) for a in equipe)."],
                       '''
import csv

with open("equipe.csv", newline="", encoding="utf-8") as f:
    equipe = list(csv.DictReader(f))
melhor = max(equipe, key=lambda a: float(a["nota"]))
print(f"Melhor nota: {melhor['atendente']} ({melhor['nota']})")
print("Total de chamados:", sum(int(a["chamados"]) for a in equipe))
''', deve=[r"DictReader\("], arquivos={"equipe.csv": "atendente,chamados,nota\nAna,25,4.6\nBia,30,4.8\nCaio,41,4.6\n"}),
        "desafio": E("Leia `clientes.csv` e grave `por_cidade.csv` com as colunas `cidade,total`, uma linha por cidade em ordem alfabética, usando `DictWriter`. Depois mostre o arquivo novo.",
                     [([], "cidade,total\nItu,630\nSorocaba,320")],
                     ["Some o consumo por cidade num dicionário (com get).", "w = csv.DictWriter(f, fieldnames=[\"cidade\", \"total\"]); w.writeheader(); um writerow por cidade."],
                     '''
import csv

with open("clientes.csv", newline="", encoding="utf-8") as f:
    totais = {}
    for c in csv.DictReader(f):
        totais[c["cidade"]] = totais.get(c["cidade"], 0) + int(c["consumo"])
with open("por_cidade.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["cidade", "total"])
    w.writeheader()
    for cidade in sorted(totais):
        w.writerow({"cidade": cidade, "total": totais[cidade]})
with open("por_cidade.csv", encoding="utf-8") as f:
    print(f.read())
''', deve=[r"DictWriter\(", r"writeheader\(\)"], arquivos={"clientes.csv": CLIENTES_CSV}),
    },
    {
        "id": "13.8", "bloco": 13, "titulo": "JSON: o formato das APIs",
        "termos": ["JSON", "json.load", "json.dump"],
        "video": [],
        "cartao": "JSON é o formato das APIs e das configurações. Com `import json`, `json.load(f)` ==lê o arquivo e devolve dicionários e listas de Python==. `json.dump(dados, f, indent=2, ensure_ascii=False)` grava bonito e com acentos. Para textos, sem arquivo: `json.loads(texto)` e `json.dumps(dados)`. `true`, `false` e `null` do JSON viram True, False e None.",
        "exemplo": C('''
import json

with open("config.json", encoding="utf-8") as f:
    config = json.load(f)
print(config["limite"], config["alertas"], config["sensores"])
config["sensores"].append("S3")
with open("config.json", "w", encoding="utf-8") as f:
    json.dump(config, f, indent=2, ensure_ascii=False)
with open("config.json", encoding="utf-8") as f:
    print(f.read())
'''),
        "exemplo_arquivos": {"config.json": CONFIG_JSON},
        "prever": P('''
import json
print(json.loads('{"ok": true, "x": null}'))
''', ["{'ok': True, 'x': None}", "{\"ok\": true, \"x\": null}", "{'ok': 'true', 'x': 'null'}", "Dá erro"], 0,
            "O loads ==traduz para Python==: true vira True e null vira None. O print mostra o dicionário de Python."),
        "investigar": P('''
import json
print(json.dumps({"nome": "Água"}))
''', ["{\"nome\": \"\\u00c1gua\"}", "{\"nome\": \"Água\"}", "{'nome': 'Água'}", "Dá erro"], 0,
            "Por padrão, ==o acento vira um código \\u==. Com ensure_ascii=False, o Á aparece normal."),
        "exercicio": E("`resposta.json` é a resposta de uma API de teste. Mostre `AgroVale: 2 leituras, total 215`.",
                       [([], "AgroVale: 2 leituras, total 215")],
                       ["dados = json.load(f); a lista está em dados[\"leituras\"].", "sum(l[\"valor\"] for l in dados[\"leituras\"])"],
                       '''
import json

with open("resposta.json", encoding="utf-8") as f:
    dados = json.load(f)
leituras = dados["leituras"]
print(f"{dados['cliente']}: {len(leituras)} leituras, total {sum(l['valor'] for l in leituras)}")
''', deve=[r"json\.load\("], arquivos={"resposta.json": '{"cliente": "AgroVale", "leituras": [{"sensor": "S1", "valor": 120}, {"sensor": "S2", "valor": 95}]}'}),
        "desafio": E("Leia `config.json`, pergunte o novo limite (inteiro), troque e salve com `json.dump`. Depois leia o arquivo de novo com `json.load` e mostre `Limite salvo: 400` e o dicionário inteiro.",
                     [(["400"], "Limite salvo: 400\n{'empresa': 'Demo', 'limite': 400, 'alertas': True, 'sensores': ['S1', 'S2']}")],
                     ["Três with: ler, gravar (\"w\") e ler de novo.", "config[\"limite\"] = int(input(...))"],
                     '''
import json

with open("config.json", encoding="utf-8") as f:
    config = json.load(f)
config["limite"] = int(input("Novo limite? "))
with open("config.json", "w", encoding="utf-8") as f:
    json.dump(config, f, indent=2, ensure_ascii=False)
with open("config.json", encoding="utf-8") as f:
    salvo = json.load(f)
print("Limite salvo:", salvo["limite"])
print(salvo)
''', deve=[r"json\.dump\(", r"json\.load\("], arquivos={"config.json": CONFIG_JSON}),
    },
    {
        "id": "13.9", "bloco": 13, "titulo": "Automação: da planilha ao relatório",
        "termos": ["pipeline", "ETL", "automation"],
        "video": [(1, 14134, "Automation")],
        "cartao": "Juntando tudo: ==ler, limpar, calcular e gravar==. Separe em funções pequenas, `ler()`, `processar()` e `gravar()`. Assim dá para testar cada parte e trocar a origem dos dados (planilha hoje, API amanhã) sem reescrever o resto. **É o trabalho do dia a dia de um analista de dados júnior.**",
        "exemplo": C('''
import csv

def ler(nome):
    with open(nome, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def processar(linhas):
    medias = {}
    for sensor in sorted({l["sensor"] for l in linhas}):
        valores = [float(l["valor"]) for l in linhas if l["sensor"] == sensor]
        medias[sensor] = sum(valores) / len(valores)
    return medias

def gravar(nome, medias):
    with open(nome, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sensor", "media"])
        for sensor, media in medias.items():
            w.writerow([sensor, f"{media:.1f}"])

gravar("resumo.csv", processar(ler("leituras.csv")))
with open("resumo.csv", encoding="utf-8") as f:
    print(f.read())
'''),
        "exemplo_arquivos": {"leituras.csv": "sensor,valor\nS1,120\nS2,95\nS1,100\n"},
        "prever": P('''
def processar(nums):
    return [n * 2 for n in nums if n > 0]

print(processar([3, -1, 5]))
''', ["[6, 10]", "[6, -2, 10]", "[3, 5]", "16"], 0,
            "Testar o processar ==sem arquivo nenhum== é uma vantagem de separar as partes."),
        "investigar": P(None, [
            "Cada parte pode ser testada e trocada sem mexer nas outras",
            "O programa fica mais rápido",
            "O Python exige três funções",
            "Para usar menos variáveis"], 0,
            "Se amanhã os dados vierem de uma API, ==só o ler() muda==. O processar continua igual e com os mesmos testes.",
            confere=False, pergunta="Por que separar a automação em `ler()`, `processar()` e `gravar()`?"),
        "exercicio": E("As funções `ler()` e `gravar()` estão prontas no editor. Escreva `processar(linhas)`, que devolve um dicionário `{cliente: total}` somando o `valor` (decimal) de cada cliente.",
                       [([], "cliente,total\nAgroVale,350.5\nRio Azul,480.0")],
                       ["totais = {}; para cada linha, totais[l[\"cliente\"]] = totais.get(l[\"cliente\"], 0) + float(l[\"valor\"]).", "No fim, return totais."],
                       '''
import csv

def ler(nome):
    with open(nome, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def processar(linhas):
    totais = {}
    for l in linhas:
        totais[l["cliente"]] = totais.get(l["cliente"], 0) + float(l["valor"])
    return totais

def gravar(nome, totais):
    with open(nome, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cliente", "total"])
        for cliente in sorted(totais):
            w.writerow([cliente, totais[cliente]])

gravar("totais.csv", processar(ler("faturas.csv")))
with open("totais.csv", encoding="utf-8") as f:
    print(f.read())
''', inicial='import csv\n\ndef ler(nome):\n    with open(nome, newline="", encoding="utf-8") as f:\n        return list(csv.DictReader(f))\n\n# escreva processar(linhas) aqui\n\ndef gravar(nome, totais):\n    with open(nome, "w", newline="", encoding="utf-8") as f:\n        w = csv.writer(f)\n        w.writerow(["cliente", "total"])\n        for cliente in sorted(totais):\n            w.writerow([cliente, totais[cliente]])\n\ngravar("totais.csv", processar(ler("faturas.csv")))\nwith open("totais.csv", encoding="utf-8") as f:\n    print(f.read())',
                       deve=[r"def processar\("], arquivos={"faturas.csv": "cliente,valor\nAgroVale,320.5\nRio Azul,480\nAgroVale,30\n"}),
        "desafio": E("Leia `vendas.csv` (`cliente;valor`), ignore as linhas com valor inválido e grave `resumo.json` com a lista de clientes do maior total para o menor: `[{\"cliente\": ..., \"total\": ...}]`. Depois mostre o arquivo e `Clientes: 2`.",
                     [([], '[{"cliente": "Rio Azul", "total": 480}, {"cliente": "AgroVale", "total": 350}]\nClientes: 2')],
                     ["csv.reader(f, delimiter=\";\"), next() no cabeçalho e um try por linha.",
                      "resumo = [{\"cliente\": c, \"total\": t} for c, t in sorted(totais.items(), key=lambda p: p[1], reverse=True)]"],
                     '''
import csv
import json

totais = {}
with open("vendas.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f, delimiter=";")
    next(leitor)
    for cliente, valor in leitor:
        try:
            totais[cliente] = totais.get(cliente, 0) + int(valor)
        except ValueError:
            continue
resumo = [{"cliente": c, "total": t} for c, t in sorted(totais.items(), key=lambda p: p[1], reverse=True)]
with open("resumo.json", "w", encoding="utf-8") as f:
    json.dump(resumo, f, ensure_ascii=False)
with open("resumo.json", encoding="utf-8") as f:
    print(f.read())
print("Clientes:", len(resumo))
''', deve=[r"json\.dump\(", r"csv\.reader\("], arquivos={"vendas.csv": "cliente;valor\nAgroVale;320\nRio Azul;480\nAgroVale;30\nRio Azul;erro\n"}),
    },
]

TESTE = [
    P('with open("a.txt") as f:\n    print(len(f.readlines()))', ["2", "1", "3", "Dá erro"], 0, "Duas linhas no arquivo.", conceito="13.2", arquivos={"a.txt": "x\ny\n"}),
    P('with open("a.txt", "w") as f:\n    f.write("1")\nwith open("a.txt", "a") as f:\n    f.write("2")\nwith open("a.txt") as f:\n    print(f.read())', ["12", "2", "1", "1\n2"], 0, "w começa do zero; a acrescenta.", conceito="13.4"),
    P('try:\n    open("x.txt")\nexcept FileNotFoundError:\n    print("faltou")', ["faltou", "Dá FileNotFoundError", "x.txt", "None"], 0, "O arquivo não existe.", conceito="13.5"),
    P('import csv\nwith open("c.csv", newline="") as f:\n    print(next(csv.DictReader(f))["b"])', ["2", "b", "{'b': '2'}", "Dá KeyError"], 0, "A coluna b da primeira linha de dados.", conceito="13.7", arquivos={"c.csv": "a,b\n1,2\n"}),
    P('import json\nprint(json.loads("[1, true, null]"))', ["[1, True, None]", "[1, true, null]", "['1', 'true', 'null']", "Dá erro"], 0, "O JSON vira Python.", conceito="13.8"),
]

LEITURAS_PROJETO = ("data,sensor,cliente,valor\n"
                    "2026-03-10,S1,AgroVale,120\n"
                    "2026-03-10,S2,Rio Azul,480\n"
                    "2026-03-11,S1,AgroVale,abc\n"
                    "2026-03-11,S3,Rio Azul,620\n"
                    "2026-03-12,S1,AgroVale,95.5\n"
                    "2026-03-12,S2,Rio Azul,-10\n")

PROJETO = {
    "id": "p13", "bloco": 13, "pasta": "projeto-13-automacao", "arquivo": "automacao.py",
    "titulo": "Automação de planilha (projeto de portfólio)",
    "resumo": "Lê a planilha de leituras, descarta linhas com defeito, gera um relatório CSV por cliente e um JSON de alertas: o tipo de automação que economiza horas por semana.",
    "conceitos": ["csv.DictReader/DictWriter", "json.dump", "funções ler/processar/gravar", "tratamento de erros"],
    "arquivos": {"leituras.csv": LEITURAS_PROJETO},
    "pedido": [
        "Leia `leituras.csv` (`data,sensor,cliente,valor`). Pergunte o limite de alerta (decimal). Ignore linhas com valor inválido ou negativo, mostrando `Linha 4 ignorada: abc` (contando o cabeçalho como linha 1).",
        "Grave `relatorio.csv` com `cliente,leituras,media,maximo` (média e máximo com 1 casa), em ordem alfabética, e `alertas.json` com a lista das leituras acima do limite: `[{\"data\": ..., \"sensor\": ..., \"valor\": ...}]`.",
        "No fim, mostre o conteúdo de `relatorio.csv` e `Alertas gravados: 1`.",
    ],
    "modelo_saida": C('''
Linha 4 ignorada: abc
Linha 7 ignorada: -10
cliente,leituras,media,maximo
AgroVale,2,107.8,120.0
Rio Azul,2,550.0,620.0
Alertas gravados: 1
'''),
    "inicial": C('''
# Projeto 13: Automação de planilha
# Mapa 5Qs
# ENTRADA: leituras.csv (data,sensor,cliente,valor) e o limite de alerta
# FAZER: limpar, resumir por cliente e separar os alertas
# RESTRIÇÕES: linha com valor inválido ou negativo é ignorada (e avisada)
# RESULTADO: relatorio.csv, alertas.json e as mensagens do LEIAME.md
# PASSOS:
# 1. def ler(nome): devolve as linhas válidas (com valor em float)
# 2. def resumir(linhas): {cliente: [valores]}
# 3. def gravar_relatorio(nome, resumo) com DictWriter
# 4. def gravar_alertas(nome, linhas, limite) com json.dump
# 5. main(): junta tudo e mostra o relatório

'''),
    "solucao": C('''
import csv
import json


def ler(nome):
    validas = []
    with open(nome, newline="", encoding="utf-8") as f:
        for n, linha in enumerate(csv.DictReader(f), 2):
            try:
                valor = float(linha["valor"])
                if valor < 0:
                    raise ValueError("negativo")
            except ValueError:
                print(f"Linha {n} ignorada: {linha['valor']}")
                continue
            linha["valor"] = valor
            validas.append(linha)
    return validas


def resumir(linhas):
    resumo = {}
    for l in linhas:
        resumo.setdefault(l["cliente"], []).append(l["valor"])
    return resumo


def gravar_relatorio(nome, resumo):
    with open(nome, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cliente", "leituras", "media", "maximo"])
        w.writeheader()
        for cliente in sorted(resumo):
            valores = resumo[cliente]
            w.writerow({"cliente": cliente, "leituras": len(valores),
                        "media": f"{sum(valores) / len(valores):.1f}", "maximo": f"{max(valores):.1f}"})


def gravar_alertas(nome, linhas, limite):
    alertas = [{"data": l["data"], "sensor": l["sensor"], "valor": l["valor"]} for l in linhas if l["valor"] > limite]
    with open(nome, "w", encoding="utf-8") as f:
        json.dump(alertas, f, indent=2, ensure_ascii=False)
    return len(alertas)


def main():
    limite = float(input("Limite de alerta? "))
    linhas = ler("leituras.csv")
    gravar_relatorio("relatorio.csv", resumir(linhas))
    qtd = gravar_alertas("alertas.json", linhas, limite)
    with open("relatorio.csv", encoding="utf-8") as f:
        print(f.read().strip())
    print("Alertas gravados:", qtd)


if __name__ == "__main__":
    main()
'''),
    "casos": [
        {"entradas": ["500"], "esperado": ["Linha 4 ignorada: abc", "Linha 7 ignorada: -10", "cliente,leituras,media,maximo",
                                           "AgroVale,2,107.8,120.0", "Rio Azul,2,550.0,620.0", "Alertas gravados: 1"]},
        {"entradas": ["100"], "esperado": ["AgroVale,2,107.8,120.0", "Alertas gravados: 3"]},
    ],
}

MINI = [
    M("m13-1", 13, 1, "Diário de atendimento", "Um arquivo que cresce a cada atendimento e mostra só o que importa: os últimos registros.", "13.4", E(
        "O arquivo `diario.txt` já tem registros. Pergunte atendimentos no formato `cliente;assunto` até `fim` e acrescente cada um como `cliente - assunto`. Depois mostre `Total de registros: 5` e os 3 últimos, do mais antigo para o mais novo.",
        [(["Lago;senha", "AgroVale;vazamento", "fim"], "Total de registros: 5\nRio Azul - leitura\nLago - senha\nAgroVale - vazamento"),
         (["fim"], "Total de registros: 3\nAgroVale - instalação\nSítio Sol - boleto\nRio Azul - leitura")],
        ["Acrescente com \"a\" e print(cliente, \"-\", assunto, file=f).", "Para os últimos: linhas = f.readlines() e linhas[-3:]."],
        '''
with open("diario.txt", "a", encoding="utf-8") as f:
    while True:
        entrada = input("cliente;assunto (ou fim)? ")
        if entrada == "fim":
            break
        cliente, assunto = entrada.split(";")
        print(cliente, "-", assunto, file=f)
with open("diario.txt", encoding="utf-8") as f:
    linhas = [l.strip() for l in f.readlines()]
print("Total de registros:", len(linhas))
for l in linhas[-3:]:
    print(l)
''', deve=[r"[\"']a[\"']"], arquivos={"diario.txt": "AgroVale - instalação\nSítio Sol - boleto\nRio Azul - leitura\n"})),
    M("m13-2", 13, 2, "Conciliação de planilhas", "Cruzar duas planilhas para achar o que foi vendido e não instalado: trabalho clássico de operações.", "13.7", E(
        "`contratos.csv` tem `cliente,sensores` (quantos foram contratados) e `instalados.csv` tem `cliente,sensor` (um por linha). Para cada cliente do contrato, em ordem alfabética, mostre `AgroVale: 2 de 3 instalados (falta 1)` ou `Rio Azul: 2 de 2 instalados (ok)`. No fim, `Clientes com pendência: 2`.",
        [([], "AgroVale: 2 de 3 instalados (falta 1)\nRio Azul: 2 de 2 instalados (ok)\nSítio Sol: 0 de 1 instalados (falta 1)\nClientes com pendência: 2")],
        ["Conte os instalados por cliente com get(c, 0) + 1, lendo instalados.csv com DictReader.",
         "Percorra os contratos em ordem e compare int(c[\"sensores\"]) com a contagem."],
        '''
import csv

with open("instalados.csv", newline="", encoding="utf-8") as f:
    instalados = {}
    for linha in csv.DictReader(f):
        instalados[linha["cliente"]] = instalados.get(linha["cliente"], 0) + 1
with open("contratos.csv", newline="", encoding="utf-8") as f:
    contratos = list(csv.DictReader(f))
pendentes = 0
for c in sorted(contratos, key=lambda c: c["cliente"]):
    contratado = int(c["sensores"])
    feito = instalados.get(c["cliente"], 0)
    if feito >= contratado:
        print(f"{c['cliente']}: {feito} de {contratado} instalados (ok)")
    else:
        print(f"{c['cliente']}: {feito} de {contratado} instalados (falta {contratado - feito})")
        pendentes += 1
print("Clientes com pendência:", pendentes)
''', deve=[r"DictReader\("], arquivos={"contratos.csv": "cliente,sensores\nRio Azul,2\nAgroVale,3\nSítio Sol,1\n",
                                         "instalados.csv": "cliente,sensor\nAgroVale,S1\nRio Azul,S7\nAgroVale,S2\nRio Azul,S8\n"})),
    M("m13-3", 13, 3, "Exportador CSV para JSON", "Transformar a planilha num JSON pronto para mandar a uma API, com os tipos certos.", "13.8", E(
        "Leia `clientes.csv` e grave `clientes.json` com a lista de clientes, cada um com `nome`, `cidade` e `consumo` **como número inteiro**, com `indent=2` e acentos normais. Depois leia o JSON de volta e mostre `3 clientes exportados` e `Consumo total: 950`.",
        [([], "3 clientes exportados\nConsumo total: 950")],
        ["Monte a lista com uma compreensão: {\"nome\": c[\"nome\"], \"cidade\": c[\"cidade\"], \"consumo\": int(c[\"consumo\"])}.",
         "Grave com json.dump(lista, f, indent=2, ensure_ascii=False) e leia de volta com json.load."],
        '''
import csv
import json

with open("clientes.csv", newline="", encoding="utf-8") as f:
    clientes = [{"nome": c["nome"], "cidade": c["cidade"], "consumo": int(c["consumo"])} for c in csv.DictReader(f)]
with open("clientes.json", "w", encoding="utf-8") as f:
    json.dump(clientes, f, indent=2, ensure_ascii=False)
with open("clientes.json", encoding="utf-8") as f:
    lidos = json.load(f)
print(len(lidos), "clientes exportados")
print("Consumo total:", sum(c["consumo"] for c in lidos))
''', deve=[r"json\.dump\(", r"json\.load\(", r"indent\s*=\s*2"], arquivos={"clientes.csv": CLIENTES_CSV})),
]

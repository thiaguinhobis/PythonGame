# Bloco 8: Dicionários, tuplas e sets. Chave e valor, get, percorrer, contar,
# lista de dicionários, aninhados, tuplas, sets e agrupar.
from base import C, E, M, P

BLOCO = {"id": 8, "titulo": "Dicionários, tuplas e sets",
         "resumo": "Dados com nome: chave e valor, registros, JSON, contagens, tuplas que não mudam e conjuntos sem repetição."}

DEGRAUS = [
    {
        "id": "8.1", "bloco": 8, "titulo": "Dicionário: chave e valor",
        "termos": ["dictionary", "key", "value"],
        "video": [(1, 8301, "Dictionaries")],
        "cartao": "Um ==dicionário guarda pares chave: valor==, entre chaves: `cliente = {\"nome\": \"AgroVale\", \"sensores\": 12}`. Você acessa **pelo nome da chave**, não pela posição: `cliente[\"nome\"]`. !!Chave que não existe dá KeyError!!. É o formato de dados mais usado em APIs (JSON).",
        "exemplo": C('''
cliente = {"nome": "AgroVale", "cidade": "Sorocaba", "sensores": 12}
print(cliente["nome"])
print(cliente["sensores"] + 1)
print(cliente)
'''),
        "prever": P('''
d = {"a": 1, "b": 2}
print(d["b"] * 10)
''', ["20", "2", "10", "Dá erro"], 0,
            "d[\"b\"] ==busca o valor da chave b==, que é 2. Vezes 10: 20."),
        "investigar": P('''
d = {"nome": "Ana"}
print(d["Nome"])
''', ["Ana", "Dá KeyError", "None", "nome"], 1,
            "A chave é \"nome\", minúsculo. **Nome com N maiúsculo é outra chave**, que não existe: KeyError.", erro="KeyError"),
        "exercicio": E("O dicionário `sensor` está no editor. Mostre `S7 está em Itu e mede 130 L/h`, pegando cada valor pela chave.",
                       [([], "S7 está em Itu e mede 130 L/h")],
                       ["sensor[\"id\"], sensor[\"cidade\"] e sensor[\"leitura\"].", "Dentro da f-string, use aspas simples nas chaves: {sensor['id']}."],
                       '''
sensor = {"id": "S7", "cidade": "Itu", "leitura": 130}
print(f"{sensor['id']} está em {sensor['cidade']} e mede {sensor['leitura']} L/h")
''', inicial='sensor = {"id": "S7", "cidade": "Itu", "leitura": 130}', deve=[r"sensor\[[\"']id[\"']\]"], nao=[r"S7 está|em Itu"]),
        "desafio": E("Pergunte o nome, a cidade e o plano do cliente e monte um dicionário com as chaves `nome`, `cidade` e `plano`. Mostre o dicionário e depois `Plano de Ana: Pro`.",
                     [(["Ana", "Itu", "Pro"], "{'nome': 'Ana', 'cidade': 'Itu', 'plano': 'Pro'}\nPlano de Ana: Pro")],
                     ["cliente = {\"nome\": nome, \"cidade\": cidade, \"plano\": plano}", "print(f\"Plano de {cliente['nome']}: {cliente['plano']}\")"],
                     '''
nome = input("Nome? ")
cidade = input("Cidade? ")
plano = input("Plano? ")
cliente = {"nome": nome, "cidade": cidade, "plano": plano}
print(cliente)
print(f"Plano de {cliente['nome']}: {cliente['plano']}")
'''),
    },
    {
        "id": "8.2", "bloco": 8, "titulo": "Criar, trocar e ler com segurança",
        "termos": ["get", "update", "default"],
        "video": [(1, 8301, "Dictionaries")],
        "cartao": "`d[\"chave\"] = valor` ==cria a chave, ou troca o valor== se ela já existe. Para ler sem risco de erro, use `d.get(\"chave\")`, que devolve None se não achar, ou `d.get(\"chave\", 0)`, que devolve o padrão. `\"chave\" in d` responde **se a chave existe**.",
        "exemplo": C('''
estoque = {"sensor": 5, "cabo": 12}
estoque["luva"] = 30
estoque["sensor"] = 4
print(estoque)
print(estoque.get("bomba", 0))
print("cabo" in estoque)
'''),
        "prever": P('''
d = {"x": 1}
d["x"] = 5
d["y"] = 2
print(d)
''', ["{'x': 5, 'y': 2}", "{'x': 1, 'y': 2}", "{'x': 1, 'x': 5, 'y': 2}", "Dá erro"], 0,
            "A chave x já existia: ==o valor é trocado==. A y é nova: entra no fim. Chave nunca se repete."),
        "investigar": P('''
d = {"a": 1}
print(d.get("b"), d.get("b", 0), "a" in d)
''', ["None 0 True", "Dá KeyError", "0 0 True", "None None False"], 0,
            "O get ==nunca dá erro==: sem padrão devolve None; com padrão, devolve o padrão."),
        "exercicio": E("O dicionário `precos` está no editor. Pergunte um item e mostre `Preço: R$ 49.90` (2 casas) ou `Item não cadastrado`, sem dar erro.",
                       [(["sensor"], "Preço: R$ 49.90"), (["bomba"], "Item não cadastrado")],
                       ["Confira com if item in precos: antes de ler.", "Dentro do if: print(f\"Preço: R$ {precos[item]:.2f}\")."],
                       '''
precos = {"sensor": 49.9, "cabo": 12.5, "luva": 8.0}
item = input("Item? ")
if item in precos:
    print(f"Preço: R$ {precos[item]:.2f}")
else:
    print("Item não cadastrado")
''', inicial='precos = {"sensor": 49.9, "cabo": 12.5, "luva": 8.0}', deve=[r"\bin\b|get\("]),
        "desafio": E("Comece com `estoque = {\"sensor\": 5}`. Pergunte entradas no formato `item quantidade` (ex.: `cabo 10`) até `fim`, somando ao estoque (item novo começa do 0). No fim, mostre o dicionário.",
                     [(["cabo 10", "sensor 3", "cabo 2", "fim"], "{'sensor': 8, 'cabo': 12}"), (["fim"], "{'sensor': 5}")],
                     ["Quebre a entrada com split(): partes[0] é o item, int(partes[1]) a quantidade.",
                      "estoque[item] = estoque.get(item, 0) + qtd"],
                     '''
estoque = {"sensor": 5}
while True:
    entrada = input("Item e quantidade (ou fim)? ")
    if entrada == "fim":
        break
    partes = entrada.split()
    item = partes[0]
    qtd = int(partes[1])
    estoque[item] = estoque.get(item, 0) + qtd
print(estoque)
''', deve=[r"get\("]),
    },
    {
        "id": "8.3", "bloco": 8, "titulo": "Remover e percorrer",
        "termos": ["items", "keys", "values"],
        "video": [(1, 8301, "Dictionaries")],
        "cartao": "`del d[\"chave\"]` apaga o par; `d.pop(\"chave\")` apaga e devolve o valor. `len(d)` conta os pares. Para percorrer: `for chave in d:` passa pelas chaves, `d.values()` dá os valores e `for k, v in d.items():` ==dá os dois juntos==, o jeito mais usado.",
        "exemplo": C('''
consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}
del consumo["Sítio Sol"]
for cliente, m3 in consumo.items():
    print(f"{cliente}: {m3} m³")
print("Total:", sum(consumo.values()))
'''),
        "prever": P('''
d = {"a": 1, "b": 2, "c": 3}
d.pop("b")
for k in d:
    print(k, end=" ")
''', ["a c", "1 3", "a b c", "b"], 0,
            "O for direto no dicionário ==passa pelas chaves==. A b foi removida."),
        "investigar": P('''
d = {"x": 10, "y": 20}
print(len(d), max(d.values()), sorted(d))
''', ["2 20 ['x', 'y']", "4 20 ['x', 'y']", "2 y ['x', 'y']", "2 20 [10, 20]"], 0,
            "São 2 pares. O maior valor é 20. ==sorted(d) ordena as chaves==, não os valores."),
        "exercicio": E("O dicionário `consumo` (cliente: m³) está no editor. Mostre cada cliente acima de 300 m³ no formato `AgroVale: 320 m³` e, no fim, `Total geral: 950 m³`.",
                       [([], "AgroVale: 320 m³\nRio Azul: 480 m³\nTotal geral: 950 m³")],
                       ["for cliente, m3 in consumo.items(): com um if m3 > 300.", "O total é sum(consumo.values())."],
                       '''
consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}
for cliente, m3 in consumo.items():
    if m3 > 300:
        print(f"{cliente}: {m3} m³")
print(f"Total geral: {sum(consumo.values())} m³")
''', inicial='consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}', deve=[r"\.items\(\)"]),
        "desafio": E("O `estoque` está no editor. Pergunte um item para dar baixa: se existir, apague com `pop` e mostre `Baixa: cabo (12 unidades)`; senão, `Item não existe`. Depois mostre `Itens restantes: 2`.",
                     [(["cabo"], "Baixa: cabo (12 unidades)\nItens restantes: 2"), (["bomba"], "Item não existe\nItens restantes: 3")],
                     ["if item in estoque: qtd = estoque.pop(item).", "No fim: print(\"Itens restantes:\", len(estoque))."],
                     '''
estoque = {"sensor": 5, "cabo": 12, "luva": 30}
item = input("Item? ")
if item in estoque:
    qtd = estoque.pop(item)
    print(f"Baixa: {item} ({qtd} unidades)")
else:
    print("Item não existe")
print("Itens restantes:", len(estoque))
''', inicial='estoque = {"sensor": 5, "cabo": 12, "luva": 30}', deve=[r"pop\("]),
    },
    {
        "id": "8.4", "bloco": 8, "titulo": "Contar com dicionário",
        "termos": ["counting", "frequency", "pattern"],
        "video": [(1, 8781, "Emoji Converter")],
        "cartao": "Um padrão que resolve muita coisa: ==contar ocorrências com um dicionário==. Para cada item, `contagem[item] = contagem.get(item, 0) + 1`. No fim, cada chave diz quantas vezes apareceu. **Serve para chamados por categoria, palavras num texto, erros por tipo.**",
        "exemplo": C('''
chamados = ["vazamento", "leitura", "vazamento", "acesso", "vazamento"]
contagem = {}
for c in chamados:
    contagem[c] = contagem.get(c, 0) + 1
print(contagem)
'''),
        "prever": P('''
cont = {}
for letra in "arara":
    cont[letra] = cont.get(letra, 0) + 1
print(cont)
''', ["{'a': 3, 'r': 2}", "{'a': 1, 'r': 1}", "{'r': 2, 'a': 3}", "{'arara': 1}"], 0,
            "O a aparece primeiro, então ==é a primeira chave==. No fim: 3 letras a e 2 letras r."),
        "investigar": P(None, [
            "Na primeira vez a chave não existe; o get devolve 0 em vez de dar erro",
            "Para o dicionário ficar em ordem",
            "Porque o + 1 só funciona com get",
            "Para apagar a chave depois"], 0,
            "Com `contagem[item] + 1`, ==a primeira ocorrência daria KeyError==. O get(item, 0) começa a contagem do zero.",
            confere=False, pergunta="Por que o contador usa `contagem.get(item, 0)` e não `contagem[item]`?"),
        "exercicio": E("Pergunte uma frase e mostre quantas vezes cada palavra aparece, na ordem em que cada uma aparece pela primeira vez: `água: 2`.",
                       [(["água limpa água boa"], "água: 2\nlimpa: 1\nboa: 1"), (["ok"], "ok: 1")],
                       ["Percorra frase.split() e conte com get.", "Depois: for palavra, n in contagem.items(): print(f\"{palavra}: {n}\")."],
                       '''
frase = input("Frase? ")
contagem = {}
for palavra in frase.split():
    contagem[palavra] = contagem.get(palavra, 0) + 1
for palavra, n in contagem.items():
    print(f"{palavra}: {n}")
''', deve=[r"get\("]),
        "desafio": E("A lista `erros` (tipos de erro do dia) está no editor. Mostre o tipo mais frequente e quantas vezes: `Mais comum: timeout (3x)`.",
                     [([], "Mais comum: timeout (3x)")],
                     ["Primeiro conte tudo num dicionário.", "Depois percorra os items() guardando o maior n e o tipo dele."],
                     '''
erros = ["timeout", "senha", "timeout", "sensor", "timeout", "senha"]
contagem = {}
for e in erros:
    contagem[e] = contagem.get(e, 0) + 1
mais = ""
maior = 0
for tipo, n in contagem.items():
    if n > maior:
        maior = n
        mais = tipo
print(f"Mais comum: {mais} ({maior}x)")
''', inicial='erros = ["timeout", "senha", "timeout", "sensor", "timeout", "senha"]', deve=[r"get\("]),
    },
    {
        "id": "8.5", "bloco": 8, "titulo": "Lista de dicionários: registros",
        "termos": ["record", "list of dicts", "dataset"],
        "video": [(1, 8301, "Dictionaries")],
        "cartao": "Uma ==lista de dicionários é uma tabela com nomes nas colunas==: cada dicionário é uma linha (um registro). `clientes[0][\"nome\"]` é o nome do primeiro. **É exatamente o formato que chega de planilhas e APIs**, então você vai ver isso todo dia.",
        "exemplo": C('''
clientes = [
    {"nome": "AgroVale", "cidade": "Sorocaba", "sensores": 12},
    {"nome": "Sítio Sol", "cidade": "Itu", "sensores": 3},
]
for c in clientes:
    print(f"{c['nome']} ({c['cidade']}): {c['sensores']} sensores")
print(clientes[1]["nome"])
'''),
        "prever": P('''
l = [{"n": 1}, {"n": 5}]
print(l[1]["n"] + l[0]["n"])
''', ["6", "15", "51", "Dá erro"], 0,
            "Primeiro a posição na lista, depois a chave: 5 + 1 = **6**."),
        "investigar": P('''
regs = [{"ok": True}, {"ok": False}, {"ok": True}]
n = 0
for r in regs:
    if r["ok"]:
        n += 1
print(n)
''', ["2", "3", "1", "True"], 0,
            "Cada volta recebe ==um dicionário inteiro==. Dois deles têm ok True."),
        "exercicio": E("A lista `clientes` está no editor. Mostre o nome de cada cliente com mais de 5 sensores e, no fim, `Total de sensores: 23`.",
                       [([], "AgroVale\nRio Azul\nTotal de sensores: 23")],
                       ["for c in clientes: e use c[\"sensores\"] e c[\"nome\"].", "Some todos os sensores num acumulador; mostre o nome só se passar de 5."],
                       '''
clientes = [{"nome": "AgroVale", "sensores": 12}, {"nome": "Sítio Sol", "sensores": 3}, {"nome": "Rio Azul", "sensores": 8}]
total = 0
for c in clientes:
    total += c["sensores"]
    if c["sensores"] > 5:
        print(c["nome"])
print("Total de sensores:", total)
''', inicial='clientes = [{"nome": "AgroVale", "sensores": 12}, {"nome": "Sítio Sol", "sensores": 3}, {"nome": "Rio Azul", "sensores": 8}]',
                       deve=[r"for \w+ in clientes"]),
        "desafio": E("Pergunte 2 clientes (nome e consumo, inteiro), monte uma lista de dicionários com as chaves `nome` e `consumo` e mostre a lista. Depois mostre `Maior: Rio Azul`.",
                     [(["AgroVale", "320", "Rio Azul", "480"], "[{'nome': 'AgroVale', 'consumo': 320}, {'nome': 'Rio Azul', 'consumo': 480}]\nMaior: Rio Azul")],
                     ["clientes.append({\"nome\": nome, \"consumo\": consumo}) dentro de um for.", "Ache o maior percorrendo a lista e guardando o dicionário de maior consumo."],
                     '''
clientes = []
for i in range(2):
    nome = input("Cliente? ")
    consumo = int(input("Consumo? "))
    clientes.append({"nome": nome, "consumo": consumo})
print(clientes)
maior = clientes[0]
for c in clientes:
    if c["consumo"] > maior["consumo"]:
        maior = c
print("Maior:", maior["nome"])
''', deve=[r"append\(\s*\{"]),
    },
    {
        "id": "8.6", "bloco": 8, "titulo": "Dados dentro de dados",
        "termos": ["nested dictionary", "JSON", "path"],
        "video": [],
        "cartao": "O valor de uma chave pode ser outro dicionário, ou uma lista. ==Para chegar lá, encadeie os colchetes==: `empresa[\"contato\"][\"email\"]`. **É assim que um JSON de verdade se parece**: camadas dentro de camadas. Leia de fora para dentro.",
        "exemplo": C('''
cliente = {
    "nome": "AgroVale",
    "contato": {"email": "ti@agrovale.com", "tel": "15 3000-0000"},
    "sensores": ["S1", "S2"],
}
print(cliente["contato"]["email"])
print(cliente["sensores"][-1])
cliente["contato"]["tel"] = "15 3111-1111"
print(cliente["contato"])
'''),
        "prever": P('''
d = {"a": {"b": {"c": 7}}}
print(d["a"]["b"]["c"])
''', ["7", "{'c': 7}", "Dá erro", "c"], 0,
            "Cada colchete ==desce uma camada==: a, depois b, depois c, que vale 7."),
        "investigar": P('''
d = {"lista": [10, 20]}
d["lista"].append(30)
print(len(d["lista"]))
''', ["3", "2", "1", "Dá erro"], 0,
            "d[\"lista\"] é uma lista de verdade: ==o append funciona direto nela==."),
        "exercicio": E("O dicionário `pedido` está no editor. Mostre `Cliente: AgroVale`, `E-mail: ti@agrovale.com` e `Itens: 3`.",
                       [([], "Cliente: AgroVale\nE-mail: ti@agrovale.com\nItens: 3")],
                       ["O nome está em pedido[\"cliente\"][\"nome\"].", "Os itens estão numa lista: len(pedido[\"itens\"])."],
                       '''
pedido = {"cliente": {"nome": "AgroVale", "email": "ti@agrovale.com"}, "itens": ["sensor", "cabo", "luva"]}
print("Cliente:", pedido["cliente"]["nome"])
print("E-mail:", pedido["cliente"]["email"])
print("Itens:", len(pedido["itens"]))
''', inicial='pedido = {"cliente": {"nome": "AgroVale", "email": "ti@agrovale.com"}, "itens": ["sensor", "cabo", "luva"]}',
                       deve=[r"\]\s*\[\s*[\"']"]),
        "desafio": E("O `cadastro` está no editor. Pergunte um cliente e quantos sensores novos ele comprou; some ao cadastro e mostre `AgroVale (Sorocaba): 15 sensores`. Cliente que não existe: `Cliente não encontrado`.",
                     [(["AgroVale", "3"], "AgroVale (Sorocaba): 15 sensores"), (["Lago Verde", "1"], "Cliente não encontrado")],
                     ["if nome in cadastro: e depois cadastro[nome][\"sensores\"] += novos.", "A cidade está em cadastro[nome][\"cidade\"]."],
                     '''
cadastro = {"AgroVale": {"cidade": "Sorocaba", "sensores": 12}, "Sítio Sol": {"cidade": "Itu", "sensores": 3}}
nome = input("Cliente? ")
novos = int(input("Sensores novos? "))
if nome in cadastro:
    cadastro[nome]["sensores"] += novos
    print(f"{nome} ({cadastro[nome]['cidade']}): {cadastro[nome]['sensores']} sensores")
else:
    print("Cliente não encontrado")
''', inicial='cadastro = {"AgroVale": {"cidade": "Sorocaba", "sensores": 12}, "Sítio Sol": {"cidade": "Itu", "sensores": 3}}'),
    },
    {
        "id": "8.7", "bloco": 8, "titulo": "Tuplas: dados que não mudam",
        "termos": ["tuple", "immutable", "unpacking"],
        "video": [(1, 8005, "Tuples"), (1, 8134, "Unpacking")],
        "cartao": "Uma ==tupla é como uma lista que não muda==: `ponto = (-23.5, -47.4)`. Use para dados fixos, como coordenadas. !!Tentar mudar dá TypeError!!. O ==desempacotamento== vale para elas: `lat, lon = ponto`. E o truque clássico para trocar valores: `a, b = b, a`.",
        "exemplo": C('''
ponto = (-23.50, -47.45)
lat, lon = ponto
print("Latitude:", lat)
print(len(ponto), ponto[1])
a, b = 1, 2
a, b = b, a
print(a, b)
'''),
        "prever": P('''
t = (1, 2, 3)
x, y, z = t
print(z, x)
''', ["3 1", "1 3", "(3, 1)", "Dá erro"], 0,
            "Cada variável ==recebe o valor da mesma posição==: x = 1, y = 2, z = 3."),
        "investigar": P('''
t = (1, 2)
t[0] = 9
''', ["(9, 2)", "Dá TypeError", "Dá IndexError", "(1, 2)"], 1,
            "Tuplas são imutáveis: **não aceitam troca de item**. Por isso são seguras para dados fixos.", erro="TypeError"),
        "exercicio": E("Pergunte dois números inteiros, guarde em `a` e `b` e **troque os valores** numa linha só, sem variável extra. Mostre `a = 7, b = 3` (para 3 e 7).",
                       [(["3", "7"], "a = 7, b = 3"), (["1", "1"], "a = 1, b = 1")],
                       ["Do lado direito, monte a tupla na ordem nova.", "a, b = b, a"],
                       '''
a = int(input("a? "))
b = int(input("b? "))
a, b = b, a
print(f"a = {a}, b = {b}")
''', deve=[r"a\s*,\s*b\s*=\s*b\s*,\s*a"]),
        "desafio": E("A lista `leituras` tem tuplas `(sensor, valor)`. Mostre só os sensores acima de 100 no formato `S2 → 130` e, no fim, a tupla de maior valor: `Maior: ('S2', 130)`.",
                     [([], "S2 → 130\nS3 → 101\nMaior: ('S2', 130)")],
                     ["for sensor, valor in leituras: desempacota cada tupla.", "Guarde a tupla inteira do maior: maior = (sensor, valor), comparando com maior[1]."],
                     '''
leituras = [("S1", 95), ("S2", 130), ("S3", 101)]
maior = leituras[0]
for sensor, valor in leituras:
    if valor > 100:
        print(f"{sensor} → {valor}")
    if valor > maior[1]:
        maior = (sensor, valor)
print("Maior:", maior)
''', inicial='leituras = [("S1", 95), ("S2", 130), ("S3", 101)]'),
    },
    {
        "id": "8.8", "bloco": 8, "titulo": "Sets: sem repetição",
        "termos": ["set", "union", "intersection"],
        "video": [],
        "cartao": "Um ==set guarda itens sem repetir e sem ordem==: `{\"a\", \"b\"}`. `set(lista)` **tira as repetições**. `s.add(x)` adiciona e `x in s` é muito rápido. Operações: `a | b` (união), `a & b` (o que tem nos dois) e `a - b` (o que só tem em a). !!Atenção!!: `{}` vazio é dicionário; set vazio é `set()`.",
        "exemplo": C('''
visitas = ["AgroVale", "Rio Azul", "AgroVale", "Sítio Sol", "Rio Azul"]
unicos = set(visitas)
print(len(unicos))
print(sorted(unicos))
semana1 = {"AgroVale", "Rio Azul"}
semana2 = {"Rio Azul", "Sítio Sol"}
print(sorted(semana1 & semana2))
print(sorted(semana1 | semana2))
'''),
        "prever": P('''
print(len(set([1, 2, 2, 3, 3, 3])))
''', ["3", "6", "1", "Dá erro"], 0,
            "O set ==guarda cada valor uma vez só==: 1, 2 e 3."),
        "investigar": P('''
a = {1, 2, 3}
b = {2, 3, 4}
print(sorted(a - b), sorted(b - a))
''', ["[1] [4]", "[1, 4] []", "[2, 3] [2, 3]", "[4] [1]"], 0,
            "a - b é ==o que está em a e não está em b==. A ordem importa na diferença. O sorted só deixa a saída em ordem."),
        "exercicio": E("Pergunte uma linha de códigos de sensores separados por espaço (com repetições) e mostre `Únicos: 3` e os códigos sem repetir, em ordem, separados por `, `.",
                       [(["S2 S1 S2 S3 S1"], "Únicos: 3\nS1, S2, S3"), (["S9"], "Únicos: 1\nS9")],
                       ["unicos = set(linha.split())", "\", \".join(sorted(unicos)) mostra em ordem."],
                       '''
unicos = set(input("Códigos? ").split())
print("Únicos:", len(unicos))
print(", ".join(sorted(unicos)))
''', deve=[r"set\("]),
        "desafio": E("Os sets `contrato` e `instalados` estão no editor. Mostre `Faltam instalar: S3, S4` (estão no contrato e não foram instalados) e `Fora do contrato: S9`, em ordem.",
                     [([], "Faltam instalar: S3, S4\nFora do contrato: S9")],
                     ["Diferença: contrato - instalados e instalados - contrato.", "Mostre com \", \".join(sorted(...))."],
                     '''
contrato = {"S1", "S2", "S3", "S4"}
instalados = {"S1", "S2", "S9"}
print("Faltam instalar:", ", ".join(sorted(contrato - instalados)))
print("Fora do contrato:", ", ".join(sorted(instalados - contrato)))
''', inicial='contrato = {"S1", "S2", "S3", "S4"}\ninstalados = {"S1", "S2", "S9"}', deve=[r"\w+\s*-\s*\w+"]),
    },
    {
        "id": "8.9", "bloco": 8, "titulo": "Agrupar por categoria",
        "termos": ["group by", "setdefault", "dict of lists"],
        "video": [],
        "cartao": "Para ==agrupar itens por categoria==, use um dicionário em que cada valor é uma lista. `grupos.setdefault(chave, []).append(item)` faz tudo: **cria a lista vazia na primeira vez** e depois só adiciona. Resultado: `{\"vazamento\": [\"Ana\", \"Caio\"], ...}`.",
        "exemplo": C('''
chamados = [("Ana", "vazamento"), ("Bia", "leitura"), ("Caio", "vazamento")]
grupos = {}
for cliente, tipo in chamados:
    grupos.setdefault(tipo, []).append(cliente)
for tipo, nomes in grupos.items():
    print(tipo, "→", ", ".join(nomes))
'''),
        "prever": P('''
g = {}
for n in [1, 2, 3, 4]:
    g.setdefault(n % 2, []).append(n)
print(g)
''', ["{1: [1, 3], 0: [2, 4]}", "{0: [2, 4], 1: [1, 3]}", "{1: 3, 0: 4}", "[[1, 3], [2, 4]]"], 0,
            "O 1 chega primeiro, então ==a chave 1 (ímpares) nasce primeiro==. Cada número vai para a lista do seu resto."),
        "investigar": P('''
d = {}
d.setdefault("x", []).append(1)
d.setdefault("x", []).append(2)
print(d)
''', ["{'x': [1, 2]}", "{'x': [2]}", "{'x': [1], 'x': [2]}", "Dá erro"], 0,
            "Na segunda vez a chave já existe: ==o setdefault devolve a lista que já está lá== e não cria outra."),
        "exercicio": E("A lista `leituras` (sensor, valor) está no editor. Agrupe os valores por sensor e mostre `S1: [95, 102]` e `S2: [130]`, na ordem em que os sensores aparecem.",
                       [([], "S1: [95, 102]\nS2: [130]")],
                       ["for sensor, valor in leituras: grupos.setdefault(sensor, []).append(valor)", "Depois, for sensor, valores in grupos.items(): print(f\"{sensor}: {valores}\")."],
                       '''
leituras = [("S1", 95), ("S2", 130), ("S1", 102)]
grupos = {}
for sensor, valor in leituras:
    grupos.setdefault(sensor, []).append(valor)
for sensor, valores in grupos.items():
    print(f"{sensor}: {valores}")
''', inicial='leituras = [("S1", 95), ("S2", 130), ("S1", 102)]', deve=[r"setdefault\("]),
        "desafio": E("Pergunte palavras numa linha e agrupe por primeira letra. Mostre cada letra em ordem alfabética, com as palavras dela em ordem: `a: agua, ar`.",
                     [(["sol agua sal ar"], "a: agua, ar\ns: sal, sol"), (["x"], "x: x")],
                     ["A chave é palavra[0]. Agrupe com setdefault.", "for letra in sorted(grupos): print(f\"{letra}: {', '.join(sorted(grupos[letra]))}\")"],
                     '''
grupos = {}
for palavra in input("Palavras? ").split():
    grupos.setdefault(palavra[0], []).append(palavra)
for letra in sorted(grupos):
    print(f"{letra}: {', '.join(sorted(grupos[letra]))}")
''', deve=[r"setdefault\("]),
    },
]

TESTE = [
    P('d = {"a": 1}\nd["a"] += 1\nprint(d["a"])', ["2", "1", "Dá erro", "{'a': 2}"], 0, "O valor da chave a vira 2.", conceito="8.2"),
    P('d = {"x": 1, "y": 2}\nprint(d.get("z", 0) + len(d))', ["2", "3", "Dá KeyError", "0"], 0, "get devolve 0; len é 2.", conceito="8.2"),
    P('c = {}\nfor x in "aab":\n    c[x] = c.get(x, 0) + 1\nprint(c["a"])', ["2", "1", "3", "Dá erro"], 0, "O a aparece duas vezes.", conceito="8.4"),
    P('a, b = (5, 6)\nprint(b)', ["6", "5", "(5, 6)", "Dá erro"], 0, "b recebe o segundo valor.", conceito="8.7"),
    P('print(len({1, 1, 2} | {2, 3}))', ["3", "5", "4", "2"], 0, "A união sem repetir: 1, 2 e 3.", conceito="8.8"),
]

PROJETO = {
    "id": "p8", "bloco": 8, "pasta": "projeto-8-inventario", "arquivo": "inventario.py",
    "titulo": "Inventário com reposição",
    "resumo": "Um controle de estoque por comandos de texto, com mínimo por item e lista do que precisa repor.",
    "conceitos": ["dicionários", "get e in", "split", "sorted"],
    "pedido": [
        "Leia comandos até `fim`: `entrada ITEM QTD`, `saida ITEM QTD` e `minimo ITEM QTD`.",
        "entrada mostra `Entrada: 10 sensor`. saida mostra `Saída: 3 sensor`, ou `Estoque insuficiente de sensor (tem 2)` se não houver o bastante. minimo mostra `Mínimo de sensor: 5`. Outro comando: `Comando inválido`.",
        "No fim, mostre `=== ESTOQUE ===`, cada item em ordem alfabética (`cabo: 12`) e `Repor: sensor` (itens abaixo do mínimo, separados por `, `) ou `Repor: nada`.",
    ],
    "modelo_saida": C('''
Entrada: 10 sensor
Entrada: 12 cabo
Saída: 7 sensor
Mínimo de sensor: 5
Estoque insuficiente de cabo (tem 12)
=== ESTOQUE ===
cabo: 12
sensor: 3
Repor: sensor
'''),
    "inicial": C('''
# Projeto 8: Inventário com reposição
# Mapa 5Qs
# ENTRADA: comandos "entrada|saida|minimo ITEM QTD" até fim
# FAZER: manter o estoque e os mínimos
# RESTRIÇÕES: saída maior que o estoque é recusada; comando errado avisa
# RESULTADO: as mensagens e o relatório do LEIAME.md
# PASSOS:
# 1. estoque = {} e minimos = {}
# 2. while True: ler; fim -> break; partes = linha.split()
# 3. if/elif para cada comando, usando estoque.get(item, 0)
# 4. no fim: for item in sorted(estoque) e a lista de reposição

'''),
    "solucao": C('''
estoque = {}
minimos = {}
while True:
    linha = input("Comando? ")
    if linha == "fim":
        break
    partes = linha.split()
    if len(partes) != 3:
        print("Comando inválido")
        continue
    comando = partes[0]
    item = partes[1]
    qtd = int(partes[2])
    if comando == "entrada":
        estoque[item] = estoque.get(item, 0) + qtd
        print(f"Entrada: {qtd} {item}")
    elif comando == "saida":
        if estoque.get(item, 0) < qtd:
            print(f"Estoque insuficiente de {item} (tem {estoque.get(item, 0)})")
        else:
            estoque[item] -= qtd
            print(f"Saída: {qtd} {item}")
    elif comando == "minimo":
        minimos[item] = qtd
        print(f"Mínimo de {item}: {qtd}")
    else:
        print("Comando inválido")
print("=== ESTOQUE ===")
repor = []
for item in sorted(estoque):
    print(f"{item}: {estoque[item]}")
    if estoque[item] < minimos.get(item, 0):
        repor.append(item)
print("Repor:", ", ".join(repor) if len(repor) > 0 else "nada")
'''),
    "casos": [
        {"entradas": ["entrada sensor 10", "entrada cabo 12", "saida sensor 7", "minimo sensor 5", "saida cabo 20", "fim"],
         "esperado": ["Entrada: 10 sensor", "Entrada: 12 cabo", "Saída: 7 sensor", "Mínimo de sensor: 5", "Estoque insuficiente de cabo (tem 12)",
                      "=== ESTOQUE ===", "cabo: 12", "sensor: 3", "Repor: sensor"]},
        {"entradas": ["entrada luva 4", "comprar luva 2", "fim"], "esperado": ["Entrada: 4 luva", "Comando inválido", "luva: 4", "Repor: nada"]},
    ],
}

MINI = [
    M("m8-1", 8, 1, "Agenda de contatos", "Nome e telefone num dicionário: o cadastro mais simples que existe.", "8.3", E(
        "Repita o menu até `0`: `1` pergunta nome e telefone e mostra `Salvo`; `2` pergunta um nome e mostra `Tel: 1111` ou `Não encontrado`; `3` mostra cada contato em ordem alfabética (`Ana: 1111`) ou `Agenda vazia`. Com `0`, mostre `Até logo`.",
        [(["1", "Bia", "2222", "1", "Ana", "1111", "2", "Ana", "2", "Caio", "3", "0"], "Salvo\nSalvo\nTel: 1111\nNão encontrado\nAna: 1111\nBia: 2222\nAté logo"),
         (["3", "0"], "Agenda vazia\nAté logo")],
        ["agenda = {} antes do laço. Salvar é agenda[nome] = tel.", "Buscar: if nome in agenda. Listar: for nome in sorted(agenda)."],
        '''
agenda = {}
while True:
    opcao = input("1 salvar, 2 buscar, 3 listar, 0 sair: ")
    if opcao == "0":
        break
    elif opcao == "1":
        nome = input("Nome? ")
        agenda[nome] = input("Telefone? ")
        print("Salvo")
    elif opcao == "2":
        nome = input("Nome? ")
        if nome in agenda:
            print("Tel:", agenda[nome])
        else:
            print("Não encontrado")
    elif opcao == "3":
        if len(agenda) == 0:
            print("Agenda vazia")
        for nome in sorted(agenda):
            print(f"{nome}: {agenda[nome]}")
print("Até logo")
''', deve=[r"=\s*\{\s*\}"])),
    M("m8-2", 8, 2, "Estoque com alerta de reposição", "Registros de estoque com mínimo por item, e o aviso do que comprar.", "8.5", E(
        "A lista `estoque` (item, qtd, minimo) está no editor. Pergunte movimentos no formato `item quantidade` até `fim` (quantidade positiva entra, negativa sai). Item desconhecido mostra `Item desconhecido: bomba`. No fim, mostre cada item (`sensor: 8`) e `Repor: cabo, luva` (abaixo do mínimo) ou `Nada para repor`.",
        [(["sensor 5", "cabo -2", "bomba 1", "fim"], "Item desconhecido: bomba\nsensor: 8\ncabo: 8\nluva: 2\nRepor: cabo, luva"),
         (["cabo 10", "luva 3", "fim"], "sensor: 3\ncabo: 20\nluva: 5\nRepor: sensor")],
        ["Para cada movimento, procure o registro: `for r in estoque:` e `if r[\"item\"] == item:`.",
         "Use uma flag para saber se achou; no fim, junte os itens com r[\"qtd\"] < r[\"minimo\"]."],
        '''
estoque = [
    {"item": "sensor", "qtd": 3, "minimo": 5},
    {"item": "cabo", "qtd": 10, "minimo": 12},
    {"item": "luva", "qtd": 2, "minimo": 4},
]
while True:
    linha = input("Movimento (ou fim)? ")
    if linha == "fim":
        break
    partes = linha.split()
    item = partes[0]
    qtd = int(partes[1])
    achou = False
    for r in estoque:
        if r["item"] == item:
            r["qtd"] += qtd
            achou = True
    if not achou:
        print("Item desconhecido:", item)
repor = []
for r in estoque:
    print(f"{r['item']}: {r['qtd']}")
    if r["qtd"] < r["minimo"]:
        repor.append(r["item"])
if len(repor) > 0:
    print("Repor:", ", ".join(repor))
else:
    print("Nada para repor")
''', inicial='estoque = [\n    {"item": "sensor", "qtd": 3, "minimo": 5},\n    {"item": "cabo", "qtd": 10, "minimo": 12},\n    {"item": "luva", "qtd": 2, "minimo": 4},\n]')),
    M("m8-3", 8, 3, "Chamados por categoria", "O relatório que todo gestor de suporte pede: quem abriu o quê.", "8.9", E(
        "Pergunte chamados no formato `cliente;categoria` até `fim`. Mostre cada categoria em ordem alfabética com a quantidade e os clientes sem repetir, em ordem: `vazamento (3): Ana, Caio`. Depois mostre `Mais comum: vazamento` (no empate, a primeira em ordem alfabética). Sem chamados, mostre `Nenhum chamado`.",
        [(["Ana;vazamento", "Bia;leitura", "Caio;vazamento", "Ana;vazamento", "fim"],
          "leitura (1): Bia\nvazamento (3): Ana, Caio\nMais comum: vazamento"),
         (["Ana;acesso", "Bia;leitura", "fim"], "acesso (1): Ana\nleitura (1): Bia\nMais comum: acesso"),
         (["fim"], "Nenhum chamado")],
        ["Agrupe com setdefault(categoria, []).append(cliente). A quantidade é o len da lista; os clientes únicos saem de sorted(set(lista)).",
         "Percorrendo as categorias em ordem e trocando o mais comum só quando len(...) for MAIOR, o empate fica com a primeira."],
        '''
grupos = {}
while True:
    linha = input("Chamado (ou fim)? ")
    if linha == "fim":
        break
    partes = linha.split(";")
    grupos.setdefault(partes[1], []).append(partes[0])
if len(grupos) == 0:
    print("Nenhum chamado")
else:
    mais = ""
    maior = 0
    for categoria in sorted(grupos):
        clientes = grupos[categoria]
        print(f"{categoria} ({len(clientes)}): {', '.join(sorted(set(clientes)))}")
        if len(clientes) > maior:
            maior = len(clientes)
            mais = categoria
    print("Mais comum:", mais)
''', deve=[r"setdefault\(", r"set\("])),
]

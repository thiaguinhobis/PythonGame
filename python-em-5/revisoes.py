# "Revise a IA": em alguns degraus, depois do exercício, aparece um código que "a IA"
# escreveu para um pedido. O aluno toca na linha com erro (ou em "Não tem erro"),
# diz por quê e corrige mexendo o mínimo. É o trabalho das vagas de avaliação de
# código de IA. Cerca de 1 em cada 5 está certo, para treinar não acusar à toa.
# O erro só usa o que o degrau (e os anteriores) já ensinaram: o validador confere.
from base import R

REVISOES = {
    "0.3": R("Mostre `Total: 30`, fazendo a conta 10 + 20 no Python.", '''
print("Total:", "10 + 20")
''', [1], "Com aspas, `10 + 20` é só texto e aparece do jeito que está. ==Sem aspas, o Python faz a conta==.",
        [([], "Total: 30")], solucao='''
print("Total:", 10 + 20)
''', motivos=["A conta está entre aspas, então vira texto e não é calculada", "Falta um sinal de igual",
              "O print não aceita vírgula", "O 30 precisa vir escrito no código"],
        dicas=["Rode o código da IA: o que aparece no lugar do 30?", "Tire as aspas só da conta. O texto `Total:` continua com aspas."],
        deve=[r"10\s*\+\s*20"]),

    "0.4": R("Mostre o status dos 3 sensores, um por linha: S1, S2 e S3 online.", '''
# Status dos sensores
print("S1 online")
# print("S2 online")
print("S3 online")
''', [3], "IAs às vezes ==deixam uma linha comentada== de algum teste. O `#` desliga a linha e o S2 nunca aparece. O comentário da linha 1 está certo e fica.",
        [([], "S1 online\nS2 online\nS3 online")], solucao='''
# Status dos sensores
print("S1 online")
print("S2 online")
print("S3 online")
''', motivos=["A linha do S2 virou comentário e o Python ignora", "O comentário da linha 1 quebra o programa",
              "Faltam aspas no S2", "Os prints estão fora de ordem"],
        dicas=["Compare a saída com o pedido: qual sensor sumiu?", "Apague só o # (e o espaço) do começo da linha do S2."]),

    "0.5": R("Mostre `Alerta: vazamento no setor 2`.", '''
echo("Alerta: vazamento no setor 2")
''', [1], "`echo` existe em outras linguagens, não no Python. ==IA às vezes mistura linguagens==, e o NameError avisa. A função certa é `print`.",
        [([], "Alerta: vazamento no setor 2")], solucao='''
print("Alerta: vazamento no setor 2")
''', motivos=["A função echo não existe no Python: a IA inventou (NameError)", "Faltam aspas no texto",
              "O texto é longo demais para uma linha", "Falta fechar o parêntese"],
        dicas=["Rode o código da IA e leia o tipo do erro.", "Troque só o nome da função pela que mostra texto na tela."]),

    "1.2": R("A leitura começa em 100 L e depois muda para 130 L. Mostre as duas, na ordem: `Leitura: 100` e `Leitura: 130`.", '''
litros = 100
print("Leitura:", litros)
litros = 130
print("Leitura:", litros)
''', [], "Está certo: cada print usa ==o valor que a variável tinha naquele momento==. Achar erro onde não tem também é um erro de revisor.",
        [([], "Leitura: 100\nLeitura: 130")]),

    "1.6": R("Pergunte o nome do cliente e mostre `Olá, AgroVale` (com o nome que foi digitado).", '''
nome = input("Cliente? ")
print("Olá,", "nome")
''', [2], "Entre aspas, `nome` é só a palavra nome. ==Sem aspas, é a variável== com o que foi digitado.",
        [(["AgroVale"], "Olá, AgroVale"), (["Rio Azul"], "Olá, Rio Azul")], solucao='''
nome = input("Cliente? ")
print("Olá,", nome)
''', motivos=["nome está entre aspas: aparece a palavra, não o valor digitado", "Falta converter com int()",
              "O input precisa vir depois do print", "A vírgula do print cola os textos"],
        dicas=["Rode com o nome AgroVale: o que aparece depois do Olá?", "Tire as aspas de volta da variável."]),

    "1.7": R("Pergunte quantos sensores o cliente tem e mostre quantos terá com 1 a mais: `Com o novo: 5`.", '''
sensores = input("Quantos sensores? ")
print("Com o novo:", sensores + 1)
''', [1, 2], "`input()` ==sempre devolve texto==, e texto + número dá TypeError. Converta com `int()`, na linha 1 ou na conta.",
        [(["4"], "Com o novo: 5"), (["10"], "Com o novo: 11")], solucao='''
sensores = int(input("Quantos sensores? "))
print("Com o novo:", sensores + 1)
''', motivos=["input devolve texto; precisa de int() antes de somar", "O + não funciona com números",
              "Faltam aspas no 1", "O print não aceita conta"],
        dicas=["Rode o código da IA e leia o tipo do erro.", "Embrulhe o input com int( ... )."]),

    "2.3": R("Mostre `Cliente: AgroVale, 3 sensores` usando as variáveis.", '''
cliente = "AgroVale"
sensores = 3
print("Cliente: {cliente}, {sensores} sensores")
''', [3], "Sem o `f`, é um texto comum e ==as chaves aparecem do jeito que estão==. Erro clássico, de IA e de gente.",
        [([], "Cliente: AgroVale, 3 sensores")], solucao='''
cliente = "AgroVale"
sensores = 3
print(f"Cliente: {cliente}, {sensores} sensores")
''', motivos=["Falta o f antes das aspas: as chaves aparecem como texto", "Chaves não funcionam com números",
              "Falta str() no 3", "Variáveis não podem ir dentro do print"],
        dicas=["Rode e veja: as chaves aparecem na tela?", "Uma letra só, antes das aspas, resolve."],
        deve=[r"\{cliente\}", r"\{sensores\}"]),

    "2.5": R("Pergunte o código do sensor e mostre em maiúsculas: `Código: S12A`.", '''
codigo = input("Código? ")
codigo.upper()
print("Código:", codigo)
''', [2, 3], "!!O texto original não muda!!: `codigo.upper()` cria um texto novo, e ele se perde. Guarde o resultado: `codigo = codigo.upper()`.",
        [(["s12a"], "Código: S12A"), (["br-7"], "Código: BR-7")], solucao='''
codigo = input("Código? ")
codigo = codigo.upper()
print("Código:", codigo)
''', motivos=["upper() devolve um texto novo, mas ninguém guardou o resultado", "upper não existe no Python",
              "Falta o f no print", "O input já vem em maiúsculas"],
        dicas=["Rode com s12a: o código saiu em maiúsculas?", "Guarde o que o método devolve na própria variável."]),

    "2.6": R("Troque os hífens do código por espaços e conte quantos havia: `BR 2026 SOR` e `Hífens: 2`.", '''
codigo = "BR-2026-SOR"
print(codigo.replace("-", " "))
print("Hífens:", codigo.count("-"))
''', [], "Está certo. Parece que o replace estragou o count, mas ==replace devolve um texto novo==: o `codigo` original ainda tem os hífens.",
        [([], "BR 2026 SOR\nHífens: 2")]),

    "2.7": R("Pergunte um código de país e mostre a primeira letra: `Primeira letra: B` para BR.", '''
codigo = input("Código? ")
print("Primeira letra:", codigo[1])
''', [2], "==O índice começa em 0==: `codigo[1]` é a segunda letra. Errar por um (off-by-one) é o bug mais comum que existe.",
        [(["BR"], "Primeira letra: B"), (["AR"], "Primeira letra: A")], solucao='''
codigo = input("Código? ")
print("Primeira letra:", codigo[0])
''', motivos=["O índice começa em 0: [1] é a segunda letra", "Falta converter para int",
              "O certo seria [-1]", "Índice só funciona com números"],
        dicas=["Rode com BR: que letra apareceu?", "Troque só o número dentro dos colchetes."]),

    "3.2": R("Pergunte quantas garrafas foram produzidas e mostre quantas caixas de 12 ficam completas: `Caixas: 4` para 50 garrafas.", '''
garrafas = int(input("Garrafas? "))
caixas = garrafas / 12
print("Caixas:", caixas)
''', [2], "`50 / 12` dá 4.1666… ==Caixa completa é divisão inteira==: `//`. O código roda sem erro na tela, por isso esse bug passa batido.",
        [(["50"], "Caixas: 4"), (["24"], "Caixas: 2")], solucao='''
garrafas = int(input("Garrafas? "))
caixas = garrafas // 12
print("Caixas:", caixas)
''', motivos=["A barra simples dá decimais; caixa completa pede a divisão inteira", "Falta o int() no input",
              "O certo seria o resto da divisão", "O print está errado"],
        dicas=["Rode com 24: deu 2 ou 2.0?", "Troque um operador por outro que você viu no 3.2."]),

    "3.3": R("Pergunte duas leituras e mostre a média: `Média: 15.0` para 10 e 20.", '''
a = float(input("Leitura 1? "))
b = float(input("Leitura 2? "))
media = a + b / 2
print("Média:", media)
''', [3], "Pela ordem da matemática, `a + b / 2` ==divide só o b==: com 10 e 20 dá 20.0. O certo é `(a + b) / 2`.",
        [(["10", "20"], "Média: 15.0"), (["7", "8"], "Média: 7.5")], solucao='''
a = float(input("Leitura 1? "))
b = float(input("Leitura 2? "))
media = (a + b) / 2
print("Média:", media)
''', motivos=["A divisão acontece antes da soma: faltam parênteses", "Precisa da divisão inteira",
              "float não serve para média", "A média precisa de round()"],
        dicas=["Faça a conta à mão com 10 e 20, na ordem da matemática.", "Parênteses vêm antes de tudo."]),

    "3.4": R("Some as três leituras do dia (120, 95 e 300) aos poucos e mostre `Total: 515 L`.", '''
total = 0
total =+ 120
total =+ 95
total =+ 300
print(f"Total: {total} L")
''', [2, 3, 4], "`total =+ 120` é lido como `total = +120`: ==troca o valor em vez de somar==. Nada de erro na tela, só o total errado (300). O certo é `+=`.",
        [([], "Total: 515 L")], solucao='''
total = 0
total += 120
total += 95
total += 300
print(f"Total: {total} L")
''', motivos=["Os sinais estão invertidos: cada linha troca o total em vez de somar", "total precisa começar em 1",
              "Falta o int()", "A f-string está errada"],
        dicas=["Rode: o total deu 300. De onde veio esse número?", "Olhe a ordem dos dois sinais nas linhas 2, 3 e 4."],
        deve=[r"\+=\s*120", r"\+=\s*95", r"\+=\s*300"]),

    "3.5": R("Pergunte o valor de uma conta e mostre arredondado em 2 casas: `Conta: R$ 10.46` para 10.456.", '''
valor = float(input("Valor? "))
print("Conta: R$", round(valor, 2))
''', [], "Está certo: `round(valor, 2)` ==arredonda de verdade== para 2 casas. Saber dizer \"pode seguir\" também é revisar.",
        [(["10.456"], "Conta: R$ 10.46"), (["3.14159"], "Conta: R$ 3.14")]),

    "3.8": R("Some 0.1 L e 0.2 L de duas leituras e mostre `Total: 0.30 L`.", '''
total = 0.1 + 0.2
print(f"Total: {total} L")
''', [2], "`0.1 + 0.2` dá 0.30000000000000004: ==o float erra na última casa==. Para mostrar, formate com `{total:.2f}`.",
        [([], "Total: 0.30 L")], solucao='''
total = 0.1 + 0.2
print(f"Total: {total:.2f} L")
''', motivos=["O float erra na última casa; falta formatar com 2 casas", "0.1 + 0.2 dá 0.3 certinho; o erro é outro",
              "Precisa de int()", "Não dá para somar decimais"],
        dicas=["Rode e veja quantas casas aparecem.", "O formato de 2 casas do degrau 2.4 resolve dentro das chaves."],
        deve=[r"0\.1\s*\+\s*0\.2"]),
    # ---------- bloco 4 ----------
    "4.4": R("Classifique a pressão (inteiro): 60 ou mais é `Alta`, de 20 a 59 é `Normal` e abaixo de 20 é `Baixa`.", """
pressao = int(input("Pressão? "))
if pressao > 60:
    print("Alta")
elif pressao >= 20:
    print("Normal")
else:
    print("Baixa")
""", [2], "O pedido diz ==60 ou mais==, e `> 60` deixa o 60 de fora: ele cai em Normal. Erro de limite é o bug mais comum de IA em faixas. Teste sempre o valor da borda.",
        [(["75"], "Alta"), (["60"], "Alta"), (["20"], "Normal"), (["10"], "Baixa")], solucao="""
pressao = int(input("Pressão? "))
if pressao >= 60:
    print("Alta")
elif pressao >= 20:
    print("Normal")
else:
    print("Baixa")
""", motivos=["Com > o 60 fica de fora; o pedido diz 60 ou mais", "O elif deveria ser outro if",
              "Falta converter com int()", "O else nunca roda"],
        dicas=["Rode com 60: o que deveria aparecer?", "Troque um sinal na linha do primeiro if."]),

    "4.5": R("Mostre `Alerta: bomba a seco` só quando o nível estiver abaixo de 20 **e** a bomba estiver ligada (`s`). Senão, `Tudo certo`.", """
nivel = int(input("Nível? "))
bomba = input("Bomba ligada (s/n)? ")
if nivel < 20 or bomba == "s":
    print("Alerta: bomba a seco")
else:
    print("Tudo certo")
""", [3], "Com `or`, basta ==uma== das condições para o alerta tocar: a bomba ligada com o tanque cheio já dispara. O pedido quer as duas juntas: `and`.",
        [(["10", "s"], "Alerta: bomba a seco"), (["50", "s"], "Tudo certo"), (["10", "n"], "Tudo certo")], solucao="""
nivel = int(input("Nível? "))
bomba = input("Bomba ligada (s/n)? ")
if nivel < 20 and bomba == "s":
    print("Alerta: bomba a seco")
else:
    print("Tudo certo")
""", motivos=["Com or basta uma condição; o pedido quer as duas, com and", "Falta o int() na bomba",
              "O sinal certo seria <=", "O else deveria vir antes do if"],
        dicas=["Rode com nível 50 e bomba s: o alerta deveria tocar?", "Troque só a palavra que junta as duas condições."]),

    "4.6": R("Pergunte o código do pedido e mostre `País atendido` se ele tiver `BR` ou `AR`; senão, `País não atendido`.", """
codigo = input("Código? ")
if "BR" or "AR" in codigo:
    print("País atendido")
else:
    print("País não atendido")
""", [2], "O Python lê `\"BR\" or (\"AR\" in codigo)`. Texto não vazio é verdade, então ==o if sempre passa==. Cada lado precisa do seu `in`: `\"BR\" in codigo or \"AR\" in codigo`.",
        [(["BR-1020"], "País atendido"), (["AR-77"], "País atendido"), (["CL-500"], "País não atendido")], solucao="""
codigo = input("Código? ")
if "BR" in codigo or "AR" in codigo:
    print("País atendido")
else:
    print("País não atendido")
""", motivos=["O \"BR\" sozinho é sempre verdade: cada lado precisa do seu in", "O certo seria and no lugar de or",
              "in não funciona com texto", "Faltam parênteses no print"],
        dicas=["Rode com CL-500: qual mensagem aparece?", "Escreva o `in codigo` também depois do BR."]),

    "4.8": R("Pergunte uma observação. Se a pessoa deixar em branco (ou só espaços), mostre `Sem observação`; senão, `Observação salva`.", """
obs = input("Observação? ").strip()
if obs:
    print("Observação salva")
else:
    print("Sem observação")
""", [], "Está certo: depois do `strip()`, ==texto vazio é falso== e o if cai no else. Usar o próprio texto como condição é o jeito pythônico.",
        [(["vazou no setor 2"], "Observação salva"), ([""], "Sem observação"), (["   "], "Sem observação")]),

    # ---------- bloco 5 ----------
    "5.1": R("Pergunte quantos sensores e mostre `Sensor 1`, `Sensor 2`… até o último, um por linha, com while.", """
n = int(input("Quantos sensores? "))
i = 1
while i < n:
    print("Sensor", i)
    i += 1
""", [3], "Com `<`, o laço para ==um antes do último==: para 3 sensores, mostra só 2. Começando em 1 e indo até n, a condição é `i <= n`.",
        [(["3"], "Sensor 1\nSensor 2\nSensor 3"), (["1"], "Sensor 1")], solucao="""
n = int(input("Quantos sensores? "))
i = 1
while i <= n:
    print("Sensor", i)
    i += 1
""", motivos=["Com < o último sensor fica de fora", "O i precisa começar em 0",
              "Falta o break", "O i += 1 deveria vir antes do print"],
        dicas=["Rode com 3: quantos sensores aparecem?", "Troque o sinal da condição do while."]),

    "5.2": R("Pergunte quantas leituras e depois cada uma (inteiros). Mostre a soma: `Soma: 60` para 10, 20 e 30.", """
quantidade = int(input("Quantas leituras? "))
contador = 0
while contador < quantidade:
    total = 0
    leitura = int(input("Leitura? "))
    total += leitura
    contador += 1
print("Soma:", total)
""", [4], "O `total = 0` está ==dentro do laço==: a cada volta o total zera e só a última leitura sobra. O acumulador começa uma vez, antes do laço.",
        [(["3", "10", "20", "30"], "Soma: 60"), (["2", "5", "6"], "Soma: 11")], solucao="""
quantidade = int(input("Quantas leituras? "))
contador = 0
total = 0
while contador < quantidade:
    leitura = int(input("Leitura? "))
    total += leitura
    contador += 1
print("Soma:", total)
""", motivos=["O total zera a cada volta porque começa dentro do laço", "O contador deveria começar em 1",
              "Falta converter a leitura com int()", "O print deveria ficar dentro do laço"],
        dicas=["Rode com 10, 20 e 30: a soma deu qual leitura?", "Mude a linha do total = 0 de lugar, para antes do while."]),

    "5.6": R("Pergunte a senha até a pessoa acertar `agua123`. No fim, mostre quantas tentativas foram: `Tentativas: 3`.", """
tentativas = 0
while True:
    senha = input("Senha? ")
    tentativas += 1
    if senha == "agua123":
        break
print("Tentativas:", tentativas)
""", [], "Está certo: a tentativa ==conta antes do teste==, então o acerto também entra na conta. O `while True` com `break` é o padrão para repetir até dar certo.",
        [(["123", "agua", "agua123"], "Tentativas: 3"), (["agua123"], "Tentativas: 1")]),

    "5.9": R("Pergunte um código e mostre `Tem número` se ele tiver pelo menos um dígito; senão, `Sem número`.", """
codigo = input("Código? ")
tem_numero = False
for c in codigo:
    if c in "0123456789":
        tem_numero = True
    else:
        tem_numero = False
if tem_numero:
    print("Tem número")
else:
    print("Sem número")
""", [6, 7], "O `else` ==desliga a flag de novo== a cada letra: só vale o último caractere. Uma flag de busca só liga; quem começa desligada é a linha antes do laço.",
        [(["BR2026X"], "Tem número"), (["S7"], "Tem número"), (["ABC"], "Sem número")], solucao="""
codigo = input("Código? ")
tem_numero = False
for c in codigo:
    if c in "0123456789":
        tem_numero = True
if tem_numero:
    print("Tem número")
else:
    print("Sem número")
""", motivos=["O else desliga a flag a cada letra; só vale o último caractere", "A flag deveria começar True",
              "in não funciona com texto", "Falta um break no else"],
        dicas=["Rode com BR2026X: o último caractere é número?", "Apague o else e a linha dentro dele."]),

    # ---------- bloco 6 ----------
    "6.1": R("Mostre a última cidade da lista sem escrever o nome: `Última: Itu`.", """
cidades = ["Sorocaba", "Votorantim", "Salto", "Itu"]
print("Última:", cidades[len(cidades)])
""", [2], "A lista tem 4 itens, nos índices ==de 0 a 3==: o índice 4 não existe e dá IndexError. O último é `cidades[-1]`.",
        [([], "Última: Itu")], solucao="""
cidades = ["Sorocaba", "Votorantim", "Salto", "Itu"]
print("Última:", cidades[-1])
""", motivos=["Os índices vão de 0 a 3; o 4 não existe", "len não funciona com listas",
              "Falta o append", "A lista precisa estar em ordem"],
        dicas=["Rode e leia o tipo do erro.", "O índice -1 pega o último, seja qual for o tamanho."],
        deve=[r"cidades\["]),

    "6.5": R("Pergunte quantas leituras e cada uma (inteiros) e mostre a lista em ordem: `Ordenadas: [10, 20, 30]`.", """
n = int(input("Quantas? "))
leituras = []
for i in range(n):
    leituras.append(int(input("Leitura? ")))
ordenadas = leituras.sort()
print("Ordenadas:", ordenadas)
""", [5], "`.sort()` ordena a própria lista e ==devolve None==. Por isso aparece `Ordenadas: None`. Para receber uma lista nova, use `sorted(leituras)`.",
        [(["3", "30", "10", "20"], "Ordenadas: [10, 20, 30]"), (["2", "8", "7"], "Ordenadas: [7, 8]")], solucao="""
n = int(input("Quantas? "))
leituras = []
for i in range(n):
    leituras.append(int(input("Leitura? ")))
ordenadas = sorted(leituras)
print("Ordenadas:", ordenadas)
""", motivos=[".sort() ordena a lista e devolve None; o certo é sorted()", "Falta o int() no append",
              "range(n) pula a última leitura", "Listas não podem ser ordenadas"],
        dicas=["Rode: o que aparece depois de Ordenadas?", "Troque o .sort() pela função que devolve uma lista nova."]),

    "6.6": R("Pergunte leituras separadas por espaço e mostre quantas passam de 100: `Acima de 100: 2` para `90 150 120`.", """
linha = input("Leituras? ")
acima = 0
for p in linha.split():
    if p > 100:
        acima += 1
print("Acima de 100:", acima)
""", [4], "O `split()` ==devolve textos==, e comparar texto com número dá TypeError. Converta cada pedaço: `int(p) > 100`.",
        [(["90 150 120"], "Acima de 100: 2"), (["50"], "Acima de 100: 0")], solucao="""
linha = input("Leituras? ")
acima = 0
for p in linha.split():
    if int(p) > 100:
        acima += 1
print("Acima de 100:", acima)
""", motivos=["Cada pedaço do split é texto; falta int() antes de comparar", "O split precisa de vírgula",
              "O acima deveria começar em 1", "O for não percorre listas"],
        dicas=["Rode e leia o tipo do erro.", "Embrulhe o p com int( ... ) na comparação."]),

    "6.7": R("Mostre cada sensor com a sua leitura, na ordem das listas: `S1: 95 L/h`.", """
sensores = ["S1", "S2", "S3"]
leituras = [95, 130, 88]
for s, l in zip(sensores, leituras):
    print(f"{s}: {l} L/h")
""", [], "Está certo: o `zip` ==junta as duas listas par a par==, e o for desempacota cada par em `s` e `l`.",
        [([], "S1: 95 L/h\nS2: 130 L/h\nS3: 88 L/h")]),

    "6.8": R("Ordene uma cópia da lista e mostre as duas: `Original: [30, 10, 20]` e `Ordenada: [10, 20, 30]`.", """
original = [30, 10, 20]
copia = original
copia.sort()
print("Original:", original)
print("Ordenada:", copia)
""", [2], "`copia = original` ==não copia==: cria um apelido para a mesma lista, e ordenar um ordena os dois. Para copiar de verdade, `original.copy()`.",
        [([], "Original: [30, 10, 20]\nOrdenada: [10, 20, 30]")], solucao="""
original = [30, 10, 20]
copia = original.copy()
copia.sort()
print("Original:", original)
print("Ordenada:", copia)
""", motivos=["copia = original é um apelido, não uma cópia: as duas mudam", "O sort() deveria ser sorted()",
              "A lista original precisa estar em ordem", "O print não mostra listas"],
        dicas=["Rode: a lista original continuou como era?", "Use o método de lista que faz uma cópia."],
        deve=[r"original\.copy\(\)", r"copia\.sort\(\)"]),

    # ---------- bloco 7 ----------
    "7.3": R("Crie `com_taxa(valor)`, que devolve o valor com 10% de taxa. Pergunte a conta e mostre `Com taxa: 110.00`.", """
def com_taxa(valor):
    total = valor * 1.1
    return

conta = float(input("Conta? "))
print(f"Com taxa: {com_taxa(conta):.2f}")
""", [3], "Um `return` vazio ==devolve None==, e None não tem formato de 2 casas: dá TypeError. A conta foi feita, mas não saiu da função: `return total`.",
        [(["100"], "Com taxa: 110.00"), (["50"], "Com taxa: 55.00")], solucao="""
def com_taxa(valor):
    total = valor * 1.1
    return total

conta = float(input("Conta? "))
print(f"Com taxa: {com_taxa(conta):.2f}")
""", motivos=["O return está vazio: a função devolve None, não o total", "A taxa de 10% é * 0.1",
              "Falta o int() na conta", "A função precisa de print"],
        dicas=["Rode e leia a mensagem: de onde vem o None?", "Diga ao return o que ele deve devolver."]),

    "7.5": R("Use `formatar(valor, moeda=\"R$\")` para mostrar um preço em dólar: `US$ 5.50` para 5.5.", """
def formatar(valor, moeda="R$"):
    return f"{moeda} {valor:.2f}"

preco = float(input("Preço em dólar? "))
print(formatar("US$", preco))
""", [5], "Os argumentos ==vão na ordem dos parâmetros==: o primeiro vira `valor`. Aqui o texto `US$` caiu no valor e quebrou o formato. Use `formatar(preco, \"US$\")` ou `moeda=\"US$\"`.",
        [(["5.5"], "US$ 5.50"), (["10"], "US$ 10.00")], solucao="""
def formatar(valor, moeda="R$"):
    return f"{moeda} {valor:.2f}"

preco = float(input("Preço em dólar? "))
print(formatar(preco, "US$"))
""", motivos=["Os argumentos estão trocados: o primeiro vira o valor", "O valor padrão R$ não deixa mudar a moeda",
              "Falta o return", "O float não aceita 2 casas"],
        dicas=["Olhe a ordem dos parâmetros no def.", "Troque a ordem dos dois argumentos na chamada (ou nomeie a moeda)."]),

    "7.7": R("Crie `adicionar(estoque, litros)` que devolve o estoque novo. Comece com 100, pergunte os litros que entraram e mostre `Estoque: 150`.", """
def adicionar(estoque, litros):
    estoque = estoque + litros

estoque = 100
litros = int(input("Litros que entraram? "))
adicionar(estoque, litros)
print("Estoque:", estoque)
""", [2, 6], "O `estoque` de dentro da função ==é outra variável==: mudar ele não muda o de fora. O jeito profissional: a função devolve com `return` e quem chama guarda o resultado.",
        [(["50"], "Estoque: 150"), (["0"], "Estoque: 100")], solucao="""
def adicionar(estoque, litros):
    return estoque + litros

estoque = 100
litros = int(input("Litros que entraram? "))
estoque = adicionar(estoque, litros)
print("Estoque:", estoque)
""", motivos=["A função muda só a variável dela; precisa devolver e guardar o resultado", "Falta o global",
              "O estoque deveria começar em 0", "Os parâmetros estão na ordem errada"],
        dicas=["Rode com 50: o estoque mudou?", "Linha 2: devolva a conta. Linha 6: guarde o que a função devolveu."]),

    "7.8": R("Crie uma função documentada que converte litros em m³. Pergunte os litros e mostre `2.5 m³` para 2500.", """
def litros_para_m3(litros: float) -> float:
    """ + '"""Converte litros em metros cúbicos."""' + """
    return litros / 1000

valor = float(input("Litros? "))
print(f"{litros_para_m3(valor):.1f} m³")
""", [], "Está certo: docstring, tipos e ==um return com a conta==. Os tipos só documentam; quem garante o resultado são os testes.",
        [(["2500"], "2.5 m³"), (["800"], "0.8 m³")]),

    # ---------- bloco 8 ----------
    "8.1": R("Mostre `S7 está em Itu`, pegando cada valor do dicionário pela chave.", """
sensor = {"id": "S7", "cidade": "Itu", "leitura": 130}
print(f"{sensor['id']} está em {sensor['Cidade']}")
""", [2], "Chave de dicionário ==diferencia maiúscula de minúscula==: `Cidade` não existe, só `cidade`. O KeyError mostra a chave que faltou.",
        [([], "S7 está em Itu")], solucao="""
sensor = {"id": "S7", "cidade": "Itu", "leitura": 130}
print(f"{sensor['id']} está em {sensor['cidade']}")
""", motivos=["A chave é cidade, com minúscula; Cidade não existe", "f-string não aceita dicionário",
              "Falta o .get()", "A leitura também precisa aparecer"],
        dicas=["Rode e leia qual chave o KeyError aponta.", "Compare a chave do print com as do dicionário."],
        deve=[r"sensor\[\s*['\"]cidade['\"]\s*\]"]),

    "8.3": R("Pergunte um cliente e mostre o consumo, `AgroVale: 320 m³`, ou `Cliente não encontrado`.", """
consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}
cliente = input("Cliente? ")
if cliente in consumo.values():
    print(f"{cliente}: {consumo[cliente]} m³")
else:
    print("Cliente não encontrado")
""", [3], "`in consumo.values()` procura ==nos números==, não nos nomes: nenhum cliente é achado. O `in` direto no dicionário já procura nas chaves.",
        [(["AgroVale"], "AgroVale: 320 m³"), (["Rio Azul"], "Rio Azul: 480 m³"), (["Lago Verde"], "Cliente não encontrado")], solucao="""
consumo = {"AgroVale": 320, "Sítio Sol": 150, "Rio Azul": 480}
cliente = input("Cliente? ")
if cliente in consumo:
    print(f"{cliente}: {consumo[cliente]} m³")
else:
    print("Cliente não encontrado")
""", motivos=["values() tem os consumos; o nome é chave, e in consumo procura nas chaves", "Falta o int() no input",
              "Dicionário não aceita in", "O else nunca roda"],
        dicas=["Rode com AgroVale: ele foi achado?", "Tire o .values() e procure direto no dicionário."]),

    "8.4": R("Pergunte uma frase e mostre quantas vezes cada palavra aparece, na ordem em que aparecem: `água: 2`.", """
frase = input("Frase? ")
contagem = {}
for palavra in frase.split():
    if palavra in contagem:
        contagem[palavra] = 1
    else:
        contagem[palavra] = 1
for palavra, n in contagem.items():
    print(f"{palavra}: {n}")
""", [5], "Quando a palavra já está no dicionário, ==ela precisa somar 1==, não voltar a 1. Os dois caminhos fazem a mesma coisa: sinal de bug.",
        [(["água limpa água boa"], "água: 2\nlimpa: 1\nboa: 1"), (["ok"], "ok: 1")], solucao="""
frase = input("Frase? ")
contagem = {}
for palavra in frase.split():
    if palavra in contagem:
        contagem[palavra] += 1
    else:
        contagem[palavra] = 1
for palavra, n in contagem.items():
    print(f"{palavra}: {n}")
""", motivos=["Palavra repetida volta a 1 em vez de somar 1", "O split corta as palavras ao meio",
              "O dicionário deveria começar com as palavras", "items() não mostra os números"],
        dicas=["Rode com água limpa água boa: quanto deu água?", "No caminho de quem já existe, some em vez de trocar."]),

    "8.5": R("Mostre quantos clientes estão no plano pro: `Clientes no plano pro: 2`.", """
clientes = [{"nome": "AgroVale", "plano": "pro"}, {"nome": "Sítio Sol", "plano": "básico"}, {"nome": "Rio Azul", "plano": "pro"}]
pro = 0
for c in clientes:
    if c["plano"] == "pro":
        pro += 1
print("Clientes no plano pro:", pro)
""", [], "Está certo: cada `c` é ==um dicionário da lista==, e `c[\"plano\"]` lê o plano daquele cliente.",
        [([], "Clientes no plano pro: 2")]),

    "8.7": R("Pergunte o sensor principal e o reserva e troque os dois numa linha só: `Principal: S2 | Reserva: S1` para S1 e S2.", """
principal = input("Principal? ")
reserva = input("Reserva? ")
principal = reserva
reserva = principal
print(f"Principal: {principal} | Reserva: {reserva}")
""", [3, 4], "Depois da linha 3, o valor antigo do principal ==já se perdeu==, e os dois ficam iguais. A troca com tupla faz tudo de uma vez: `principal, reserva = reserva, principal`.",
        [(["S1", "S2"], "Principal: S2 | Reserva: S1"), (["A", "B"], "Principal: B | Reserva: A")], solucao="""
principal = input("Principal? ")
reserva = input("Reserva? ")
principal, reserva = reserva, principal
print(f"Principal: {principal} | Reserva: {reserva}")
""", motivos=["A linha 3 apaga o valor antigo antes de ele ser usado: os dois ficam iguais", "Falta o int() nos inputs",
              "As linhas 3 e 4 estão na ordem errada", "A f-string não mostra a barra"],
        dicas=["Rode com S1 e S2: o que aparece nos dois?", "Troque as linhas 3 e 4 por uma troca com tupla."],
        deve=[r"principal\s*,\s*reserva\s*=\s*reserva\s*,\s*principal"]),

    "8.8": R("Pergunte os códigos de sensores separados por espaço e mostre quantos são diferentes: `Únicos: 3`.", """
codigos = input("Códigos? ").split()
unicos = set(codigos)
print("Únicos:", len(codigos))
""", [3], "O set foi criado, mas ==o len conta a lista== com as repetições. Revise se cada variável criada está sendo usada.",
        [(["S2 S1 S2 S3 S1"], "Únicos: 3"), (["S9 S9"], "Únicos: 1")], solucao="""
codigos = input("Códigos? ").split()
unicos = set(codigos)
print("Únicos:", len(unicos))
""", motivos=["O len conta a lista com repetições, não o set", "set não tira repetições",
              "O split precisa de vírgula", "len não funciona com set"],
        dicas=["Rode com S2 S1 S2 S3 S1: deu quanto?", "Qual variável guarda os códigos sem repetir?"]),
}

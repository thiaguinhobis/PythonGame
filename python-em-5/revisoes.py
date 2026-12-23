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
    # ---------- bloco 9 ----------
    "9.2": R("Pergunte quantos sensores o cliente tem. Se não for um número inteiro, mostre `Digite um número`, sem o programa quebrar.", """
try:
    sensores = int(input("Quantos sensores? "))
    print("Sensores:", sensores)
except TypeError:
    print("Digite um número")
""", [4], "`int(\"doze\")` dá ==ValueError==, não TypeError. O except só pega o tipo que ele nomeia, e o programa quebra do mesmo jeito. Leia o tipo no erro antes de escrever o except.",
        [(["12"], "Sensores: 12"), (["doze"], "Digite um número")], solucao="""
try:
    sensores = int(input("Quantos sensores? "))
    print("Sensores:", sensores)
except ValueError:
    print("Digite um número")
""", motivos=["int() com texto dá ValueError; o except pega o tipo errado", "Falta o finally",
              "O print deveria ficar fora do try", "try não funciona com input"],
        dicas=["Rode com doze e leia o tipo do erro.", "Troque só o nome do erro no except."]),

    "9.3": R("Pergunte o cliente e mostre o plano, `Plano: Pro`, ou `Cliente não cadastrado` se ele não existir.", """
planos = {"AgroVale": "Pro", "Rio Azul": "Básico"}
cliente = input("Cliente? ")
try:
    print("Plano:", planos[cliente])
except IndexError:
    print("Cliente não cadastrado")
""", [5], "Chave que não existe no dicionário dá ==KeyError==. IndexError é de posição em lista. Com o tipo errado, o except não pega nada.",
        [(["AgroVale"], "Plano: Pro"), (["Sítio Sol"], "Cliente não cadastrado")], solucao="""
planos = {"AgroVale": "Pro", "Rio Azul": "Básico"}
cliente = input("Cliente? ")
try:
    print("Plano:", planos[cliente])
except KeyError:
    print("Cliente não cadastrado")
""", motivos=["Chave que falta dá KeyError; IndexError é de lista", "Dicionário não aceita try",
              "Falta o as e", "O input deveria ficar dentro do try"],
        dicas=["Rode com Sítio Sol e leia o tipo do erro.", "Troque o nome do erro no except."]),

    "9.4": R("Pergunte os litros (decimal). Se não for número, `Valor inválido`; se for, mostre em m³: `m³: 2.5` para 2500.", """
try:
    litros = float(input("Litros? "))
except ValueError:
    print("Valor inválido")
else:
    print(f"m³: {litros / 1000}")
""", [], "Está certo: o `else` do try ==só roda quando não houve erro==, então a conta usa um número de verdade. O try protege só a linha que pode falhar.",
        [(["2500"], "m³: 2.5"), (["muito"], "Valor inválido")]),

    "9.5": R("Pergunte a leitura até vir um número inteiro. A cada erro, `Digite um número inteiro`. No fim, `Leitura aceita: 250`.", """
while True:
    texto = input("Leitura? ")
    try:
        leitura = int(texto)
    except ValueError:
        print("Digite um número inteiro")
    break
print("Leitura aceita:", leitura)
""", [7], "O `break` está ==fora do try==: o laço sai na primeira volta, mesmo com erro, e a `leitura` nem existe. Ele só deve rodar quando a conversão deu certo.",
        [(["abc", "250"], "Digite um número inteiro\nLeitura aceita: 250"), (["250"], "Leitura aceita: 250")], solucao="""
while True:
    texto = input("Leitura? ")
    try:
        leitura = int(texto)
        break
    except ValueError:
        print("Digite um número inteiro")
print("Leitura aceita:", leitura)
""", motivos=["O break sai do laço mesmo quando a leitura deu erro", "O while True nunca para",
              "Falta converter com float", "O print final deveria estar no except"],
        dicas=["Rode com abc e depois 250: ele pergunta de novo?", "Leve o break para dentro do try, logo depois da conversão."]),

    "9.6": R("Escreva `validar_cep(cep)`: se não tiver 8 caracteres, recuse com `ValueError(\"CEP precisa ter 8 dígitos\")`. Mostre `CEP: 13087000` ou `Erro: …`.", """
def validar_cep(cep):
    if len(cep) != 8:
        return ValueError("CEP precisa ter 8 dígitos")
    return cep

try:
    print("CEP:", validar_cep(input("CEP? ")))
except ValueError as e:
    print("Erro:", e)
""", [3], "`return ValueError(...)` só ==devolve o erro como um valor comum==: nada é lançado e o except nunca roda. Para recusar, é `raise`.",
        [(["13087000"], "CEP: 13087000"), (["123"], "Erro: CEP precisa ter 8 dígitos")], solucao="""
def validar_cep(cep):
    if len(cep) != 8:
        raise ValueError("CEP precisa ter 8 dígitos")
    return cep

try:
    print("CEP:", validar_cep(input("CEP? ")))
except ValueError as e:
    print("Erro:", e)
""", motivos=["return devolve o erro como valor; para lançar é raise", "len não funciona com texto",
              "O except precisa vir antes do try", "Falta o int() no CEP"],
        dicas=["Rode com 123: apareceu CEP ou Erro?", "Troque uma palavra na linha 3."]),

    # ---------- bloco 10 ----------
    "10.1": R("Crie a classe `Sensor` com `codigo` e `cidade`. Pergunte os dois e mostre `S7 em Itu`.", """
class Sensor:
    def __init__(self, codigo, cidade):
        self.codigo = codigo
        cidade = cidade

s = Sensor(input("Código? "), input("Cidade? "))
print(f"{s.codigo} em {s.cidade}")
""", [4], "Sem o `self.`, `cidade = cidade` só ==mexe numa variável local== e some no fim do `__init__`. O objeto fica sem o atributo e dá AttributeError.",
        [(["S7", "Itu"], "S7 em Itu"), (["S2", "Salto"], "S2 em Salto")], solucao="""
class Sensor:
    def __init__(self, codigo, cidade):
        self.codigo = codigo
        self.cidade = cidade

s = Sensor(input("Código? "), input("Cidade? "))
print(f"{s.codigo} em {s.cidade}")
""", motivos=["Falta o self. na cidade: ela não vira atributo do objeto", "A classe precisa de return",
              "Os inputs estão na ordem errada", "f-string não lê atributos"],
        dicas=["Rode e leia qual atributo falta.", "Compare a linha 3 com a linha 4."]),

    "10.2": R("Complete `Reservatorio` com `encher(litros)`, que soma aos litros. Pergunte quanto entrou e mostre `Nível: 300`.", """
class Reservatorio:
    def __init__(self):
        self.litros = 0

    def encher(litros):
        self.litros += litros

r = Reservatorio()
r.encher(int(input("Litros? ")))
print("Nível:", r.litros)
""", [5], "Todo método recebe ==o próprio objeto primeiro==, no `self`. Sem ele, o Python passa o objeto no lugar de `litros` e reclama de argumentos a mais.",
        [(["300"], "Nível: 300"), (["0"], "Nível: 0")], solucao="""
class Reservatorio:
    def __init__(self):
        self.litros = 0

    def encher(self, litros):
        self.litros += litros

r = Reservatorio()
r.encher(int(input("Litros? ")))
print("Nível:", r.litros)
""", motivos=["O método esqueceu o self como primeiro parâmetro", "O __init__ precisa receber os litros",
              "+= não funciona em atributo", "Falta o return no encher"],
        dicas=["Rode e leia a mensagem: quantos argumentos ele esperava?", "Olhe os parâmetros do __init__ e copie o primeiro."]),

    "10.3": R("Acrescente o `__str__` para `print(s)` mostrar `S7: 130 L/h`.", """
class Sensor:
    def __init__(self, codigo, leitura):
        self.codigo = codigo
        self.leitura = leitura

    def __str__(self):
        print(f"{self.codigo}: {self.leitura} L/h")

s = Sensor(input("Código? "), int(input("Leitura? ")))
print(s)
""", [7], "O `__str__` ==devolve o texto==; quem mostra é o print de fora. Com print dentro, ele devolve None e o Python reclama que não recebeu um texto.",
        [(["S7", "130"], "S7: 130 L/h"), (["S1", "95"], "S1: 95 L/h")], solucao="""
class Sensor:
    def __init__(self, codigo, leitura):
        self.codigo = codigo
        self.leitura = leitura

    def __str__(self):
        return f"{self.codigo}: {self.leitura} L/h"

s = Sensor(input("Código? "), int(input("Leitura? ")))
print(s)
""", motivos=["O __str__ precisa devolver o texto com return, não mostrar com print", "Falta o self no print de fora",
              "O __str__ precisa de parâmetro extra", "f-string não funciona em classe"],
        dicas=["Rode e leia o erro: o que o __str__ devolveu?", "Troque o print da linha 7 por return (sem parênteses em volta)."]),

    "10.4": R("Cada `Chamado` recebe um número em sequência. Pergunte os clientes numa linha e mostre `Chamado 1: AgroVale`, `Chamado 2: …`.", """
class Chamado:
    proximo = 1

    def __init__(self, cliente):
        self.cliente = cliente
        self.numero = self.proximo
        self.proximo += 1

for nome in input("Clientes? ").split():
    c = Chamado(nome)
    print(f"Chamado {c.numero}: {c.cliente}")
""", [7], "`self.proximo += 1` cria ==um atributo só daquele objeto==; o da classe continua 1 e todo chamado sai com o número 1. O contador compartilhado é `Chamado.proximo`.",
        [(["AgroVale RioAzul"], "Chamado 1: AgroVale\nChamado 2: RioAzul"), (["Sol"], "Chamado 1: Sol")], solucao="""
class Chamado:
    proximo = 1

    def __init__(self, cliente):
        self.cliente = cliente
        self.numero = self.proximo
        Chamado.proximo += 1

for nome in input("Clientes? ").split():
    c = Chamado(nome)
    print(f"Chamado {c.numero}: {c.cliente}")
""", motivos=["self.proximo += 1 muda só o objeto; o contador da classe não sobe", "O proximo deveria começar em 0",
              "O split precisa de vírgula", "Falta o __str__"],
        dicas=["Rode com dois clientes: quais números saíram?", "Na linha 7, aumente o contador pela classe, não pelo objeto."]),

    "10.6": R("Crie `SensorPressao(Sensor)` com o dado extra `limite`, aproveitando o `__init__` da mãe. Mostre `S7 (Itu) - limite 40`.", """
class Sensor:
    def __init__(self, codigo, cidade):
        self.codigo = codigo
        self.cidade = cidade

class SensorPressao(Sensor):
    def __init__(self, codigo, cidade, limite):
        super().__init__(self, codigo, cidade)
        self.limite = limite

s = SensorPressao(input("Código? "), input("Cidade? "), int(input("Limite? ")))
print(f"{s.codigo} ({s.cidade}) - limite {s.limite}")
""", [8], "O `super()` ==já passa o self sozinho==. Escrever `self` de novo manda um argumento a mais, e dá TypeError. Erro muito comum de IA.",
        [(["S7", "Itu", "40"], "S7 (Itu) - limite 40"), (["P2", "Salto", "25"], "P2 (Salto) - limite 25")], solucao="""
class Sensor:
    def __init__(self, codigo, cidade):
        self.codigo = codigo
        self.cidade = cidade

class SensorPressao(Sensor):
    def __init__(self, codigo, cidade, limite):
        super().__init__(codigo, cidade)
        self.limite = limite

s = SensorPressao(input("Código? "), input("Cidade? "), int(input("Limite? ")))
print(f"{s.codigo} ({s.cidade}) - limite {s.limite}")
""", motivos=["super() já passa o self; o self extra vira argumento a mais", "Falta o self.limite na mãe",
              "A filha não pode ter __init__", "O int() do limite está errado"],
        dicas=["Rode e leia: quantos argumentos foram passados?", "Tire um argumento da chamada do super()."]),

    "10.7": R("Escreva `contar_textos(itens)`, que conta só os itens que são texto. Mostre `Textos: 2` para a lista do código.", """
def contar_textos(itens):
    n = 0
    for x in itens:
        if isinstance(x, str):
            n += 1
    return n

print("Textos:", contar_textos([10, "S1", 2.5, "S2", 7]))
""", [], "Está certo: `isinstance(x, str)` ==pergunta o tipo== de cada item, e só os dois textos contam.",
        [([], "Textos: 2")]),

    "10.8": R("A classe `Tanque` tem a property `percentual`. Pergunte capacidade e litros e mostre `Nível: 25.0%`.", """
class Tanque:
    def __init__(self, capacidade, litros):
        self.capacidade = capacidade
        self.litros = litros

    @property
    def percentual(self):
        return self.litros / self.capacidade * 100

t = Tanque(int(input("Capacidade? ")), int(input("Litros? ")))
print(f"Nível: {t.percentual():.1f}%")
""", [11], "Uma property ==se lê como atributo==, sem parênteses: `t.percentual`. Com `()`, o Python tenta chamar o número que ela devolveu e dá TypeError.",
        [(["1000", "250"], "Nível: 25.0%"), (["500", "500"], "Nível: 100.0%")], solucao="""
class Tanque:
    def __init__(self, capacidade, litros):
        self.capacidade = capacidade
        self.litros = litros

    @property
    def percentual(self):
        return self.litros / self.capacidade * 100

t = Tanque(int(input("Capacidade? ")), int(input("Litros? ")))
print(f"Nível: {t.percentual:.1f}%")
""", motivos=["Property se usa sem parênteses; com () ele tenta chamar um número", "Falta o return na property",
              "A conta precisa de //", "O @property está no lugar errado"],
        dicas=["Rode e leia: o que não pode ser chamado?", "Tire os parênteses depois de percentual."]),

    # ---------- bloco 11 ----------
    "11.1": R("Pergunte leituras separadas por espaço e, com uma compreensão, mostre a soma: `Soma: 60`.", """
nums = [t for t in input("Leituras? ").split()]
print("Soma:", sum(nums))
""", [1], "A compreensão ==copiou os textos== sem converter: `sum` de textos dá TypeError. A conversão vai na expressão da compreensão: `int(t)`.",
        [(["10 20 30"], "Soma: 60"), (["5"], "Soma: 5")], solucao="""
nums = [int(t) for t in input("Leituras? ").split()]
print("Soma:", sum(nums))
""", motivos=["A compreensão guarda textos; falta int(t)", "sum não funciona com listas",
              "O split precisa de vírgula", "A compreensão precisa de if"],
        dicas=["Rode e leia o tipo do erro.", "Mude só o começo da compreensão, antes do for."]),

    "11.4": R("Mostre os produtos do mais barato ao mais caro: `Cabo: R$ 12.50`.", """
produtos = [{"nome": "Cabo", "preco": 12.5}, {"nome": "Antena", "preco": 89.9}, {"nome": "Bateria", "preco": 45.0}]
for p in sorted(produtos, key=lambda p: p["nome"]):
    print(f"{p['nome']}: R$ {p['preco']:.2f}")
""", [2], "A lambda ==ordena pelo nome==, então sai em ordem alfabética. O pedido é pelo preço: `key=lambda p: p[\"preco\"]`. Sem erro na tela, só a ordem errada.",
        [([], "Cabo: R$ 12.50\nBateria: R$ 45.00\nAntena: R$ 89.90")], solucao="""
produtos = [{"nome": "Cabo", "preco": 12.5}, {"nome": "Antena", "preco": 89.9}, {"nome": "Bateria", "preco": 45.0}]
for p in sorted(produtos, key=lambda p: p["preco"]):
    print(f"{p['nome']}: R$ {p['preco']:.2f}")
""", motivos=["A lambda ordena pelo nome; o pedido é pelo preço", "Falta reverse=True",
              "sorted não aceita dicionários", "O :.2f muda a ordem"],
        dicas=["Rode: a ordem é de preço ou alfabética?", "Mude a chave que a lambda devolve."],
        deve=[r"lambda\s+\w+\s*:\s*\w+\[\s*['\"]preco['\"]\s*\]"]),

    "11.5": R("Pergunte leituras decimais numa linha e, com `map`, mostre `Soma: 6.5` e `Maior: 3.5`.", """
nums = map(float, input("Leituras? ").split())
print("Soma:", sum(nums))
print("Maior:", max(nums))
""", [1], "O `map` entrega ==um valor por vez, uma vez só==. O `sum` gasta tudo, e o `max` recebe nada: ValueError. Guarde numa lista: `list(map(...))`.",
        [(["1.5 1.5 3.5"], "Soma: 6.5\nMaior: 3.5"), (["2"], "Soma: 2.0\nMaior: 2.0")], solucao="""
nums = list(map(float, input("Leituras? ").split()))
print("Soma:", sum(nums))
print("Maior:", max(nums))
""", motivos=["O map só pode ser percorrido uma vez; o max recebe ele vazio", "float não funciona com map",
              "max não aceita decimais", "Falta o int()"],
        dicas=["Rode e veja qual linha quebra: a do sum ou a do max?", "Embrulhe o map com list( ... )."]),

    "11.6": R("Pergunte pressões numa linha e mostre `Alguma baixa: True` (alguma abaixo de 20) e `Todas abaixo de 80: True`.", """
nums = [int(t) for t in input("Pressões? ").split()]
print("Alguma baixa:", any(x < 20 for x in nums))
print("Todas abaixo de 80:", all(x < 80 for x in nums))
""", [], "Está certo: `any` ==basta um==, `all` ==precisa de todos==. Cada um recebe a condição item por item.",
        [(["30 15 50"], "Alguma baixa: True\nTodas abaixo de 80: True"), (["40 90"], "Alguma baixa: False\nTodas abaixo de 80: False")]),

    "11.8": R("Escreva `fatorial(n)` recursivo (5! = 5 × 4 × 3 × 2 × 1 = 120). Pergunte n e mostre o resultado.", """
def fatorial(n):
    if n == 0:
        return 0
    return n * fatorial(n - 1)

print(fatorial(int(input("n? "))))
""", [3], "O caso base devolve 0, e ==qualquer conta vezes 0 dá 0==: todo fatorial sai zero. Por definição, 0! é 1.",
        [(["5"], "120"), (["0"], "1")], solucao="""
def fatorial(n):
    if n == 0:
        return 1
    return n * fatorial(n - 1)

print(fatorial(int(input("n? "))))
""", motivos=["O caso base devolve 0, e a multiplicação inteira vira 0", "Falta o caso base",
              "A função não pode chamar ela mesma", "O n - 1 deveria ser n + 1"],
        dicas=["Rode com 5: por que deu 0?", "Quanto vale 0! (fatorial de zero)?"]),

    "11.9": R("Escreva o gerador `multiplos(n, ate)`, que entrega os múltiplos de n até `ate`. Mostre os de n até 20: `5 10 15 20`.", """
def multiplos(n, ate):
    for i in range(n, ate + 1, n):
        return i

print(*multiplos(int(input("n? ")), 20))
""", [3], "`return` ==encerra a função no primeiro valor==. Gerador entrega um de cada vez e continua: é `yield`.",
        [(["5"], "5 10 15 20"), (["7"], "7 14")], solucao="""
def multiplos(n, ate):
    for i in range(n, ate + 1, n):
        yield i

print(*multiplos(int(input("n? ")), 20))
""", motivos=["return para no primeiro valor; gerador usa yield", "O range precisa começar em 0",
              "O * do print está errado", "Falta uma lista para guardar"],
        dicas=["Rode e leia o erro: o que a função devolveu?", "Troque uma palavra na linha 3."]),

    # ---------- bloco 12 ----------
    "12.1": R("Pergunte a área de um terreno quadrado (m²) e mostre o lado com 2 casas: `Lado: 12.00 m`.", """
import math

area = float(input("Área do terreno (m²)? "))
print(f"Lado: {sqrt(area):.2f} m")
""", [1, 4], "Com `import math`, as funções ficam ==dentro do módulo==: `math.sqrt`. `sqrt` sozinho só existe com `from math import sqrt`.",
        [(["144"], "Lado: 12.00 m"), (["2"], "Lado: 1.41 m")], solucao="""
import math

area = float(input("Área do terreno (m²)? "))
print(f"Lado: {math.sqrt(area):.2f} m")
""", motivos=["Com import math, a função se chama math.sqrt", "sqrt não aceita decimais",
              "Falta o int() na área", "O :.2f precisa vir antes"],
        dicas=["Rode e leia o tipo do erro.", "Ponha o nome do módulo antes de sqrt (ou mude o import)."]),

    "12.3": R("Pergunte dia, mês e ano da fatura e mostre o vencimento, 15 dias depois: `Vencimento: 25/03/2026`.", """
from datetime import date, timedelta

dia = int(input("Dia? "))
mes = int(input("Mês? "))
ano = int(input("Ano? "))
vencimento = date(dia, mes, ano) + timedelta(days=15)
print("Vencimento:", vencimento.strftime("%d/%m/%Y"))
""", [6], "O `date` recebe ==ano, mês e dia==, nessa ordem. Com o dia primeiro, o 2026 vira o dia e dá ValueError. Confira a ordem dos parâmetros em todo módulo novo.",
        [(["10", "3", "2026"], "Vencimento: 25/03/2026"), (["20", "12", "2026"], "Vencimento: 04/01/2027")], solucao="""
from datetime import date, timedelta

dia = int(input("Dia? "))
mes = int(input("Mês? "))
ano = int(input("Ano? "))
vencimento = date(ano, mes, dia) + timedelta(days=15)
print("Vencimento:", vencimento.strftime("%d/%m/%Y"))
""", motivos=["date recebe ano, mês e dia; a ordem está trocada", "timedelta não soma dias",
              "O strftime está com o formato errado", "Falta importar o datetime inteiro"],
        dicas=["Rode e leia a mensagem: qual valor está fora da faixa?", "Troque a ordem dos argumentos do date."]),

    "12.4": R("Pergunte os sensores que deram alerta numa linha e mostre o campeão: `Mais alertas: S2 (3)`.", """
from collections import Counter

c = Counter(input("Sensores com alerta? ").split())
sensor, n = c.most_common(1)[0]
print(f"Mais alertas: {sensor} ({n})")
""", [], "Está certo: `most_common(1)` devolve ==uma lista com o par mais comum==, e o `[0]` pega esse par para desempacotar.",
        [(["S2 S1 S2 S3 S2"], "Mais alertas: S2 (3)"), (["S9"], "Mais alertas: S9 (1)")]),

    "12.6": R("Pergunte uma mensagem e mostre a lista dos números que aparecem nela: `['120', '95']`.", """
import re

msg = input("Mensagem? ")
print(re.findall(r"\\d", msg))
""", [4], "`\\d` acha ==um dígito por vez==, e o 120 vira três pedaços. Para pegar o número inteiro, um ou mais dígitos seguidos: `\\d+`.",
        [(["Leituras de hoje: 120 e 95"], "['120', '95']"), (["sem leituras"], "[]")], solucao="""
import re

msg = input("Mensagem? ")
print(re.findall(r"\\d+", msg))
""", motivos=["\\d pega um dígito só; falta o + para pegar o número inteiro", "findall só acha o primeiro",
              "Falta o int() na mensagem", "O r antes do padrão está errado"],
        dicas=["Rode: o 120 saiu inteiro?", "Acrescente um símbolo depois do \\d."]),

    "12.8": R("Monte o cadastro da AgroVale a partir do `padrao`, sem estragar o padrão: o padrão continua sem alertas.", """
import copy

padrao = {"plano": "Pro", "alertas": []}
agro = copy.copy(padrao)
agro["alertas"].append("vazamento")
print(agro)
print(padrao)
""", [4], "`copy.copy` faz ==cópia rasa==: o dicionário é novo, mas a lista de dentro é a mesma. Para copiar o que está dentro também, `copy.deepcopy`.",
        [([], "{'plano': 'Pro', 'alertas': ['vazamento']}\n{'plano': 'Pro', 'alertas': []}")], solucao="""
import copy

padrao = {"plano": "Pro", "alertas": []}
agro = copy.deepcopy(padrao)
agro["alertas"].append("vazamento")
print(agro)
print(padrao)
""", motivos=["Cópia rasa divide a lista de dentro; precisa de deepcopy", "append não funciona em dicionário",
              "O padrao precisa ser uma tupla", "Falta o import do copy"],
        dicas=["Rode: o padrão ganhou o alerta também?", "Troque copy.copy pela cópia funda."],
        deve=[r"copy\.deepcopy\("]),
    # ---------- bloco 13 ----------
    "13.2": R("O arquivo `clientes.txt` tem um cliente por linha e algumas linhas em branco. Mostre quantos clientes são: `Clientes: 3`.", """
f = open("clientes.txt", encoding="utf-8")
n = 0
for linha in f:
    n += 1
f.close()
print("Clientes:", n)
""", [4], "Linha em branco também é linha: ==o laço conta tudo==. Antes de contar, teste se sobra texto depois do `strip()`.",
        [([], "Clientes: 3")], solucao="""
f = open("clientes.txt", encoding="utf-8")
n = 0
for linha in f:
    if linha.strip():
        n += 1
f.close()
print("Clientes:", n)
""", motivos=["As linhas em branco também entram na conta", "O arquivo precisa do with",
              "Falta o read() antes do for", "O close() apaga o arquivo"],
        dicas=["Abra o arquivo (o 📄 do exercício) e conte as linhas vazias.", "Ponha um if com strip() antes do n += 1."],
        deve=[r"strip\(\)"], arquivos={"clientes.txt": "AgroVale\n\nRio Azul\nSítio Sol\n\n"}),

    "13.3": R("Pergunte 3 tarefas, grave uma por linha em `tarefas.txt` e depois mostre o arquivo.", """
with open("tarefas.txt", "w", encoding="utf-8") as f:
    for i in range(3):
        f.write(input("Tarefa? "))
with open("tarefas.txt", encoding="utf-8") as f:
    print(f.read().strip())
""", [3], "Diferente do print, o `write` ==não pula linha sozinho==: as três tarefas grudam numa só. Acrescente o `\"\\n\"`.",
        [(["ligar", "trocar sensor", "relatório"], "ligar\ntrocar sensor\nrelatório")], solucao="""
with open("tarefas.txt", "w", encoding="utf-8") as f:
    for i in range(3):
        f.write(input("Tarefa? ") + "\\n")
with open("tarefas.txt", encoding="utf-8") as f:
    print(f.read().strip())
""", motivos=["write não pula linha: falta o \\n no fim de cada tarefa", "O modo w não grava texto",
              "Precisa de dois with para escrever", "O strip apaga as tarefas"],
        dicas=["Rode: as tarefas saíram em linhas separadas?", "Some uma quebra de linha ao que o write grava."]),

    "13.4": R("O `log.txt` já tem um evento. Pergunte um evento novo, **acrescente** no fim do log e mostre o log inteiro.", """
with open("log.txt", "w", encoding="utf-8") as f:
    print("- " + input("Evento? "), file=f)
with open("log.txt", encoding="utf-8") as f:
    print(f.read().strip())
""", [1], "O modo `\"w\"` ==apaga o arquivo antes de escrever==: o evento antigo sumiu. Para acrescentar no fim, é `\"a\"`. Esse bug em log de cliente é dor de cabeça real.",
        [(["S7 sem sinal"], "- sistema ligado\n- S7 sem sinal")], solucao="""
with open("log.txt", "a", encoding="utf-8") as f:
    print("- " + input("Evento? "), file=f)
with open("log.txt", encoding="utf-8") as f:
    print(f.read().strip())
""", motivos=["O modo w apaga o que já existia; para acrescentar é a", "print não escreve em arquivo",
              "Falta o close()", "O encoding está errado"],
        dicas=["Rode: o evento sistema ligado continua lá?", "Troque uma letra no primeiro open."],
        deve=[r"open\(\s*\"log\.txt\"\s*,\s*\"a\""], arquivos={"log.txt": "- sistema ligado\n"}),

    "13.5": R("Pergunte o nome de um arquivo e mostre quantas palavras ele tem (`Palavras: 4`), ou `Arquivo não existe`.", """
try:
    with open(input("Arquivo? "), encoding="utf-8") as f:
        print("Palavras:", len(f.read().split()))
except FileNotFoundError:
    print("Arquivo não existe")
""", [], "Está certo: o try ==pega só o erro esperado==, o de arquivo que falta, e o `with` fecha o arquivo sozinho.",
        [(["nota.txt"], "Palavras: 4"), (["x.txt"], "Arquivo não existe")], arquivos={"nota.txt": "vazamento no setor 2\n"}),

    "13.6": R("O `consumo.csv` usa `;` como separador e tem cabeçalho. Mostre `Total: 950 m³`.", """
import csv

with open("consumo.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f)
    next(leitor)
    total = 0
    for cliente, m3 in leitor:
        total += int(m3)
print(f"Total: {total} m³")
""", [4], "Sem `delimiter=\";\"`, o leitor ==procura vírgulas== e cada linha vira um pedaço só. Aí não dá para separar em cliente e m3. CSV brasileiro usa muito o `;`.",
        [([], "Total: 950 m³")], solucao="""
import csv

with open("consumo.csv", newline="", encoding="utf-8") as f:
    leitor = csv.reader(f, delimiter=";")
    next(leitor)
    total = 0
    for cliente, m3 in leitor:
        total += int(m3)
print(f"Total: {total} m³")
""", motivos=["O leitor procura vírgulas; falta delimiter=\";\"", "O next() apaga a primeira leitura",
              "csv não lê números", "Falta o strip()"],
        dicas=["Rode e leia o erro: quantos valores vieram em cada linha?", "Diga ao csv.reader qual é o separador."],
        deve=[r"delimiter"], arquivos={"consumo.csv": "cliente;consumo\nAgroVale;320\nRio Azul;480\nSítio Sol;150\n"}),

    "13.7": R("O `equipe.csv` tem `atendente,chamados,nota`. Mostre `Total de chamados: 96`.", """
import csv

with open("equipe.csv", newline="", encoding="utf-8") as f:
    equipe = list(csv.DictReader(f))
print("Total de chamados:", sum(a["chamados"] for a in equipe))
""", [5], "Do CSV ==tudo chega como texto==, até os números. `sum` de textos dá TypeError: converta cada valor com `int()`.",
        [([], "Total de chamados: 96")], solucao="""
import csv

with open("equipe.csv", newline="", encoding="utf-8") as f:
    equipe = list(csv.DictReader(f))
print("Total de chamados:", sum(int(a["chamados"]) for a in equipe))
""", motivos=["Os valores do CSV são texto; falta int() antes de somar", "DictReader não lê cabeçalho",
              "Falta o delimiter", "sum não funciona com dicionários"],
        dicas=["Rode e leia o tipo do erro.", "Embrulhe o a[\"chamados\"] com int( ... )."],
        deve=[r"int\("], arquivos={"equipe.csv": "atendente,chamados,nota\nAna,25,4.6\nBia,30,4.8\nCaio,41,4.6\n"}),

    "13.8": R("O `resposta.json` veio de uma API de teste. Mostre `AgroVale - 2 leituras`.", """
import json

with open("resposta.json", encoding="utf-8") as f:
    dados = json.loads(f)
print(dados["cliente"], "-", len(dados["leituras"]), "leituras")
""", [4], "`json.loads` lê ==um texto==; para ler direto do arquivo aberto é `json.load` (sem o s). Dica para lembrar: o s é de string.",
        [([], "AgroVale - 2 leituras")], solucao="""
import json

with open("resposta.json", encoding="utf-8") as f:
    dados = json.load(f)
print(dados["cliente"], "-", len(dados["leituras"]), "leituras")
""", motivos=["loads lê texto; para o arquivo aberto é load", "JSON não tem listas",
              "Falta o encoding", "O with fecha o arquivo cedo demais"],
        dicas=["Rode e leia o erro: o que o loads esperava receber?", "Tire uma letra do nome da função."],
        deve=[r"json\.load\(\s*f\s*\)"], arquivos={"resposta.json": '{"cliente": "AgroVale", "leituras": [{"sensor": "S1", "valor": 120}, {"sensor": "S2", "valor": 95}]}\n'}),

    # ---------- bloco 14 ----------
    "14.1": R("Pergunte palavras numa linha e mostre-as separadas por ` > `: `ler > pensar > fazer`.", """
palavras = input("Palavras? ").split()
print(palavras, sep=" > ")
""", [2], "Sem o `*`, o print recebe ==uma coisa só, a lista==, e o `sep` não tem o que separar. O `*` espalha os itens como argumentos.",
        [(["ler pensar fazer"], "ler > pensar > fazer"), (["ok"], "ok")], solucao="""
palavras = input("Palavras? ").split()
print(*palavras, sep=" > ")
""", motivos=["Sem * o print recebe a lista inteira como um valor só", "O sep só funciona com números",
              "Falta o end", "O split precisa de \" > \""],
        dicas=["Rode: apareceram colchetes?", "Ponha um símbolo antes de palavras no print."]),

    "14.3": R("Pergunte um inteiro e mostre em binário e hexadecimal, **sem o prefixo**: `Binário: 1010` e `Hexa: a`.", """
n = int(input("Número? "))
print("Binário:", bin(n))
print("Hexa:", hex(n)[2:])
""", [2], "`bin(10)` devolve `0b1010`: ==vem com o prefixo==. A linha do hexa corta com `[2:]`, a do binário esqueceu. Revise linhas parecidas lado a lado.",
        [(["10"], "Binário: 1010\nHexa: a"), (["255"], "Binário: 11111111\nHexa: ff")], solucao="""
n = int(input("Número? "))
print("Binário:", bin(n)[2:])
print("Hexa:", hex(n)[2:])
""", motivos=["bin() devolve com o prefixo 0b; falta cortar com [2:]", "O certo seria oct()",
              "hex não aceita inteiros", "Falta o int() no print"],
        dicas=["Rode com 10: o que vem antes do 1010?", "Copie o corte da linha do hexa."]),

    "14.8": R("Pergunte uma leitura com casas decimais e mostre só a parte inteira: `Cortado: 12` para 12.7.", """
texto = input("Leitura? ")
print("Cortado:", int(texto))
""", [2], "`int(\"12.7\")` dá ==ValueError==: o int só converte texto de número inteiro. Converta para float antes: `int(float(texto))`. Pegadinha clássica da PCEP.",
        [(["12.7"], "Cortado: 12"), (["8.2"], "Cortado: 8")], solucao="""
texto = input("Leitura? ")
print("Cortado:", int(float(texto)))
""", motivos=["int() não aceita texto com ponto; precisa passar por float antes", "int() arredonda para cima",
              "O input já devolve número", "Falta o round()"],
        dicas=["Rode com 12.7 e leia o tipo do erro.", "Embrulhe o texto com float( ... ) dentro do int."]),

    "14.9": R("Pergunte um código e conte os dígitos: `Dígitos: 4` para `BR-2026`.", """
texto = input("Código? ")
digitos = 0
for c in texto:
    if c.isalnum():
        digitos += 1
print("Dígitos:", digitos)
""", [4], "`isalnum()` é ==letra ou número==, então o B e o R também contam. Para só dígitos, `isdigit()`. Nomes parecidos, comportamentos diferentes.",
        [(["BR-2026"], "Dígitos: 4"), (["abc"], "Dígitos: 0")], solucao="""
texto = input("Código? ")
digitos = 0
for c in texto:
    if c.isdigit():
        digitos += 1
print("Dígitos:", digitos)
""", motivos=["isalnum conta letras também; para dígitos é isdigit", "O for não percorre texto",
              "Falta o strip()", "isalnum conta o hífen"],
        dicas=["Rode com BR-2026: quanto deu e por quê?", "Troque o teste por um que aceita só números."]),

    "14.10": R("Pergunte um código e mostre ele invertido e os 3 últimos caracteres: `Invertido: 6202RB` e `Últimos 3: 026`.", """
codigo = input("Código? ")
print("Invertido:", codigo[::-1])
print("Últimos 3:", codigo[-3:])
""", [], "Está certo: `[::-1]` ==anda de trás para frente== e `[-3:]` começa 3 antes do fim e vai até o final.",
        [(["BR2026"], "Invertido: 6202RB\nÚltimos 3: 026"), (["S7X"], "Invertido: X7S\nÚltimos 3: S7X")]),

    # ---------- bloco 15 ----------
    "15.1": R("Regra: abaixo de 100 é `baixo`; 100 ou mais é `normal`. A IA escreveu a função **e** o teste, e o teste falha.", """
def faixa(litros):
    if litros < 100:
        return "baixo"
    return "normal"

def test_faixa():
    assert faixa(50) == "baixo"
    assert faixa(100) == "baixo"

test_faixa()
print("Testes ok")
""", [8], "Aqui a função está certa e ==o erro está no teste==: pela regra, 100 é normal. Teste que falha nem sempre é código quebrado; confira o teste contra a regra.",
        [([], "Testes ok")], solucao="""
def faixa(litros):
    if litros < 100:
        return "baixo"
    return "normal"

def test_faixa():
    assert faixa(50) == "baixo"
    assert faixa(100) == "normal"

test_faixa()
print("Testes ok")
""", motivos=["O teste espera baixo para 100, mas a regra diz normal", "A função deveria usar <=",
              "assert não funciona dentro de função", "Falta chamar a função faixa"],
        dicas=["Releia a regra: 100 é baixo ou normal?", "Mude o que o segundo assert espera, não a função."],
        deve=[r"faixa\(100\)\s*==\s*\"normal\"", r"<\s*100"]),

    "15.4": R("Escreva `buscar(lista, alvo)`, que devolve a posição do alvo ou -1. Pergunte o alvo e mostre `Posição: 3` para 140.", """
def buscar(lista, alvo):
    for i, v in enumerate(lista):
        if v == alvo:
            return i
        else:
            return -1

leituras = [120, 95, 130, 140]
print("Posição:", buscar(leituras, int(input("Alvo? "))))
""", [5, 6], "O `else` devolve -1 ==já no primeiro item diferente==: a busca nunca passa do começo. O -1 só vale depois de olhar todos, fora do laço.",
        [(["140"], "Posição: 3"), (["120"], "Posição: 0"), (["77"], "Posição: -1")], solucao="""
def buscar(lista, alvo):
    for i, v in enumerate(lista):
        if v == alvo:
            return i
    return -1

leituras = [120, 95, 130, 140]
print("Posição:", buscar(leituras, int(input("Alvo? "))))
""", motivos=["O return -1 dentro do laço para a busca no primeiro item", "enumerate começa em 1",
              "Falta o break", "A lista precisa estar em ordem"],
        dicas=["Rode com 140: quantos itens a busca olhou?", "Tire o else e deixe o return -1 depois do for."]),

    "15.5": R("Escreva o selection sort em `ordenar(lista)`, sem sorted. Pergunte números e mostre a lista em ordem: `[1, 3, 5, 9]`.", """
def ordenar(lista):
    itens = lista[:]
    for i in range(len(itens)):
        menor = i
        for j in range(i + 1, len(itens) - 1):
            if itens[j] < itens[menor]:
                menor = j
        itens[i], itens[menor] = itens[menor], itens[i]
    return itens

print(ordenar([int(t) for t in input("Números? ").split()]))
""", [5], "O `range` já para antes do fim; com `- 1`, ==o último item nunca é comparado==. Erro de um a menos, o mais comum em laços.",
        [(["5 3 9 1"], "[1, 3, 5, 9]"), (["4 2 8 6"], "[2, 4, 6, 8]")], solucao="""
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
""", motivos=["O - 1 deixa o último item fora das comparações", "A troca da linha 8 está invertida",
              "O menor deveria começar em 0", "lista[:] não copia"],
        dicas=["Rode com 5 3 9 1: onde ficou o 1?", "O range já exclui o fim. Precisa do - 1?"]),

    "15.6": R("Crie `fazer_multiplicador(fator)`, que devolve uma função. Pergunte n e mostre o dobro e o triplo: `10 15` para 5.", """
def fazer_multiplicador(fator):
    def multiplicar(x):
        return x * fator
    return multiplicar

dobro = fazer_multiplicador(2)
triplo = fazer_multiplicador(3)
n = int(input("n? "))
print(dobro(n), triplo(n))
""", [], "Está certo: cada função devolvida ==lembra o seu fator==. É uma closure, e o `return multiplicar` vai sem parênteses, porque devolve a função.",
        [(["5"], "10 15"), (["0"], "0 0")]),

    "15.7": R("O decorator `registrar` avisa qual função foi chamada. Mostre `Chamando area` e depois o resultado, `12`.", """
def registrar(func):
    def embrulho(*args):
        print("Chamando", func.__name__)
        func(*args)
    return embrulho

@registrar
def area(largura, altura):
    return largura * altura

print(area(3, 4))
""", [4], "O embrulho chama a função mas ==joga o resultado fora==: sem `return`, ele devolve None. Decorator precisa devolver o que a função original devolveu.",
        [([], "Chamando area\n12")], solucao="""
def registrar(func):
    def embrulho(*args):
        print("Chamando", func.__name__)
        return func(*args)
    return embrulho

@registrar
def area(largura, altura):
    return largura * altura

print(area(3, 4))
""", motivos=["O embrulho não devolve o resultado da função: sai None", "O @ precisa vir depois do def",
              "__name__ não existe em funções", "*args não aceita dois valores"],
        dicas=["Rode: o que apareceu no lugar do 12?", "O embrulho precisa devolver o que func(*args) calcula."],
        deve=[r"return\s+func\("]),

    "15.9": R("A API de teste devolve `(status, corpo em JSON)`. Pergunte o sensor e mostre `S1: 120 L/h` ou `Sensor não encontrado`.", """
import json

def api_get(caminho):
    if caminho == "/sensores/S1":
        return 200, json.dumps({"codigo": "S1", "vazao": 120})
    return 404, json.dumps({"erro": "não encontrado"})

status, corpo = api_get("/sensores/" + input("Sensor? "))
if status == 200:
    dados = corpo
    print(f"{dados['codigo']}: {dados['vazao']} L/h")
else:
    print("Sensor não encontrado")
""", [10], "O corpo de uma API ==chega como texto==, não como dicionário. Pedir `['codigo']` a um texto dá TypeError. Converta com `json.loads(corpo)`.",
        [(["S1"], "S1: 120 L/h"), (["S9"], "Sensor não encontrado")], solucao="""
import json

def api_get(caminho):
    if caminho == "/sensores/S1":
        return 200, json.dumps({"codigo": "S1", "vazao": 120})
    return 404, json.dumps({"erro": "não encontrado"})

status, corpo = api_get("/sensores/" + input("Sensor? "))
if status == 200:
    dados = json.loads(corpo)
    print(f"{dados['codigo']}: {dados['vazao']} L/h")
else:
    print("Sensor não encontrado")
""", motivos=["O corpo é texto JSON; falta json.loads antes de ler as chaves", "O status 200 é erro",
              "dumps deveria ser load", "Falta o try"],
        dicas=["Rode com S1 e leia o erro: o que é o corpo?", "Converta o texto em dicionário na linha 10."]),

    # ---------- bloco 16 ----------
    "16.1": R("Crie a tabela `cidades`, grave Itu e Salto e mostre quantas cidades há: `2 cidades`.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE cidades (nome TEXT)")
con.execute("INSERT INTO cidades VALUES ('Itu')")
con.execute("INSERT INTO cidades VALUES ('Salto')")
print(len(con.execute("SELECT * FROM cidades").fetchall()), "cidades")
""", [], "Está certo: o `fetchall()` devolve ==uma lista com as linhas==, e o `len` conta quantas vieram.",
        [([], "2 cidades")]),

    "16.2": R("Pergunte o nome do cliente, grave na tabela e mostre `AgroVale cadastrado`. Tem que funcionar com qualquer nome.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (nome TEXT)")
nome = input("Cliente? ")
con.execute(f"INSERT INTO clientes VALUES ('{nome}')")
for linha in con.execute("SELECT nome FROM clientes").fetchall():
    print(linha[0], "cadastrado")
""", [6], "Com f-string, ==o texto digitado vira parte do SQL==: o apóstrofo de D'Água fecha a aspa e quebra o comando. É a porta da injeção de SQL. Use `?`.",
        [(["AgroVale"], "AgroVale cadastrado"), (["Sítio D'Água"], "Sítio D'Água cadastrado")], solucao="""
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (nome TEXT)")
nome = input("Cliente? ")
con.execute("INSERT INTO clientes VALUES (?)", (nome,))
for linha in con.execute("SELECT nome FROM clientes").fetchall():
    print(linha[0], "cadastrado")
""", motivos=["A f-string mistura o texto digitado no SQL; o apóstrofo quebra o comando", "TEXT não aceita acentos",
              "Falta o commit", "O SELECT deveria vir antes do INSERT"],
        dicas=["Rode com Sítio D'Água e leia o erro.", "Troque a f-string por ? e passe o nome numa tupla."],
        deve=[r"\?"]),

    "16.3": R("Pergunte um cliente e mostre os sensores dele, um por linha.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", "AgroVale", 120), ("S2", "Rio Azul", 95), ("S3", "Rio Azul", 300), ("S4", "AgroVale", 80)])
cliente = input("Cliente? ")
linhas = con.execute("SELECT sensor FROM leituras WHERE cliente = ?", (cliente)).fetchall()
for linha in linhas:
    print(linha[0])
""", [7], "`(cliente)` ==não é tupla==, só parênteses: o texto vai sozinho, e cada letra conta como um valor. Tupla de um item precisa da vírgula: `(cliente,)`.",
        [(["Rio Azul"], "S2\nS3"), (["AgroVale"], "S1\nS4")], solucao="""
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", "AgroVale", 120), ("S2", "Rio Azul", 95), ("S3", "Rio Azul", 300), ("S4", "AgroVale", 80)])
cliente = input("Cliente? ")
linhas = con.execute("SELECT sensor FROM leituras WHERE cliente = ?", (cliente,)).fetchall()
for linha in linhas:
    print(linha[0])
""", motivos=["(cliente) não é tupla; falta a vírgula: (cliente,)", "O WHERE não aceita ?",
              "Falta o AND", "fetchall só devolve uma linha"],
        dicas=["Rode e leia: quantos valores foram passados?", "Acrescente um caractere dentro dos parênteses."]),

    "16.4": R("Mostre os 3 **maiores** consumos da tabela, do maior para o menor: `S3: 300 L`.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 95), ("S3", 300), ("S4", 80), ("S5", 235)])
for sensor, litros in con.execute("SELECT sensor, litros FROM leituras ORDER BY litros LIMIT 3").fetchall():
    print(f"{sensor}: {litros} L")
""", [6], "Sem `DESC`, o `ORDER BY` ==vai do menor para o maior==, e o LIMIT pega os 3 menores. Ranking de maiores pede `ORDER BY litros DESC`.",
        [([], "S3: 300 L\nS5: 235 L\nS1: 120 L")], solucao="""
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 95), ("S3", 300), ("S4", 80), ("S5", 235)])
for sensor, litros in con.execute("SELECT sensor, litros FROM leituras ORDER BY litros DESC LIMIT 3").fetchall():
    print(f"{sensor}: {litros} L")
""", motivos=["Sem DESC a ordem é do menor para o maior", "LIMIT 3 pega só 2 linhas",
              "ORDER BY não funciona com números", "Falta o WHERE"],
        dicas=["Rode: saíram os maiores ou os menores?", "Acrescente uma palavra depois de ORDER BY litros."],
        deve=[r"ORDER BY litros DESC"]),

    "16.5": R("Mostre quantas leituras há e a média: `5 leituras, média 166.0 L`.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 95), ("S3", 300), ("S4", 80), ("S5", 235)])
n, media = con.execute("SELECT COUNT(*), AVG(litros) FROM leituras").fetchone()
print(f"{n} leituras, média {media:.1f} L")
""", [], "Está certo: uma consulta só ==faz as duas contas no banco==, e o `fetchone` devolve a única linha do resultado.",
        [([], "5 leituras, média 166.0 L")]),

    "16.6": R("Mostre, em ordem alfabética, os clientes com total **acima de 200 L**: `Fazenda Sol: 235 L`.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", "AgroVale", 120), ("S2", "Rio Azul", 95), ("S3", "Rio Azul", 300), ("S4", "AgroVale", 80), ("S5", "Fazenda Sol", 235)])
consulta = "SELECT cliente, SUM(litros) FROM leituras WHERE SUM(litros) > 200 GROUP BY cliente ORDER BY cliente"
for cliente, total in con.execute(consulta).fetchall():
    print(f"{cliente}: {total} L")
""", [6], "O `WHERE` filtra ==linha por linha, antes de agrupar==: ainda não existe SUM. Filtro sobre o total do grupo é `HAVING`, depois do GROUP BY.",
        [([], "Fazenda Sol: 235 L\nRio Azul: 395 L")], solucao="""
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, cliente TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", "AgroVale", 120), ("S2", "Rio Azul", 95), ("S3", "Rio Azul", 300), ("S4", "AgroVale", 80), ("S5", "Fazenda Sol", 235)])
consulta = "SELECT cliente, SUM(litros) FROM leituras GROUP BY cliente HAVING SUM(litros) > 200 ORDER BY cliente"
for cliente, total in con.execute(consulta).fetchall():
    print(f"{cliente}: {total} L")
""", motivos=["WHERE não filtra totais de grupo; o certo é HAVING depois do GROUP BY", "SUM não funciona com INTEGER",
              "O ORDER BY precisa vir antes do GROUP BY", "Falta o COUNT(*)"],
        dicas=["Rode e leia o erro do SQL.", "Troque o WHERE por HAVING e leve o filtro para depois do GROUP BY."],
        deve=[r"HAVING"]),

    "16.7": R("Mostre cada sensor com o nome do cliente, juntando as duas tabelas: `S1: AgroVale`.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (id INTEGER, nome TEXT)")
con.executemany("INSERT INTO clientes VALUES (?, ?)", [(1, "AgroVale"), (2, "Rio Azul")])
con.execute("CREATE TABLE leituras (sensor TEXT, cliente_id INTEGER, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", 1, 120), ("S2", 2, 95), ("S3", 2, 300)])
consulta = "SELECT leituras.sensor, clientes.nome FROM leituras JOIN clientes ON leituras.sensor = clientes.id ORDER BY leituras.sensor"
for sensor, nome in con.execute(consulta).fetchall():
    print(f"{sensor}: {nome}")
""", [8], "O JOIN liga ==pela coluna que guarda o id do cliente==, a `cliente_id`. Comparando o sensor com o id, nada combina e o resultado vem vazio, sem erro nenhum.",
        [([], "S1: AgroVale\nS2: Rio Azul\nS3: Rio Azul")], solucao="""
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE clientes (id INTEGER, nome TEXT)")
con.executemany("INSERT INTO clientes VALUES (?, ?)", [(1, "AgroVale"), (2, "Rio Azul")])
con.execute("CREATE TABLE leituras (sensor TEXT, cliente_id INTEGER, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?, ?)", [("S1", 1, 120), ("S2", 2, 95), ("S3", 2, 300)])
consulta = "SELECT leituras.sensor, clientes.nome FROM leituras JOIN clientes ON leituras.cliente_id = clientes.id ORDER BY leituras.sensor"
for sensor, nome in con.execute(consulta).fetchall():
    print(f"{sensor}: {nome}")
""", motivos=["O ON liga a coluna errada; o certo é leituras.cliente_id = clientes.id", "JOIN precisa de WHERE",
              "O ORDER BY apaga as linhas", "Falta o GROUP BY"],
        dicas=["Rode: veio alguma linha?", "Qual coluna de leituras guarda o id do cliente?"],
        deve=[r"cliente_id\s*=\s*clientes\.id|clientes\.id\s*=\s*leituras\.cliente_id"]),

    "16.8": R("O sensor S2 foi lido errado. Pergunte o valor certo, corrija **só o S2** e mostre a tabela.", """
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 9999), ("S3", 80)])
novo = int(input("Valor certo do S2? "))
con.execute("UPDATE leituras SET litros = ?", (novo,))
con.commit()
for sensor, litros in con.execute("SELECT * FROM leituras").fetchall():
    print(f"{sensor}: {litros} L")
""", [7], "`UPDATE` sem `WHERE` ==muda todas as linhas==: os três sensores viraram 95. É um dos bugs mais perigosos de IA em banco de produção. Sempre leia o WHERE antes de rodar.",
        [(["95"], "S1: 120 L\nS2: 95 L\nS3: 80 L"), (["110"], "S1: 120 L\nS2: 110 L\nS3: 80 L")], solucao="""
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE leituras (sensor TEXT, litros INTEGER)")
con.executemany("INSERT INTO leituras VALUES (?, ?)", [("S1", 120), ("S2", 9999), ("S3", 80)])
novo = int(input("Valor certo do S2? "))
con.execute("UPDATE leituras SET litros = ? WHERE sensor = ?", (novo, "S2"))
con.commit()
for sensor, litros in con.execute("SELECT * FROM leituras").fetchall():
    print(f"{sensor}: {litros} L")
""", motivos=["Sem WHERE o UPDATE muda todas as linhas", "Falta o rollback",
              "O commit desfaz a mudança", "UPDATE não aceita ?"],
        dicas=["Rode com 95: quantos sensores mudaram?", "Acrescente um WHERE para o sensor S2 (com ?)."]),
}

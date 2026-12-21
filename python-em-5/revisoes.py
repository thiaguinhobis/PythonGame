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
}

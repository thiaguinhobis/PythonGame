# Conteúdo do app "Python em 5": blocos 0 a 2.
# Este arquivo é a fonte da verdade. Rode `python validar.py` para conferir
# tudo e gerar o degraus.json que o app lê.
#
# Formato de um degrau:
#   cartao     texto curto (até ~60 palavras); `crase` vira código
#   exemplo    código que roda com o botão "Rodar exemplo"
#   prever     pergunta "o que aparece?" (sempre conferida rodando o código)
#   investigar pergunta extra (modos 5 e 10 min)
#   exercicio  código para escrever, com casos de teste e 2 dicas
#   desafio    exercício extra (modo 10 min)
#   video      [ (1 ou 2, segundo de início, nome do capítulo) ]
#                1 = Mosh, Python Full Course for Beginners
#                2 = Mosh, Learn Python Programming


def C(s):
    """Tira a quebra de linha do começo e do fim de um bloco de código."""
    return s.strip("\n")


def P(codigo, opcoes, certa, explicacao, entradas=None, erro=None, confere=True, pergunta=None):
    q = {"codigo": C(codigo) if codigo else "", "opcoes": opcoes, "certa": certa,
         "explicacao": explicacao, "confere": confere}
    if entradas:
        q["entradas"] = entradas
    if erro:
        q["erro"] = erro
    if pergunta:
        q["pergunta"] = pergunta
    return q


def E(enunciado, casos, dicas, solucao, inicial="", deve=None, nao=None):
    return {"enunciado": enunciado, "inicial": C(inicial) + ("\n" if inicial else ""),
            "casos": [{"entradas": c[0], "esperado": c[1]} for c in casos],
            "deve": deve or [], "nao": nao or [], "dicas": dicas, "solucao": C(solucao)}


BLOCOS = [
    {"id": 0, "titulo": "Primeiros passos", "resumo": "O que é um programa, print, ordem, comentários e erros."},
    {"id": 1, "titulo": "Variáveis e tipos", "resumo": "Guardar valores, tipos de dados, input() e conversão."},
    {"id": 2, "titulo": "Textos", "resumo": "Aspas, f-strings, casas decimais, métodos, índice e fatiamento."},
]

DEGRAUS = [
    # ------------------------------------------------------------------ BLOCO 0
    {
        "id": "0.1", "bloco": 0, "titulo": "O que é um programa",
        "termos": ["program", "print", "string"],
        "video": [(1, 370, "Your First Python Program"), (2, 0, "What is Python?")],
        "cartao": "Um ==programa é uma lista de instruções== que o computador segue, **uma de cada vez**. A instrução `print()` **mostra na tela** o que estiver dentro dos parênteses. !!Texto vai sempre entre aspas!!: `print(\"Bom dia!\")`.",
        "exemplo": C('''
print("Bom dia!")
print("Sensor 12 online")
'''),
        "prever": P('''
print("Olá")
print("Thiago")
''', ["Olá Thiago", "Olá\nThiago", "Thiago\nOlá", "Dá erro"], 1,
            "**Cada print() mostra uma linha.** Dois prints, duas linhas, na ordem em que aparecem."),
        "investigar": P(None, [
            "Para o Python saber que é um texto, e não um nome ou comando",
            "Porque toda palavra em Python precisa de aspas",
            "Só para ficar bonito",
            "Para mostrar em negrito"], 0,
            "Sem aspas, o Python acha que Olá é um nome que ele deveria conhecer. ==Com aspas, é só um texto para mostrar.==",
            confere=False, pergunta="Por que \"Olá\" precisa de aspas dentro do print?"),
        "exercicio": E("Escreva um programa que mostre exatamente: `Olá, mundo!`",
                       [([], "Olá, mundo!")],
                       ["Use a instrução print() com o texto dentro dos parênteses.",
                        "O texto vai entre aspas: print(\"...\"). Confira a vírgula e a exclamação."],
                       'print("Olá, mundo!")', inicial="# escreva seu código abaixo"),
        "desafio": E("Mostre três linhas: `Cliente: AgroVale`, `Sensores: 12` e `Status: ativo`.",
                     [([], "Cliente: AgroVale\nSensores: 12\nStatus: ativo")],
                     ["Um print para cada linha.", "São três prints, um embaixo do outro, cada texto entre aspas."],
                     '''
print("Cliente: AgroVale")
print("Sensores: 12")
print("Status: ativo")
'''),
    },
    {
        "id": "0.2", "bloco": 0, "titulo": "De cima para baixo",
        "termos": ["line", "order", "run"],
        "video": [(1, 491, "How Python Code Gets Executed"), (2, 1546, "How Python Code is Executed")],
        "cartao": "O Python lê o programa ==de cima para baixo, linha por linha==. A ordem das linhas **é a ordem do que acontece**. !!Trocar duas linhas de lugar muda o resultado.!!",
        "exemplo": C('''
print("1. Ligar a bomba")
print("2. Abrir a válvula")
print("3. Medir a vazão")
'''),
        "prever": P('''
print("C")
print("A")
print("B")
''', ["A\nB\nC", "C\nA\nB", "C A B", "B\nA\nC"], 1,
            "O Python não organiza nada sozinho: ele segue ==a ordem exata das linhas==."),
        "investigar": P(None, [
            "Aparecem só 2 linhas, na mesma ordem de antes",
            "Dá erro: o programa precisa ter 3 linhas",
            "As linhas trocam de ordem",
            "Aparece uma linha vazia no lugar"], 0,
            "**Cada linha é uma instrução independente.** Sem a do meio, as outras duas rodam normalmente.",
            confere=False, pergunta="Num programa com 3 prints, o que acontece se você apagar o do meio?"),
        "exercicio": E("O roteiro de atendimento está fora de ordem. Reordene as linhas para mostrar `Primeiro`, `Segundo` e `Terceiro`.",
                       [([], "Primeiro\nSegundo\nTerceiro")],
                       ["Não precisa escrever nada novo: só mudar as linhas de lugar.",
                        "A linha com \"Primeiro\" precisa ser a primeira do programa."],
                       '''
print("Primeiro")
print("Segundo")
print("Terceiro")
''', inicial='''
print("Terceiro")
print("Primeiro")
print("Segundo")
'''),
        "desafio": E("Mostre uma contagem regressiva: `3`, `2`, `1` e depois `Lançar!`, cada um numa linha.",
                     [([], "3\n2\n1\nLançar!")],
                     ["São 4 prints.", "Comece pelo print do 3 e termine com o do Lançar!."],
                     '''
print("3")
print("2")
print("1")
print("Lançar!")
'''),
    },
    {
        "id": "0.3", "bloco": 0, "titulo": "Texto × número",
        "termos": ["number", "text", "quotes"],
        "video": [(1, 370, "Your First Python Program")],
        "cartao": "**Números ficam sem aspas** e o Python faz a conta: `print(2 + 3)` mostra 5. **Com aspas é texto**, mostrado do jeito que está: `print(\"2 + 3\")` mostra 2 + 3. ==As aspas decidem: texto ou conta.==",
        "exemplo": C('''
print(10 + 5)
print("10 + 5")
'''),
        "prever": P('''
print("7 + 1")
print(7 + 1)
''', ["8\n8", "7 + 1\n8", "8\n7 + 1", "7 + 1\n7 + 1"], 1,
            "O primeiro está entre aspas: é texto, aparece igualzinho. O segundo é conta: **aparece o resultado**."),
        "investigar": P('''
print("5" + "5")
''', ["10", "55", "5 + 5", "Dá erro"], 1,
            "Com aspas, \"5\" é texto. ==O + entre dois textos cola um no outro==: 55.",
            pergunta="E este? Repare nas aspas."),
        "exercicio": E("Um cliente tem 12 sensores e vai instalar mais 8. Mostre o total usando uma conta (deixe o Python somar).",
                       [([], "20")],
                       ["Sem aspas, o Python calcula.", "Coloque a conta 12 + 8 dentro do print, sem aspas."],
                       "print(12 + 8)", deve=[r"12\s*\+\s*8"]),
        "desafio": E("Mostre `Total:` numa linha e, na linha de baixo, o resultado de 150 + 275 (calculado pelo Python).",
                     [([], "Total:\n425")],
                     ["Um print com texto e outro com a conta.", "print(\"Total:\") e depois print(150 + 275)."],
                     '''
print("Total:")
print(150 + 275)
''', deve=[r"150\s*\+\s*275"]),
    },
    {
        "id": "0.4", "bloco": 0, "titulo": "Comentários",
        "termos": ["comment", "#"],
        "video": [(1, 10754, "Comments")],
        "cartao": "Tudo que vem depois de `#` na linha é um ==comentário: o Python ignora==. Serve para **explicar o código para pessoas**, ou para **desligar uma linha** sem apagá-la.",
        "exemplo": C('''
# mostra o status do sensor
print("Sensor ativo")  # comentário no fim da linha também vale
'''),
        "prever": P('''
# print("A")
print("B")
# print("C")
''', ["A\nB\nC", "B", "A\nC", "Não aparece nada"], 1,
            "**As linhas que começam com # são ignoradas.** Só o print(\"B\") roda."),
        "investigar": P(None, [
            "Explicar o porquê do código para quem ler depois (inclusive você)",
            "Deixar o programa mais rápido",
            "Mostrar mensagens na tela",
            "Guardar senhas"], 0,
            "==Comentário é para gente, não para o computador.== Em equipe, bons comentários economizam horas.",
            confere=False, pergunta="Num código de trabalho, para que servem os comentários?"),
        "exercicio": E("Use `#` para desligar a linha errada, sem apagá-la, de modo que apareça só `Bomba ligada`.",
                       [([], "Bomba ligada")],
                       ["Um # no começo da linha faz o Python ignorá-la.",
                        "Coloque # antes do print(\"Bomba desligada\")."],
                       '''
print("Bomba ligada")
# print("Bomba desligada")
''', inicial='''
print("Bomba ligada")
print("Bomba desligada")
''', deve=[r"#\s*print\(\"Bomba desligada\"\)"]),
        "desafio": E("Escreva 2 linhas: um comentário explicando o que o programa faz e um print que mostre `Relatório diário`.",
                     [([], "Relatório diário")],
                     ["A primeira linha começa com #.", "# gera o título do relatório, e embaixo print(\"Relatório diário\")."],
                     '''
# mostra o título do relatório
print("Relatório diário")
''', deve=[r"^\s*#"]),
    },
    {
        "id": "0.5", "bloco": 0, "titulo": "Erros fazem parte",
        "termos": ["error", "SyntaxError", "NameError"],
        "video": [(2, 1215, "Running Python Code")],
        "cartao": "Quando algo está errado, o Python **para e mostra um erro** com ==a linha e o tipo==. `SyntaxError`: escreveu fora das regras (ex.: aspas sem fechar). `NameError`: usou um nome que não existe (ex.: `prnt`). **Ler o erro é metade da solução.**",
        "exemplo": C('''
print("Tudo certo")
prnt("Isso vai quebrar")
'''),
        "prever": P('''
print("Início")
prnt("Meio")
print("Fim")
''', ["Início\nMeio\nFim", "Mostra Início e depois para com NameError", "Não mostra nada", "Início\nFim"], 1,
            "O Python roda a linha 1, chega em prnt (que não existe) e **para ali**. !!A linha 3 nunca roda.!!",
            erro="NameError"),
        "investigar": P('''
print("Início")
print("Fim)
''', ["Mostra Início e depois dá erro", "Não mostra nada: dá SyntaxError antes de rodar qualquer linha",
      "Mostra Início e Fim", "Mostra só Fim"], 1,
            "Erro de sintaxe é diferente: ==o Python confere a escrita do arquivo inteiro antes de começar.== Achou aspas sem fechar, nem começa.",
            erro="SyntaxError", pergunta="E se o erro for de escrita (aspas sem fechar)?"),
        "exercicio": E("Corrija os dois erros para o programa mostrar `Sensor ativo` e `Leitura ok`.",
                       [([], "Sensor ativo\nLeitura ok")],
                       ["Rode e leia a mensagem: ela diz a linha do problema.",
                        "Na linha 1 falta fechar as aspas. Na linha 2, o nome certo é print."],
                       '''
print("Sensor ativo")
print("Leitura ok")
''', inicial='''
print("Sensor ativo)
prnt("Leitura ok")
'''),
        "desafio": E("Mais dois erros para caçar. Faça aparecer `Olá` e `Tchau`.",
                     [([], "Olá\nTchau")],
                     ["Maiúsculas importam em Python.",
                      "print é tudo minúsculo e sempre usa parênteses."],
                     '''
print("Olá")
print("Tchau")
''', inicial='''
Print("Olá")
print "Tchau"
'''),
    },
    # ------------------------------------------------------------------ BLOCO 1
    {
        "id": "1.1", "bloco": 1, "titulo": "Variáveis",
        "termos": ["variable", "assignment", "value"],
        "video": [(1, 783, "Variables"), (2, 1783, "Variables")],
        "cartao": "Uma ==variável é um nome que guarda um valor==, como uma etiqueta numa caixa. `cliente = \"AgroVale\"` guarda o texto na variável `cliente`. Depois é só usar o nome, !!sem aspas!!: `print(cliente)`.",
        "exemplo": C('''
cliente = "AgroVale"
sensores = 12
print(cliente)
print(sensores)
'''),
        "prever": P('''
cidade = "Sorocaba"
print("cidade")
print(cidade)
''', ["Sorocaba\nSorocaba", "cidade\nSorocaba", "cidade\ncidade", "Sorocaba\ncidade"], 1,
            "Com aspas é o texto \"cidade\". **Sem aspas é a variável**, que guarda Sorocaba."),
        "investigar": P(None, [
            "Guarda o valor 35 na variável vazao",
            "Pergunta se vazao é igual a 35",
            "Mostra 35 na tela",
            "Soma 35 à vazão"], 0,
            "Em Python, ==o sinal de igual significa 'guarde isto aqui'==. Comparar é outra coisa, que vem mais adiante.",
            confere=False, pergunta="Em `vazao = 35`, o que o sinal = faz?"),
        "exercicio": E("Crie uma variável chamada `responsavel` com o texto `Thiago` e mostre-a com print (sem aspas dentro do print).",
                       [([], "Thiago")],
                       ["Primeiro guarde: nome = valor. Depois mostre: print(nome).",
                        "responsavel = \"Thiago\" e na linha de baixo print(responsavel)."],
                       '''
responsavel = "Thiago"
print(responsavel)
''', deve=[r"responsavel\s*=", r"print\(\s*responsavel\s*\)"]),
        "desafio": E("Crie as variáveis `cliente` (texto `Fazenda Sol`) e `sensores` (número 8) e mostre as duas, cada uma numa linha.",
                     [([], "Fazenda Sol\n8")],
                     ["Duas variáveis, dois prints.", "O número 8 fica sem aspas."],
                     '''
cliente = "Fazenda Sol"
sensores = 8
print(cliente)
print(sensores)
''', deve=[r"cliente\s*=", r"sensores\s*=\s*8", r"print\(\s*cliente\s*\)", r"print\(\s*sensores\s*\)"]),
    },
    {
        "id": "1.2", "bloco": 1, "titulo": "Mudar o valor",
        "termos": ["reassign", "update"],
        "video": [(1, 783, "Variables")],
        "cartao": "Uma variável pode receber outro valor a qualquer momento, e ==o antigo é substituído==. Como o Python lê de cima para baixo, **cada print usa o valor que a variável tinha naquele momento**.",
        "exemplo": C('''
status = "offline"
print(status)
status = "online"
print(status)
'''),
        "prever": P('''
leitura = 100
leitura = 140
print(leitura)
''', ["100", "140", "100\n140", "240"], 1,
            "O 140 substituiu o 100 antes do print. **Só o último valor fica guardado.**"),
        "investigar": P('''
x = 5
print(x)
x = 9
''', ["5", "9", "5\n9", "Dá erro"], 0,
            "!!O print veio antes da troca.!! Naquele momento, x ainda valia 5.",
            pergunta="E se a troca vier depois do print?"),
        "exercicio": E("A leitura do hidrômetro começou em 120. Atualize a mesma variável para 135 e mostre o novo valor.",
                       [([], "135")],
                       ["Escreva leitura = ... de novo, com o valor novo.",
                        "Embaixo do comentário: leitura = 135 e depois print(leitura)."],
                       '''
leitura = 120
# atualize abaixo
leitura = 135
print(leitura)
''', inicial='''
leitura = 120
# atualize abaixo
''', deve=[r"leitura\s*=\s*120", r"leitura\s*=\s*135", r"print\(\s*leitura\s*\)"]),
        "desafio": E("Comece com `status = \"pendente\"`, mostre, troque para `\"resolvido\"` e mostre de novo.",
                     [([], "pendente\nresolvido")],
                     ["São 4 linhas: guardar, mostrar, trocar, mostrar.",
                      "status = \"pendente\", print(status), status = \"resolvido\", print(status)."],
                     '''
status = "pendente"
print(status)
status = "resolvido"
print(status)
''', deve=[r"status\s*=\s*[\"']pendente", r"status\s*=\s*[\"']resolvido"]),
    },
    {
        "id": "1.3", "bloco": 1, "titulo": "Nomes que o Python aceita",
        "termos": ["snake_case", "case-sensitive"],
        "video": [(2, 1783, "Variables")],
        "cartao": "Nomes podem ter letras, números e `_`, mas !!não podem começar com número nem ter espaço!!. ==Maiúscula importa==: `Nome` e `nome` são diferentes. O padrão do Python é `snake_case`: **tudo minúsculo, com sublinhado entre as palavras** (`consumo_mensal`).",
        "exemplo": C('''
consumo_mensal = 3500
Consumo_mensal = 10
print(consumo_mensal)
'''),
        "prever": P('''
nome = "Ana"
print(Nome)
''', ["Ana", "nome", "Dá NameError: Nome (com N maiúsculo) não existe", "Dá SyntaxError"], 2,
            "==Para o Python, Nome e nome são nomes diferentes.== Só nome foi criado.", erro="NameError"),
        "investigar": P(None, ["leitura_diaria", "2leitura", "leitura diaria", "LeituraDiaria"], 0,
                        "2leitura começa com número e 'leitura diaria' tem espaço: dão erro. "
                        "LeituraDiaria funciona, mas **o padrão para variáveis é snake_case**.",
                        confere=False, pergunta="Qual nome é válido E segue o padrão do Python?"),
        "exercicio": E("Os nomes estão inválidos. Troque por `leitura_1` e `nome_cliente` (em todas as linhas onde aparecem).",
                       [([], "50\nAna")],
                       ["Nome não pode começar com número nem ter espaço.",
                        "1leitura vira leitura_1 e 'nome cliente' vira nome_cliente, nas 4 linhas."],
                       '''
leitura_1 = 50
nome_cliente = "Ana"
print(leitura_1)
print(nome_cliente)
''', inicial='''
1leitura = 50
nome cliente = "Ana"
print(1leitura)
print(nome cliente)
''', deve=[r"leitura_1", r"nome_cliente"]),
        "desafio": E("Crie `consumo_mensal` com 4200 e `cidade_cliente` com o texto `Itu`, e mostre as duas.",
                     [([], "4200\nItu")],
                     ["Nomes em snake_case, como pedido.", "Número sem aspas, texto com aspas."],
                     '''
consumo_mensal = 4200
cidade_cliente = "Itu"
print(consumo_mensal)
print(cidade_cliente)
''', deve=[r"consumo_mensal\s*=", r"cidade_cliente\s*="]),
    },
    {
        "id": "1.4", "bloco": 1, "titulo": "Tipos de dados",
        "termos": ["int", "float", "str", "bool", "type()"],
        "video": [(2, 1910, "Dynamic Typing")],
        "cartao": "Todo valor tem um ==tipo==. `int`: **número inteiro** (12). `float`: **número com ponto** (12.5). `str`: **texto** (\"12\"). `bool`: **verdadeiro ou falso** (`True`, `False`). A função `type()` diz o tipo de um valor.",
        "exemplo": C('''
print(type(12))
print(type(12.5))
print(type("12"))
print(type(True))
'''),
        "prever": P('''
print(type("3.5"))
''', ["<class 'float'>", "<class 'str'>", "<class 'int'>", "3.5"], 1,
            "Está entre aspas, então **é texto (str)**, mesmo parecendo número."),
        "investigar": P('''
print(type(False))
''', ["<class 'str'>", "<class 'bool'>", "<class 'int'>", "Dá erro"], 1,
            "True e False (com maiúscula, sem aspas) **são do tipo bool**.",
            pergunta="E o False, sem aspas?"),
        "exercicio": E("Crie `vazao = 12.5` e `ativo = True` e mostre o tipo de cada uma, nessa ordem.",
                       [([], "<class 'float'>\n<class 'bool'>")],
                       ["type(variavel) devolve o tipo; coloque isso dentro do print.",
                        "print(type(vazao)) e print(type(ativo))."],
                       '''
vazao = 12.5
ativo = True
print(type(vazao))
print(type(ativo))
''', deve=[r"type\(\s*vazao\s*\)", r"type\(\s*ativo\s*\)"]),
        "desafio": E("Mostre o tipo do número 2026 e, embaixo, o tipo do texto \"2026\".",
                     [([], "<class 'int'>\n<class 'str'>")],
                     ["Um sem aspas, outro com aspas.", "print(type(2026)) e print(type(\"2026\"))."],
                     '''
print(type(2026))
print(type("2026"))
'''),
    },
    {
        "id": "1.5", "bloco": 1, "titulo": "Juntar textos",
        "termos": ["concatenate", "+", "comma"],
        "video": [(1, 1771, "Strings")],
        "cartao": "Duas formas de juntar. ==Com vírgula no print==, `print(\"Cliente:\", nome)`, o Python **põe um espaço** entre as partes. ==Com o sinal +==, `\"Olá, \" + nome`, os textos **colam sem espaço**, e você controla tudo.",
        "exemplo": C('''
nome = "Ana"
print("Cliente:", nome)
print("Olá, " + nome + "!")
'''),
        "prever": P('''
nome = "Leo"
print("Oi" + nome)
print("Oi", nome)
''', ["Oi Leo\nOi Leo", "OiLeo\nOi Leo", "OiLeo\nOiLeo", "Oi Leo\nOiLeo"], 1,
            "**O + cola sem espaço** (OiLeo). **A vírgula separa com um espaço** (Oi Leo)."),
        "investigar": P('''
sensores = 12
print("Sensores: " + sensores)
''', ["Sensores: 12", "Dá TypeError: não dá para juntar texto com número usando +", "Sensores:12", "Dá NameError"], 1,
            "!!O + não junta texto com número.!! Use vírgula: print(\"Sensores:\", sensores). Mais adiante você aprende a converter.",
            erro="TypeError", pergunta="E com um número?"),
        "exercicio": E("Com a variável `nome` já criada, mostre exatamente `Olá, Ana!` usando +.",
                       [([], "Olá, Ana!")],
                       ["São três pedaços: \"Olá, \", nome e \"!\".",
                        "print(\"Olá, \" + nome + \"!\"). Repare no espaço depois da vírgula."],
                       '''
nome = "Ana"
print("Olá, " + nome + "!")
''', inicial='nome = "Ana"', deve=[r"\+\s*nome\s*\+"]),
        "desafio": E("Com `cliente = \"AgroVale\"` e `sensores = 12`, mostre `AgroVale tem 12 sensores` usando vírgulas no print.",
                     [([], "AgroVale tem 12 sensores")],
                     ["A vírgula já põe os espaços.", "print(cliente, \"tem\", sensores, \"sensores\")."],
                     '''
cliente = "AgroVale"
sensores = 12
print(cliente, "tem", sensores, "sensores")
''', inicial='''
cliente = "AgroVale"
sensores = 12
''', deve=[r"print\(\s*cliente\s*,"]),
    },
    {
        "id": "1.6", "bloco": 1, "titulo": "Receber dados: input()",
        "termos": ["input", "prompt", "user"],
        "video": [(1, 1101, "Receiving Input")],
        "cartao": "`input()` **para o programa e espera a pessoa digitar**. ==O que ela digita vira um texto==, que você guarda numa variável: `cidade = input(\"Cidade? \")`. Aqui no app, o que seria digitado já vem pronto em cada exercício.",
        "exemplo": C('''
nome = input("Seu nome? ")
print("Bem-vindo,", nome)
'''),
        "exemplo_entradas": ["Thiago"],
        "prever": P('''
cidade = input()
print("Cidade:", cidade)
''', ["Cidade: cidade", "Cidade: Itu", "Itu", "Dá erro"], 1,
            "A pessoa digitou Itu. O input() **devolveu esse texto** e ele foi guardado em cidade.",
            entradas=["Itu"], pergunta="O que aparece se a pessoa digitar Itu?"),
        "investigar": P('''
idade = input()
print(type(idade))
''', ["<class 'int'>", "<class 'str'>", "<class 'float'>", "Depende do número"], 1,
            "==input() SEMPRE devolve texto==, mesmo que a pessoa digite números. Isso causa muito bug de iniciante.",
            entradas=["25"], pergunta="A pessoa digitou 25. Qual o tipo?"),
        "exercicio": E("Pergunte a cidade com input() e mostre `Cidade:` seguido do que foi digitado. (Testes: Sorocaba e Itu.)",
                       [(["Sorocaba"], "Cidade: Sorocaba"), (["Itu"], "Cidade: Itu")],
                       ["Guarde o input() numa variável e depois mostre.",
                        "cidade = input(\"Cidade? \") e print(\"Cidade:\", cidade)."],
                       '''
cidade = input("Cidade? ")
print("Cidade:", cidade)
''', deve=[r"input\("]),
        "desafio": E("Pergunte primeiro o nome do cliente e depois o número do chamado. Mostre: `Chamado 4521 aberto para Ana`.",
                     [(["Ana", "4521"], "Chamado 4521 aberto para Ana"), (["Bruno", "77"], "Chamado 77 aberto para Bruno")],
                     ["Dois input(), duas variáveis, na ordem pedida.",
                      "print(\"Chamado\", numero, \"aberto para\", nome)."],
                     '''
nome = input("Nome? ")
numero = input("Chamado? ")
print("Chamado", numero, "aberto para", nome)
''', deve=[r"input\([\s\S]*input\("]),
    },
    {
        "id": "1.7", "bloco": 1, "titulo": "Converter tipos",
        "termos": ["int()", "float()", "str()", "ValueError"],
        "video": [(1, 1366, "Type Conversion"), (2, 3545, "Type Conversions")],
        "cartao": "`input()` !!sempre devolve texto!!. Para fazer conta, ==converta==: `int(\"20\")` vira 20, `float(\"3.5\")` vira 3.5 e `str(20)` vira \"20\". Converter um texto que não é número dá `ValueError`: `int(\"abc\")`.",
        "exemplo": C('''
a = "20"
b = "5"
print(a + b)
print(int(a) + int(b))
'''),
        "prever": P('''
x = input()
y = input()
print(x + y)
''', ["7", "34", "3 + 4", "Dá erro"], 1,
            "!!Sem converter, x e y são textos.!! O + cola: 34.",
            entradas=["3", "4"], pergunta="A pessoa digitou 3 e depois 4. O que aparece?"),
        "investigar": P('''
sensores = 12
print("Sensores: " + str(sensores))
''', ["Sensores: 12", "Dá TypeError", "Sensores: str(12)", "Sensores:12"], 0,
            "**str() transforma o número em texto.** Agora o + junta texto com texto e funciona.",
            pergunta="Lembra do TypeError do degrau 1.5? E agora?"),
        "exercicio": E("Leia duas leituras do hidrômetro (dois input) e mostre a soma como número inteiro.",
                       [(["120", "135"], "255"), (["10", "5"], "15")],
                       ["Converta cada input com int() antes de somar.",
                        "a = int(input()), b = int(input()) e print(a + b)."],
                       '''
a = int(input("Leitura 1? "))
b = int(input("Leitura 2? "))
print(a + b)
''', deve=[r"int\("]),
        "desafio": E("Leia o consumo de ontem e o de hoje (números com ponto, ex.: 10.5) e mostre `Total:` e a soma.",
                     [(["10.5", "2.25"], "Total: 12.75"), (["1.5", "1.5"], "Total: 3.0")],
                     ["Número com ponto é float.",
                      "Converta com float() e mostre com print(\"Total:\", soma)."],
                     '''
ontem = float(input("Ontem? "))
hoje = float(input("Hoje? "))
print("Total:", ontem + hoje)
''', deve=[r"float\("]),
    },
    # ------------------------------------------------------------------ BLOCO 2
    {
        "id": "2.1", "bloco": 2, "titulo": "Aspas dentro de textos",
        "termos": ["string", "quotes", "apostrophe"],
        "video": [(2, 2359, "Strings")],
        "cartao": "Texto pode usar **aspas duplas ou simples**: \"oi\" ou 'oi'. Para ter aspas dentro do texto, ==use o outro tipo por fora==: `'Ele disse \"ok\"'` ou `\"It's ok\"`.",
        "exemplo": C('''
print("Sensor 'S-12' ativo")
print('Cliente disse "obrigado"')
'''),
        "prever": P('''
print('Status: "online"')
''', ['Status: "online"', "Status: online", "'Status: \"online\"'", "Dá erro"], 0,
            "As aspas simples de fora só marcam onde o texto começa e termina. **As duplas de dentro fazem parte do texto.**"),
        "investigar": P('''
print("Ele disse "oi"")
''', ['Ele disse "oi"', "Dá SyntaxError: a segunda aspa dupla fecha o texto antes da hora", "Ele disse oi", "Não mostra nada e continua"], 1,
            "O Python acha que o texto terminou em \"Ele disse \" e não entende o resto. ==Use aspas simples por fora.==",
            erro="SyntaxError", pergunta="E com aspas duplas dentro de aspas duplas?"),
        "exercicio": E("Mostre exatamente: `O sensor \"S-12\" está ativo`",
                       [([], 'O sensor "S-12" está ativo')],
                       ["O texto tem aspas duplas dentro.",
                        "Use aspas simples por fora: print('...')."],
                       '''
print('O sensor "S-12" está ativo')
'''),
        "desafio": E("Mostre `It's working`, com o apóstrofo.",
                     [([], "It's working")],
                     ["O apóstrofo é uma aspa simples.", "Use aspas duplas por fora."],
                     '''
print("It's working")
'''),
    },
    {
        "id": "2.2", "bloco": 2, "titulo": "Caracteres especiais",
        "termos": ["escape sequence", "\\n", "\\t"],
        "video": [(2, 2612, "Escape Sequences")],
        "cartao": "Dentro de um texto, a **barra invertida começa um código especial**: `\\n` ==pula linha==, `\\t` dá um espaço de tabulação e `\\\\` mostra a própria barra.",
        "exemplo": C(r'''
print("Linha 1\nLinha 2")
print("Nome:\tAna")
print("C:\\dados")
'''),
        "prever": P(r'''
print("A\nB")
''', ["A\\nB", "A\nB", "AB", "A B"], 1,
            "O \\n não aparece: ele **vira uma quebra de linha**."),
        "investigar": P(r'''
print("Cliente\nCidade\nStatus")
''', ["1", "2", "3", "Dá erro"], 2,
            "**Dois \\n quebram o texto em três linhas.**",
            confere=False, pergunta="Quantas linhas aparecem?"),
        "exercicio": E("Com UM único print, mostre duas linhas: `Cliente: Ana` e `Status: ativo`.",
                       [([], "Cliente: Ana\nStatus: ativo")],
                       ["Use o código que pula linha dentro do texto.",
                        "print(\"Cliente: Ana\\nStatus: ativo\")."],
                       r'''
print("Cliente: Ana\nStatus: ativo")
''', deve=[r"\\n"], nao=[r"print[\s\S]*print"]),
        "desafio": E("Com um print, mostre: `Caminho: C:\\dados` (com uma barra invertida).",
                     [([], "Caminho: C:\\dados")],
                     ["Para mostrar uma barra, escreva duas.", "print(\"Caminho: C:\\\\dados\")."],
                     r'''
print("Caminho: C:\\dados")
'''),
    },
    {
        "id": "2.3", "bloco": 2, "titulo": "f-strings",
        "termos": ["f-string", "formatted string", "{ }"],
        "video": [(1, 2256, "Formatted Strings"), (2, 2814, "Formatted Strings")],
        "cartao": "Uma ==f-string é um texto com f antes das aspas==. Dentro dela, `{variavel}` **é trocado pelo valor**: `f\"Olá, {nome}!\"`. É o jeito mais usado para montar mensagens, e funciona com números **sem precisar de str()**.",
        "exemplo": C('''
nome = "Ana"
litros = 350
print(f"{nome} consumiu {litros} litros")
'''),
        "prever": P('''
cidade = "Itu"
print(f"Cidade: {cidade}")
print("Cidade: {cidade}")
''', ["Cidade: Itu\nCidade: Itu", "Cidade: Itu\nCidade: {cidade}", "Cidade: {cidade}\nCidade: Itu", "Dá erro"], 1,
            "!!Sem o f na frente!!, as chaves são só texto comum."),
        "investigar": P('''
a = 2
b = 3
print(f"{a} + {b} = {a + b}")
''', ["2 + 3 = 5", "a + b = a + b", "2 + 3 = 2 + 3", "5 = 5"], 0,
            "**Dentro das chaves pode ir uma conta.** O que está fora delas é texto normal.",
            pergunta="E com uma conta dentro das chaves?"),
        "exercicio": E("Use uma f-string com as duas variáveis para mostrar: `Fazenda Sol consumiu 350 litros`.",
                       [([], "Fazenda Sol consumiu 350 litros")],
                       ["f antes das aspas e cada variável entre chaves.",
                        "print(f\"{cliente} consumiu {litros} litros\")."],
                       '''
cliente = "Fazenda Sol"
litros = 350
print(f"{cliente} consumiu {litros} litros")
''', inicial='''
cliente = "Fazenda Sol"
litros = 350
''', deve=[r"f[\"']", r"\{\s*cliente\s*\}", r"\{\s*litros\s*\}"]),
        "desafio": E("Leia o nome do cliente e mostre com f-string: `Olá, Ana! Seu chamado foi aberto.`",
                     [(["Ana"], "Olá, Ana! Seu chamado foi aberto."), (["Leo"], "Olá, Leo! Seu chamado foi aberto.")],
                     ["Guarde o input() numa variável e use-a entre chaves.",
                      "nome = input() e print(f\"Olá, {nome}! Seu chamado foi aberto.\")."],
                     '''
nome = input("Nome? ")
print(f"Olá, {nome}! Seu chamado foi aberto.")
''', deve=[r"f[\"']", r"input\("]),
    },
    {
        "id": "2.4", "bloco": 2, "titulo": "Casas decimais",
        "termos": [":.2f", "decimal places", "round"],
        "video": [(2, 2814, "Formatted Strings")],
        "cartao": "Na f-string, `{valor:.2f}` mostra o número com ==2 casas decimais, arredondando==. `.1f` mostra 1 casa e `.0f` nenhuma. **Ótimo para dinheiro e medidas**: `f\"R$ {preco:.2f}\"`.",
        "exemplo": C('''
preco = 7.5
print(f"R$ {preco:.2f}")
print(f"{3.14159:.1f}")
'''),
        "prever": P('''
v = 2.678
print(f"{v:.2f}")
''', ["2.67", "2.68", "2.678", "2.7"], 1,
            "Duas casas, **arredondando**: 2.678 vira 2.68."),
        "investigar": P('''
litros = 1500
print(f"{litros:.2f}")
''', ["1500", "1500.00", "15.00", "Dá erro (é int)"], 1,
            "**Funciona com int também**: o número ganha as casas decimais na hora de mostrar.",
            pergunta="E com um número inteiro?"),
        "exercicio": E("Mostre o valor da conta com 2 casas: `Total: R$ 7.50`",
                       [([], "Total: R$ 7.50")],
                       ["Use f-string com :.2f dentro das chaves.",
                        "print(f\"Total: R$ {total:.2f}\")."],
                       '''
total = 7.5
print(f"Total: R$ {total:.2f}")
''', inicial="total = 7.5", deve=[r":\.2f"]),
        "desafio": E("Leia um consumo (número com ponto) e mostre com 1 casa: `Consumo: 12.3 m³`",
                     [(["12.345"], "Consumo: 12.3 m³"), (["8"], "Consumo: 8.0 m³")],
                     ["Converta com float() e use :.1f.",
                        "c = float(input()) e print(f\"Consumo: {c:.1f} m³\")."],
                     '''
c = float(input("Consumo? "))
print(f"Consumo: {c:.1f} m³")
''', deve=[r"float\(", r":\.1f"]),
    },
    {
        "id": "2.5", "bloco": 2, "titulo": "Métodos de texto",
        "termos": ["method", "upper", "strip", "len"],
        "video": [(1, 2450, "String Methods"), (2, 2944, "Useful String Methods")],
        "cartao": "Textos têm ==métodos, ações chamadas com ponto==: `.upper()` maiúsculo, `.lower()` minúsculo, `.title()` iniciais maiúsculas, `.strip()` tira espaços das pontas. `len(texto)` conta os caracteres. !!O texto original não muda!!: o método devolve um novo.",
        "exemplo": C('''
cidade = "  sorocaba  "
print(cidade.strip())
print(cidade.strip().title())
print(len("Itu"))
'''),
        "prever": P('''
nome = "ana souza"
print(nome.title())
''', ["ANA SOUZA", "Ana souza", "Ana Souza", "ana souza"], 2,
            "title() deixa maiúscula ==a primeira letra de CADA palavra==."),
        "investigar": P('''
s = "Itu"
s.upper()
print(s)
''', ["ITU", "Itu", "itu", "Dá erro"], 1,
            "upper() devolve um texto novo, !!mas ele não foi guardado!!. Para mudar s: s = s.upper().",
            pergunta="Pegadinha clássica: e aqui?"),
        "exercicio": E("O nome da cidade veio bagunçado. Mostre-o sem espaços nas pontas e com iniciais maiúsculas e, embaixo, quantos caracteres tem o nome limpo.",
                       [([], "São Roque\n9")],
                       ["strip() limpa, title() arruma as maiúsculas e len() conta.",
                        "limpa = cidade.strip().title(), depois print(limpa) e print(len(limpa))."],
                       '''
cidade = "  são roque  "
limpa = cidade.strip().title()
print(limpa)
print(len(limpa))
''', inicial='cidade = "  são roque  "', deve=[r"strip\(", r"title\(", r"len\("]),
        "desafio": E("Leia um e-mail (pode vir com espaços e maiúsculas) e mostre-o limpo e todo em minúsculas.",
                     [(["  Ana@Fazenda.COM "], "ana@fazenda.com"), (["LEO@agro.com"], "leo@agro.com")],
                     ["Dois métodos, um depois do outro.", "print(email.strip().lower())."],
                     '''
email = input("E-mail? ")
print(email.strip().lower())
''', deve=[r"strip\(", r"lower\("]),
    },
    {
        "id": "2.6", "bloco": 2, "titulo": "Trocar e procurar",
        "termos": ["replace", "count", "find", "startswith"],
        "video": [(1, 2450, "String Methods")],
        "cartao": "`.replace(\"a\", \"b\")` **troca pedaços** do texto. `.count(\"x\")` **conta** quantas vezes aparece. `.find(\"x\")` **diz a posição** (==contando a partir de 0==; -1 se não achar). `.startswith(\"BR\")` responde **True ou False**.",
        "exemplo": C('''
codigo = "BR-2026-XYZ"
print(codigo.replace("-", ""))
print(codigo.count("2"))
print(codigo.startswith("BR"))
'''),
        "prever": P('''
t = "banana"
print(t.count("a"))
''', ["2", "3", "1", "6"], 1,
            "b-a-n-a-n-a: a letra a aparece **3 vezes**."),
        "investigar": P('''
s = "SP-0451"
print(s.find("-"))
''', ["2", "3", "-1", "1"], 0,
            "==As posições começam em 0==: S é 0, P é 1 e o hífen é 2.",
            pergunta="Em que posição está o hífen?"),
        "exercicio": E("O código do sensor veio em minúsculas e com hifens. Mostre-o em maiúsculas e sem hifens.",
                       [([], "BR2026XYZ")],
                       ["replace() troca o hífen por um texto vazio \"\".",
                        "print(codigo.upper().replace(\"-\", \"\"))."],
                       '''
codigo = "br-2026-xyz"
print(codigo.upper().replace("-", ""))
''', inicial='codigo = "br-2026-xyz"', deve=[r"replace\(", r"upper\("]),
        "desafio": E("Leia uma mensagem do cliente e mostre `True` se ela começar com `URGENTE` (assim, em maiúsculas) ou `False` se não.",
                     [(["URGENTE: vazamento"], "True"), (["Bom dia"], "False")],
                     ["Existe um método que responde True ou False sobre o começo do texto.",
                      "print(msg.startswith(\"URGENTE\"))."],
                     '''
msg = input("Mensagem? ")
print(msg.startswith("URGENTE"))
''', deve=[r"startswith\("]),
    },
    {
        "id": "2.7", "bloco": 2, "titulo": "Índice: um caractere por vez",
        "termos": ["index", "[0]", "[-1]", "IndexError"],
        "video": [(1, 1771, "Strings")],
        "cartao": "Cada caractere do texto tem uma posição, o índice, que ==começa em 0==: `texto[0]` é o primeiro. **Índice negativo conta do fim**: `texto[-1]` é o último. !!Pedir uma posição que não existe dá IndexError.!!",
        "exemplo": C('''
codigo = "SP-0451"
print(codigo[0])
print(codigo[-1])
'''),
        "prever": P('''
s = "AGUA"
print(s[1])
''', ["A", "G", "U", "Dá erro"], 1,
            "A=0, G=1, U=2, A=3. **O índice 1 é o segundo caractere.**"),
        "investigar": P('''
s = "Itu"
print(s[3])
''', ["u", "Dá IndexError: as posições vão de 0 a 2", "I", "Mostra vazio"], 1,
            "\"Itu\" tem 3 caracteres: posições 0, 1 e 2. !!A posição 3 não existe.!!",
            erro="IndexError", pergunta="E a posição 3 de \"Itu\"?"),
        "exercicio": E("Mostre o primeiro e o último caractere do código do sensor, cada um numa linha.",
                       [([], "S\n1")],
                       ["O primeiro é a posição 0; o último, -1.",
                        "print(codigo[0]) e print(codigo[-1])."],
                       '''
codigo = "SP-0451"
print(codigo[0])
print(codigo[-1])
''', inicial='codigo = "SP-0451"', deve=[r"\[\s*0\s*\]", r"\[\s*-1\s*\]"]),
        "desafio": E("Leia a sigla de um estado (2 letras) e mostre cada letra numa linha.",
                     [(["SP"], "S\nP"), (["MG"], "M\nG")],
                     ["Posições 0 e 1.", "uf = input() e depois print(uf[0]) e print(uf[1])."],
                     '''
uf = input("UF? ")
print(uf[0])
print(uf[1])
'''),
    },
    {
        "id": "2.8", "bloco": 2, "titulo": "Fatiamento",
        "termos": ["slicing", "[a:b]", "[::-1]"],
        "video": [(1, 1771, "Strings")],
        "cartao": "Fatiar é pegar um pedaço: `texto[a:b]` vai do índice a ==até ANTES de b==. `texto[:3]` pega **os 3 primeiros** e `texto[3:]` vai **do 3 até o fim**. `texto[::-1]` inverte o texto.",
        "exemplo": C('''
codigo = "BR-2026-XYZ"
print(codigo[:2])
print(codigo[3:7])
print(codigo[8:])
print("abc"[::-1])
'''),
        "prever": P('''
s = "Sorocaba"
print(s[:4])
''', ["Soro", "Sor", "Sorocaba", "roca"], 0,
            "[:4] pega **as posições 0, 1, 2 e 3**: Soro."),
        "investigar": P('''
s = "BR-2026-XYZ"
print(s[3:7])
''', ["2026", "-202", "2026-", "BR-2"], 0,
            "Do índice 3 até o 6 (!!o 7 fica de fora!!): 2026.",
            pergunta="E um pedaço do meio?"),
        "exercicio": E("O código tem o formato UF-NÚMERO-LETRA. Usando fatiamento, mostre a UF (`SP`) numa linha e o número (`0451`) na outra.",
                       [([], "SP\n0451")],
                       ["Conte as posições: S=0, P=1, -=2, 0=3 ...",
                        "codigo[:2] para a UF e codigo[3:7] para o número."],
                       '''
codigo = "SP-0451-K"
print(codigo[:2])
print(codigo[3:7])
''', inicial='codigo = "SP-0451-K"', deve=[r"\[[^\]]*:[^\]]*\]"]),
        "desafio": E("Leia um código no formato `XX-0000` e mostre só os 4 números do fim.",
                     [(["SP-0451"], "0451"), (["MG-9900"], "9900")],
                     ["Os números começam na posição 3.", "print(codigo[3:])."],
                     '''
codigo = input("Código? ")
print(codigo[3:])
''', deve=[r"\[[^\]]*:[^\]]*\]"]),
    },
]

# Teste de cada bloco: 5 perguntas novas; passa com 4 acertos.
TESTES = {
    0: [
        P('print("2 + 2")\nprint(2 + 2)', ["4\n4", "2 + 2\n4", "2 + 2\n2 + 2", "4\n2 + 2"], 1,
          "Com aspas é texto; sem aspas, o Python calcula."),
        P('# print("X")\nprint("Y")', ["X\nY", "Y", "X", "Não aparece nada"], 1, "A linha com # é ignorada."),
        P('print("B")\nprint("A")', ["A\nB", "B A", "B\nA", "BA"], 2, "A ordem das linhas é a ordem do resultado."),
        P('prnt("Oi")', ["Oi", "Dá NameError", "Dá SyntaxError", "Não aparece nada, sem erro"], 1,
          "prnt não existe: NameError.", erro="NameError"),
        P('print("10" + "1")', ["11", "101", "10 + 1", "Dá erro"], 1, "Dois textos colados: 101."),
    ],
    1: [
        P('x = "5"\nprint(x + x)', ["10", "55", "x + x", "Dá erro"], 1, "x guarda o texto \"5\"; texto + texto cola."),
        P('print(type(7.0))', ["<class 'int'>", "<class 'float'>", "<class 'str'>", "7.0"], 1,
          "Tem ponto: float, mesmo terminando em .0."),
        P('n = input()\nprint(int(n) + 1)', ["91", "10", "n + 1", "Dá erro"], 1,
          "int() converte \"9\" em 9; 9 + 1 = 10.", entradas=["9"]),
        P('valor = "abc"\nprint(int(valor))', ["abc", "0", "Dá ValueError", "Dá NameError"], 2,
          "\"abc\" não é número: ValueError.", erro="ValueError"),
        P('nome = "Ana"\nprint("Oi", nome + "!")', ["Oi Ana!", "OiAna!", "Oi Ana !", "Oi nome!"], 0,
          "nome + \"!\" vira Ana!; a vírgula põe um espaço antes."),
    ],
    2: [
        P('s = "  Oi  "\nprint(len(s.strip()))', ["6", "2", "4", "Dá erro"], 1, "Sem os espaços sobra Oi: 2 caracteres."),
        P('print("Python"[1:4])', ["Pyt", "yth", "ytho", "ython"], 1, "Posições 1, 2 e 3: y, t, h."),
        P('v = 9.876\nprint(f"{v:.1f}")', ["9.8", "9.9", "9.87", "10"], 1, "Uma casa, arredondando: 9.9."),
        P('print("a-b-c".replace("-", ""))', ["a-b-c", "abc", "a b c", "Dá erro"], 1, "Troca cada hífen por nada."),
        P('print("Itu".upper()[0])', ["i", "I", "ITU", "Dá erro"], 1, "Primeiro ITU, depois a posição 0: I."),
    ],
}

# Qual degrau cada pergunta de teste mede (o modelo do aluno usa isso para
# atualizar o domínio do conceito certo).
CONCEITO_TESTE = {
    0: ["0.3", "0.4", "0.2", "0.5", "0.3"],
    1: ["1.5", "1.4", "1.7", "1.7", "1.5"],
    2: ["2.5", "2.8", "2.4", "2.6", "2.7"],
}
for _b, _ids in CONCEITO_TESTE.items():
    for _q, _c in zip(TESTES[_b], _ids):
        _q["conceito"] = _c

# Projetos (feitos no VS Code). Os testes conferem se cada linha esperada
# aparece na saída do programa.
PROJETOS = [
    {
        "id": "p0", "bloco": 0, "pasta": "projeto-0-aviso", "arquivo": "aviso.py",
        "titulo": "Aviso de manutenção",
        "resumo": "Seu primeiro script fora do app: um aviso para os clientes, rodando no terminal do VS Code.",
        "conceitos": ["print", "ordem das linhas", "texto × número", "comentários"],
        "pedido": [
            "Mostre o aviso exatamente com as linhas abaixo, na mesma ordem.",
            "O total de horas (2 + 3) precisa ser calculado pelo Python: não escreva o 5.",
            "Coloque um comentário no topo dizendo o que o programa faz.",
        ],
        "modelo_saida": C('''
*** AVISO DE MANUTENÇÃO ***
Sábado: 2 horas sem leitura
Domingo: 3 horas sem leitura
Total de horas paradas:
5
Obrigado pela paciência!
'''),
        "inicial": C('''
# Projeto 0: Aviso de manutenção
# Mapa 5Qs
# ENTRADA: nenhuma (o texto já é conhecido)
# FAZER: mostrar o aviso para os clientes
# RESTRIÇÕES: o total de horas é calculado pelo Python
# RESULTADO: as 6 linhas do LEIAME.md
# PASSOS:
# 1. um print para cada linha, na ordem
# 2. na linha do total, use uma conta sem aspas

'''),
        "solucao": C('''
# Mostra o aviso de manutenção do fim de semana
print("*** AVISO DE MANUTENÇÃO ***")
print("Sábado: 2 horas sem leitura")
print("Domingo: 3 horas sem leitura")
print("Total de horas paradas:")
print(2 + 3)
print("Obrigado pela paciência!")
'''),
        "casos": [
            {"entradas": [],
             "esperado": ["*** AVISO DE MANUTENÇÃO ***", "Sábado: 2 horas sem leitura", "Domingo: 3 horas sem leitura",
                          "Total de horas paradas:", "5", "Obrigado pela paciência!"]},
        ],
    },
    {
        "id": "p1", "bloco": 1, "pasta": "projeto-1-ficha", "arquivo": "ficha.py",
        "titulo": "Ficha de cliente",
        "resumo": "Um programa que pergunta os dados de um cliente e monta uma ficha organizada.",
        "conceitos": ["print", "variáveis", "input()", "int() e float()", "type()", "vírgula no print"],
        "pedido": [
            "Pergunte, nesta ordem: nome do cliente, cidade, número de sensores e consumo do mês em litros (pode ter ponto).",
            "Converta os sensores com int() e o consumo com float().",
            "Mostre a ficha exatamente com as linhas abaixo (os valores mudam conforme o que for digitado).",
        ],
        "modelo_saida": C('''
=== FICHA DO CLIENTE ===
Cliente: AgroVale
Cidade: Sorocaba
Sensores: 12
Com reserva: 13
Consumo: 3500.5 litros
Tipo do consumo: <class 'float'>
'''),
        "inicial": C('''
# Projeto 1: Ficha de cliente
# Mapa 5Qs
# ENTRADA: nome, cidade, sensores (inteiro) e consumo (com ponto)
# FAZER: montar uma ficha organizada
# RESTRIÇÕES: sensores e consumo chegam como texto: converta
# RESULTADO: as 7 linhas do LEIAME.md
# PASSOS:
# 1. pedir os 4 dados com input(), nesta ordem
# 2. converter sensores com int() e consumo com float()
# 3. mostrar o título e cada linha da ficha
# 4. "Com reserva" é o número de sensores + 1

'''),
        "solucao": C('''
nome = input("Nome do cliente? ")
cidade = input("Cidade? ")
sensores = int(input("Sensores? "))
consumo = float(input("Consumo do mês (litros)? "))
print("=== FICHA DO CLIENTE ===")
print("Cliente:", nome)
print("Cidade:", cidade)
print("Sensores:", sensores)
print("Com reserva:", sensores + 1)
print("Consumo:", consumo, "litros")
print("Tipo do consumo:", type(consumo))
'''),
        "casos": [
            {"entradas": ["AgroVale", "Sorocaba", "12", "3500.5"],
             "esperado": ["=== FICHA DO CLIENTE ===", "Cliente: AgroVale", "Cidade: Sorocaba", "Sensores: 12",
                          "Com reserva: 13", "Consumo: 3500.5 litros", "Tipo do consumo: <class 'float'>"]},
            {"entradas": ["Sítio Bela Vista", "Itu", "3", "820"],
             "esperado": ["Cliente: Sítio Bela Vista", "Cidade: Itu", "Sensores: 3", "Com reserva: 4",
                          "Consumo: 820.0 litros"]},
        ],
    },
    {
        "id": "p2", "bloco": 2, "pasta": "projeto-2-mensagens", "arquivo": "mensagens.py",
        "titulo": "Mensagens para clientes",
        "resumo": "Limpa dados digitados às pressas e gera mensagens em português e inglês.",
        "conceitos": ["f-strings", ":.2f", "strip, title, upper", "replace", "fatiamento"],
        "pedido": [
            "Pergunte, nesta ordem: nome do cliente (pode vir bagunçado), código do sensor (formato uf-0000-x, em minúsculas) e consumo em litros.",
            "Limpe o nome (sem espaços nas pontas, iniciais maiúsculas) e o código (maiúsculas, sem hifens).",
            "O estado são as 2 primeiras letras do código. O consumo aparece com 2 casas decimais.",
            "Mostre as 5 linhas abaixo, usando f-strings.",
        ],
        "modelo_saida": C('''
Olá, Ana Souza!
Sensor: SP0451K
Estado: SP
Consumo: 1234.50 litros
Hi, Ana Souza! Your sensor SP0451K used 1234.50 liters.
'''),
        "inicial": C('''
# Projeto 2: Mensagens para clientes
# Mapa 5Qs
# ENTRADA: nome bagunçado, código do sensor (uf-0000-x) e consumo
# FAZER: limpar os dados e montar mensagens em PT e EN
# RESTRIÇÕES: espaços sobrando, letras misturadas, consumo como texto
# RESULTADO: as 5 linhas do LEIAME.md
# PASSOS:
# 1. pedir os 3 dados com input()
# 2. nome: strip() e title()
# 3. código: upper() e replace() para tirar os hifens
# 4. estado: as 2 primeiras letras do código (fatiamento)
# 5. consumo: float() e mostrar com :.2f numa f-string

'''),
        "solucao": C('''
nome = input("Nome? ").strip().title()
codigo = input("Código do sensor? ").upper().replace("-", "")
consumo = float(input("Consumo (litros)? "))
print(f"Olá, {nome}!")
print(f"Sensor: {codigo}")
print(f"Estado: {codigo[:2]}")
print(f"Consumo: {consumo:.2f} litros")
print(f"Hi, {nome}! Your sensor {codigo} used {consumo:.2f} liters.")
'''),
        "casos": [
            {"entradas": ["  ana souza ", "sp-0451-k", "1234.5"],
             "esperado": ["Olá, Ana Souza!", "Sensor: SP0451K", "Estado: SP", "Consumo: 1234.50 litros",
                          "Hi, Ana Souza! Your sensor SP0451K used 1234.50 liters."]},
            {"entradas": ["BRUNO lima", "mg-9900-a", "80"],
             "esperado": ["Olá, Bruno Lima!", "Sensor: MG9900A", "Estado: MG", "Consumo: 80.00 litros",
                          "Hi, Bruno Lima! Your sensor MG9900A used 80.00 liters."]},
        ],
    },
]


# Mini-projetos: desafios aplicados que rodam no próprio app. Cada um abre quando o
# degrau "requer" estiver feito e só usa o que foi ensinado até ali.
def M(id, bloco, nivel, titulo, resumo, requer, ex):
    return {"id": id, "bloco": bloco, "nivel": nivel, "titulo": titulo, "resumo": resumo, "requer": requer, **ex}


MINI = [
    M("m0-1", 0, 1, "Aviso no quadro da empresa", "Um aviso de 4 linhas para a TV da recepção.", "0.2", E(
        "Mostre exatamente estas 4 linhas, nesta ordem:\n`================`\n`MANUTENÇÃO HOJE`\n`================`\n`Sistema volta às 14h`",
        [([], "================\nMANUTENÇÃO HOJE\n================\nSistema volta às 14h")],
        ["Um **print** para cada linha, de cima para baixo.", "A primeira e a terceira linha são iguais: `print(\"================\")`."],
        '''
print("================")
print("MANUTENÇÃO HOJE")
print("================")
print("Sistema volta às 14h")
''')),
    M("m0-2", 0, 2, "Relatório rápido de consumo", "Um mini-relatório em que o Python faz a conta do total.", "0.3", E(
        "O cliente gastou 120 litros de manhã e 85 à tarde. Mostre:\n`Relatório do dia`\n`Manhã: 120 litros`\n`Tarde: 85 litros`\n`Total em litros:`\n`205`\n!!O 205 precisa ser calculado pelo Python!!: escreva a conta, não o resultado.",
        [([], "Relatório do dia\nManhã: 120 litros\nTarde: 85 litros\nTotal em litros:\n205")],
        ["As 4 primeiras linhas são texto: vão **entre aspas**.", "Na última, a conta vai **sem aspas**: `print(120 + 85)`."],
        '''
print("Relatório do dia")
print("Manhã: 120 litros")
print("Tarde: 85 litros")
print("Total em litros:")
print(120 + 85)
''', deve=[r"120\s*\+\s*85"], nao=[r"print\(\s*205"])),
    M("m0-3", 0, 3, "Conserte o script do estagiário", "Um script de atendimento com erros. Seu trabalho: fazer funcionar.", "0.5", E(
        "O script tem **2 erros** e uma linha de teste que não pode aparecer. Conserte os erros e ==desligue a linha de DEBUG com # sem apagá-la==. A saída deve ser:\n`Bem-vindo ao suporte`\n`Escolha uma opção:`\n`1 - Consultar consumo`\n`2 - Falar com atendente`",
        [([], "Bem-vindo ao suporte\nEscolha uma opção:\n1 - Consultar consumo\n2 - Falar com atendente")],
        ["Rode e leia o erro: ele diz a linha. Um texto ficou **sem fechar as aspas**.", "O segundo erro é um nome escrito errado (**NameError**). Para desligar uma linha, ponha `#` no começo dela."],
        '''
print("Bem-vindo ao suporte")
print("Escolha uma opção:")
# print("DEBUG: teste do estagiário")
print("1 - Consultar consumo")
print("2 - Falar com atendente")
''', inicial='''
print("Bem-vindo ao suporte)
prnt("Escolha uma opção:")
print("DEBUG: teste do estagiário")
print("1 - Consultar consumo")
print("2 - Falar com atendente")
''', deve=[r"^\s*#.*DEBUG"])),
    M("m1-1", 1, 1, "Crachá de visitante", "Pergunta nome e empresa e monta o crachá da portaria.", "1.6", E(
        "Pergunte o **nome** e depois a **empresa** do visitante e mostre:\n`=== VISITANTE ===`\n`Nome: Ana Souza`\n`Empresa: AgroVale`",
        [(["Ana Souza", "AgroVale"], "=== VISITANTE ===\nNome: Ana Souza\nEmpresa: AgroVale"),
         (["Rui Prado", "Hidro Sul"], "=== VISITANTE ===\nNome: Rui Prado\nEmpresa: Hidro Sul")],
        ["Dois `input()`, cada um guardado numa variável: `nome = input(\"Nome? \")`.", "Use a vírgula no print: `print(\"Nome:\", nome)`."],
        '''
nome = input("Nome? ")
empresa = input("Empresa? ")
print("=== VISITANTE ===")
print("Nome:", nome)
print("Empresa:", empresa)
''', deve=[r"input\("])),
    M("m1-2", 1, 2, "Somador de turnos", "A primeira calculadora: soma as leituras de três turnos.", "1.7", E(
        "Pergunte os litros de **3 turnos** (números inteiros) e mostre a soma: `Total do dia: 600 litros`.",
        [(["200", "150", "250"], "Total do dia: 600 litros"), (["10", "0", "5"], "Total do dia: 15 litros")],
        ["`input()` devolve texto: \"200\" + \"150\" daria **200150**. Converta cada um com `int()`.", "`total = a + b + c` com os três já convertidos, e depois `print(\"Total do dia:\", total, \"litros\")`."],
        '''
a = int(input("Turno 1? "))
b = int(input("Turno 2? "))
c = int(input("Turno 3? "))
total = a + b + c
print("Total do dia:", total, "litros")
''', deve=[r"int\("])),
    M("m1-3", 1, 3, "Mini-inventário", "Atualiza o estoque de um item quando chega uma remessa.", "1.7", E(
        "Pergunte o **nome do item**, a **quantidade em estoque** e a **quantidade chegando**. Mostre:\n`Item: Sensor de vazão`\n`Em estoque: 7`\n`Chegando: 5`\n`Novo estoque: 12`\n`Tipo do estoque: <class 'int'>`",
        [(["Sensor de vazão", "7", "5"], "Item: Sensor de vazão\nEm estoque: 7\nChegando: 5\nNovo estoque: 12\nTipo do estoque: <class 'int'>"),
         (["Válvula", "0", "20"], "Item: Válvula\nEm estoque: 0\nChegando: 20\nNovo estoque: 20\nTipo do estoque: <class 'int'>")],
        ["O nome fica texto; as quantidades precisam de `int()` para a conta dar certo.", "`novo = estoque + chegando`. A última linha usa `type(novo)`."],
        '''
item = input("Item? ")
estoque = int(input("Em estoque? "))
chegando = int(input("Chegando? "))
novo = estoque + chegando
print("Item:", item)
print("Em estoque:", estoque)
print("Chegando:", chegando)
print("Novo estoque:", novo)
print("Tipo do estoque:", type(novo))
''', deve=[r"int\(", r"type\("])),
    M("m2-1", 2, 1, "Mensagem de boas-vindas", "A mensagem automática que o cliente recebe ao contratar um plano.", "2.3", E(
        "Pergunte o **nome** e o **plano** e mostre, ==usando f-string==:\n`Olá, Ana! Seu plano Pro já está ativo.`\n`Qualquer dúvida, responda este e-mail.`",
        [(["Ana", "Pro"], "Olá, Ana! Seu plano Pro já está ativo.\nQualquer dúvida, responda este e-mail."),
         (["Carlos", "Básico"], "Olá, Carlos! Seu plano Básico já está ativo.\nQualquer dúvida, responda este e-mail.")],
        ["f-string: `f\"Olá, {nome}!\"` troca `{nome}` pelo valor.", "A segunda linha é um texto fixo, sem variáveis."],
        '''
nome = input("Nome? ")
plano = input("Plano? ")
print(f"Olá, {nome}! Seu plano {plano} já está ativo.")
print("Qualquer dúvida, responda este e-mail.")
''', deve=[r"f[\"']"])),
    M("m2-2", 2, 2, "Recibo formatado", "Arruma um nome digitado de qualquer jeito e mostra o valor com centavos.", "2.5", E(
        "Pergunte o **cliente** (pode vir com espaços e letras bagunçadas) e o **valor** (com ponto). Mostre:\n`RECIBO`\n`Cliente: Agrovale Ltda`\n`Valor: R$ 1234.50`",
        [(["   agroVALE ltda ", "1234.5"], "RECIBO\nCliente: Agrovale Ltda\nValor: R$ 1234.50"),
         (["sítio DA serra", "80"], "RECIBO\nCliente: Sítio Da Serra\nValor: R$ 80.00")],
        ["Limpe o nome com `.strip()` e arrume as iniciais com `.title()`, um depois do outro.", "O valor vira número com `float()` e aparece com `{valor:.2f}`."],
        '''
cliente = input("Cliente? ").strip().title()
valor = float(input("Valor? "))
print("RECIBO")
print(f"Cliente: {cliente}")
print(f"Valor: R$ {valor:.2f}")
''', deve=[r"\.strip\(", r"\.title\(", r":\.2f"])),
    M("m2-3", 2, 3, "Leitor de código de rastreio", "Quebra um código de rastreio em partes, como um sistema de logística.", "2.8", E(
        "O código tem sempre o formato `BR-2026-SOR-0042`. Pergunte o código e mostre:\n`País: BR`\n`Ano: 2026`\n`Cidade: SOR`\n`Número: 0042`\n`Código limpo: BR2026SOR0042`\n`Hífens: 3`",
        [(["BR-2026-SOR-0042"], "País: BR\nAno: 2026\nCidade: SOR\nNúmero: 0042\nCódigo limpo: BR2026SOR0042\nHífens: 3"),
         (["AR-2027-BUE-9001"], "País: AR\nAno: 2027\nCidade: BUE\nNúmero: 9001\nCódigo limpo: AR2027BUE9001\nHífens: 3")],
        ["Escreva os índices embaixo do código: B=0, R=1, -=2, 2=3… O ano vai do **3 até antes do 7**.", "Fatias: `[:2]`, `[3:7]`, `[8:11]`, `[12:]`. Depois `.replace(\"-\", \"\")` e `.count(\"-\")`."],
        '''
codigo = input("Código? ")
print(f"País: {codigo[:2]}")
print(f"Ano: {codigo[3:7]}")
print(f"Cidade: {codigo[8:11]}")
print(f"Número: {codigo[12:]}")
print(f"Código limpo: {codigo.replace('-', '')}")
print(f"Hífens: {codigo.count('-')}")
''', deve=[r"\[\s*\d*\s*:\s*\d*\s*\]"])),
]

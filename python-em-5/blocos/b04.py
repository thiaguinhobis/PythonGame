# Bloco 4: Decisões. Comparações, if/elif/else, and/or/not, in, aninhamento,
# verdadeiro e falso, expressão condicional e match/case.
from base import C, E, M, P

BLOCO = {"id": 4, "titulo": "Decisões",
         "resumo": "Comparar valores e escolher caminhos: if, elif, else, and, or, not, in e match."}

DEGRAUS = [
    {
        "id": "4.1", "bloco": 4, "titulo": "Comparar: True ou False",
        "termos": ["comparison", "boolean", "equality"],
        "video": [(1, 4285, "Comparison Operators")],
        "cartao": "Comparar dá ==True ou False==: `5 > 3` é True. Os sinais: `>`, `<`, `>=` (maior ou igual), `<=` (menor ou igual), `==` (igual) e `!=` (diferente). !!Cuidado!!: `=` guarda um valor; `==` compara. **Textos também se comparam**, e maiúsculas contam.",
        "exemplo": C('''
leitura = 130
print(leitura > 100)
print(leitura == 100)
print(leitura != 100)
'''),
        "prever": P('''
x = 7
print(x >= 7)
print(x < 7)
''', ["True\nFalse", "False\nTrue", "True\nTrue", "7\n7"], 0,
            "7 é maior **ou igual** a 7: True. 7 não é menor que 7: False."),
        "investigar": P('''
print("abc" == "ABC")
''', ["True", "False", "Dá erro", "abc"], 1,
            "Para o Python, ==a e A são caracteres diferentes==. Para comparar sem ligar para maiúsculas, use `.lower()` dos dois lados."),
        "exercicio": E("Pergunte a leitura de um sensor (inteiro) e mostre `Acima do limite: True` se ela for maior que 100 (ou `Acima do limite: False`).",
                       [(["130"], "Acima do limite: True"), (["100"], "Acima do limite: False")],
                       ["A comparação já dá True ou False: dá para colocar direto no print.",
                        "print(\"Acima do limite:\", leitura > 100)"],
                       '''
leitura = int(input("Leitura? "))
print("Acima do limite:", leitura > 100)
''', deve=[r">"]),
        "desafio": E("Pergunte dois códigos de cliente e mostre `Mesmo cliente: True` se forem iguais, ignorando maiúsculas e espaços nas pontas (ou `Mesmo cliente: False`).",
                     [(["AGRO1", " agro1 "], "Mesmo cliente: True"), (["AGRO1", "AGRO2"], "Mesmo cliente: False")],
                     ["Limpe os dois textos com .strip() e .lower() antes de comparar.",
                      "`a = input().strip().lower()`, o mesmo para b, e `print(\"Mesmo cliente:\", a == b)`."],
                     '''
a = input("Código 1? ").strip().lower()
b = input("Código 2? ").strip().lower()
print("Mesmo cliente:", a == b)
''', deve=[r"=="]),
    },
    {
        "id": "4.2", "bloco": 4, "titulo": "if: só quando for verdade",
        "termos": ["if statement", "condition", "indentation"],
        "video": [(1, 3497, "If Statements")],
        "cartao": "`if` executa um bloco **só quando a condição é True**. A linha do if ==termina com dois-pontos== e as linhas de dentro ficam ==recuadas 4 espaços==. !!Sem recuo, a linha fica fora do if e roda sempre!!. No app, o Enter depois dos dois-pontos já recua sozinho.",
        "exemplo": C('''
leitura = 130
if leitura > 100:
    print("Alerta: consumo alto")
print("Fim da leitura")
'''),
        "prever": P('''
n = 3
if n > 5:
    print("grande")
print("pronto")
''', ["grande\npronto", "pronto", "grande", "Nada aparece"], 1,
            "3 > 5 é False: o bloco recuado é pulado. **O print sem recuo está fora do if** e roda sempre."),
        "investigar": P('''
x = 1
if x > 5:
    print("A")
    print("B")
print("C")
''', ["A\nB\nC", "B\nC", "C", "A\nC"], 2,
            "As duas linhas recuadas (A e B) ==pertencem ao if==. Como 1 > 5 é False, as duas são puladas."),
        "exercicio": E("Pergunte a pressão (inteiro). Se for menor que 20, mostre `Pressão baixa!`. Em qualquer caso, mostre depois `Leitura registrada`.",
                       [(["15"], "Pressão baixa!\nLeitura registrada"), (["30"], "Leitura registrada")],
                       ["O aviso fica dentro do if (recuado); o \"Leitura registrada\" fica fora (sem recuo).",
                        "if pressao < 20:  e na linha de baixo, com 4 espaços, o print do aviso."],
                       '''
pressao = int(input("Pressão? "))
if pressao < 20:
    print("Pressão baixa!")
print("Leitura registrada")
''', deve=[r"^\s*if\b"]),
        "desafio": E("Pergunte o valor da conta (com ponto). Se for maior que 500, aplique 10% de desconto (`valor *= 0.9`). Mostre `Total: R$ 540.00` (para 600), com 2 casas.",
                     [(["600"], "Total: R$ 540.00"), (["100"], "Total: R$ 100.00"), (["500"], "Total: R$ 500.00")],
                     ["Só o desconto fica dentro do if; o print fica fora, porque sempre mostra o total.",
                      "if valor > 500:  recuado: valor *= 0.9. Depois, sem recuo, o print com :.2f."],
                     '''
valor = float(input("Valor? "))
if valor > 500:
    valor *= 0.9
print(f"Total: R$ {valor:.2f}")
''', deve=[r"^\s*if\b"]),
    },
    {
        "id": "4.3", "bloco": 4, "titulo": "else: o caminho do contrário",
        "termos": ["else", "branch", "two-way decision"],
        "video": [(1, 3497, "If Statements")],
        "cartao": "`else` é o ==caminho do contrário==: roda quando a condição do if é False. Fica no mesmo recuo do if e também termina com dois-pontos. **Sempre um dos dois blocos roda, nunca os dois.**",
        "exemplo": C('''
nivel = 35
if nivel >= 50:
    print("Reservatório ok")
else:
    print("Reservatório baixo")
'''),
        "prever": P('''
estoque = 0
if estoque > 0:
    print("Disponível")
else:
    print("Esgotado")
''', ["Disponível", "Esgotado", "Disponível\nEsgotado", "Dá erro"], 1,
            "0 > 0 é False, então ==roda o bloco do else==: Esgotado."),
        "investigar": P(None, [
            "Sempre exatamente um",
            "Os dois, quando a condição é True",
            "Nenhum, quando a condição é False",
            "Depende do recuo do print"], 0,
            "if/else é uma bifurcação: ==ou um caminho, ou o outro==. Nunca os dois, nunca nenhum.",
            confere=False, pergunta="Num if com else, quantos dos dois blocos rodam?"),
        "exercicio": E("Pergunte um número inteiro e mostre `Par` ou `Ímpar`.",
                       [(["8"], "Par"), (["7"], "Ímpar"), (["0"], "Par")],
                       ["Um número é par quando o resto da divisão por 2 é zero.",
                        "`if n % 2 == 0:` mostra Par; o `else:` mostra Ímpar."],
                       '''
n = int(input("Número? "))
if n % 2 == 0:
    print("Par")
else:
    print("Ímpar")
''', deve=[r"%\s*2", r"else"]),
        "desafio": E("Pergunte o consumo deste mês e o do mês anterior (inteiros, em litros). Mostre `Subiu 120 litros` (para 520 e 400) ou `Não subiu`.",
                     [(["520", "400"], "Subiu 120 litros"), (["300", "300"], "Não subiu"), (["100", "250"], "Não subiu")],
                     ["Compare atual > anterior. A diferença é atual - anterior.",
                      "No if, use f\"Subiu {atual - anterior} litros\"; no else, \"Não subiu\"."],
                     '''
atual = int(input("Este mês? "))
anterior = int(input("Mês anterior? "))
if atual > anterior:
    print(f"Subiu {atual - anterior} litros")
else:
    print("Não subiu")
''', deve=[r"else"]),
    },
    {
        "id": "4.4", "bloco": 4, "titulo": "elif: mais de dois caminhos",
        "termos": ["elif", "multi-way decision", "order"],
        "video": [(1, 3497, "If Statements")],
        "cartao": "Para mais de dois caminhos, use `elif` (senão, se). O Python ==testa de cima para baixo e para no primeiro True==; o `else` final pega o resto. !!A ordem das condições importa!!: comece pela mais restrita.",
        "exemplo": C('''
consumo = 18
if consumo > 30:
    print("Faixa 3")
elif consumo > 15:
    print("Faixa 2")
else:
    print("Faixa 1")
'''),
        "prever": P('''
nota = 85
if nota >= 90:
    print("A")
elif nota >= 80:
    print("B")
elif nota >= 70:
    print("C")
else:
    print("D")
''', ["A", "B", "B\nC", "C"], 1,
            "85 >= 90 é False; 85 >= 80 é True: mostra B e ==para ali==. As outras nem são testadas."),
        "investigar": P('''
x = 95
if x > 50:
    print("médio")
elif x > 90:
    print("alto")
''', ["alto", "médio", "médio\nalto", "Nada aparece"], 1,
            "95 > 50 já é True, então o Python para no primeiro bloco. ==Com a ordem errada, o elif x > 90 nunca roda.=="),
        "exercicio": E("Classifique o nível do reservatório (inteiro, em %): 70 ou mais é `Normal`, de 30 a 69 é `Atenção` e abaixo de 30 é `Crítico`.",
                       [(["80"], "Normal"), (["70"], "Normal"), (["45"], "Atenção"), (["10"], "Crítico")],
                       ["Comece pelo maior: if nivel >= 70. Depois elif nivel >= 30. O resto é else.",
                        "Como o Python para no primeiro True, o elif nivel >= 30 só vê níveis abaixo de 70."],
                       '''
nivel = int(input("Nível (%)? "))
if nivel >= 70:
    print("Normal")
elif nivel >= 30:
    print("Atenção")
else:
    print("Crítico")
''', deve=[r"elif"]),
        "desafio": E("Tarifa por faixa: até 10 m³ o m³ custa R$ 3.00; de 11 a 20, R$ 4.50; acima de 20, R$ 6.00 (a tarifa vale para todo o consumo). Pergunte o consumo (inteiro) e mostre `Valor: R$ 67.50` (para 15).",
                     [(["8"], "Valor: R$ 24.00"), (["15"], "Valor: R$ 67.50"), (["25"], "Valor: R$ 150.00"), (["10"], "Valor: R$ 30.00")],
                     ["Primeiro descubra a tarifa com if/elif/else e guarde numa variável.",
                      "Depois, fora do if, mostre consumo * tarifa com :.2f."],
                     '''
consumo = int(input("Consumo (m³)? "))
if consumo <= 10:
    tarifa = 3.00
elif consumo <= 20:
    tarifa = 4.50
else:
    tarifa = 6.00
print(f"Valor: R$ {consumo * tarifa:.2f}")
''', deve=[r"elif"]),
    },
    {
        "id": "4.5", "bloco": 4, "titulo": "and, or, not",
        "termos": ["logical operator", "truth table", "negation"],
        "video": [(1, 3992, "Logical Operators")],
        "cartao": "`and` é ==True só se as duas forem True==. `or` é True se **pelo menos uma** for True. `not` inverte: `not True` é False. Exemplo: `if pressao < 20 and vazao > 0:` só alerta quando as duas coisas acontecem juntas.",
        "exemplo": C('''
pressao = 15
vazao = 8
print(pressao < 20 and vazao > 0)
print(pressao < 20 or vazao > 10)
print(not pressao < 20)
'''),
        "prever": P('''
a = True
b = False
print(a and b)
print(a or b)
''', ["False\nTrue", "True\nFalse", "True\nTrue", "False\nFalse"], 0,
            "`and` precisa das duas: False. `or` precisa de uma: True. ==Tabela-verdade: and é exigente, or é generoso.=="),
        "investigar": P('''
x = 15
print(x > 10 and x < 20, not x > 10)
''', ["True False", "True True", "False False", "False True"], 0,
            "15 está entre 10 e 20: True. `x > 10` é True, e o `not` inverte para False."),
        "exercicio": E("Um vazamento é provável quando a vazão é maior que 0 **e** a hora é 5 ou menos (madrugada). Pergunte a vazão (inteiro) e a hora (0 a 23) e mostre `Possível vazamento` ou `Normal`.",
                       [(["3", "2"], "Possível vazamento"), (["0", "2"], "Normal"), (["3", "14"], "Normal"), (["5", "5"], "Possível vazamento")],
                       ["As duas condições precisam ser verdade ao mesmo tempo: use and.",
                        "if vazao > 0 and hora <= 5:"],
                       '''
vazao = int(input("Vazão? "))
hora = int(input("Hora? "))
if vazao > 0 and hora <= 5:
    print("Possível vazamento")
else:
    print("Normal")
''', deve=[r"\band\b"]),
        "desafio": E("Fim de semana ou feriado tem plantão. Pergunte o dia da semana (ex.: `sábado`) e se é feriado (`s` ou `n`). Mostre `Plantão` ou `Expediente normal`.",
                     [(["sábado", "n"], "Plantão"), (["domingo", "n"], "Plantão"), (["terça", "s"], "Plantão"), (["terça", "n"], "Expediente normal")],
                     ["Basta uma das três coisas ser verdade: use or.",
                      "`if dia == \"sábado\" or dia == \"domingo\" or feriado == \"s\":`"],
                     '''
dia = input("Dia da semana? ")
feriado = input("Feriado (s/n)? ")
if dia == "sábado" or dia == "domingo" or feriado == "s":
    print("Plantão")
else:
    print("Expediente normal")
''', deve=[r"\bor\b"]),
    },
    {
        "id": "4.6", "bloco": 4, "titulo": "in e comparações encadeadas",
        "termos": ["membership", "substring", "chained comparison"],
        "video": [(1, 4285, "Comparison Operators")],
        "cartao": "`\"BR\" in codigo` responde ==se um texto está dentro do outro== (True ou False); `not in` é o contrário. E dá para **encadear comparações** como na matemática: `0 <= nivel <= 100` é o mesmo que `nivel >= 0 and nivel <= 100`.",
        "exemplo": C('''
email = "suporte@agua.com"
print("@" in email)
print("gmail" in email)
nivel = 75
print(0 <= nivel <= 100)
'''),
        "prever": P('''
print("sol" in "Sorocaba")
print("oro" in "Sorocaba")
''', ["False\nTrue", "True\nTrue", "True\nFalse", "False\nFalse"], 0,
            "\"sol\" não aparece em Sorocaba (S-o-r-o…), mas ==\"oro\" aparece logo no começo==."),
        "investigar": P('''
x = 150
print(10 < x < 100)
''', ["True", "False", "Dá erro", "150"], 1,
            "É `10 < x and x < 100`. 150 é maior que 10, mas **não é menor que 100**: False."),
        "exercicio": E("Pergunte um e-mail e mostre `E-mail válido` se ele tiver `@` e também `.`; senão, `E-mail inválido`.",
                       [(["ana@agro.com"], "E-mail válido"), (["ana.agro.com"], "E-mail inválido"), (["ana@agro"], "E-mail inválido")],
                       ["Use in duas vezes, ligadas por and.",
                        "if \"@\" in email and \".\" in email:"],
                       '''
email = input("E-mail? ")
if "@" in email and "." in email:
    print("E-mail válido")
else:
    print("E-mail inválido")
''', deve=[r"\bin\b"]),
        "desafio": E("Pergunte uma temperatura (com ponto). Mostre `Dentro da faixa` se estiver entre 18 e 26, inclusive, usando comparação encadeada; senão, `Fora da faixa`.",
                     [(["22.5"], "Dentro da faixa"), (["26"], "Dentro da faixa"), (["30"], "Fora da faixa"), (["17.9"], "Fora da faixa")],
                     ["Inclusive quer dizer que 18 e 26 também valem: use <=.", "if 18 <= t <= 26:"],
                     '''
t = float(input("Temperatura? "))
if 18 <= t <= 26:
    print("Dentro da faixa")
else:
    print("Fora da faixa")
''', deve=[r"\d+\s*<=?\s*\w+\s*<=?\s*\d+"]),
    },
    {
        "id": "4.7", "bloco": 4, "titulo": "if dentro de if",
        "termos": ["nested if", "flowchart", "trace table"],
        "video": [(1, 3497, "If Statements")],
        "cartao": "Um if pode ficar dentro de outro: ==cada nível ganha mais 4 espaços==. O de dentro **só é testado quando o de fora é True**. Útil quando uma pergunta só faz sentido depois de outra: primeiro \"o sensor está online?\", depois \"a leitura está alta?\".",
        "exemplo": C('''
online = True
leitura = 140
if online:
    if leitura > 100:
        print("Online, leitura alta")
    else:
        print("Online, leitura normal")
else:
    print("Sensor offline")
'''),
        "prever": P('''
a = 5
b = 2
if a > 3:
    if b > 3:
        print("X")
    else:
        print("Y")
else:
    print("Z")
''', ["X", "Y", "Z", "Y\nZ"], 1,
            "a > 3 é True: entra. Lá dentro, b > 3 é False: vai para o else **de dentro**. ==Cada else pertence ao if do mesmo recuo.=="),
        "investigar": P(None, [
            "Ele nem é testado",
            "Ele é testado mesmo assim",
            "O else dele roda",
            "Dá erro"], 0,
            "O if de dentro está no bloco do de fora. ==Se o de fora é False, o bloco inteiro é pulado==, com tudo o que tem dentro.",
            confere=False, pergunta="Num if dentro de outro, o que acontece com o de dentro quando o de fora é False?"),
        "exercicio": E("Pergunte se o cliente tem contrato (`s` ou `n`). Se tiver, pergunte o número de sensores (inteiro): mais de 10 mostra `Cliente grande`; senão, `Cliente pequeno`. Sem contrato, mostre `Sem contrato` e não pergunte mais nada.",
                       [(["s", "12"], "Cliente grande"), (["s", "3"], "Cliente pequeno"), (["n"], "Sem contrato")],
                       ["O input dos sensores fica DENTRO do if do contrato: sem contrato, ele não pode rodar.",
                        "`if contrato == \"s\":` e, recuado, `sensores = int(input(...))` e outro if/else com mais recuo."],
                       '''
contrato = input("Tem contrato (s/n)? ")
if contrato == "s":
    sensores = int(input("Sensores? "))
    if sensores > 10:
        print("Cliente grande")
    else:
        print("Cliente pequeno")
else:
    print("Sem contrato")
''', deve=[r"^\s{4,}if\b"]),
        "desafio": E("Login: pergunte o usuário. Se for `suporte`, pergunte a senha: `agua123` mostra `Bem-vindo`; outra mostra `Senha errada`. Se o usuário for outro, mostre `Usuário não encontrado`.",
                     [(["suporte", "agua123"], "Bem-vindo"), (["suporte", "x"], "Senha errada"), (["ana"], "Usuário não encontrado")],
                     ["A senha só é perguntada quando o usuário existe: input dentro do primeiro if.",
                      "Dentro do if do usuário, outro if/else para a senha."],
                     '''
usuario = input("Usuário? ")
if usuario == "suporte":
    senha = input("Senha? ")
    if senha == "agua123":
        print("Bem-vindo")
    else:
        print("Senha errada")
else:
    print("Usuário não encontrado")
''', deve=[r"^\s{4,}if\b"]),
    },
    {
        "id": "4.8", "bloco": 4, "titulo": "Verdadeiro, falso e vazio",
        "termos": ["truthy", "falsy", "empty string"],
        "video": [(1, 3992, "Logical Operators")],
        "cartao": "Numa condição, todo valor vira True ou False. ==São falsos o 0, o 0.0 e o texto vazio==; o resto é verdadeiro. `bool(\"\")` mostra False. Por isso `if nome:` quer dizer **\"se o nome não estiver vazio\"** e `if not nome:` quer dizer \"se estiver vazio\".",
        "exemplo": C('''
nome = input("Nome? ")
if nome:
    print("Olá,", nome)
else:
    print("Você não digitou nada")
'''),
        "exemplo_entradas": ["Ana"],
        "prever": P('''
print(bool(0), bool("0"), bool(""))
''', ["False True False", "False False False", "True True False", "False True True"], 0,
            "O número 0 é falso. ==\"0\" entre aspas é um texto com um caractere==: verdadeiro. O texto vazio é falso."),
        "investigar": P('''
print(bool("  "), bool("  ".strip()))
''', ["True False", "False False", "True True", "False True"], 0,
            "Espaços contam como caracteres: \"  \" é verdadeiro. **Depois do .strip() sobra o texto vazio**: falso."),
        "exercicio": E("Pergunte o nome do cliente. Se a pessoa não digitar nada (ou só espaços), mostre `Nome obrigatório`; senão, `Cadastro de Ana` com o nome sem espaços nas pontas. Use o próprio texto como condição.",
                       [(["  Ana  "], "Cadastro de Ana"), ([""], "Nome obrigatório"), (["   "], "Nome obrigatório")],
                       ["Limpe com .strip() primeiro. Um texto vazio é falso.",
                        "nome = input().strip()  e depois  if not nome:  ...  else:  ..."],
                       '''
nome = input("Nome? ").strip()
if not nome:
    print("Nome obrigatório")
else:
    print(f"Cadastro de {nome}")
''', nao=[r"==\s*[\"']|len\("]),
        "desafio": E("Pergunte quantos chamados abertos o cliente tem (inteiro). Use o próprio número como condição, sem comparação, e mostre `Tem chamados abertos` ou `Tudo resolvido`.",
                     [(["3"], "Tem chamados abertos"), (["0"], "Tudo resolvido")],
                     ["Zero é falso; qualquer outro número é verdadeiro.", "if chamados:  print(...)  else:  print(...)"],
                     '''
chamados = int(input("Chamados abertos? "))
if chamados:
    print("Tem chamados abertos")
else:
    print("Tudo resolvido")
''', nao=[r"==|!=|<|>"]),
    },
    {
        "id": "4.9", "bloco": 4, "titulo": "Escolher numa linha só",
        "termos": ["conditional expression", "ternary", "inline if"],
        "video": [(1, 3497, "If Statements")],
        "cartao": "Quando um if só escolhe ==entre dois valores==, dá para escrever numa linha: `status = \"alto\" if leitura > 100 else \"normal\"`. Lê-se: **valor A se a condição for True, senão valor B**. Fica ótimo dentro de f-strings.",
        "exemplo": C('''
leitura = 130
status = "alto" if leitura > 100 else "normal"
print(status)
print(f"{leitura} L: {'alerta' if leitura > 120 else 'ok'}")
'''),
        "prever": P('''
n = 4
print("par" if n % 2 == 0 else "ímpar")
''', ["par", "ímpar", "par ímpar", "Dá erro"], 0,
            "4 % 2 é 0, a condição é True: ==fica o valor da esquerda==, par."),
        "investigar": P('''
x = 0
msg = "tem" if x else "vazio"
print(msg)
''', ["tem", "vazio", "0", "Dá erro"], 1,
            "0 é falso (degrau anterior), então fica o valor do else: **vazio**."),
        "exercicio": E("Pergunte a quantidade de sensores (inteiro) e mostre `1 sensor` ou `5 sensores`, usando a expressão condicional numa linha para escolher a palavra.",
                       [(["1"], "1 sensor"), (["5"], "5 sensores"), (["0"], "0 sensores")],
                       ["`palavra = \"sensor\" if n == 1 else \"sensores\"`", "Depois: print(n, palavra) ou uma f-string."],
                       '''
n = int(input("Sensores? "))
palavra = "sensor" if n == 1 else "sensores"
print(n, palavra)
''', deve=[r"if .+ else"]),
        "desafio": E("Pergunte o valor da compra (com ponto). O frete é grátis a partir de 200; abaixo disso, custa 25. Mostre `Frete: R$ 0.00` ou `Frete: R$ 25.00` numa única f-string com a expressão condicional.",
                     [(["250"], "Frete: R$ 0.00"), (["199.9"], "Frete: R$ 25.00"), (["200"], "Frete: R$ 0.00")],
                     ["Dentro das chaves dá para escrever a expressão inteira, e o :.2f vem no fim.",
                      "print(f\"Frete: R$ {0 if valor >= 200 else 25:.2f}\")"],
                     '''
valor = float(input("Valor da compra? "))
print(f"Frete: R$ {0 if valor >= 200 else 25:.2f}")
''', deve=[r"if .+ else"]),
    },
    {
        "id": "4.10", "bloco": 4, "titulo": "match: um valor, vários casos",
        "termos": ["match statement", "case", "wildcard"],
        "video": [],
        "cartao": "`match` compara um valor com várias opções, ==uma por case==. `case \"1\" | \"um\":` aceita mais de uma opção. `case _:` é o **padrão para todo o resto**, como o else. Fica mais limpo que muitos elif quando você compara sempre a mesma variável.",
        "exemplo": C('''
opcao = "2"
match opcao:
    case "1":
        print("Ver consumo")
    case "2":
        print("Abrir chamado")
    case _:
        print("Opção inválida")
'''),
        "prever": P('''
cor = "amarelo"
match cor:
    case "verde":
        print("ok")
    case "amarelo" | "laranja":
        print("atenção")
    case _:
        print("parar")
''', ["ok", "atenção", "parar", "atenção\nparar"], 1,
            "amarelo bate com o segundo case (que aceita amarelo ou laranja). ==Só um case roda.=="),
        "investigar": P('''
x = "9"
match x:
    case "1":
        print("um")
    case _:
        print("outro")
''', ["um", "outro", "Nada aparece", "Dá erro"], 1,
            "\"9\" não é \"1\", então cai no `case _`, que pega todo o resto."),
        "exercicio": E("Menu do atendimento: pergunte a opção e mostre `1` → `Consumo do mês`, `2` → `Segunda via`, `3` → `Falar com atendente` e qualquer outra → `Opção inválida`. Use match.",
                       [(["1"], "Consumo do mês"), (["2"], "Segunda via"), (["3"], "Falar com atendente"), (["7"], "Opção inválida")],
                       ["O input é texto, então os casos são \"1\", \"2\" e \"3\", com aspas.",
                        "match opcao:  case \"1\":  ...  e no fim  case _:  print(\"Opção inválida\")."],
                       '''
opcao = input("Opção? ")
match opcao:
    case "1":
        print("Consumo do mês")
    case "2":
        print("Segunda via")
    case "3":
        print("Falar com atendente")
    case _:
        print("Opção inválida")
''', deve=[r"\bmatch\b", r"case _"]),
        "desafio": E("Pergunte um idioma (`pt`, `en` ou `es`, aceitando também maiúsculas) e mostre a saudação `Olá!`, `Hello!` ou `¡Hola!`. Para qualquer outro, `Idioma não suportado`.",
                     [(["pt"], "Olá!"), (["EN"], "Hello!"), (["es"], "¡Hola!"), (["fr"], "Idioma não suportado")],
                     ["Converta para minúsculo antes do match.", "match idioma.lower():"],
                     '''
idioma = input("Idioma? ")
match idioma.lower():
    case "pt":
        print("Olá!")
    case "en":
        print("Hello!")
    case "es":
        print("¡Hola!")
    case _:
        print("Idioma não suportado")
''', deve=[r"\bmatch\b"]),
    },
]

TESTE = [
    P('print(5 == 5.0, "a" != "A")', ["True True", "False True", "True False", "False False"], 0,
      "5 e 5.0 valem o mesmo; a e A são caracteres diferentes.", conceito="4.1"),
    P('x = 3\nif x > 5:\n    print("A")\nelif x > 2:\n    print("B")\nelse:\n    print("C")', ["A", "B", "C", "B\nC"], 1,
      "3 > 5 é False; 3 > 2 é True: B, e para ali.", conceito="4.4"),
    P('print(True and not False or False)', ["True", "False", "Dá erro", "None"], 0,
      "not False é True; True and True é True; True or False é True.", conceito="4.5"),
    P('print(1 < 5 < 3)', ["True", "False", "Dá erro", "5"], 1, "É 1 < 5 and 5 < 3: a segunda parte é falsa.", conceito="4.6"),
    P('n = ""\nprint("cheio" if n else "vazio")', ["cheio", "vazio", "Dá erro", "n"], 1, "O texto vazio é falso.", conceito="4.8"),
]

PROJETO = {
    "id": "p4", "bloco": 4, "pasta": "projeto-4-conversor", "arquivo": "conversor.py",
    "titulo": "Conversor de unidades de água",
    "resumo": "Converte entre litros, metros cúbicos e galões, com menu e validação, como uma ferramenta de suporte.",
    "conceitos": ["if/elif/else", "comparações", "operadores", "f-string com casas decimais"],
    "pedido": [
        "Mostre o título `=== CONVERSOR ===` e pergunte a opção: 1 litros→m³, 2 m³→litros, 3 litros→galões, 4 galões→litros.",
        "Depois pergunte o valor (com ponto).",
        "Valor negativo: mostre `Valor não pode ser negativo`. Opção fora de 1 a 4: `Opção inválida`.",
        "Senão, mostre a conversão no formato abaixo, com 2 casas no resultado (1 m³ = 1000 litros; 1 galão = 3.785 litros).",
    ],
    "modelo_saida": C('''
=== CONVERSOR ===
1500.0 L = 1.50 m³
'''),
    "inicial": C('''
# Projeto 4: Conversor de unidades de água
# Mapa 5Qs
# ENTRADA: opção (1 a 4) e valor (com ponto)
# FAZER: converter entre litros, m³ e galões
# RESTRIÇÕES: valor negativo e opção inválida têm mensagem própria
# RESULTADO: título e uma linha com a conversão (2 casas)
# PASSOS:
# 1. mostrar o título e ler opção e valor
# 2. if valor < 0 -> mensagem; elif opcao == "1" ... (uma conta para cada opção)
# 3. else final -> opção inválida

'''),
    "solucao": C('''
print("=== CONVERSOR ===")
opcao = input("1 L→m³  2 m³→L  3 L→gal  4 gal→L: ")
valor = float(input("Valor? "))
if valor < 0:
    print("Valor não pode ser negativo")
elif opcao == "1":
    print(f"{valor} L = {valor / 1000:.2f} m³")
elif opcao == "2":
    print(f"{valor} m³ = {valor * 1000:.2f} L")
elif opcao == "3":
    print(f"{valor} L = {valor / 3.785:.2f} gal")
elif opcao == "4":
    print(f"{valor} gal = {valor * 3.785:.2f} L")
else:
    print("Opção inválida")
'''),
    "casos": [
        {"entradas": ["1", "1500"], "esperado": ["=== CONVERSOR ===", "1500.0 L = 1.50 m³"]},
        {"entradas": ["3", "10"], "esperado": ["10.0 L = 2.64 gal"]},
        {"entradas": ["4", "2"], "esperado": ["2.0 gal = 7.57 L"]},
        {"entradas": ["2", "-1"], "esperado": ["Valor não pode ser negativo"]},
        {"entradas": ["7", "1"], "esperado": ["Opção inválida"]},
    ],
}

MINI = [
    M("m4-1", 4, 1, "Alerta de vazamento", "O primeiro robô de alerta: compara o consumo de hoje com a média.", "4.3", E(
        "Pergunte o consumo de hoje e a média diária (inteiros, em litros). Se hoje for **mais que o dobro** da média, mostre `ALERTA: possível vazamento`; senão, `Consumo normal`. Depois, sempre, mostre `Diferença: 500 litros` (hoje menos a média).",
        [(["900", "400"], "ALERTA: possível vazamento\nDiferença: 500 litros"), (["500", "400"], "Consumo normal\nDiferença: 100 litros"),
         (["800", "400"], "Consumo normal\nDiferença: 400 litros")],
        ["O dobro da média é media * 2. Exatamente o dobro ainda não é alerta.",
         "if hoje > media * 2: ... else: ...  e o print da diferença fica fora, sem recuo."],
        '''
hoje = int(input("Consumo de hoje? "))
media = int(input("Média diária? "))
if hoje > media * 2:
    print("ALERTA: possível vazamento")
else:
    print("Consumo normal")
print(f"Diferença: {hoje - media} litros")
''')),
    M("m4-2", 4, 2, "Calculadora com menu", "Uma calculadora de verdade, que não quebra com divisão por zero.", "4.7", E(
        "Pergunte dois números (com ponto) e a operação (`+`, `-`, `*` ou `/`). Mostre `Resultado: 14.00` (para 10, 4 e `+`), com 2 casas. Divisão por zero mostra `Não dá para dividir por zero` e outra operação mostra `Operação inválida`.",
        [(["10", "4", "+"], "Resultado: 14.00"), (["10", "4", "/"], "Resultado: 2.50"), (["10", "0", "/"], "Não dá para dividir por zero"),
         (["10", "4", "x"], "Operação inválida"), (["3", "2", "*"], "Resultado: 6.00"), (["3", "5", "-"], "Resultado: -2.00")],
        ["Um if/elif para cada operação. Na divisão, um if dentro do elif confere se o segundo número é zero.",
         "`elif op == \"/\":` e, recuado, `if b == 0:` com o aviso e um else com o resultado."],
        '''
a = float(input("Primeiro número? "))
b = float(input("Segundo número? "))
op = input("Operação (+ - * /)? ")
if op == "+":
    print(f"Resultado: {a + b:.2f}")
elif op == "-":
    print(f"Resultado: {a - b:.2f}")
elif op == "*":
    print(f"Resultado: {a * b:.2f}")
elif op == "/":
    if b == 0:
        print("Não dá para dividir por zero")
    else:
        print(f"Resultado: {a / b:.2f}")
else:
    print("Operação inválida")
''', deve=[r"elif"])),
    M("m4-3", 4, 3, "Atendimento automático", "Um menu de atendimento com submenus, como uma URA de telefone.", "4.10", E(
        "Pergunte a opção do menu e use match:\n`1`: pergunte o consumo (inteiro) e mostre `Faixa: Econômica` (até 10), `Faixa: Normal` (até 20) ou `Faixa: Alta`.\n`2`: pergunte o mês (inteiro); de 1 a 12, mostre `Segunda via do mês 3 enviada`; senão, `Mês inválido`.\n`3`: mostre `Transferindo para um atendente...`.\nOutra: `Opção inválida`.",
        [(["1", "8"], "Faixa: Econômica"), (["1", "25"], "Faixa: Alta"), (["1", "20"], "Faixa: Normal"), (["2", "3"], "Segunda via do mês 3 enviada"),
         (["2", "13"], "Mês inválido"), (["3"], "Transferindo para um atendente..."), (["9"], "Opção inválida")],
        ["Cada case faz o seu próprio input. Dentro do case \"1\", um if/elif/else; dentro do case \"2\", uma comparação encadeada.",
         "case \"2\":  mes = int(input())  e  if 1 <= mes <= 12: print(f\"Segunda via do mês {mes} enviada\")."],
        '''
opcao = input("Opção? ")
match opcao:
    case "1":
        consumo = int(input("Consumo (m³)? "))
        if consumo <= 10:
            print("Faixa: Econômica")
        elif consumo <= 20:
            print("Faixa: Normal")
        else:
            print("Faixa: Alta")
    case "2":
        mes = int(input("Mês? "))
        if 1 <= mes <= 12:
            print(f"Segunda via do mês {mes} enviada")
        else:
            print("Mês inválido")
    case "3":
        print("Transferindo para um atendente...")
    case _:
        print("Opção inválida")
''', deve=[r"\bmatch\b"])),
]

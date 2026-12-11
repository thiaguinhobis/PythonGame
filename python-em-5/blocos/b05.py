# Bloco 5: Repetição. while, contador e acumulador, for e range, laço em texto,
# break e sentinela, continue, laços aninhados, flag e else no laço.
from base import C, E, M, P

BLOCO = {"id": 5, "titulo": "Repetição",
         "resumo": "Repetir sem copiar código: while, for, range, break, continue e os padrões contador, acumulador e flag."}

DEGRAUS = [
    {
        "id": "5.1", "bloco": 5, "titulo": "while: repetir enquanto",
        "termos": ["while loop", "iteration", "infinite loop"],
        "video": [(1, 4843, "While Loops")],
        "cartao": "`while` ==repete um bloco enquanto a condição for True==. A cada volta, o Python testa a condição de novo. !!Algo dentro do laço precisa mudar a condição!!, senão ele nunca para (laço infinito). O recuo funciona igual ao do if.",
        "exemplo": C('''
nivel = 0
while nivel < 100:
    nivel += 25
    print("Enchendo:", nivel)
print("Cheio!")
'''),
        "prever": P('''
n = 3
while n > 0:
    print(n)
    n -= 1
''', ["3\n2\n1", "3\n2\n1\n0", "2\n1\n0", "3"], 0,
            "Mostra 3, 2 e 1. Quando n chega a 0, ==a condição n > 0 fica False== e o laço para antes de mostrar o 0."),
        "investigar": P('''
x = 10
while x < 5:
    print("dentro")
print("fora")
''', ["dentro\nfora", "fora", "dentro, para sempre", "Dá erro"], 1,
            "A condição já é False na primeira vez: **o bloco roda zero vezes**. O while testa antes de entrar."),
        "exercicio": E("Pergunte um número inteiro N e mostre a contagem de 1 até N, um número por linha, usando while.",
                       [(["3"], "1\n2\n3"), (["1"], "1"), (["0"], "")],
                       ["Crie uma variável que começa em 1 e repita enquanto ela for menor ou igual a N.",
                        "Dentro do laço: mostre a variável e some 1 a ela (i += 1)."],
                       '''
n = int(input("N? "))
i = 1
while i <= n:
    print(i)
    i += 1
''', inicial="n = int(input(\"N? \"))", deve=[r"\bwhile\b"]),
        "desafio": E("Pergunte quantos litros o reservatório tem. A cada hora ele perde 150 litros. Enquanto ainda tiver 150 ou mais, mostre `Hora 1: 850 litros` e assim por diante. No fim, mostre `Reabastecer!`.",
                     [(["1000"], "Hora 1: 850 litros\nHora 2: 700 litros\nHora 3: 550 litros\nHora 4: 400 litros\nHora 5: 250 litros\nHora 6: 100 litros\nReabastecer!"),
                      (["300"], "Hora 1: 150 litros\nHora 2: 0 litros\nReabastecer!")],
                     ["Você precisa de duas variáveis: os litros e a hora (que começa em 0).",
                      "while litros >= 150:  litros -= 150, hora += 1 e o print. O Reabastecer! fica fora do laço."],
                     '''
litros = int(input("Litros? "))
hora = 0
while litros >= 150:
    litros -= 150
    hora += 1
    print(f"Hora {hora}: {litros} litros")
print("Reabastecer!")
''', deve=[r"\bwhile\b"]),
    },
    {
        "id": "5.2", "bloco": 5, "titulo": "Contador e acumulador",
        "termos": ["counter", "accumulator", "running total"],
        "video": [(1, 4843, "While Loops")],
        "cartao": "Dois padrões que você vai usar sempre. ==Contador==: começa em 0 e faz `+= 1` a cada coisa que acontece. ==Acumulador==: começa em 0 e faz `+= valor`, somando aos poucos. !!Crie os dois antes do laço!!; dentro, só atualize.",
        "exemplo": C('''
total = 0
contador = 0
while contador < 3:
    leitura = int(input("Leitura? "))
    total += leitura
    contador += 1
print("Soma:", total)
'''),
        "exemplo_entradas": ["10", "20", "30"],
        "prever": P('''
soma = 0
i = 1
while i <= 4:
    soma += i
    i += 1
print(soma)
''', ["10", "4", "15", "6"], 0,
            "Teste de mesa: soma vale 1, depois 3, 6 e **10**. O i é o contador; a soma é o acumulador."),
        "investigar": P('''
i = 0
while i < 3:
    total = 0
    total += 5
    i += 1
print(total)
''', ["15", "5", "0", "Dá erro"], 1,
            "O `total = 0` está **dentro** do laço: ==a cada volta a soma recomeça do zero==. Por isso o acumulador nasce antes do laço."),
        "exercicio": E("Pergunte quantas leituras serão digitadas e depois cada leitura (inteiros). Mostre `Soma: 60` e `Média: 20.0` (média com 1 casa).",
                       [(["3", "10", "20", "30"], "Soma: 60\nMédia: 20.0"), (["2", "5", "6"], "Soma: 11\nMédia: 5.5")],
                       ["Leia a quantidade primeiro. Depois um while com um contador e um acumulador.",
                        "Dentro do laço: leitura = int(input()), total += leitura e contador += 1. A média é total / quantidade."],
                       '''
quantidade = int(input("Quantas leituras? "))
total = 0
contador = 0
while contador < quantidade:
    leitura = int(input("Leitura? "))
    total += leitura
    contador += 1
print("Soma:", total)
print(f"Média: {total / quantidade:.1f}")
''', deve=[r"\bwhile\b", r"\+="]),
        "desafio": E("Pergunte 5 leituras (inteiros) e mostre quantas passaram de 100: `Acima de 100: 2`.",
                     [(["120", "80", "101", "100", "99"], "Acima de 100: 2"), (["1", "2", "3", "4", "5"], "Acima de 100: 0")],
                     ["Você precisa de dois contadores: um para as voltas e outro para as leituras acima de 100.",
                      "Dentro do laço, um if leitura > 100: acima += 1."],
                     '''
voltas = 0
acima = 0
while voltas < 5:
    leitura = int(input("Leitura? "))
    if leitura > 100:
        acima += 1
    voltas += 1
print("Acima de 100:", acima)
''', deve=[r"\bif\b"]),
    },
    {
        "id": "5.3", "bloco": 5, "titulo": "for e range",
        "termos": ["for loop", "range", "loop variable"],
        "video": [(1, 6108, "For Loops")],
        "cartao": "`for i in range(5):` repete o bloco ==5 vezes==, e a variável i vale 0, 1, 2, 3 e 4. !!O range começa em 0 e para antes do número!!. Use `for` quando você **sabe quantas vezes** vai repetir; `while`, quando depende de uma condição.",
        "exemplo": C('''
for i in range(3):
    print("Volta", i)
print("Fim")
'''),
        "prever": P('''
for i in range(4):
    print(i)
''', ["0\n1\n2\n3", "1\n2\n3\n4", "0\n1\n2\n3\n4", "4"], 0,
            "range(4) produz 4 números, ==começando do 0==: 0, 1, 2 e 3. O 4 fica de fora."),
        "investigar": P('''
total = 0
for i in range(5):
    total += i
print(total)
''', ["10", "15", "5", "4"], 0,
            "Soma 0 + 1 + 2 + 3 + 4 = **10**. O for é ótimo para acumular sem precisar cuidar do contador."),
        "exercicio": E("Pergunte quantas vezes repetir (inteiro) e mostre `Verificando sensor...` essa quantidade de vezes. No fim, mostre `Pronto`.",
                       [(["3"], "Verificando sensor...\nVerificando sensor...\nVerificando sensor...\nPronto"), (["1"], "Verificando sensor...\nPronto")],
                       ["for i in range(vezes): com o print recuado.", "O print do Pronto fica sem recuo, fora do for."],
                       '''
vezes = int(input("Quantas vezes? "))
for i in range(vezes):
    print("Verificando sensor...")
print("Pronto")
''', deve=[r"for .+ in range\("]),
        "desafio": E("Pergunte N e mostre a tabuada do N de 1 a 10, no formato `7 x 1 = 7`.",
                     [(["7"], "\n".join(f"7 x {i} = {7 * i}" for i in range(1, 11))),
                      (["2"], "\n".join(f"2 x {i} = {2 * i}" for i in range(1, 11)))],
                     ["range(10) dá 0 a 9; o multiplicador é i + 1.",
                      "print(f\"{n} x {i + 1} = {n * (i + 1)}\")"],
                     '''
n = int(input("N? "))
for i in range(10):
    print(f"{n} x {i + 1} = {n * (i + 1)}")
''', deve=[r"\bfor\b"]),
    },
    {
        "id": "5.4", "bloco": 5, "titulo": "range com início, fim e passo",
        "termos": ["start", "stop", "step"],
        "video": [(1, 6108, "For Loops")],
        "cartao": "`range(1, 6)` vai de 1 até 5. `range(0, 20, 5)` pula de 5 em 5: 0, 5, 10, 15. Com passo negativo, conta para trás: `range(3, 0, -1)` dá 3, 2, 1. Bônus: `print(x, end=\" \")` ==troca a quebra de linha por um espaço== e `sep=\"-\"` muda o separador entre os valores.",
        "exemplo": C('''
for n in range(1, 6):
    print(n, end=" ")
print()
for n in range(10, 0, -3):
    print(n, end=" ")
print()
print("a", "b", "c", sep="-")
'''),
        "prever": P('''
for i in range(2, 9, 3):
    print(i, end=" ")
''', ["2 5 8", "2 5 8 11", "3 6 9", "2\n5\n8"], 0,
            "Começa em 2 e soma 3: 2, 5, 8. O próximo seria 11, que ==passa do fim (9)==. O end=\" \" deixa tudo na mesma linha."),
        "investigar": P('''
print(1, 2, 3, sep="")
''', ["123", "1 2 3", "1,2,3", "6"], 0,
            "O separador normal é um espaço. Com `sep=\"\"`, ==os valores saem colados==."),
        "exercicio": E("Pergunte N e mostre a contagem regressiva de N até 1 numa linha só, separada por espaço, e depois `Lançar!` na linha de baixo. Para 5: `5 4 3 2 1` e `Lançar!`.",
                       [(["5"], "5 4 3 2 1\nLançar!"), (["1"], "1\nLançar!")],
                       ["range(n, 0, -1) conta de n até 1. Use end=\" \" no print de dentro.",
                        "Depois do for, um print() vazio quebra a linha antes do Lançar!."],
                       '''
n = int(input("N? "))
for i in range(n, 0, -1):
    print(i, end=" ")
print()
print("Lançar!")
''', deve=[r"range\(.+,.+,\s*-1\s*\)", r"end\s*="]),
        "desafio": E("Pergunte o primeiro e o último dia de um período (inteiros). As leituras acontecem de 3 em 3 dias, a partir do primeiro. Mostre os dias de leitura até o último (inclusive), numa linha, separados por espaço.",
                     [(["1", "10"], "1 4 7 10"), (["5", "12"], "5 8 11")],
                     ["O range para ANTES do fim: para incluir o último dia, use fim + 1.",
                      "for dia in range(inicio, fim + 1, 3): print(dia, end=\" \")"],
                     '''
inicio = int(input("Primeiro dia? "))
fim = int(input("Último dia? "))
for dia in range(inicio, fim + 1, 3):
    print(dia, end=" ")
print()
''', deve=[r"range\(.+,.+,\s*3\s*\)"]),
    },
    {
        "id": "5.5", "bloco": 5, "titulo": "Percorrer um texto",
        "termos": ["iterate", "character", "count"],
        "video": [(1, 6108, "For Loops")],
        "cartao": "O `for` também ==percorre um texto, um caractere por vez==: `for letra in \"água\":` faz 4 voltas. Junte com um contador e um if para **contar o que interessa**: dígitos, vogais, hífens… E com `+=` dá para montar um texto novo, pedaço por pedaço.",
        "exemplo": C('''
codigo = "BR-12-SP"
for c in codigo:
    print(c, end=" ")
print()
'''),
        "prever": P('''
n = 0
for c in "banana":
    if c == "a":
        n += 1
print(n)
''', ["3", "2", "6", "1"], 0,
            "O for passa por b, a, n, a, n, a. ==O contador só sobe nas três letras a==."),
        "investigar": P('''
for c in "ok":
    print(c * 2)
''', ["oo\nkk", "okok", "o\nk", "oo kk"], 0,
            "Duas voltas: na primeira c é \"o\", na segunda é \"k\". Cada um é repetido 2 vezes, um print por linha."),
        "exercicio": E("Pergunte um código e mostre quantos dígitos ele tem: `Dígitos: 4` (para `BR-2026-X`). Dica: o texto `\"0123456789\"` tem todos os dígitos, então dá para usar `in`.",
                       [(["BR-2026-X"], "Dígitos: 4"), (["ABC"], "Dígitos: 0"), (["12a3"], "Dígitos: 3")],
                       ["Percorra o código com for c in codigo e conte quando c estiver em \"0123456789\".",
                        "if c in \"0123456789\": digitos += 1 (com digitos = 0 antes do for)."],
                       '''
codigo = input("Código? ")
digitos = 0
for c in codigo:
    if c in "0123456789":
        digitos += 1
print("Dígitos:", digitos)
''', deve=[r"for \w+ in \w+"]),
        "desafio": E("Pergunte uma frase e mostre-a sem as vogais minúsculas (a, e, i, o, u).",
                     [(["sensor de vazao"], "snsr d vz"), (["xyz"], "xyz")],
                     ["Comece com resultado = \"\" e vá juntando os caracteres que NÃO são vogais.",
                      "if c not in \"aeiou\": resultado += c"],
                     '''
frase = input("Frase? ")
resultado = ""
for c in frase:
    if c not in "aeiou":
        resultado += c
print(resultado)
''', deve=[r"\bfor\b"], nao=[r"replace"]),
    },
    {
        "id": "5.6", "bloco": 5, "titulo": "break e o laço até sair",
        "termos": ["break", "sentinel", "while True"],
        "video": [(1, 5047, "Building a Guessing Game")],
        "cartao": "`break` ==sai do laço na hora==. Um padrão muito usado: `while True:` (repete para sempre) com um `if` que faz `break` quando aparece um valor de parada, o **sentinela**. Exemplo: repetir até a pessoa digitar `sair`.",
        "exemplo": C('''
while True:
    cmd = input("Comando? ")
    if cmd == "sair":
        break
    print("Executando", cmd)
print("Até logo")
'''),
        "exemplo_entradas": ["status", "reiniciar", "sair"],
        "prever": P('''
for i in range(10):
    if i == 3:
        break
    print(i)
''', ["0\n1\n2", "0\n1\n2\n3", "3", "0\n1\n2\n3\n4\n5\n6\n7\n8\n9"], 0,
            "Quando i chega a 3, o break encerra o laço **antes do print**. O 3 não aparece."),
        "investigar": P('''
total = 0
while True:
    n = int(input())
    if n == 0:
        break
    total += n
print(total)
''', ["12", "0", "5", "Dá erro"], 0,
            "Soma 5 e 7. Quando vem o 0 (o sentinela), sai do laço ==sem somar o 0==: 12.", entradas=["5", "7", "0"]),
        "exercicio": E("Pergunte leituras (inteiros) até a pessoa digitar `0`. No fim, mostre `Leituras: 3` (quantas foram, sem contar o 0) e `Soma: 60`.",
                       [(["10", "20", "30", "0"], "Leituras: 3\nSoma: 60"), (["0"], "Leituras: 0\nSoma: 0")],
                       ["while True: com um input. Se for 0, break. Senão, conte e some.",
                        "O `if n == 0: break` vem antes do `contador += 1` e do `total += n`."],
                       '''
contador = 0
total = 0
while True:
    n = int(input("Leitura (0 para parar)? "))
    if n == 0:
        break
    contador += 1
    total += n
print("Leituras:", contador)
print("Soma:", total)
''', deve=[r"while True", r"\bbreak\b"]),
        "desafio": E("Senha com 3 tentativas: pergunte a senha até a pessoa acertar (`agua123`) ou errar 3 vezes. Acertou: `Acesso liberado`. Errou as 3: `Bloqueado`.",
                     [(["agua123"], "Acesso liberado"), (["x", "agua123"], "Acesso liberado"), (["x", "y", "z"], "Bloqueado")],
                     ["Conte as tentativas erradas. São duas formas de sair do laço, cada uma com o seu break.",
                      "Acertou: mostra e break. Errou: tentativas += 1 e, se chegou a 3, mostra Bloqueado e break."],
                     '''
tentativas = 0
while True:
    senha = input("Senha? ")
    if senha == "agua123":
        print("Acesso liberado")
        break
    tentativas += 1
    if tentativas == 3:
        print("Bloqueado")
        break
''', deve=[r"\bbreak\b"]),
    },
    {
        "id": "5.7", "bloco": 5, "titulo": "continue: pular uma volta",
        "termos": ["continue", "skip", "filter"],
        "video": [(1, 6108, "For Loops")],
        "cartao": "`continue` ==pula o resto desta volta== e vai direto para a próxima. **Útil para ignorar o que não interessa**: leituras inválidas, linhas vazias, valores negativos. Diferente do `break`, que encerra o laço inteiro.",
        "exemplo": C('''
for n in range(1, 8):
    if n % 3 == 0:
        continue
    print(n, end=" ")
print()
'''),
        "prever": P('''
for i in range(5):
    if i == 2:
        continue
    print(i)
''', ["0\n1\n3\n4", "0\n1", "0\n1\n2\n3\n4", "2"], 0,
            "Na volta do 2, o continue pula o print. ==O laço segue normalmente== com 3 e 4."),
        "investigar": P(None, [
            "break encerra o laço; continue pula só a volta atual",
            "Os dois encerram o laço",
            "continue encerra o laço; break pula a volta atual",
            "break só funciona no while"], 0,
            "**break sai de vez. continue só pula para a próxima volta.** Os dois funcionam no for e no while.",
            confere=False, pergunta="Qual a diferença entre break e continue?"),
        "exercicio": E("Pergunte 5 leituras (inteiros). Leituras negativas são erro do sensor: ignore-as com `continue`. Mostre `Soma das válidas: 60`.",
                       [(["10", "-5", "20", "-1", "30"], "Soma das válidas: 60"), (["-1", "-1", "-1", "-1", "4"], "Soma das válidas: 4")],
                       ["for i in range(5): com o input dentro. Se a leitura for negativa, continue.",
                        "if leitura < 0: continue  e, depois desse if, total += leitura."],
                       '''
total = 0
for i in range(5):
    leitura = int(input("Leitura? "))
    if leitura < 0:
        continue
    total += leitura
print("Soma das válidas:", total)
''', deve=[r"\bcontinue\b"]),
        "desafio": E("Pergunte N e mostre os números de 1 a N numa linha, pulando os múltiplos de 5.",
                     [(["12"], "1 2 3 4 6 7 8 9 11 12"), (["4"], "1 2 3 4")],
                     ["Múltiplo de 5 é quando o resto da divisão por 5 é zero.",
                      "`if n % 5 == 0: continue` e depois `print(n, end=\" \")`."],
                     '''
limite = int(input("N? "))
for n in range(1, limite + 1):
    if n % 5 == 0:
        continue
    print(n, end=" ")
print()
''', deve=[r"\bcontinue\b"]),
    },
    {
        "id": "5.8", "bloco": 5, "titulo": "Laço dentro de laço",
        "termos": ["nested loop", "row", "column"],
        "video": [(1, 6466, "Nested Loops")],
        "cartao": "Um laço pode ficar dentro de outro. ==Para cada volta do de fora, o de dentro roda inteiro==. Com 3 voltas fora e 4 dentro, o bloco de dentro roda **12 vezes**. Serve para tabelas: cada linha (de fora) tem várias colunas (de dentro).",
        "exemplo": C('''
for sala in range(1, 3):
    for sensor in range(1, 4):
        print(f"Sala {sala}, sensor {sensor}")
'''),
        "prever": P('''
for i in range(2):
    for j in range(3):
        print(i, j)
''', ["0 0\n0 1\n0 2\n1 0\n1 1\n1 2", "0 0\n1 1\n2 2", "0 0\n1 0\n0 1\n1 1\n0 2\n1 2", "0 0\n0 1\n1 0\n1 1"], 0,
            "Com i = 0, o j passa por 0, 1 e 2; ==só depois o i vira 1== e o j recomeça."),
        "investigar": P('''
n = 0
for i in range(3):
    for j in range(4):
        n += 1
print(n)
''', ["12", "7", "4", "3"], 0,
            "3 voltas de fora × 4 de dentro = **12** vezes o n += 1."),
        "exercicio": E("Pergunte N e desenhe um quadrado de `*` com N linhas e N colunas, usando um laço dentro de outro.",
                       [(["3"], "***\n***\n***"), (["1"], "*")],
                       ["O laço de fora faz as linhas; o de dentro mostra cada * com end=\"\".",
                        "Depois do laço de dentro (ainda dentro do de fora), um print() vazio quebra a linha."],
                       '''
n = int(input("N? "))
for linha in range(n):
    for coluna in range(n):
        print("*", end="")
    print()
''', deve=[r"^\s*for .+\n\s+for "]),
        "desafio": E("Pergunte N e mostre, para cada número de 1 a N, uma linha com ele vezes 1, 2 e 3, separados por espaço. Para N = 2: `1 2 3` e `2 4 6`.",
                     [(["2"], "1 2 3\n2 4 6"), (["3"], "1 2 3\n2 4 6\n3 6 9")],
                     ["Fora: for n in range(1, N + 1). Dentro: for m in range(1, 4).",
                      "Dentro, print(n * m, end=\" \"); depois do de dentro, print()."],
                     '''
limite = int(input("N? "))
for n in range(1, limite + 1):
    for m in range(1, 4):
        print(n * m, end=" ")
    print()
''', deve=[r"^\s*for .+\n\s+for "]),
    },
    {
        "id": "5.9", "bloco": 5, "titulo": "Procurar: flag e else no laço",
        "termos": ["flag", "search", "for-else"],
        "video": [(1, 6108, "For Loops")],
        "cartao": "Para procurar algo, use uma ==flag==: uma variável que começa `False` e vira `True` quando você acha. Depois do laço, um if na flag diz o resultado. O Python também tem o `else` no laço: ele roda **só se o laço terminar sem break**.",
        "exemplo": C('''
codigo = "AB-7C"
achou = False
for c in codigo:
    if c in "0123456789":
        achou = True
        break
print("Tem número:", achou)
'''),
        "prever": P('''
for i in range(3):
    if i == 5:
        break
else:
    print("não achei")
''', ["não achei", "Nada aparece", "0\n1\n2", "Dá erro"], 0,
            "O i nunca chega a 5, então ==o laço termina sem break== e o else roda."),
        "investigar": P('''
tem = False
for c in "xyz":
    if c == "y":
        tem = True
print(tem)
''', ["True", "False", "y", "Dá erro"], 0,
            "A flag começa False e ==vira True quando aparece o y==. Depois, ninguém a volta para False."),
        "exercicio": E("Pergunte um texto e mostre `Tem espaço` se ele tiver pelo menos um espaço, senão `Sem espaço`. Use uma flag num for que passa por cada caractere.",
                       [(["Bom dia"], "Tem espaço"), (["BR2026"], "Sem espaço")],
                       ["Crie `tem_espaco = False` antes do for e mude para True quando `c == \" \"`.",
                        "Depois do for: if tem_espaco: ... else: ..."],
                       '''
texto = input("Texto? ")
tem_espaco = False
for c in texto:
    if c == " ":
        tem_espaco = True
if tem_espaco:
    print("Tem espaço")
else:
    print("Sem espaço")
''', deve=[r"=\s*False", r"=\s*True"], nao=[r"[\"'] [\"']\s+in\s+\w+"]),
        "desafio": E("Número primo: pergunte N (maior que 1) e mostre `Primo` ou `Não é primo`. Tente dividir N por 2, 3… até N - 1: se algum resto der 0, não é primo.",
                     [(["7"], "Primo"), (["9"], "Não é primo"), (["2"], "Primo"), (["15"], "Não é primo")],
                     ["`for d in range(2, n):` e, se `n % d == 0`, achou um divisor.",
                      "Use uma flag (primo = True, que vira False) ou o else do for com break."],
                     '''
n = int(input("N? "))
primo = True
for d in range(2, n):
    if n % d == 0:
        primo = False
        break
if primo:
    print("Primo")
else:
    print("Não é primo")
''', deve=[r"\bfor\b"]),
    },
]

TESTE = [
    P('i = 0\nwhile i < 3:\n    i += 1\nprint(i)', ["3", "2", "0", "4"], 0, "Para quando i vale 3, e aí mostra.", conceito="5.1"),
    P('for i in range(1, 10, 4):\n    print(i, end=" ")', ["1 5 9", "1 4 7", "1 5", "0 4 8"], 0, "Começa em 1 e soma 4: 1, 5, 9.", conceito="5.4"),
    P('t = 0\nfor c in "a1b2":\n    if c in "0123456789":\n        t += 1\nprint(t)', ["2", "4", "0", "3"], 0, "Só 1 e 2 são dígitos.", conceito="5.5"),
    P('for i in range(5):\n    if i == 3:\n        break\n    print(i, end="")', ["012", "0123", "01234", "3"], 0, "O break sai antes de mostrar o 3.", conceito="5.6"),
    P('n = 0\nfor i in range(2):\n    for j in range(3):\n        n += 1\nprint(n)', ["6", "5", "3", "2"], 0, "2 voltas fora × 3 dentro.", conceito="5.8"),
]

PROJETO = {
    "id": "p5", "bloco": 5, "pasta": "projeto-5-painel", "arquivo": "painel.py",
    "titulo": "Painel de leituras",
    "resumo": "Recebe leituras até você digitar fim, ignora as inválidas e monta um resumo, como um painel de monitoramento.",
    "conceitos": ["while True e break", "contador e acumulador", "maior e menor sem lista", "continue"],
    "pedido": [
        "Pergunte leituras (inteiros) até a pessoa digitar `fim`.",
        "Leitura negativa: mostre `Leitura inválida ignorada` e não conte.",
        "No fim, mostre o resumo abaixo: quantidade, soma, maior, menor, média (1 casa) e quantas passaram de 100.",
        "Sem nenhuma leitura válida, mostre só `Nenhuma leitura válida`.",
    ],
    "modelo_saida": C('''
Leitura inválida ignorada
=== RESUMO ===
Leituras válidas: 3
Soma: 350
Maior: 150
Menor: 80
Média: 116.7
Acima de 100: 2
'''),
    "inicial": C('''
# Projeto 5: Painel de leituras
# Mapa 5Qs
# ENTRADA: várias leituras, até digitar "fim"
# FAZER: resumir as leituras válidas
# RESTRIÇÕES: negativas são ignoradas com aviso; sem leituras, mensagem própria
# RESULTADO: o resumo do LEIAME.md
# PASSOS:
# 1. contador, soma e acima_100 começam em 0 antes do laço
# 2. while True: ler o texto; se for "fim", break
# 3. converter com int(); se negativa, avisar e continue
# 4. maior e menor: na primeira leitura válida (contador == 0), as duas recebem a leitura;
#    depois, compare com if
# 5. depois do laço: se contador == 0, mensagem; senão, o resumo

'''),
    "solucao": C('''
contador = 0
soma = 0
acima = 0
maior = 0
menor = 0
while True:
    texto = input("Leitura (ou fim)? ")
    if texto == "fim":
        break
    leitura = int(texto)
    if leitura < 0:
        print("Leitura inválida ignorada")
        continue
    if contador == 0:
        maior = leitura
        menor = leitura
    if leitura > maior:
        maior = leitura
    if leitura < menor:
        menor = leitura
    if leitura > 100:
        acima += 1
    contador += 1
    soma += leitura
if contador == 0:
    print("Nenhuma leitura válida")
else:
    print("=== RESUMO ===")
    print("Leituras válidas:", contador)
    print("Soma:", soma)
    print("Maior:", maior)
    print("Menor:", menor)
    print(f"Média: {soma / contador:.1f}")
    print("Acima de 100:", acima)
'''),
    "casos": [
        {"entradas": ["120", "80", "-5", "150", "fim"],
         "esperado": ["Leitura inválida ignorada", "=== RESUMO ===", "Leituras válidas: 3", "Soma: 350", "Maior: 150", "Menor: 80",
                      "Média: 116.7", "Acima de 100: 2"]},
        {"entradas": ["fim"], "esperado": ["Nenhuma leitura válida"]},
        {"entradas": ["50", "fim"], "esperado": ["Leituras válidas: 1", "Maior: 50", "Menor: 50", "Média: 50.0", "Acima de 100: 0"]},
    ],
}

MINI = [
    M("m5-1", 5, 1, "Consumo da semana", "Sete leituras, um total e uma média: o relatório semanal em poucas linhas.", "5.3", E(
        "Pergunte o consumo de cada um dos 7 dias da semana (inteiros, em litros). Depois de cada leitura, mostre `Dia 1: 120 litros`. No fim, mostre `Total: X litros` e `Média: Y litros` (média com 1 casa).",
        [(["120", "100", "90", "130", "110", "80", "70"],
          "Dia 1: 120 litros\nDia 2: 100 litros\nDia 3: 90 litros\nDia 4: 130 litros\nDia 5: 110 litros\nDia 6: 80 litros\nDia 7: 70 litros\nTotal: 700 litros\nMédia: 100.0 litros"),
         (["1", "1", "1", "1", "1", "1", "2"],
          "Dia 1: 1 litros\nDia 2: 1 litros\nDia 3: 1 litros\nDia 4: 1 litros\nDia 5: 1 litros\nDia 6: 1 litros\nDia 7: 2 litros\nTotal: 8 litros\nMédia: 1.1 litros")],
        ["for dia in range(7): com o input e o print dentro. O dia mostrado é dia + 1.",
         "Acumule em total (que começa em 0 antes do for). A média é total / 7."],
        '''
total = 0
for dia in range(7):
    litros = int(input("Consumo? "))
    print(f"Dia {dia + 1}: {litros} litros")
    total += litros
print(f"Total: {total} litros")
print(f"Média: {total / 7:.1f} litros")
''', deve=[r"\bfor\b"])),
    M("m5-2", 5, 2, "Calculadora que repete", "A calculadora do bloco 4, agora rodando até você digitar sair.", "5.7", E(
        "Repita: pergunte a operação (`+`, `-`, `*`, `/` ou `sair`). Com `sair`, encerre e mostre `Calculadora encerrada`. Operação desconhecida mostra `Operação inválida` e volta a perguntar (sem pedir números). Senão, pergunte dois números (com ponto) e mostre `Resultado: 5.00`; divisão por zero mostra `Não dá para dividir por zero`.",
        [(["+", "2", "3", "*", "4", "2.5", "sair"], "Resultado: 5.00\nResultado: 10.00\nCalculadora encerrada"),
         (["/", "1", "0", "sair"], "Não dá para dividir por zero\nCalculadora encerrada"),
         (["sair"], "Calculadora encerrada"), (["%", "-", "1", "3", "sair"], "Operação inválida\nResultado: -2.00\nCalculadora encerrada")],
        ["while True: primeiro a operação. sair → break. Inválida → aviso e continue (antes de pedir os números).",
         "Depois, os dois números e o mesmo if/elif da calculadora do bloco 4."],
        '''
while True:
    op = input("Operação (+ - * / ou sair)? ")
    if op == "sair":
        break
    if op != "+" and op != "-" and op != "*" and op != "/":
        print("Operação inválida")
        continue
    a = float(input("Primeiro número? "))
    b = float(input("Segundo número? "))
    if op == "+":
        print(f"Resultado: {a + b:.2f}")
    elif op == "-":
        print(f"Resultado: {a - b:.2f}")
    elif op == "*":
        print(f"Resultado: {a * b:.2f}")
    elif b == 0:
        print("Não dá para dividir por zero")
    else:
        print(f"Resultado: {a / b:.2f}")
print("Calculadora encerrada")
''', deve=[r"\bbreak\b", r"\bcontinue\b"])),
    M("m5-3", 5, 3, "Jogo de adivinhação", "O clássico: o computador pensa num número e você tem 5 chances.", "5.9", E(
        "O número secreto é 37. Dê 5 chances: a cada palpite (inteiro), mostre `Mais alto`, `Mais baixo` ou `Acertou em 3 tentativas!` (use `1 tentativa!` no singular). Se errar as 5, mostre `Fim de jogo. O número era 37`.",
        [(["50", "20", "37"], "Mais baixo\nMais alto\nAcertou em 3 tentativas!"),
         (["1", "2", "3", "4", "5"], "Mais alto\nMais alto\nMais alto\nMais alto\nMais alto\nFim de jogo. O número era 37"),
         (["37"], "Acertou em 1 tentativa!")],
        ["for tentativa in range(1, 6): com o palpite dentro. Acertou: mostra e break. O else do for (ou uma flag) mostra o fim de jogo.",
         "A palavra pode vir de uma expressão condicional: `\"tentativa\" if tentativa == 1 else \"tentativas\"`."],
        '''
SECRETO = 37
for tentativa in range(1, 6):
    palpite = int(input("Palpite? "))
    if palpite == SECRETO:
        palavra = "tentativa" if tentativa == 1 else "tentativas"
        print(f"Acertou em {tentativa} {palavra}!")
        break
    elif palpite < SECRETO:
        print("Mais alto")
    else:
        print("Mais baixo")
else:
    print(f"Fim de jogo. O número era {SECRETO}")
''', deve=[r"\bbreak\b"])),
]

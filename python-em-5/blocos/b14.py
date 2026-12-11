# Bloco 14: Detalhes do PCEP. As "pegadinhas" que a prova cobra: print avançado,
# escapes, bases numéricas, notação científica, bits, precedência, is × ==,
# conversões, caracteres e fatias.
from base import C, E, M, P

BLOCO = {"id": 14, "titulo": "Detalhes do PCEP",
         "resumo": "Os detalhes que a certificação PCEP cobra e que pegam quem só programou no automático: leia cada linha como a prova lê."}

DEGRAUS = [
    {
        "id": "14.1", "bloco": 14, "titulo": "print nos detalhes",
        "termos": ["sep", "end", "print()"],
        "video": [],
        "cartao": "O print junta os argumentos com `sep` (padrão: um espaço) e termina com `end` (padrão: `\\n`). `print()` sozinho ==imprime só uma quebra de linha==. `print(\"a\", \"b\", sep=\"\")` gruda; `end=\"\"` faz o próximo print continuar na mesma linha. `print(*lista, sep=\", \")` espalha a lista. **A prova adora combinar os dois.**",
        "exemplo": C('''
print("a", "b", "c", sep="-")
print("sem quebra", end=" | ")
print("continua aqui")
print()
nums = [1, 2, 3]
print(*nums, sep=", ", end=".\\n")
'''),
        "prever": P('''
print("x", "y", sep="", end="!")
print("z")
''', ["xy!z", "x y!z", "xy!\nz", "x y !\nz"], 0,
            "sep=\"\" gruda x e y; end=\"!\" ==troca a quebra de linha== por !, e o z continua na mesma linha."),
        "investigar": P('''
print(1, 2, sep="\\n", end="")
print(3)
''', ["1\n23", "1\n2\n3", "123", "1 2\n3"], 0,
            "O separador é uma quebra de linha; ==o fim não é==. O 3 gruda no 2."),
        "exercicio": E("Pergunte 3 palavras numa linha e mostre-as separadas por ` > `, terminando com ` (fim)`, usando só um print com `*`, `sep` e `end`.",
                       [(["ler pensar fazer"], "ler > pensar > fazer (fim)")],
                       ["palavras = input().split()", "print(*palavras, sep=\" > \", end=\" (fim)\\n\")"],
                       '''
palavras = input("Palavras? ").split()
print(*palavras, sep=" > ", end=" (fim)\\n")
''', deve=[r"print\(\s*\*", r"sep\s*=", r"end\s*="], nao=[r"join\("]),
        "desafio": E("Pergunte um número n e mostre um triângulo de asteriscos com n linhas, usando `end=\"\"` para montar cada linha (sem `*` de repetir texto).",
                     [(["3"], "*\n**\n***"), (["1"], "*")],
                     ["Dois for: o de fora conta as linhas; o de dentro imprime \"*\" com end=\"\".", "Depois do for de dentro, um print() vazio quebra a linha."],
                     '''
n = int(input("n? "))
for i in range(1, n + 1):
    for j in range(i):
        print("*", end="")
    print()
''', deve=[r"end\s*=\s*[\"'][\"']"], nao=[r"[\"']\*[\"']\s*\*\s*\w"]),
    },
    {
        "id": "14.2", "bloco": 14, "titulo": "Escapes e texto de várias linhas",
        "termos": ["escape", "multiline", "raw string"],
        "video": [],
        "cartao": "A barra invertida **muda o caractere seguinte**: `\\n` quebra a linha, `\\t` é tabulação, `\\\\` é uma barra, `\\'` e `\\\"` são aspas dentro de aspas. ==Cada escape conta como UM caractere==: `len(\"a\\nb\")` é 3. Três aspas (`\"\"\"...\"\"\"`) fazem um texto de várias linhas. Com `r` na frente, a barra vale ela mesma.",
        "exemplo": C('''
print("Nome:\\tAgroVale")
print("Ela disse: \\"ok\\"")
print("C:\\\\dados\\\\leituras.csv")
print(len("a\\nb"))
aviso = """Linha 1
Linha 2"""
print(aviso)
print(r"sem escape: \\n")
'''),
        "prever": P('''
print(len("\\t\\\\"))
''', ["2", "4", "3", "1"], 0,
            "\\t é um caractere e \\\\ é outro (uma barra só). ==Total: 2=="),
        "investigar": P('''
t = """a
b"""
print(len(t))
''', ["3", "2", "4", "5"], 0,
            "A quebra de linha dentro das três aspas ==é um caractere de verdade==: a, \\n, b."),
        "exercicio": E("Mostre exatamente as duas linhas do modelo usando **um print só**, com `\\t` e `\\n`: `Sensor` TAB `Valor` e depois `S1` TAB `120`.",
                       [([], "Sensor\tValor\nS1\t120")],
                       ["Escreva tudo num texto só, com \\t entre as colunas e \\n entre as linhas.", "print(\"Sensor\\tValor\\nS1\\t120\")"],
                       '''
print("Sensor\\tValor\\nS1\\t120")
''', deve=[r"\\t", r"\\n"], nao=[r"print[\s\S]*print"]),
        "desafio": E("Pergunte uma pasta e um arquivo e mostre o caminho no estilo Windows, com barras invertidas: `C:\\dados\\leituras.csv`.",
                     [(["dados", "leituras.csv"], "C:\\dados\\leituras.csv")],
                     ["Uma barra invertida dentro do texto se escreve \\\\.", "print(\"C:\\\\\" + pasta + \"\\\\\" + arquivo)"],
                     '''
pasta = input("Pasta? ")
arquivo = input("Arquivo? ")
print("C:\\\\" + pasta + "\\\\" + arquivo)
''', deve=[r"\\\\"]),
    },
    {
        "id": "14.3", "bloco": 14, "titulo": "Binário, octal e hexadecimal",
        "termos": ["binary", "octal", "hexadecimal"],
        "video": [],
        "cartao": "Inteiros podem ser escritos em outras bases: `0b1010` (binário) é 10, `0o17` (octal) é 15 e `0xFF` (hexa) é 255. ==O print sempre mostra em decimal==. Para o outro lado, `bin(10)`, `oct(15)` e `hex(255)` devolvem **textos** (`'0b1010'`). E `int(\"ff\", 16)` lê um texto numa base.",
        "exemplo": C('''
print(0b1010, 0o17, 0xFF)
print(bin(10), oct(15), hex(255))
print(int("1010", 2), int("ff", 16))
print(type(bin(10)))
'''),
        "prever": P('''
print(0b11 + 0x10)
''', ["19", "0b11 + 0x10", "21", "1110"], 0,
            "0b11 é 3 e 0x10 é 16 (1 × 16). ==3 + 16 = 19==, mostrado em decimal."),
        "investigar": P('''
print(bin(5) + "1")
''', ["0b1011", "6", "Dá TypeError", "0b110"], 0,
            "bin devolve ==o texto '0b101'==. Texto + texto gruda."),
        "exercicio": E("Pergunte um número inteiro e mostre-o em binário, octal e hexadecimal, **sem o prefixo**: `Binário: 1010`.",
                       [(["10"], "Binário: 1010\nOctal: 12\nHexa: a"), (["255"], "Binário: 11111111\nOctal: 377\nHexa: ff")],
                       ["bin(n) devolve '0b1010': pegue a partir da posição 2.", "bin(n)[2:], oct(n)[2:] e hex(n)[2:]"],
                       '''
n = int(input("Número? "))
print("Binário:", bin(n)[2:])
print("Octal:", oct(n)[2:])
print("Hexa:", hex(n)[2:])
''', deve=[r"bin\(", r"hex\("]),
        "desafio": E("Uma cor de tela vem como texto hexa `#RRGGBB`. Pergunte a cor e mostre os três valores em decimal: `R=255 G=128 B=0`.",
                     [(["#FF8000"], "R=255 G=128 B=0"), (["#000000"], "R=0 G=0 B=0")],
                     ["Fatie o texto: cor[1:3], cor[3:5] e cor[5:7].", "int(pedaco, 16) lê o pedaço em hexa."],
                     '''
cor = input("Cor? ")
r = int(cor[1:3], 16)
g = int(cor[3:5], 16)
b = int(cor[5:7], 16)
print(f"R={r} G={g} B={b}")
''', deve=[r"int\([^)]*,\s*16\s*\)"]),
    },
    {
        "id": "14.4", "bloco": 14, "titulo": "Notação científica e sublinhado",
        "termos": ["scientific notation", "float literal", "underscore"],
        "video": [],
        "cartao": "`1e3` é 1 × 10³, e ==é sempre float==: 1000.0. `2.5e-3` é 0.0025. O sublinhado separa os milhares só para os olhos: `1_000_000` é um milhão (int). **A prova pergunta o tipo**: `type(1e3)` é float, mesmo sem ponto. E float tem limite de precisão: `0.1 + 0.2` não é exatamente 0.3.",
        "exemplo": C('''
print(1e3, 2.5e-3, type(1e3))
litros_ano = 1_250_000
print(litros_ano, type(litros_ano))
print(0.1 + 0.2)
print(round(0.1 + 0.2, 2) == 0.3)
'''),
        "prever": P('''
print(2e2 + 1)
''', ["201.0", "201", "2e21", "Dá erro"], 0,
            "2e2 é ==200.0, um float==. Float + int dá float."),
        "investigar": P('''
print(1_000 * 2, 0.1 + 0.2 == 0.3)
''', ["2000 False", "1_000_000 False", "2000 True", "Dá SyntaxError"], 0,
            "O _ some na hora de rodar. E `0.1 + 0.2` dá ==0.30000000000000004==: comparar floats com `==` engana."),
        "exercicio": E("Pergunte uma vazão em notação científica (ex.: `1.5e3`) e mostre `Vazão: 1500.0 L/h` e `Em m³/h: 1.5`.",
                       [(["1.5e3"], "Vazão: 1500.0 L/h\nEm m³/h: 1.5"), (["2e2"], "Vazão: 200.0 L/h\nEm m³/h: 0.2")],
                       ["float() entende notação científica.", "m³ = litros / 1000"],
                       '''
v = float(input("Vazão? "))
print("Vazão:", v, "L/h")
print("Em m³/h:", v / 1000)
''', deve=[r"float\("]),
        "desafio": E("Para comparar floats com segurança, escreva `quase_igual(a, b)` que devolve True se a diferença absoluta for menor que `1e-9`. Mostre `quase_igual(0.1 + 0.2, 0.3)` e `quase_igual(0.1, 0.2)`.",
                     [([], "True\nFalse")],
                     ["abs(a - b) < 1e-9", "Devolva a comparação direto: return abs(a - b) < 1e-9."],
                     '''
def quase_igual(a, b):
    return abs(a - b) < 1e-9

print(quase_igual(0.1 + 0.2, 0.3))
print(quase_igual(0.1, 0.2))
''', deve=[r"1e-9"]),
    },
    {
        "id": "14.5", "bloco": 14, "titulo": "Operações com bits",
        "termos": ["bitwise", "shift", "mask"],
        "video": [],
        "cartao": "Operam bit a bit, em inteiros: `&` (E: 1 só se os dois forem 1), `|` (OU), `^` (OU exclusivo: 1 se forem diferentes) e `~x`, que ==dá -x - 1==. `x << 1` empurra os bits para a esquerda (dobra); `x >> 1`, para a direita (divide por 2, inteiro). **Não confunda** `&` com `and`. Uso real: permissões e flags de sensores.",
        "exemplo": C('''
a = 0b1100
b = 0b1010
print(a & b, a | b, a ^ b)
print(bin(a & b), bin(a | b), bin(a ^ b))
print(~5, 3 << 2, 20 >> 1)
'''),
        "prever": P('''
print(6 & 3, 6 | 3)
''', ["2 7", "9 9", "True True", "3 6"], 0,
            "6 é 110 e 3 é 011. E: ==010, que é 2==. OU: 111, que é 7."),
        "investigar": P('''
print(~0, 5 ^ 5, 1 << 3)
''', ["-1 0 8", "1 0 8", "-1 10 3", "0 1 8"], 0,
            "~x é -x - 1, então ~0 é -1. ==Um número XOR ele mesmo dá 0==. 1 << 3 é 1 × 2³."),
        "exercicio": E("Pergunte dois inteiros e mostre `E: 2`, `OU: 7`, `XOU: 5` e `Dobro de a com <<: 12` (para 6 e 3).",
                       [(["6", "3"], "E: 2\nOU: 7\nXOU: 5\nDobro de a com <<: 12"), (["1", "1"], "E: 1\nOU: 1\nXOU: 0\nDobro de a com <<: 2")],
                       ["Use &, | e ^ entre a e b.", "a << 1 dobra a."],
                       '''
a = int(input("a? "))
b = int(input("b? "))
print("E:", a & b)
print("OU:", a | b)
print("XOU:", a ^ b)
print("Dobro de a com <<:", a << 1)
''', deve=[r"&", r"\^", r"<<"]),
        "desafio": E("Um sensor manda um status de 8 bits. O bit 0 (valor 1) é `bateria baixa`, o bit 1 (valor 2) é `sem sinal` e o bit 2 (valor 4) é `vazamento`. Pergunte o status (inteiro) e mostre cada alerta ativo, ou `Tudo ok`.",
                     [(["5"], "bateria baixa\nvazamento"), (["0"], "Tudo ok"), (["2"], "sem sinal")],
                     ["Um bit está ligado se status & valor for diferente de 0.", "Percorra uma lista de pares (valor, nome)."],
                     '''
status = int(input("Status? "))
alertas = [(1, "bateria baixa"), (2, "sem sinal"), (4, "vazamento")]
algum = False
for valor, nome in alertas:
    if status & valor:
        print(nome)
        algum = True
if not algum:
    print("Tudo ok")
''', deve=[r"status\s*&|&\s*status"]),
    },
    {
        "id": "14.6", "bloco": 14, "titulo": "Precedência e divisões com negativos",
        "termos": ["precedence", "associativity", "floor division"],
        "video": [(1, 3093, "Operator Precedence")],
        "cartao": "Ordem, da mais forte para a mais fraca: `**`, sinal (`-x`), `* / // %`, `+ -`, comparações, `not`, `and`, `or`. Pegadinhas: `-2 ** 2` é -4, ==a potência vem antes do sinal==, e `2 ** 3 ** 2` é 512 (a potência vai **da direita para a esquerda**). Com negativos, `//` arredonda **para baixo**: `-7 // 2` é -4, e `-7 % 2` é 1.",
        "exemplo": C('''
print(-2 ** 2, (-2) ** 2)
print(2 ** 3 ** 2)
print(-7 // 2, -7 % 2, 7 // -2)
print(not 1 == 2 and 3 > 2 or False)
'''),
        "prever": P('''
print(2 + 3 * 4 ** 2 // 10)
''', ["6", "8", "4", "14"], 0,
            "Primeiro `4 ** 2` = 16; depois `3 * 16` = 48 e `48 // 10` = 4 (da esquerda para a direita); ==por fim 2 + 4 = 6=="),
        "investigar": P('''
print(-9 // 4, -9 % 4)
''', ["-3 3", "-2 -1", "-2 1", "-3 -1"], 0,
            "-9 / 4 é -2.25, e o // ==arredonda para baixo: -3==. O resto acompanha: -3 × 4 + 3 = -9."),
        "exercicio": E("Mostre com o Python (e tente adivinhar antes) os resultados de `-3 ** 2`, `2 ** -1`, `17 % -5` e `not 0 or 0 and 1`, um por linha.",
                       [([], "-9\n0.5\n-3\nTrue")],
                       ["Escreva cada expressão exatamente como está dentro de um print.", "Depois confira com a ordem do cartão por que cada uma deu aquilo."],
                       '''
print(-3 ** 2)
print(2 ** -1)
print(17 % -5)
print(not 0 or 0 and 1)
''', deve=[r"-3 \*\* 2", r"17 % -5"]),
        "desafio": E("Escreva `divisao_exata(a, b)` que devolve o quociente e o resto como a matemática ensina para o **dividendo negativo com divisor positivo**: resto sempre entre 0 e b - 1, e `a == q * b + r`. Mostre o resultado para `-7` e `2` (`q=-4 r=1`) e para `7` e `2`.",
                     [([], "q=-4 r=1\nq=3 r=1")],
                     ["O // e o % do Python já seguem essa regra quando b é positivo.", "return a // b, a % b"],
                     '''
def divisao_exata(a, b):
    return a // b, a % b

q, r = divisao_exata(-7, 2)
print(f"q={q} r={r}")
q, r = divisao_exata(7, 2)
print(f"q={q} r={r}")
''', deve=[r"def divisao_exata", r"//", r"%"]),
    },
    {
        "id": "14.7", "bloco": 14, "titulo": "is e == não são a mesma coisa",
        "termos": ["identity", "equality", "id"],
        "video": [],
        "cartao": "`==` pergunta se os **valores** são iguais. `is` pergunta se é ==o mesmo objeto na memória== (o mesmo `id`). Duas listas iguais criadas separadas: `==` é True e `is` é False. Depois de `b = a`, os dois são True. Use `is` **só com None**: `if x is None:`. Para números e textos, use sempre `==`.",
        "exemplo": C('''
a = [1, 2]
b = [1, 2]
c = a
print(a == b, a is b)
print(a == c, a is c)
print(id(a) == id(c))
x = None
print(x is None)
'''),
        "prever": P('''
a = [0]
b = a
b.append(1)
print(a, a is b)
''', ["[0, 1] True", "[0] False", "[0, 1] False", "[0] True"], 0,
            "b = a ==não copia==: os dois nomes apontam para a mesma lista."),
        "investigar": P('''
a = [1]
b = a[:]
print(a == b, a is b)
''', ["True False", "True True", "False False", "False True"], 0,
            "A fatia [:] ==cria uma lista nova== com os mesmos valores."),
        "exercicio": E("Escreva `descrever(x)` que devolve `vazio` se x for None (use `is`), `zero` se x for igual a 0 e `valor` no resto. Mostre o resultado para `None`, `0` e `5`.",
                       [([], "vazio\nzero\nvalor")],
                       ["if x is None: vem primeiro.", "Para o zero, use `==` (nunca `is` com números)."],
                       '''
def descrever(x):
    if x is None:
        return "vazio"
    if x == 0:
        return "zero"
    return "valor"

print(descrever(None))
print(descrever(0))
print(descrever(5))
''', deve=[r"is None"]),
        "desafio": E("Mostre, um por linha, o resultado de: `[] == []`, `[] is []`, `None is None` e, com `t = (1, 2)` e `u = t`, `t is u`.",
                     [([], "True\nFalse\nTrue\nTrue")],
                     ["Cada [] cria uma lista nova.", "u = t não cria nada: é outro nome para a mesma tupla."],
                     '''
print([] == [])
print([] is [])
print(None is None)
t = (1, 2)
u = t
print(t is u)
''', deve=[r"\[\]\s+is\s+\[\]"]),
    },
    {
        "id": "14.8", "bloco": 14, "titulo": "Conversões que a prova cobra",
        "termos": ["type conversion", "truncation", "banker's rounding"],
        "video": [],
        "cartao": "`int(3.9)` é 3 e `int(-3.9)` é -3: ==o int corta, não arredonda==. `int(\" 12 \")` aceita espaços, mas `int(\"3.5\")` dá ValueError. `bool(\"0\")` e `bool(\" \")` são True (texto não vazio). `round(2.5)` é 2 e `round(3.5)` é 4: **empate vai para o par**. `str(1.0)` é \"1.0\" e `float(\"1e2\")` é 100.0.",
        "exemplo": C('''
print(int(3.9), int(-3.9), int(" 12 "))
print(bool("0"), bool(""), bool(0.0), bool([0]))
print(round(2.5), round(3.5), round(-2.5))
print(str(1.0), float("1e2"), int(True) + 1)
'''),
        "prever": P('''
print(int(7.99) + round(0.5))
''', ["7", "8", "9", "7.5"], 0,
            "int(7.99) corta para 7. round(0.5) ==empata e vai para o par, 0==. 7 + 0 = 7."),
        "investigar": P('''
print(int("3.5"))
''', ["Dá ValueError", "3", "4", "3.5"], 0,
            "int de texto ==só aceita inteiro escrito==. Para \"3.5\", primeiro float, depois int.", erro="ValueError"),
        "exercicio": E("Pergunte uma leitura em texto com casas decimais (ex.: `12.7`) e mostre `Cortado: 12`, `Arredondado: 13` e `Texto não vazio: True`.",
                       [(["12.7"], "Cortado: 12\nArredondado: 13\nTexto não vazio: True"), (["-2.5"], "Cortado: -2\nArredondado: -2\nTexto não vazio: True")],
                       ["v = float(texto); int(v) corta e round(v) arredonda.", "bool(texto)"],
                       '''
texto = input("Leitura? ")
v = float(texto)
print("Cortado:", int(v))
print("Arredondado:", round(v))
print("Texto não vazio:", bool(texto))
''', deve=[r"int\(", r"round\(", r"bool\("]),
        "desafio": E("Mostre o tipo e o valor de cada expressão, no formato `int 3`: `7 // 2`, `7 / 7`, `True + True`, `\"3\" * 2` e `3 * 1.0`.",
                     [([], "int 3\nfloat 1.0\nint 2\nstr 33\nfloat 3.0")],
                     ["type(x).__name__ dá o nome do tipo.", "Guarde as expressões numa lista e percorra."],
                     '''
for x in [7 // 2, 7 / 7, True + True, "3" * 2, 3 * 1.0]:
    print(type(x).__name__, x)
''', deve=[r"type\("]),
    },
    {
        "id": "14.9", "bloco": 14, "titulo": "Caracteres: ord, chr e testes de texto",
        "termos": ["ord", "chr", "isdigit"],
        "video": [],
        "cartao": "Cada caractere tem um número (Unicode): `ord(\"A\")` é 65 e `chr(97)` é \"a\". Por isso ==textos se comparam letra a letra pelo número==: `\"Z\" < \"a\"` é True (maiúsculas vêm antes). Testes úteis: `isdigit()` (só dígitos), `isalpha()` (só letras), `isalnum()`, `isupper()`, `islower()` e `isspace()`. Texto vazio dá False em todos.",
        "exemplo": C('''
print(ord("A"), ord("a"), chr(66))
print("Z" < "a", "abc" < "abd", "10" < "9")
print("2026".isdigit(), "Água".isalpha(), "S12".isalnum())
print("ABC".isupper(), " ".isspace(), "".isdigit())
'''),
        "prever": P('''
print(chr(ord("a") + 2))
''', ["c", "99", "a2", "Dá TypeError"], 0,
            "ord(\"a\") é 97; 97 + 2 é 99, ==e chr(99) é \"c\"=="),
        "investigar": P('''
print(sorted(["banana", "Abacate", "caju"]))
''', ["['Abacate', 'banana', 'caju']", "['banana', 'caju', 'Abacate']", "['Abacate', 'caju', 'banana']", "['caju', 'banana', 'Abacate']"], 0,
            "O A maiúsculo (65) vem antes do b (98) e do c (99). ==Aqui coincidiu com a ordem do dicionário==, mas nem sempre: \"Z\" vem antes de \"a\"."),
        "exercicio": E("Pergunte um texto e conte `Letras: 4`, `Dígitos: 3` e `Outros: 2`.",
                       [(["Água 123!"], "Letras: 4\nDígitos: 3\nOutros: 2"), (["S1-S2"], "Letras: 2\nDígitos: 2\nOutros: 1")],
                       ["Percorra cada caractere com for c in texto.", "if c.isalpha(): ... elif c.isdigit(): ... else: ..."],
                       '''
texto = input("Texto? ")
letras = digitos = outros = 0
for c in texto:
    if c.isalpha():
        letras += 1
    elif c.isdigit():
        digitos += 1
    else:
        outros += 1
print("Letras:", letras)
print("Dígitos:", digitos)
print("Outros:", outros)
''', deve=[r"isalpha\(\)", r"isdigit\(\)"]),
        "desafio": E("Pergunte uma letra maiúscula e mostre a posição dela no alfabeto e a letra seguinte (depois do Z vem o A): `C é a letra 3, depois vem D`.",
                     [(["C"], "C é a letra 3, depois vem D"), (["Z"], "Z é a letra 26, depois vem A")],
                     ["Posição: ord(letra) - ord(\"A\") + 1.", "Seguinte: chr((pos % 26) + ord(\"A\"))."],
                     '''
letra = input("Letra? ")
pos = ord(letra) - ord("A") + 1
seguinte = chr(pos % 26 + ord("A"))
print(f"{letra} é a letra {pos}, depois vem {seguinte}")
''', deve=[r"ord\(", r"chr\("]),
    },
    {
        "id": "14.10", "bloco": 14, "titulo": "Fatias, tuplas e outras pegadinhas",
        "termos": ["slicing", "immutability", "singleton tuple"],
        "video": [],
        "cartao": "Fatia com passo: `lista[::2]` pega um sim, um não; `lista[::-1]` ==inverte a lista==. Fatia fora do tamanho não dá erro: `[1, 2][5:]` é `[]`. `del lista[1:3]` apaga um pedaço. Tupla de um item precisa de vírgula: `(5,)`; `(5)` é **só o número 5**. Texto é imutável: `s[0] = \"x\"` dá TypeError. `[0] * 3` é `[0, 0, 0]`.",
        "exemplo": C('''
nums = [10, 20, 30, 40, 50]
print(nums[::2], nums[::-1], nums[1:4:2])
print(nums[10:], "Python"[-3:])
del nums[1:3]
print(nums)
print(type((5)), type((5,)), [0] * 3)
'''),
        "prever": P('''
s = "abcdef"
print(s[1::2], s[-2:])
''', ["bdf ef", "ace ef", "bdf fe", "bd ef"], 0,
            "s[1::2] começa no b e ==pula de 2 em 2==: b, d, f. s[-2:] pega os dois últimos."),
        "investigar": P('''
t = (1, [2, 3])
t[1].append(4)
print(t)
''', ["(1, [2, 3, 4])", "Dá TypeError", "(1, [2, 3])", "(1, 2, 3, 4)"], 0,
            "A tupla não deixa ==trocar quem está dentro==, mas a lista que está lá dentro continua mutável."),
        "exercicio": E("Pergunte uma palavra e mostre `Palíndromo` se ela for igual de trás para frente (sem diferenciar maiúsculas), senão `Não é palíndromo`. Use `[::-1]`.",
                       [(["Arara"], "Palíndromo"), (["Água"], "Não é palíndromo"), (["osso"], "Palíndromo")],
                       ["p = palavra.lower()", "`if p == p[::-1]:`"],
                       '''
p = input("Palavra? ").lower()
if p == p[::-1]:
    print("Palíndromo")
else:
    print("Não é palíndromo")
''', deve=[r"\[::-1\]"]),
        "desafio": E("A lista `leituras` está no editor. Usando só fatias, mostre: as 3 primeiras, as 2 últimas, as de posição par (0, 2, 4...) e a lista invertida, uma por linha.",
                     [([], "[120, 95, 130]\n[101, 88]\n[120, 130, 101]\n[88, 101, 140, 130, 95, 120]")],
                     ["[:3], [-2:], [::2] e [::-1].", "Fatias nunca mudam a lista original."],
                     '''
leituras = [120, 95, 130, 140, 101, 88]
print(leituras[:3])
print(leituras[-2:])
print(leituras[::2])
print(leituras[::-1])
''', inicial="leituras = [120, 95, 130, 140, 101, 88]", deve=[r"\[::2\]", r"\[::-1\]"], nao=[r"reverse\(", r"for "]),
    },
]

TESTE = [
    P('print(0x1F)', ["31", "1F", "0x1F", "115"], 0, "1 × 16 + 15 = 31.", conceito="14.3"),
    P('print(5 ^ 3, 5 >> 1)', ["6 2", "125 2", "8 2", "6 10"], 0, "101 XOR 011 = 110; 5 >> 1 = 2.", conceito="14.5"),
    P('print(-2 ** 2 + 7 // -2)', ["-8", "0", "-7", "1"], 0, "-4 + (-4) = -8.", conceito="14.6"),
    P('print(int(-1.7), round(1.5), round(2.5))', ["-1 2 2", "-2 2 3", "-1 2 3", "-2 1 2"], 0, "int corta; empate vai para o par.", conceito="14.8"),
    P('print(len((5,)), "b" > "B")', ["1 True", "Dá TypeError", "1 False", "5 True"], 0, "(5,) é uma tupla de um item; b (98) > B (66).", conceito="14.10"),
]

PROJETO = {
    "id": "p14", "bloco": 14, "pasta": "projeto-14-texto", "arquivo": "analisar_texto.py",
    "titulo": "Analisador de mensagens",
    "resumo": "Analisa o texto de mensagens de clientes caractere por caractere: a base de filtros de spam, validadores e limpeza de dados.",
    "conceitos": ["isalpha/isdigit/isupper", "ord e chr", "fatias", "print com sep e end"],
    "pedido": [
        "Leia mensagens até `fim`. Para cada uma, mostre numa linha só, com `sep=\" | \"`: `#1`, `letras=15`, `dígitos=4`, `maiúsculas=2` e `GRITO` se mais da metade das letras for maiúscula (senão `normal`).",
        "No fim, mostre `Caracteres mais comuns:` e os 3 caracteres (só letras, em minúsculas) mais frequentes de todas as mensagens juntas, no formato `a=5`, separados por espaço; no empate, em ordem alfabética.",
        "E mostre `Invertida: ` seguida da última mensagem de trás para frente. Sem mensagens, mostre só `Nenhuma mensagem`.",
    ],
    "modelo_saida": C('''
#1 | letras=15 | dígitos=4 | maiúsculas=2 | normal
#2 | letras=7 | dígitos=0 | maiúsculas=7 | GRITO
Caracteres mais comuns: s=4 e=3 r=3
Invertida: !ETNEGRU
'''),
    "inicial": C('''
# Projeto 14: Analisador de mensagens
# Mapa 5Qs
# ENTRADA: mensagens até fim
# FAZER: contar letras, dígitos e maiúsculas; achar os caracteres mais comuns
# RESTRIÇÕES: GRITO quando mais da metade das letras é maiúscula
# RESULTADO: as linhas do LEIAME.md
# PASSOS:
# 1. while True: ler; fim -> break; guarde as mensagens numa lista
# 2. para cada uma: percorra os caracteres com isalpha, isdigit e isupper
# 3. print(f"#{n}", f"letras={...}", ..., sep=" | ")
# 4. conte as letras (minúsculas) num dicionário e ordene com key=lambda p: (-p[1], p[0])
# 5. mensagens[-1][::-1]

'''),
    "solucao": C('''
mensagens = []
while True:
    msg = input("Mensagem (ou fim)? ")
    if msg == "fim":
        break
    mensagens.append(msg)

if len(mensagens) == 0:
    print("Nenhuma mensagem")
else:
    contagem = {}
    for n, msg in enumerate(mensagens, 1):
        letras = digitos = maiusculas = 0
        for c in msg:
            if c.isalpha():
                letras += 1
                contagem[c.lower()] = contagem.get(c.lower(), 0) + 1
                if c.isupper():
                    maiusculas += 1
            elif c.isdigit():
                digitos += 1
        tom = "GRITO" if letras > 0 and maiusculas > letras / 2 else "normal"
        print(f"#{n}", f"letras={letras}", f"dígitos={digitos}", f"maiúsculas={maiusculas}", tom, sep=" | ")
    top = sorted(contagem.items(), key=lambda p: (-p[1], p[0]))[:3]
    print("Caracteres mais comuns:", " ".join(f"{c}={q}" for c, q in top))
    print("Invertida:", mensagens[-1][::-1])
'''),
    "casos": [
        {"entradas": ["Sensor S12 parou as 10h", "URGENTE!", "fim"],
         "esperado": ["#1 | letras=15 | dígitos=4 | maiúsculas=2 | normal", "#2 | letras=7 | dígitos=0 | maiúsculas=7 | GRITO",
                      "Caracteres mais comuns: s=4 e=3 r=3", "Invertida: !ETNEGRU"]},
        {"entradas": ["fim"], "esperado": ["Nenhuma mensagem"]},
    ],
}

MINI = [
    M("m14-1", 14, 1, "Conversor de bases", "O conversor que todo técnico de rede e de sensores usa: decimal, binário, octal e hexa nos dois sentidos.", "14.3", E(
        "Leia linhas até `fim`. Se a linha começar com `0b`, `0o` ou `0x`, converta para decimal (`0xff = 255`); se for um número decimal, mostre as três bases (`255 = 0b11111111 = 0o377 = 0xff`). Qualquer outra coisa: `Não entendi: abc`.",
        [(["0xff", "255", "0b101", "abc", "fim"], "0xff = 255\n255 = 0b11111111 = 0o377 = 0xff\n0b101 = 5\nNão entendi: abc"),
         (["0o17", "fim"], "0o17 = 15")],
        ["int(texto, 0) entende os prefixos sozinho: int(\"0xff\", 0) é 255.",
         "Use try/except ValueError para o \"Não entendi\"."],
        '''
while True:
    t = input("Número (ou fim)? ")
    if t == "fim":
        break
    try:
        if t[:2] in ("0b", "0o", "0x"):
            print(f"{t} = {int(t, 0)}")
        else:
            n = int(t)
            print(f"{n} = {bin(n)} = {oct(n)} = {hex(n)}")
    except ValueError:
        print("Não entendi:", t)
''', deve=[r"bin\(", r"hex\("])),
    M("m14-2", 14, 2, "Permissões com bits", "Guardar várias permissões num número só, como sistemas e sensores fazem.", "14.5", E(
        "As permissões são `LER = 1`, `ESCREVER = 2` e `ADMIN = 4`. O usuário começa com 0. Leia comandos até `fim`: `dar ler` liga o bit (com `|`), `tirar ler` desliga (com `& ~`) e `ver` mostra `Permissões: ler, escrever (3)` ou `Permissões: nenhuma (0)`.",
        [(["dar ler", "dar escrever", "ver", "tirar ler", "dar admin", "ver", "fim"], "Permissões: ler, escrever (3)\nPermissões: escrever, admin (6)"),
         (["ver", "fim"], "Permissões: nenhuma (0)")],
        ["Guarde {\"ler\": 1, \"escrever\": 2, \"admin\": 4}. Dar: perm = perm | valor. Tirar: perm = perm & ~valor.",
         "Para listar, percorra o dicionário e confira perm & valor."],
        '''
BITS = {"ler": 1, "escrever": 2, "admin": 4}
perm = 0
while True:
    linha = input("Comando (ou fim)? ")
    if linha == "fim":
        break
    partes = linha.split()
    if partes[0] == "dar":
        perm = perm | BITS[partes[1]]
    elif partes[0] == "tirar":
        perm = perm & ~BITS[partes[1]]
    elif partes[0] == "ver":
        ativas = [nome for nome, v in BITS.items() if perm & v]
        texto = ", ".join(ativas) if ativas else "nenhuma"
        print(f"Permissões: {texto} ({perm})")
''', deve=[r"\|", r"&\s*~"])),
    M("m14-3", 14, 3, "Cifra de César", "A criptografia mais antiga da história, feita com ord e chr.", "14.9", E(
        "Pergunte um deslocamento (inteiro) e uma mensagem. Troque cada letra **minúscula sem acento** (de `a` a `z`) pela que está n posições depois, voltando ao `a` depois do `z`; o resto fica igual. Mostre `Cifrada: ...` e, desfazendo com o deslocamento negativo, `Original: ...`.",
        [(["3", "ataque as 10h!"], "Cifrada: dwdtxh dv 10k!\nOriginal: ataque as 10h!"), (["1", "xyz"], "Cifrada: yza\nOriginal: xyz")],
        ["Para uma letra c: chr((ord(c) - ord(\"a\") + n) % 26 + ord(\"a\")).",
         "Escreva cifrar(texto, n) e use cifrar(cifrada, -n) para voltar."],
        '''
def cifrar(texto, n):
    saida = ""
    for c in texto:
        if "a" <= c <= "z":
            saida += chr((ord(c) - ord("a") + n) % 26 + ord("a"))
        else:
            saida += c
    return saida

n = int(input("Deslocamento? "))
msg = input("Mensagem? ")
cifrada = cifrar(msg, n)
print("Cifrada:", cifrada)
print("Original:", cifrar(cifrada, -n))
''', deve=[r"ord\(", r"chr\("])),
]

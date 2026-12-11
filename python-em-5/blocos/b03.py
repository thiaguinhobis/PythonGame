# Bloco 3: Números. Operadores, ordem das contas, +=, round/abs, min/max, math.
from base import C, E, M, P

BLOCO = {"id": 3, "titulo": "Números",
         "resumo": "Contas, divisão inteira e resto, potência, ordem das operações, arredondar e o módulo math."}

DEGRAUS = [
    {
        "id": "3.1", "bloco": 3, "titulo": "Contas básicas",
        "termos": ["operator", "division", "float"],
        "video": [(1, 2913, "Arithmetic Operations")],
        "cartao": "O Python faz contas: `+` soma, `-` subtrai, `*` multiplica e `/` divide. !!A divisão sempre dá float!!: `10 / 2` mostra 5.0. ==Guarde o resultado numa variável== para usar depois: `total = 350 * 30`.",
        "exemplo": C('''
litros_dia = 350
dias = 30
print(litros_dia * dias)
print(litros_dia / 2)
'''),
        "prever": P('''
print(9 - 4)
print(10 / 4)
''', ["5\n2.5", "5\n2", "5.0\n2.5", "Dá erro"], 0,
            "9 - 4 é 5 (inteiro menos inteiro dá inteiro). ==A divisão sempre devolve float==: 2.5."),
        "investigar": P('''
print(8 / 2)
''', ["4", "4.0", "8/2", "Dá erro"], 1,
            "Mesmo quando a divisão é exata, `/` devolve float: **4.0**, com ponto."),
        "exercicio": E("Um sensor mede 45 litros por hora. Pergunte quantas horas ele ficou ligado (número inteiro) e mostre `Litros: 360` (para 8 horas).",
                       [(["8"], "Litros: 360"), (["3"], "Litros: 135")],
                       ["Converta o que foi digitado com int() antes de fazer a conta.",
                        "Multiplique 45 pelas horas e mostre com print(\"Litros:\", ...)."],
                       '''
horas = int(input("Horas ligado? "))
print("Litros:", 45 * horas)
''', inicial="# o sensor mede 45 litros por hora", deve=[r"\*"]),
        "desafio": E("A água custa R$ 12.50 por metro cúbico. Pergunte o consumo em m³ (pode ter ponto) e mostre `Valor: R$ 125.00` (para 10 m³), com 2 casas.",
                     [(["10"], "Valor: R$ 125.00"), (["3.2"], "Valor: R$ 40.00")],
                     ["O consumo pode ter ponto: use float().", "Faça a conta dentro da f-string: {consumo * 12.50:.2f}."],
                     '''
consumo = float(input("Consumo em m³? "))
print(f"Valor: R$ {consumo * 12.50:.2f}")
'''),
    },
    {
        "id": "3.2", "bloco": 3, "titulo": "Divisão inteira e resto",
        "termos": ["floor division", "modulo", "remainder"],
        "video": [(1, 2913, "Arithmetic Operations")],
        "cartao": "`//` faz a ==divisão inteira== (joga fora a parte decimal) e `%` dá o ==resto== da divisão: `17 // 5` é 3 e `17 % 5` é 2. **Ótimos para converter unidades**: 135 minutos são `135 // 60` horas e `135 % 60` minutos. Resto de dividir por 2: 0 é par, 1 é ímpar.",
        "exemplo": C('''
minutos = 135
print(minutos // 60, "h")
print(minutos % 60, "min")
'''),
        "prever": P('''
print(20 // 6)
print(20 % 6)
''', ["3\n2", "3.33\n2", "2\n3", "3\n0"], 0,
            "6 cabe **3 vezes** em 20 (18) e ==sobram 2==. `//` dá o 3; `%` dá o 2."),
        "investigar": P('''
print(7 % 2, 8 % 2)
''', ["1 0", "0 1", "3.5 4", "1 1"], 0,
            "7 dividido por 2 sobra 1 (ímpar); 8 dividido por 2 sobra 0 (par). ==Resto 0 = divisão exata.=="),
        "exercicio": E("Os sensores vão em caixas de 6. Pergunte a quantidade de sensores e mostre quantas caixas ficam completas e quantos sobram: `Caixas: 3` e `Sobram: 2` (para 20).",
                       [(["20"], "Caixas: 3\nSobram: 2"), (["12"], "Caixas: 2\nSobram: 0")],
                       ["Caixas completas é a divisão inteira por 6; o que sobra é o resto.",
                        "Use sensores // 6 e sensores % 6, cada um no seu print."],
                       '''
sensores = int(input("Sensores? "))
print("Caixas:", sensores // 6)
print("Sobram:", sensores % 6)
''', inicial="sensores = int(input(\"Sensores? \"))", deve=[r"//", r"%"]),
        "desafio": E("Pergunte um tempo em segundos e mostre no formato `2 min e 5 s` (para 125).",
                     [(["125"], "2 min e 5 s"), (["59"], "0 min e 59 s")],
                     ["Um minuto tem 60 segundos: divisão inteira por 60 e resto da divisão por 60.",
                      "Numa f-string: f\"{s // 60} min e {s % 60} s\"."],
                     '''
s = int(input("Segundos? "))
print(f"{s // 60} min e {s % 60} s")
''', deve=[r"//", r"%"]),
    },
    {
        "id": "3.3", "bloco": 3, "titulo": "Potência e ordem das contas",
        "termos": ["power", "precedence", "parentheses"],
        "video": [(1, 3093, "Operator Precedence")],
        "cartao": "`**` é potência: `2 ** 3` é 8. O Python segue a ==ordem da matemática==: primeiro `**`, depois `*`, `/`, `//` e `%`, e por último `+` e `-`. **Parênteses vêm antes de tudo**: `(2 + 3) * 4` é 20. !!Na dúvida, use parênteses!!.",
        "exemplo": C('''
print(2 + 3 * 4)
print((2 + 3) * 4)
print(10 ** 2)
'''),
        "prever": P('''
print(1 + 2 * 3)
''', ["9", "7", "6", "123"], 1,
            "A multiplicação vem antes: 2 * 3 = 6, depois 1 + 6 = **7**. Para dar 9, seria `(1 + 2) * 3`."),
        "investigar": P('''
print(2 * 3 ** 2)
''', ["36", "18", "12", "Dá erro"], 1,
            "A potência vem antes da multiplicação: `3 ** 2` = 9, depois `2 * 9` = **18**."),
        "exercicio": E("Pergunte 3 leituras inteiras e mostre a média com 1 casa: `Média: 20.0` (para 10, 20 e 30). A média é a soma dividida por 3.",
                       [(["10", "20", "30"], "Média: 20.0"), (["1", "2", "2"], "Média: 1.7")],
                       ["Sem parênteses, só a última leitura seria dividida por 3.",
                        "Some entre parênteses e depois divida: (a + b + c) / 3, mostrando com :.1f."],
                       '''
a = int(input("Leitura 1? "))
b = int(input("Leitura 2? "))
c = int(input("Leitura 3? "))
print(f"Média: {(a + b + c) / 3:.1f}")
''', deve=[r"\(.*\+.*\)\s*/\s*3"]),
        "desafio": E("Pergunte o raio de um reservatório redondo, em metros, e mostre `Área: 28.26 m²` (para 3), com 2 casas. Use 3.14 como pi e `**` para o raio ao quadrado.",
                     [(["3"], "Área: 28.26 m²"), (["10"], "Área: 314.00 m²")],
                     ["A área do círculo é pi vezes o raio ao quadrado.", "`3.14 * raio ** 2` (a potência acontece primeiro)."],
                     '''
raio = float(input("Raio em metros? "))
print(f"Área: {3.14 * raio ** 2:.2f} m²")
''', deve=[r"\*\*"]),
    },
    {
        "id": "3.4", "bloco": 3, "titulo": "Somar aos poucos: +=",
        "termos": ["augmented assignment", "accumulate", "update"],
        "video": [(1, 2913, "Arithmetic Operations")],
        "cartao": "`total += 50` é o mesmo que `total = total + 50`: ==pega o valor atual e soma==. Também existem `-=`, `*=` e `/=`. **Muito usado para acumular aos poucos**, como um hidrômetro que vai somando a água que passa.",
        "exemplo": C('''
total = 0
total += 120
total += 85
print(total)
'''),
        "prever": P('''
x = 10
x -= 3
x *= 2
print(x)
''', ["14", "4", "17", "10"], 0,
            "Linha por linha: x começa em 10, `-= 3` deixa 7, `*= 2` deixa **14**."),
        "investigar": P(None, [
            "Soma 5 ao valor que estoque já tinha",
            "Troca o valor de estoque por 5",
            "Compara estoque com 5",
            "Dá erro se estoque não valer 5"], 0,
            "`estoque += 5` é `estoque = estoque + 5`: ==o novo valor depende do antigo==. Por isso a variável precisa existir antes.",
            confere=False, pergunta="O que a linha `estoque += 5` faz?"),
        "exercicio": E("O estoque começa com 40 sensores. Pergunte quantos chegaram e quantos saíram (inteiros) e mostre `Estoque: 45` (chegaram 10, saíram 5). Use `+=` e `-=`.",
                       [(["10", "5"], "Estoque: 45"), (["0", "40"], "Estoque: 0")],
                       ["Leia os dois números com int(input()) e atualize a variável estoque.",
                        "estoque += chegaram, depois estoque -= sairam, e por fim o print."],
                       '''
estoque = 40
chegaram = int(input("Chegaram? "))
sairam = int(input("Saíram? "))
estoque += chegaram
estoque -= sairam
print("Estoque:", estoque)
''', inicial="estoque = 40", deve=[r"\+=", r"-="]),
        "desafio": E("Uma tarifa de R$ 80.00 sobe 10% (multiplique por 1.1) e depois ganha R$ 5.00 de desconto. Mostre `Tarifa: R$ 83.00` usando `*=` e `-=`.",
                     [([], "Tarifa: R$ 83.00")],
                     ["Comece com tarifa = 80.00 e atualize a mesma variável duas vezes.",
                      "tarifa *= 1.1, depois tarifa -= 5, e mostre com :.2f."],
                     '''
tarifa = 80.00
tarifa *= 1.1
tarifa -= 5
print(f"Tarifa: R$ {tarifa:.2f}")
''', inicial="tarifa = 80.00", deve=[r"\*=", r"-="]),
    },
    {
        "id": "3.5", "bloco": 3, "titulo": "Arredondar: round() e abs()",
        "termos": ["round", "absolute value", "built-in function"],
        "video": [(1, 3304, "Math Functions")],
        "cartao": "`round(3.14159, 2)` arredonda para 3.14 (o segundo número é a quantidade de casas). `round(2.7)` dá 3. `abs(-5)` dá ==a distância até o zero==: 5. !!O round muda o número!!; o `:.2f` da f-string só muda como ele aparece.",
        "exemplo": C('''
leitura = 12.3456
print(round(leitura, 1))
print(round(leitura))
print(abs(-8))
'''),
        "prever": P('''
print(round(7.86, 1))
print(abs(-2.5))
''', ["7.9\n2.5", "7.8\n-2.5", "8\n2.5", "7.86\n2.5"], 0,
            "Com 1 casa, 7.86 vira **7.9** (arredonda para cima). `abs` tira o sinal: 2.5."),
        "investigar": P('''
print(abs(100 - 130))
''', ["30", "-30", "230", "Dá erro"], 0,
            "100 - 130 é -30, e `abs` tira o sinal: **30**. ==abs é ótimo para medir diferença sem se importar com quem é maior.=="),
        "exercicio": E("Pergunte a leitura esperada e a medida (podem ter ponto) e mostre a diferença sem sinal, arredondada a 1 casa: `Diferença: 2.5` (para 100 e 97.53).",
                       [(["100", "97.53"], "Diferença: 2.5"), (["50", "52.04"], "Diferença: 2.0")],
                       ["Diferença sem sinal é abs(a - b). Depois arredonde com round(..., 1).",
                        "print(\"Diferença:\", round(abs(esperada - medida), 1))"],
                       '''
esperada = float(input("Esperada? "))
medida = float(input("Medida? "))
print("Diferença:", round(abs(esperada - medida), 1))
''', deve=[r"abs\(", r"round\("]),
        "desafio": E("Pergunte um valor em reais e a cotação do dólar (com ponto) e mostre `US$ 18.18` (para 100 e 5.5), arredondando com round() a 2 casas.",
                     [(["100", "5.5"], "US$ 18.18"), (["250", "4.8"], "US$ 52.08")],
                     ["Em dólares é o valor em reais dividido pela cotação.", "print(\"US$\", round(reais / cotacao, 2))"],
                     '''
reais = float(input("Reais? "))
cotacao = float(input("Cotação do dólar? "))
print("US$", round(reais / cotacao, 2))
''', deve=[r"round\("]),
    },
    {
        "id": "3.6", "bloco": 3, "titulo": "Maior e menor: max() e min()",
        "termos": ["maximum", "minimum", "argument"],
        "video": [(1, 3304, "Math Functions")],
        "cartao": "`max(12, 40, 7)` devolve o ==maior== (40) e `min(12, 40, 7)` o ==menor== (7). **Funcionam com quantos valores você quiser**, separados por vírgula. Com textos, comparam em ordem alfabética: `max(\"ana\", \"bia\")` é bia.",
        "exemplo": C('''
print(max(120, 85, 210))
print(min(120, 85, 210))
'''),
        "prever": P('''
print(max(3, 9, 9, 1))
print(min(-2, 0, 5))
''', ["9\n-2", "9\n0", "22\n3", "1\n5"], 0,
            "O maior é **9** (repetido não importa) e o menor é **-2**: negativo é menor que zero."),
        "investigar": P('''
print(max(4, 2.5) + min(4, 2.5))
''', ["6.5", "6", "4", "2.5"], 0,
            "max dá 4, min dá 2.5, e a soma é **6.5**. ==O resultado de uma função pode entrar direto numa conta.=="),
        "exercicio": E("Pergunte as leituras de 3 sensores (inteiros) e mostre `Maior: 40` e `Menor: 12` (para 40, 12 e 33).",
                       [(["40", "12", "33"], "Maior: 40\nMenor: 12"), (["5", "5", "9"], "Maior: 9\nMenor: 5")],
                       ["Leia as 3 leituras com int(input()).", "print(\"Maior:\", max(a, b, c)) e o mesmo com min."],
                       '''
a = int(input("Sensor 1? "))
b = int(input("Sensor 2? "))
c = int(input("Sensor 3? "))
print("Maior:", max(a, b, c))
print("Menor:", min(a, b, c))
''', deve=[r"max\(", r"min\("]),
        "desafio": E("Pergunte 4 temperaturas (podem ter ponto) e mostre a amplitude, que é a maior menos a menor, com 1 casa: `Amplitude: 7.5` (para 21.5, 18, 25.5 e 19).",
                     [(["21.5", "18", "25.5", "19"], "Amplitude: 7.5"), (["10", "10", "10", "12.4"], "Amplitude: 2.4")],
                     ["Calcule max(...) - min(...) com as 4 temperaturas.", "Mostre com f\"Amplitude: {valor:.1f}\"."],
                     '''
a = float(input("T1? "))
b = float(input("T2? "))
c = float(input("T3? "))
d = float(input("T4? "))
print(f"Amplitude: {max(a, b, c, d) - min(a, b, c, d):.1f}")
''', deve=[r"max\(", r"min\("]),
    },
    {
        "id": "3.7", "bloco": 3, "titulo": "O módulo math",
        "termos": ["module", "import", "square root"],
        "video": [(1, 3304, "Math Functions")],
        "cartao": "Algumas funções ficam guardadas em **módulos**. `import math` ==traz o módulo para o programa==, e aí você usa com ponto: `math.sqrt(16)` é a raiz quadrada (4.0), `math.ceil(2.1)` arredonda **para cima** (3), `math.floor(2.9)` **para baixo** (2) e `math.pi` vale 3.14159…",
        "exemplo": C('''
import math
print(math.sqrt(81))
print(math.ceil(4.2))
print(math.floor(4.8))
'''),
        "prever": P('''
import math
print(math.ceil(7.01))
print(math.floor(7.99))
''', ["8\n7", "7\n8", "7\n7", "8\n8"], 0,
            "`ceil` (teto) sempre sobe: **8**. `floor` (chão) sempre desce: **7**. Não importa se está perto."),
        "investigar": P(None, [
            "math.ceil(23 / 10)",
            "math.floor(23 / 10)",
            "round(23 / 10)",
            "23 // 10"], 0,
            "23 / 10 = 2.3 caminhões. Não dá para mandar 0.3 de caminhão: ==sobra também precisa de transporte==, então arredonda para cima: 3.",
            confere=False, pergunta="Cada caminhão leva 10 m³. Qual conta diz quantos caminhões levam 23 m³?"),
        "exercicio": E("Cada caixa leva 8 sensores. Pergunte quantos sensores serão enviados e mostre `Caixas: 3` (para 20), arredondando para cima.",
                       [(["20"], "Caixas: 3"), (["16"], "Caixas: 2")],
                       ["Divida os sensores por 8 e arredonde para cima.", "print(\"Caixas:\", math.ceil(sensores / 8)), com import math no topo."],
                       '''
import math
sensores = int(input("Sensores? "))
print("Caixas:", math.ceil(sensores / 8))
''', inicial="import math", deve=[r"math\.ceil"]),
        "desafio": E("Um terreno quadrado tem a área informada em m². Pergunte a área e mostre o lado com 1 casa: `Lado: 7.1 m` (para 50). O lado é a raiz quadrada da área.",
                     [(["50"], "Lado: 7.1 m"), (["144"], "Lado: 12.0 m")],
                     ["Raiz quadrada é math.sqrt().", "print(f\"Lado: {math.sqrt(area):.1f} m\")"],
                     '''
import math
area = float(input("Área em m²? "))
print(f"Lado: {math.sqrt(area):.1f} m")
''', deve=[r"math\.sqrt"]),
    },
    {
        "id": "3.8", "bloco": 3, "titulo": "Texto vezes número e o float que erra",
        "termos": ["repetition", "truncate", "floating point"],
        "video": [(1, 2913, "Arithmetic Operations")],
        "cartao": "`\"-\" * 20` ==repete o texto== 20 vezes. `int(7.9)` !!corta a parte decimal!! (vira 7, não arredonda). E o float às vezes erra na última casa: `0.1 + 0.2` dá 0.30000000000000004. **Para mostrar, formate** com `:.2f`; para dinheiro, conte em centavos.",
        "exemplo": C('''
print("=" * 15)
print(int(7.9))
print(0.1 + 0.2)
print(f"{0.1 + 0.2:.2f}")
'''),
        "prever": P('''
print("ab" * 3)
print(int(9.99))
''', ["ababab\n9", "ab3\n10", "ababab\n10", "Dá erro"], 0,
            "Texto vezes número repete: **ababab**. `int` corta, não arredonda: 9.99 vira **9**."),
        "investigar": P('''
print("5" * 2)
''', ["10", "55", "5 5", "Dá erro"], 1,
            "\"5\" tem aspas: é texto. ==Texto vezes número repete o texto==: **55**. Para dar 10, seria `5 * 2`."),
        "exercicio": E("Pergunte um título e mostre-o entre duas linhas de `=` do mesmo tamanho. Para `Junho`: `=====`, `Junho` e `=====`.",
                       [(["Junho"], "=====\nJunho\n====="), (["Relatório"], "=========\nRelatório\n=========")],
                       ["len(titulo) diz quantos caracteres o título tem.", "linha = \"=\" * len(titulo); depois mostre linha, titulo, linha."],
                       '''
titulo = input("Título? ")
linha = "=" * len(titulo)
print(linha)
print(titulo)
print(linha)
''', deve=[r"\*\s*len\("]),
        "desafio": E("Pergunte o valor de uma conta (com ponto) e o número de pessoas. Trabalhe em centavos (`round(valor * 100)`) e mostre `Cada um: R$ 33.33` e `Centavos que sobram: 1` (para 100 e 3).",
                     [(["100", "3"], "Cada um: R$ 33.33\nCentavos que sobram: 1"), (["10.50", "2"], "Cada um: R$ 5.25\nCentavos que sobram: 0")],
                     ["centavos = round(valor * 100). Divida os centavos com // e veja o resto com %.",
                      "cada = centavos // pessoas; mostre cada / 100 com :.2f e centavos % pessoas."],
                     '''
valor = float(input("Valor da conta? "))
pessoas = int(input("Pessoas? "))
centavos = round(valor * 100)
print(f"Cada um: R$ {centavos // pessoas / 100:.2f}")
print(f"Centavos que sobram: {centavos % pessoas}")
''', deve=[r"//", r"%"]),
    },
]

TESTE = [
    P('print(17 // 5, 17 % 5)', ["3 2", "3.4 2", "2 3", "3 0"], 0, "5 cabe 3 vezes em 17 e sobram 2.", conceito="3.2"),
    P('print(2 + 3 * 2 ** 2)', ["14", "100", "22", "50"], 0, "Primeiro `2 ** 2` = 4, depois `3 * 4` = 12, por fim `2 + 12`.", conceito="3.3"),
    P('x = 5\nx += 2\nx *= 3\nprint(x)', ["21", "11", "15", "17"], 0, "5 + 2 = 7, e 7 * 3 = 21.", conceito="3.4"),
    P('print(round(4.567, 1), abs(-3))', ["4.6 3", "4.5 3", "4.6 -3", "5 3"], 0, "Uma casa: 4.6. abs tira o sinal.", conceito="3.5"),
    P('import math\nprint(math.ceil(9.1) + math.floor(9.9))', ["19", "20", "18", "19.0"], 0, "ceil sobe para 10, floor desce para 9.", conceito="3.7"),
]

PROJETO = {
    "id": "p3", "bloco": 3, "pasta": "projeto-3-conta-agua", "arquivo": "conta_agua.py",
    "titulo": "Calculadora de conta de água",
    "resumo": "Calcula o consumo e o valor da conta a partir das leituras do hidrômetro, como no atendimento de verdade.",
    "conceitos": ["operadores", "ordem das contas", "f-string com casas decimais", "conversão de tipos"],
    "pedido": [
        "Pergunte, nesta ordem: leitura anterior (m³, inteiro), leitura atual (m³, inteiro), dias do período e tarifa por m³ (com ponto).",
        "Consumo = atual - anterior. Em litros = consumo * 1000.",
        "Média por dia = litros / dias, com 1 casa. Valor = consumo * tarifa, com 2 casas.",
        "Mostre exatamente as linhas abaixo.",
    ],
    "modelo_saida": C('''
=== CONTA DE ÁGUA ===
Consumo: 18 m³
Em litros: 18000
Média por dia: 600.0 litros
Valor: R$ 81.00
'''),
    "inicial": C('''
# Projeto 3: Calculadora de conta de água
# Mapa 5Qs
# ENTRADA: leitura anterior, leitura atual, dias, tarifa por m³
# FAZER: calcular consumo, litros, média diária e valor
# RESTRIÇÕES: média com 1 casa, valor com 2 casas
# RESULTADO: as 5 linhas do LEIAME.md
# PASSOS:
# 1. ler os 4 dados e converter (int para leituras e dias, float para tarifa)
# 2. consumo = atual - anterior; litros = consumo * 1000
# 3. média = litros / dias; valor = consumo * tarifa
# 4. mostrar com f-strings

'''),
    "solucao": C('''
anterior = int(input("Leitura anterior (m³)? "))
atual = int(input("Leitura atual (m³)? "))
dias = int(input("Dias do período? "))
tarifa = float(input("Tarifa por m³? "))
consumo = atual - anterior
litros = consumo * 1000
print("=== CONTA DE ÁGUA ===")
print(f"Consumo: {consumo} m³")
print(f"Em litros: {litros}")
print(f"Média por dia: {litros / dias:.1f} litros")
print(f"Valor: R$ {consumo * tarifa:.2f}")
'''),
    "casos": [
        {"entradas": ["1520", "1538", "30", "4.50"],
         "esperado": ["=== CONTA DE ÁGUA ===", "Consumo: 18 m³", "Em litros: 18000", "Média por dia: 600.0 litros", "Valor: R$ 81.00"]},
        {"entradas": ["300", "307", "31", "5.25"],
         "esperado": ["Consumo: 7 m³", "Em litros: 7000", "Média por dia: 225.8 litros", "Valor: R$ 36.75"]},
    ],
}

MINI = [
    M("m3-1", 3, 1, "Calculadora de conta de água", "Do hidrômetro para o valor da conta, em poucas linhas.", "3.4", E(
        "Pergunte a leitura anterior e a atual do hidrômetro (inteiros, em m³). O consumo é atual menos anterior e cada m³ custa R$ 4.50. Mostre:\n`Consumo: 12 m³`\n`Valor: R$ 54.00`",
        [(["1520", "1532"], "Consumo: 12 m³\nValor: R$ 54.00"), (["300", "300"], "Consumo: 0 m³\nValor: R$ 0.00")],
        ["Leia as duas leituras com int(input()) e calcule consumo = atual - anterior.",
         "O valor é consumo * 4.50; mostre com f\"Valor: R$ {valor:.2f}\"."],
        '''
anterior = int(input("Leitura anterior? "))
atual = int(input("Leitura atual? "))
consumo = atual - anterior
print(f"Consumo: {consumo} m³")
print(f"Valor: R$ {consumo * 4.50:.2f}")
''')),
    M("m3-2", 3, 2, "Conversor de real para dólar e euro", "O conversor que você usaria com clientes da América Latina.", "3.5", E(
        "Pergunte o valor em reais, a cotação do dólar e a do euro (com ponto). Mostre, com 2 casas:\n`Dólar: US$ 181.82`\n`Euro: € 166.67`\n(para 1000, 5.5 e 6)",
        [(["1000", "5.5", "6"], "Dólar: US$ 181.82\nEuro: € 166.67"), (["550", "5.5", "5"], "Dólar: US$ 100.00\nEuro: € 110.00")],
        ["Em cada moeda, divida os reais pela cotação.", "Use f-strings com :.2f, uma linha para cada moeda."],
        '''
reais = float(input("Reais? "))
dolar = float(input("Cotação do dólar? "))
euro = float(input("Cotação do euro? "))
print(f"Dólar: US$ {reais / dolar:.2f}")
print(f"Euro: € {reais / euro:.2f}")
''')),
    M("m3-3", 3, 3, "Relatório de vazamento", "Quanto vazou, por quanto tempo e quantos caminhões-pipa para repor.", "3.8", E(
        "Pergunte quantos litros vazam por minuto e por quantos minutos o vazamento durou (inteiros). Cada caminhão-pipa leva 1000 litros. Mostre:\n`Total: 1620 litros`\n`Duração: 2 h 15 min`\n`Caminhões: 2`\n(para 12 e 135; os caminhões arredondam para cima)",
        [(["12", "135"], "Total: 1620 litros\nDuração: 2 h 15 min\nCaminhões: 2"), (["5", "60"], "Total: 300 litros\nDuração: 1 h 0 min\nCaminhões: 1")],
        ["Total é litros por minuto vezes minutos. Horas e minutos saem de // 60 e % 60.",
         "Caminhões: math.ceil(total / 1000), com import math no topo."],
        '''
import math
por_minuto = int(input("Litros por minuto? "))
minutos = int(input("Minutos? "))
total = por_minuto * minutos
print(f"Total: {total} litros")
print(f"Duração: {minutos // 60} h {minutos % 60} min")
print(f"Caminhões: {math.ceil(total / 1000)}")
''', deve=[r"//", r"%", r"math\.ceil"])),
]

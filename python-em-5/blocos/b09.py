# Bloco 9: Erros e exceções. Ler o traceback, try/except, exceções específicas,
# else/finally, validar entrada, raise, assert e caça ao bug.
from base import C, E, M, P

BLOCO = {"id": 9, "titulo": "Erros e exceções",
         "resumo": "Programas que não quebram: entender o erro, tratar o que pode dar errado, recusar dados ruins e testar."}

DEGRAUS = [
    {
        "id": "9.1", "bloco": 9, "titulo": "Ler a mensagem de erro", "exemplo_erro": True,
        "termos": ["traceback", "exception", "ValueError"],
        "video": [(1, 10422, "Exceptions")],
        "cartao": "A mensagem de erro (o **traceback**) se lê ==de baixo para cima==: a última linha diz **o tipo e o motivo**, e logo acima vem a linha que quebrou. Os tipos mais comuns: `ValueError` (valor errado: `int(\"abc\")`), `TypeError` (tipos que não combinam: `\"a\" + 1`), `IndexError` (posição que não existe), `KeyError` (chave que não existe) e `ZeroDivisionError`.",
        "exemplo": C('''
leituras = [120, 95]
print(leituras[0])
print(leituras[5])
print("esta linha nunca roda")
'''),
        "prever": P('''
print(10 / 0)
''', ["Dá ZeroDivisionError", "0", "Dá ValueError", "10"], 0,
            "Dividir por zero não existe na matemática nem no Python: **ZeroDivisionError**.", erro="ZeroDivisionError"),
        "investigar": P('''
codigo = "12a"
print(int(codigo) + 1)
''', ["13", "Dá ValueError", "Dá TypeError", "12a1"], 1,
            "O tipo do dado está certo (é texto), mas ==o valor não vira número==: ValueError.", erro="ValueError"),
        "exercicio": E("O código no editor quebra com TypeError. Conserte para mostrar `Total: 15` (para 10 e 5).",
                       [(["10", "5"], "Total: 15"), (["7", "0"], "Total: 7")],
                       ["Texto + número não combina. A soma precisa ser feita antes, só com números.",
                        "print(\"Total:\", int(a) + int(b))"],
                       '''
a = input("Primeiro? ")
b = input("Segundo? ")
print("Total:", int(a) + int(b))
''', inicial='a = input("Primeiro? ")\nb = input("Segundo? ")\nprint("Total: " + int(a) + int(b))'),
        "desafio": E("O código no editor tem 2 erros, um de cada vez. Conserte para mostrar a média diária da AgroVale nos 30 dias da primeira posição: `Média: 10.67 m³/dia`.",
                     [([], "Média: 10.67 m³/dia")],
                     ["Rode, leia a última linha do erro e conserte. Depois rode de novo para achar o próximo.",
                      "A chave certa é \"AgroVale\" (V maiúsculo) e a primeira posição da lista é 0."],
                     '''
consumo = {"AgroVale": 320, "Rio Azul": 480}
dias = [30, 31]
print(f"Média: {consumo['AgroVale'] / dias[0]:.2f} m³/dia")
''', inicial='consumo = {"AgroVale": 320, "Rio Azul": 480}\ndias = [30, 31]\nprint(f"Média: {consumo[\'Agrovale\'] / dias[2]:.2f} m³/dia")'),
    },
    {
        "id": "9.2", "bloco": 9, "titulo": "try e except",
        "termos": ["try", "except", "handle"],
        "video": [(1, 10422, "Exceptions")],
        "cartao": "Coloque o código que pode falhar dentro de `try:` e diga o que fazer se falhar em `except TipoDoErro:`. ==Se der erro, o Python pula para o except e o programa continua==, em vez de quebrar. Se não der erro, o except é ignorado.",
        "exemplo": C('''
texto = "12a"
try:
    n = int(texto)
    print("Número:", n)
except ValueError:
    print("Isso não é um número inteiro")
print("O programa continua")
'''),
        "prever": P('''
try:
    print("A")
    x = 1 / 0
    print("B")
except ZeroDivisionError:
    print("C")
''', ["A\nC", "A\nB\nC", "C", "A\nB"], 0,
            "O erro acontece na segunda linha: ==o resto do try é pulado== (B não aparece) e o except roda."),
        "investigar": P('''
try:
    print(int("7") + 1)
except ValueError:
    print("erro")
''', ["8", "erro", "8\nerro", "71"], 0,
            "Sem erro, **o except nem roda**. Ele só entra em cena quando algo falha."),
        "exercicio": E("Pergunte a leitura do hidrômetro. Se for um número inteiro, mostre `Leitura: 120`; senão, mostre `Leitura inválida`, sem o programa quebrar.",
                       [(["120"], "Leitura: 120"), (["12O"], "Leitura inválida"), (["dez"], "Leitura inválida")],
                       ["Coloque o int(input()) dentro do try.", "except ValueError: print(\"Leitura inválida\")"],
                       '''
try:
    leitura = int(input("Leitura? "))
    print("Leitura:", leitura)
except ValueError:
    print("Leitura inválida")
''', deve=[r"try\s*:", r"except ValueError"]),
        "desafio": E("A lista `leituras` (textos vindos do sensor) está no editor. Some só os que viram número inteiro; para cada um que não vira, mostre `Ignorado: 12a`. No fim, `Soma: 225 (2 ignorados)`.",
                     [([], "Ignorado: 12a\nIgnorado: erro\nSoma: 225 (2 ignorados)")],
                     ["Um try dentro do for: cada item tem a sua chance.", "No except, mostre o item e some 1 num contador de ignorados."],
                     '''
leituras = ["120", "12a", "95", "erro", "10"]
soma = 0
ignorados = 0
for texto in leituras:
    try:
        soma += int(texto)
    except ValueError:
        print("Ignorado:", texto)
        ignorados += 1
print(f"Soma: {soma} ({ignorados} ignorados)")
''', inicial='leituras = ["120", "12a", "95", "erro", "10"]', deve=[r"try\s*:"]),
    },
    {
        "id": "9.3", "bloco": 9, "titulo": "O erro certo e o `as e`",
        "termos": ["specific exception", "as", "message"],
        "video": [(1, 10422, "Exceptions")],
        "cartao": "Capture ==o tipo de erro que você espera==, com um except para cada: `except ValueError:` e depois `except ZeroDivisionError:`. Ou junte: `except (ValueError, KeyError):`. Com `except ValueError as e:`, a variável `e` guarda o erro, e `print(e)` mostra a mensagem. !!Um except que pega tudo esconde bugs!!: seja específico.",
        "exemplo": C('''
for texto in ["10", "abc", "0"]:
    try:
        print(100 / int(texto))
    except ValueError:
        print("Não é número:", texto)
    except ZeroDivisionError:
        print("Não dá para dividir por zero")
'''),
        "prever": P('''
try:
    x = int("7") + "1"
except ValueError:
    print("valor")
except TypeError:
    print("tipo")
''', ["tipo", "valor", "valor\ntipo", "71"], 0,
            "O int(\"7\") funciona. O problema é **7 + \"1\"**: número com texto é TypeError."),
        "investigar": P('''
d = {"a": 1}
try:
    print(d["b"])
except (KeyError, IndexError):
    print("não achei")
''', ["não achei", "Dá KeyError", "1", "None"], 0,
            "Com parênteses, ==um except só cobre vários tipos==. KeyError está na lista."),
        "exercicio": E("A lista `sensores` está no editor. Pergunte uma posição e mostre o sensor. Se a posição não existir, `Posição inválida`; se não for número, `Digite um número`.",
                       [(["1"], "S2"), (["9"], "Posição inválida"), (["x"], "Digite um número")],
                       ["Dois except: um para IndexError e um para ValueError.", "O try envolve o int(input()) e o print(sensores[pos])."],
                       '''
sensores = ["S1", "S2", "S3"]
try:
    pos = int(input("Posição? "))
    print(sensores[pos])
except IndexError:
    print("Posição inválida")
except ValueError:
    print("Digite um número")
''', inicial='sensores = ["S1", "S2", "S3"]', deve=[r"except IndexError", r"except ValueError"]),
        "desafio": E("O `estoque` está no editor. Pergunte `item quantidade` (ex.: `cabo 3`) e mostre `Sobram 9 cabo`. Trate: item que não existe (`Item não existe`), quantidade que não é número (`Quantidade inválida`) e linha sem as duas partes (`Use: item quantidade`).",
                     [(["cabo 3"], "Sobram 9 cabo"), (["bomba 1"], "Item não existe"), (["cabo x"], "Quantidade inválida"), (["cabo"], "Use: item quantidade")],
                     ["partes[1] numa linha com uma palavra só dá IndexError; estoque[\"bomba\"] dá KeyError; int(\"x\") dá ValueError.",
                      "Um try com os três passos e três except, um para cada tipo."],
                     '''
estoque = {"sensor": 5, "cabo": 12}
partes = input("Item e quantidade? ").split()
try:
    item = partes[0]
    qtd = int(partes[1])
    print(f"Sobram {estoque[item] - qtd} {item}")
except IndexError:
    print("Use: item quantidade")
except KeyError:
    print("Item não existe")
except ValueError:
    print("Quantidade inválida")
''', inicial='estoque = {"sensor": 5, "cabo": 12}', deve=[r"except KeyError"]),
    },
    {
        "id": "9.4", "bloco": 9, "titulo": "else e finally",
        "termos": ["else", "finally", "cleanup"],
        "video": [],
        "cartao": "Depois dos except, dois blocos opcionais. `else:` roda **só se o try não deu erro**: é o caminho feliz. `finally:` roda ==sempre, com erro ou sem==: serve para fechar uma conexão, salvar um log, encerrar o atendimento.",
        "exemplo": C('''
for texto in ["8", "oito"]:
    try:
        n = int(texto)
    except ValueError:
        print(texto, "→ inválido")
    else:
        print(texto, "→ dobro:", n * 2)
    finally:
        print("conferido")
'''),
        "prever": P('''
try:
    print(1)
except ValueError:
    print(2)
else:
    print(3)
finally:
    print(4)
''', ["1\n3\n4", "1\n2\n3\n4", "1\n4", "1\n3"], 0,
            "Sem erro: o except é pulado, ==o else roda e o finally também=="),
        "investigar": P('''
try:
    print("a")
    x = 1 / 0
finally:
    print("b")
''', ["a, b e depois ZeroDivisionError", "a e depois ZeroDivisionError", "a\nb", "Só ZeroDivisionError"], 0,
            "Não há except, então o erro não é tratado. Mas **o finally roda antes de o programa parar**.", erro="ZeroDivisionError"),
        "exercicio": E("Pergunte a leitura (inteiro). Se for inválida, `Leitura inválida`; se for válida, `Leitura registrada: 120` (no else). Sempre, no fim, `Fim do atendimento` (no finally).",
                       [(["120"], "Leitura registrada: 120\nFim do atendimento"), (["abc"], "Leitura inválida\nFim do atendimento")],
                       ["No try fica só o que pode falhar: o int(input()).", "else: mostra a leitura; finally: mostra o fim."],
                       '''
try:
    leitura = int(input("Leitura? "))
except ValueError:
    print("Leitura inválida")
else:
    print("Leitura registrada:", leitura)
finally:
    print("Fim do atendimento")
''', deve=[r"else\s*:", r"finally\s*:"]),
        "desafio": E("Pergunte litros e horas (decimais) e mostre `Vazão: 12.5 L/h`. Trate `Erro: digite números` e `Erro: horas não pode ser zero`. Sempre mostre `Registro salvo no log`.",
                     [(["25", "2"], "Vazão: 12.5 L/h\nRegistro salvo no log"), (["25", "0"], "Erro: horas não pode ser zero\nRegistro salvo no log"),
                      (["vinte", "2"], "Erro: digite números\nRegistro salvo no log")],
                     ["try com os dois float(input()) e a divisão; except ValueError e except ZeroDivisionError.", "else mostra a vazão; finally mostra o log."],
                     '''
try:
    litros = float(input("Litros? "))
    horas = float(input("Horas? "))
    vazao = litros / horas
except ValueError:
    print("Erro: digite números")
except ZeroDivisionError:
    print("Erro: horas não pode ser zero")
else:
    print(f"Vazão: {vazao} L/h")
finally:
    print("Registro salvo no log")
''', deve=[r"finally\s*:"]),
    },
    {
        "id": "9.5", "bloco": 9, "titulo": "Perguntar até vir certo",
        "termos": ["input validation", "retry", "loop"],
        "video": [],
        "cartao": "O padrão para entrada do usuário: `while True:` com um try dentro. Se a conversão funcionar, `break`; se não, o except avisa e ==o laço pergunta de novo==. **O break fica dentro do try, depois da conversão**: só chega nele quem digitou certo. Regras extras (faixa, positivo) entram com if.",
        "exemplo": C('''
while True:
    try:
        idade = int(input("Idade? "))
        break
    except ValueError:
        print("Digite um número inteiro")
print("Ok:", idade)
'''),
        "exemplo_entradas": ["vinte", "20"],
        "prever": P('''
while True:
    try:
        n = int(input())
        break
    except ValueError:
        print("de novo")
print(n * 2)
''', ["de novo\nde novo\n8", "de novo\n8", "8", "de novo\nde novo"], 0,
            "a e b falham: duas voltas com \"de novo\". O 4 converte, ==o break sai do laço== e mostra 8.", entradas=["a", "b", "4"]),
        "investigar": P(None, [
            "Porque só chega no break quem passou pelo int() sem erro",
            "Porque o break só funciona dentro de try",
            "Para o except rodar depois",
            "Tanto faz: fora do try daria o mesmo"], 0,
            "Se o int() falhar, ==o Python pula direto para o except== e o break nunca é alcançado: o laço continua.",
            confere=False, pergunta="Por que o `break` fica dentro do `try`, logo depois do `int(input())`?"),
        "exercicio": E("Pergunte uma leitura até ela ser um inteiro entre 0 e 1000. Mensagens: `Digite um número inteiro` e `Fora da faixa (0 a 1000)`. No fim, `Leitura aceita: 250`.",
                       [(["abc", "5000", "250"], "Digite um número inteiro\nFora da faixa (0 a 1000)\nLeitura aceita: 250"), (["0"], "Leitura aceita: 0")],
                       ["Depois do int(), um if confere a faixa: se estiver certa, break; senão, a mensagem de faixa.",
                        "if 0 <= leitura <= 1000: break"],
                       '''
while True:
    try:
        leitura = int(input("Leitura? "))
        if 0 <= leitura <= 1000:
            break
        print("Fora da faixa (0 a 1000)")
    except ValueError:
        print("Digite um número inteiro")
print("Leitura aceita:", leitura)
''', deve=[r"while True", r"try\s*:"]),
        "desafio": E("Pergunte 3 leituras decimais. Cada uma é perguntada de novo até ser válida, com a mensagem `Inválido, digite de novo`. No fim, `Média: 12.50`. (Dica de vida real: `12,5` com vírgula não vira float.)",
                     [(["10", "12,5", "12.5", "x", "15"], "Inválido, digite de novo\nInválido, digite de novo\nMédia: 12.50"), (["1", "2", "3"], "Média: 2.00")],
                     ["Um for de 3 voltas; dentro dele, o while True com try.", "Some cada leitura válida e divida por 3 no fim."],
                     '''
soma = 0
for i in range(3):
    while True:
        try:
            soma += float(input(f"Leitura {i + 1}? "))
            break
        except ValueError:
            print("Inválido, digite de novo")
print(f"Média: {soma / 3:.2f}")
''', deve=[r"while True", r"try\s*:"]),
    },
    {
        "id": "9.6", "bloco": 9, "titulo": "raise: recusar dados ruins",
        "termos": ["raise", "validation", "guard"],
        "video": [],
        "cartao": "Você também pode **lançar** um erro: `raise ValueError(\"leitura negativa\")`. Use dentro de funções para ==recusar dados que não fazem sentido==; quem chamou decide o que fazer, com try. A mensagem que você escreveu aparece em `print(e)`. É melhor parar cedo do que gravar um dado errado.",
        "exemplo": C('''
def registrar(leitura):
    if leitura < 0:
        raise ValueError("leitura negativa não existe")
    return f"Registrado: {leitura}"

for valor in [120, -5]:
    try:
        print(registrar(valor))
    except ValueError as e:
        print("Recusado:", e)
'''),
        "prever": P('''
def f(x):
    if x > 10:
        raise ValueError("grande demais")
    return x

try:
    print(f(3))
    print(f(30))
    print(f(1))
except ValueError as e:
    print(e)
''', ["3\ngrande demais", "3\ngrande demais\n1", "3\n30\n1", "grande demais"], 0,
            "f(30) lança o erro: ==o resto do try é pulado==, então f(1) nunca roda."),
        "investigar": P('''
def carregar(dados):
    if len(dados) == 0:
        raise ValueError("sem dados")
    return dados[0]

print(carregar([]))
''', ["Dá ValueError: sem dados", "None", "Dá IndexError", "[]"], 0,
            "Sem try em volta, o erro que você lançou ==para o programa==, com a sua mensagem.", erro="ValueError"),
        "exercicio": E("Escreva `validar_codigo(codigo)`: se o código não tiver 6 caracteres, lance `ValueError(\"código precisa ter 6 caracteres\")`; senão, devolva o código em maiúsculas. Pergunte um código e mostre `Código: AB1234` ou `Erro: código precisa ter 6 caracteres`.",
                       [(["ab1234"], "Código: AB1234"), (["ab12"], "Erro: código precisa ter 6 caracteres")],
                       ["Dentro da função: if len(codigo) != 6: raise ValueError(\"...\").", "Fora: try: print(\"Código:\", validar_codigo(...)) except ValueError as e: print(\"Erro:\", e)."],
                       '''
def validar_codigo(codigo):
    if len(codigo) != 6:
        raise ValueError("código precisa ter 6 caracteres")
    return codigo.upper()

try:
    print("Código:", validar_codigo(input("Código? ")))
except ValueError as e:
    print("Erro:", e)
''', deve=[r"raise ValueError", r"def validar_codigo"]),
        "desafio": E("Escreva `usar_creditos(saldo, valor)`, que devolve o saldo novo. Lance `ValueError` com `valor precisa ser positivo` (valor 0 ou menos) ou `saldo insuficiente` (valor maior que o saldo). Pergunte saldo e valor (inteiros) e mostre `Novo saldo: 70` ou `Erro: saldo insuficiente`.",
                     [(["100", "30"], "Novo saldo: 70"), (["100", "130"], "Erro: saldo insuficiente"), (["100", "0"], "Erro: valor precisa ser positivo")],
                     ["Dois if com raise antes do return saldo - valor.", "Chame a função dentro do try e mostre o erro com as e."],
                     '''
def usar_creditos(saldo, valor):
    if valor <= 0:
        raise ValueError("valor precisa ser positivo")
    if valor > saldo:
        raise ValueError("saldo insuficiente")
    return saldo - valor

saldo = int(input("Saldo? "))
valor = int(input("Valor? "))
try:
    print("Novo saldo:", usar_creditos(saldo, valor))
except ValueError as e:
    print("Erro:", e)
''', deve=[r"raise ValueError"]),
    },
    {
        "id": "9.7", "bloco": 9, "titulo": "assert: testes simples",
        "termos": ["assert", "test", "AssertionError"],
        "video": [],
        "cartao": "`assert condição, \"mensagem\"` ==para o programa com AssertionError se a condição for falsa==; se for verdadeira, não faz nada. Uso principal: **testar suas funções** com casos que você sabe a resposta, como `assert dobro(3) == 6`. Se nada aparecer, passou. É a ideia por trás do pytest. !!Não use assert para conferir o que o usuário digita!!: para isso há if e raise.",
        "exemplo": C('''
def media(valores):
    return sum(valores) / len(valores)

assert media([10, 20]) == 15
assert media([5]) == 5
print("Todos os testes passaram")
'''),
        "prever": P('''
assert 2 + 2 == 5, "conta errada"
print("ok")
''', ["Dá AssertionError: conta errada", "ok", "False", "Dá ValueError"], 0,
            "A condição é falsa: o assert ==para o programa== com a sua mensagem, e o print nunca roda.", erro="AssertionError"),
        "investigar": P('''
def maior(a, b):
    if a > b:
        return a
    return b

assert maior(3, 1) == 3
assert maior(1, 3) == 3
assert maior(2, 2) == 2
print("ok")
''', ["ok", "Dá AssertionError", "3", "Nada aparece"], 0,
            "Os três asserts são verdadeiros, ==então ficam em silêncio==, e o print roda. **Testar o empate** (2, 2) é um bom hábito."),
        "exercicio": E("A função `com_desconto` no editor tem um bug, e os testes pegam. Conserte **a função** (não os asserts) para mostrar `Testes ok`.",
                       [([], "Testes ok")],
                       ["Desconto de 10% em 100 é 10 reais: o pct é porcentagem, não reais.", "return valor - valor * pct / 100"],
                       '''
def com_desconto(valor, pct):
    return valor - valor * pct / 100

assert com_desconto(100, 10) == 90
assert com_desconto(200, 10) == 180
assert com_desconto(50, 0) == 50
print("Testes ok")
''', inicial='def com_desconto(valor, pct):\n    return valor - pct\n\nassert com_desconto(100, 10) == 90\nassert com_desconto(200, 10) == 180\nassert com_desconto(50, 0) == 50\nprint("Testes ok")',
                       deve=[r"assert com_desconto\(100, 10\) == 90", r"assert com_desconto\(200, 10\) == 180", r"assert com_desconto\(50, 0\) == 50"]),
        "desafio": E("Escreva `classificar(litros)`, que devolve `baixo` (menos de 100), `normal` (100 a 500) ou `alto` (mais de 500). Escreva **pelo menos 4 asserts**, incluindo os limites 100 e 500, e no fim mostre `Testes ok`.",
                     [([], "Testes ok")],
                     ["Os limites são onde os bugs moram: teste 99, 100, 500 e 501.", "`assert classificar(100) == \"normal\"`"],
                     '''
def classificar(litros):
    if litros < 100:
        return "baixo"
    elif litros <= 500:
        return "normal"
    return "alto"

assert classificar(99) == "baixo"
assert classificar(100) == "normal"
assert classificar(500) == "normal"
assert classificar(501) == "alto"
print("Testes ok")
''', deve=[r"def classificar", r"(assert[\s\S]*){4}", r"classificar\(100\)", r"classificar\(500\)"]),
    },
    {
        "id": "9.8", "bloco": 9, "titulo": "Caça ao bug",
        "termos": ["bug", "debugging", "trace table"],
        "video": [],
        "cartao": "O pior bug não dá erro: ==o programa roda e o resultado sai errado==. O método: **1)** reproduza com um caso pequeno; **2)** mostre as variáveis no meio (`print(\"debug\", i, total)`); **3)** faça o teste de mesa; **4)** corrija e rode os testes. Suspeitos de sempre: range no lugar errado, acumulador zerado no laço, `=` no lugar de `+=`.",
        "exemplo": C('''
leituras = [10, 20, 30]
total = 0
for i in range(1, len(leituras)):
    total += leituras[i]
    print("debug:", i, leituras[i], total)
print("Total:", total)
'''),
        "prever": P('''
for n in [1, 2, 3]:
    total = 0
    total += n
print(total)
''', ["3", "6", "0", "1"], 0,
            "O acumulador está **dentro** do laço: ==é zerado a cada volta==. Sobra só o último, 3."),
        "investigar": P(None, [
            "Rodar com um caso pequeno e mostrar as variáveis no meio",
            "Reescrever o programa inteiro",
            "Trocar todos os nomes das variáveis",
            "Rodar de novo até dar certo"], 0,
            "Primeiro, ==veja o que o programa está fazendo de verdade==. O print de depuração mostra onde o valor começa a errar.",
            confere=False, pergunta="O programa roda sem erro, mas a soma sai menor que a esperada. Qual é o primeiro passo?"),
        "exercicio": E("A função `media` no editor roda, mas dá `10.0` para `[10, 20, 30]`. Ache o bug e conserte para mostrar `20.0`.",
                       [([], "20.0")],
                       ["Ponha um print(\"debug\", v, total) dentro do for e veja o total.", "O total está sendo trocado, não somado: total += v."],
                       '''
def media(valores):
    total = 0
    for v in valores:
        total += v
    return total / len(valores)

print(media([10, 20, 30]))
''', inicial='def media(valores):\n    total = 0\n    for v in valores:\n        total = v\n    return total / len(valores)\n\nprint(media([10, 20, 30]))',
                       deve=[r"for v in valores"], nao=[r"sum\("]),
        "desafio": E("O código no editor devia mostrar o cliente de maior consumo, `Maior: Rio Azul (480 m³)`, mas mostra outro. Ache e conserte o bug.",
                     [([], "Maior: Rio Azul (480 m³)")],
                     ["Mostre maior e nome em cada volta: o maior muda alguma vez?", "Quando acha um consumo maior, é preciso guardar também o novo maior: maior = m3."],
                     '''
consumo = {"AgroVale": 320, "Rio Azul": 480, "Sítio Sol": 150}
maior = 0
nome = ""
for cliente, m3 in consumo.items():
    if m3 > maior:
        maior = m3
        nome = cliente
print(f"Maior: {nome} ({maior} m³)")
''', inicial='consumo = {"AgroVale": 320, "Rio Azul": 480, "Sítio Sol": 150}\nmaior = 0\nnome = ""\nfor cliente, m3 in consumo.items():\n    if m3 > maior:\n        nome = cliente\nprint(f"Maior: {nome} ({maior} m³)")',
                     nao=[r"max\("]),
    },
]

TESTE = [
    P('try:\n    print(int("x"))\nexcept ValueError:\n    print("ops")', ["ops", "Dá ValueError", "x", "None"], 0, "int(\"x\") falha e o except trata.", conceito="9.2"),
    P('try:\n    print([1, 2][5])\nexcept KeyError:\n    print("chave")\nexcept IndexError:\n    print("posição")', ["posição", "chave", "Dá IndexError", "chave\nposição"], 0, "Posição 5 numa lista de 2: IndexError.", conceito="9.3"),
    P('try:\n    n = 1\nexcept ValueError:\n    print("a")\nelse:\n    print("b")\nfinally:\n    print("c")', ["b\nc", "a\nc", "c", "a\nb\nc"], 0, "Sem erro: else e finally.", conceito="9.4"),
    P('def f(x):\n    if x < 0:\n        raise ValueError("negativo")\n    return x\ntry:\n    f(-1)\nexcept ValueError as e:\n    print(e)', ["negativo", "-1", "Dá ValueError", "None"], 0, "O raise manda a mensagem para o e.", conceito="9.6"),
    P('assert 1 < 2\nprint("passou")', ["passou", "Dá AssertionError", "True", "Nada aparece"], 0, "Condição verdadeira: o assert fica em silêncio.", conceito="9.7"),
]

PROJETO = {
    "id": "p9", "bloco": 9, "pasta": "projeto-9-validador", "arquivo": "validador.py",
    "titulo": "Validador de cadastros de sensores",
    "resumo": "Confere linha por linha um lote de cadastros e diz exatamente o que está errado em cada uma, sem nunca quebrar.",
    "conceitos": ["funções", "raise", "try/except", "split"],
    "pedido": [
        "Leia linhas no formato `codigo;cliente;vazao` até `fim`.",
        "Escreva `validar(linha)` que devolve `(codigo, cliente, vazao)` ou lança `ValueError` com a primeira regra quebrada: `esperava 3 campos`; `código deve ser S + número` (ex.: `S12`); `cliente vazio`; `vazão não é número`; `vazão negativa`.",
        "Para cada linha, mostre `Linha 1 ok: S12 (AgroVale) 130.0 L/h` ou `Linha 2 com erro: vazão negativa`. No fim, `Válidas: 2 | Com erro: 3`.",
    ],
    "modelo_saida": C('''
Linha 1 ok: S12 (AgroVale) 130.0 L/h
Linha 2 com erro: vazão negativa
Linha 3 com erro: código deve ser S + número
Linha 4 com erro: esperava 3 campos
Linha 5 ok: S7 (Rio Azul) 88.5 L/h
Válidas: 2 | Com erro: 3
'''),
    "inicial": C('''
# Projeto 9: Validador de cadastros de sensores
# Mapa 5Qs
# ENTRADA: linhas "codigo;cliente;vazao" até fim
# FAZER: validar cada linha e explicar o primeiro problema
# RESTRIÇÕES: nunca quebrar; uma mensagem clara por linha
# RESULTADO: as linhas e o resumo do LEIAME.md
# PASSOS:
# 1. def validar(linha): split(";"), uma regra por vez, raise ValueError("...")
# 2. para o código: começa com "S" e int(codigo[1:]) funciona (try/except dentro)
# 3. while True: ler; fim -> break; contar a linha
# 4. try: validar(...) / except ValueError as e: mostrar o erro
# 5. no fim, mostrar os totais

'''),
    "solucao": C('''
def validar(linha):
    partes = linha.split(";")
    if len(partes) != 3:
        raise ValueError("esperava 3 campos")
    codigo = partes[0].strip()
    cliente = partes[1].strip()
    if not codigo.startswith("S"):
        raise ValueError("código deve ser S + número")
    try:
        int(codigo[1:])
    except ValueError:
        raise ValueError("código deve ser S + número")
    if cliente == "":
        raise ValueError("cliente vazio")
    try:
        vazao = float(partes[2])
    except ValueError:
        raise ValueError("vazão não é número")
    if vazao < 0:
        raise ValueError("vazão negativa")
    return codigo, cliente, vazao


n = 0
validas = 0
erros = 0
while True:
    linha = input("Cadastro (ou fim)? ")
    if linha == "fim":
        break
    n += 1
    try:
        codigo, cliente, vazao = validar(linha)
    except ValueError as e:
        print(f"Linha {n} com erro: {e}")
        erros += 1
    else:
        print(f"Linha {n} ok: {codigo} ({cliente}) {vazao:.1f} L/h")
        validas += 1
print(f"Válidas: {validas} | Com erro: {erros}")
'''),
    "casos": [
        {"entradas": ["S12;AgroVale;130", "S3;Sítio Sol;-2", "X9;Lago;10", "S4;Lago", "S7;Rio Azul;88.5", "fim"],
         "esperado": ["Linha 1 ok: S12 (AgroVale) 130.0 L/h", "Linha 2 com erro: vazão negativa", "Linha 3 com erro: código deve ser S + número",
                      "Linha 4 com erro: esperava 3 campos", "Linha 5 ok: S7 (Rio Azul) 88.5 L/h", "Válidas: 2 | Com erro: 3"]},
        {"entradas": ["Sx;Lago;1", "S1; ;5", "S2;Lago;dez", "fim"],
         "esperado": ["Linha 1 com erro: código deve ser S + número", "Linha 2 com erro: cliente vazio", "Linha 3 com erro: vazão não é número",
                      "Válidas: 0 | Com erro: 3"]},
    ],
}

MINI = [
    M("m9-1", 9, 1, "Média segura", "A média de consumo que não quebra com vírgula, letra ou zero dias.", "9.3", E(
        "Pergunte clientes até `fim`. Para cada um, pergunte consumo (m³) e dias (decimais) e mostre `AgroVale: 10.67 m³/dia`. Com texto inválido, `AgroVale: digite números (use ponto)`; com dias 0, `AgroVale: dias não pode ser zero`. No fim, `Calculados: 1 | Com erro: 2`.",
        [(["AgroVale", "320", "30", "Rio Azul", "480", "0", "Lago", "12,5", "3", "fim"],
          "AgroVale: 10.67 m³/dia\nRio Azul: dias não pode ser zero\nLago: digite números (use ponto)\nCalculados: 1 | Com erro: 2"),
         (["fim"], "Calculados: 0 | Com erro: 0")],
        ["Leia o consumo e os dias como texto primeiro (para não bagunçar as perguntas) e converta com float() dentro do try.", "Dois except (ValueError e ZeroDivisionError), cada um somando 1 nos erros."],
        '''
ok = 0
erros = 0
while True:
    cliente = input("Cliente (ou fim)? ")
    if cliente == "fim":
        break
    consumo = input("Consumo? ")
    dias = input("Dias? ")
    try:
        print(f"{cliente}: {float(consumo) / float(dias):.2f} m³/dia")
        ok += 1
    except ValueError:
        print(f"{cliente}: digite números (use ponto)")
        erros += 1
    except ZeroDivisionError:
        print(f"{cliente}: dias não pode ser zero")
        erros += 1
print(f"Calculados: {ok} | Com erro: {erros}")
''', deve=[r"except ValueError", r"except ZeroDivisionError"])),
    M("m9-2", 9, 2, "Coletor de leituras à prova de erro", "Pergunta de novo até o dado fazer sentido: o atendente que nunca desiste.", "9.5", E(
        "Pergunte quantas leituras serão digitadas (repita até ser inteiro maior que zero, com `Digite um inteiro maior que zero`). Depois pergunte cada leitura (repita até ser decimal maior ou igual a zero, com `Leitura inválida, digite de novo`). No fim, `Total: 230.5 | Maior: 130.0`.",
        [(["dois", "0", "2", "130", "-5", "abc", "100.5"],
          "Digite um inteiro maior que zero\nDigite um inteiro maior que zero\nLeitura inválida, digite de novo\nLeitura inválida, digite de novo\nTotal: 230.5 | Maior: 130.0"),
         (["1", "7"], "Total: 7.0 | Maior: 7.0")],
        ["Dois laços while True com try: um para a quantidade e outro, dentro de um for, para cada leitura.",
         "Na leitura, se valor < 0, mostre a mensagem e continue; senão, break."],
        '''
while True:
    try:
        qtd = int(input("Quantas leituras? "))
        if qtd > 0:
            break
        print("Digite um inteiro maior que zero")
    except ValueError:
        print("Digite um inteiro maior que zero")
total = 0
maior = 0
for i in range(qtd):
    while True:
        try:
            valor = float(input(f"Leitura {i + 1}? "))
            if valor >= 0:
                break
            print("Leitura inválida, digite de novo")
        except ValueError:
            print("Leitura inválida, digite de novo")
    total += valor
    if valor > maior:
        maior = valor
print(f"Total: {total} | Maior: {maior}")
''', deve=[r"while True", r"try\s*:"])),
    M("m9-3", 9, 3, "Validador de cadastro", "Cada campo com sua função de validação, e a lista completa do que corrigir.", "9.6", E(
        "Escreva 3 funções que lançam `ValueError`: `validar_nome` (`nome curto demais`, menos de 3 letras), `validar_email` (`e-mail inválido`: precisa de um `@` só, com `.` depois dele) e `validar_telefone` (`telefone só com números` ou `telefone precisa de 10 ou 11 dígitos`). Pergunte nome, e-mail e telefone. Se tudo estiver certo, `Cadastro aceito: Ana`; senão, `Problemas: 2` e cada um numa linha começando com `- `.",
        [(["Ana", "ana@agro.com", "15999990000"], "Cadastro aceito: Ana"),
         (["Al", "al.agro.com", "15999990000"], "Problemas: 2\n- nome curto demais\n- e-mail inválido"),
         (["Bia", "bia@agro", "15 9999"], "Problemas: 2\n- e-mail inválido\n- telefone só com números"),
         (["Caio", "c@x.io", "159999"], "Problemas: 1\n- telefone precisa de 10 ou 11 dígitos")],
        ["E-mail: partes = email.split(\"@\"); precisa de len(partes) igual a 2 e \".\" in partes[1]. Telefone: int(tel) dentro de um try.",
         "Chame cada função no seu próprio try e guarde as mensagens numa lista de problemas."],
        '''
def validar_nome(nome):
    if len(nome.strip()) < 3:
        raise ValueError("nome curto demais")


def validar_email(email):
    partes = email.split("@")
    if len(partes) != 2 or "." not in partes[1]:
        raise ValueError("e-mail inválido")


def validar_telefone(tel):
    try:
        int(tel)
    except ValueError:
        raise ValueError("telefone só com números")
    if len(tel) not in (10, 11):
        raise ValueError("telefone precisa de 10 ou 11 dígitos")


nome = input("Nome? ")
email = input("E-mail? ")
tel = input("Telefone? ")
problemas = []
try:
    validar_nome(nome)
except ValueError as e:
    problemas.append(str(e))
try:
    validar_email(email)
except ValueError as e:
    problemas.append(str(e))
try:
    validar_telefone(tel)
except ValueError as e:
    problemas.append(str(e))
if len(problemas) == 0:
    print("Cadastro aceito:", nome)
else:
    print("Problemas:", len(problemas))
    for p in problemas:
        print("-", p)
''', deve=[r"raise ValueError", r"def validar_email"])),
]

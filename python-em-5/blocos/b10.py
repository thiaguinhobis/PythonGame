# Bloco 10: Classes. Objetos, métodos, métodos especiais, atributo de classe,
# herança, super(), composição, @property e @dataclass com exceção própria.
from base import C, E, M, P

BLOCO = {"id": 10, "titulo": "Classes e objetos",
         "resumo": "Juntar dados e ações num molde só: sensores, contas e clientes como objetos, do jeito que os sistemas de verdade são escritos."}

SENSOR_BASE = '''class Sensor:
    def __init__(self, codigo, cliente):
        self.codigo = codigo
        self.cliente = cliente

    def descrever(self):
        return f"{self.codigo} ({self.cliente})"'''

DEGRAUS = [
    {
        "id": "10.1", "bloco": 10, "titulo": "Classe, objeto e self",
        "termos": ["class", "object", "self"],
        "video": [(1, 10906, "Classes"), (1, 11266, "Constructors")],
        "cartao": "Uma ==classe é um molde==; cada **objeto** feito com ele tem os próprios dados. `class Sensor:` cria o molde. `def __init__(self, codigo):` roda ao criar o objeto e guarda os dados em `self.codigo = codigo`. **self é \"este objeto\"**. `s = Sensor(\"S1\")` cria um; `s.codigo` lê o atributo.",
        "exemplo": C('''
class Sensor:
    def __init__(self, codigo, cliente):
        self.codigo = codigo
        self.cliente = cliente
        self.leituras = []

s1 = Sensor("S1", "AgroVale")
s2 = Sensor("S2", "Rio Azul")
print(s1.codigo, s1.cliente)
print(s2.cliente)
s1.leituras.append(120)
print(len(s1.leituras), len(s2.leituras))
'''),
        "prever": P('''
class Ponto:
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = Ponto(3, 4)
p.x = 10
print(p.x + p.y)
''', ["14", "7", "Dá erro", "34"], 0,
            "O atributo x foi trocado para 10 depois de criado: ==atributos mudam como variáveis==. 10 + 4 = 14."),
        "investigar": P('''
class Ponto:
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = Ponto(3)
''', ["Dá TypeError", "Cria o ponto com y = 0", "Cria o ponto com y = None", "Dá NameError"], 0,
            "O __init__ pede x e y. ==Faltou um argumento==: TypeError, igual a uma função comum.", erro="TypeError"),
        "exercicio": E("Crie a classe `Cliente` com os atributos `nome`, `cidade` e `plano`. Pergunte os três, crie o objeto e mostre `Ana (Itu) - plano Pro` usando os atributos.",
                       [(["Ana", "Itu", "Pro"], "Ana (Itu) - plano Pro")],
                       ["def __init__(self, nome, cidade, plano): e um self.x = x para cada um.",
                        "c = Cliente(nome, cidade, plano) e depois print(f\"{c.nome} ({c.cidade}) - plano {c.plano}\")."],
                       '''
class Cliente:
    def __init__(self, nome, cidade, plano):
        self.nome = nome
        self.cidade = cidade
        self.plano = plano

c = Cliente(input("Nome? "), input("Cidade? "), input("Plano? "))
print(f"{c.nome} ({c.cidade}) - plano {c.plano}")
''', deve=[r"class Cliente", r"def __init__\(self", r"\w+\.nome"]),
        "desafio": E("Crie a classe `Conta` com `titular` e `saldo`, que começa em 0 se não for informado. Crie `Conta(\"Ana\")` e `Conta(\"Bia\", 50)`, some 30 ao saldo da Ana e mostre `Ana: 30` e `Bia: 50`.",
                     [([], "Ana: 30\nBia: 50")],
                     ["Valor padrão funciona no __init__ como em qualquer função: saldo=0.", "c1.saldo += 30"],
                     '''
class Conta:
    def __init__(self, titular, saldo=0):
        self.titular = titular
        self.saldo = saldo

c1 = Conta("Ana")
c2 = Conta("Bia", 50)
c1.saldo += 30
print(f"{c1.titular}: {c1.saldo}")
print(f"{c2.titular}: {c2.saldo}")
''', deve=[r"saldo\s*=\s*0", r"Conta\(\s*[\"']Ana[\"']\s*\)"]),
    },
    {
        "id": "10.2", "bloco": 10, "titulo": "Métodos: o objeto faz coisas",
        "termos": ["method", "behavior", "state"],
        "video": [(1, 10906, "Classes")],
        "cartao": "Um **método** é uma função dentro da classe, com `self` como primeiro parâmetro: `def registrar(self, valor):`. Ele ==mexe nos dados do próprio objeto==: `self.leituras.append(valor)`. Na chamada, `s.registrar(120)`, **o Python passa o s como self sozinho**. Dados e ações juntos: essa é a ideia de objeto.",
        "exemplo": C('''
class Sensor:
    def __init__(self, codigo):
        self.codigo = codigo
        self.leituras = []

    def registrar(self, valor):
        self.leituras.append(valor)

    def media(self):
        return sum(self.leituras) / len(self.leituras)

s = Sensor("S1")
s.registrar(100)
s.registrar(140)
print(s.codigo, "média:", s.media())
'''),
        "prever": P('''
class Contador:
    def __init__(self):
        self.n = 0

    def somar(self):
        self.n += 1

c = Contador()
c.somar()
c.somar()
d = Contador()
d.somar()
print(c.n, d.n)
''', ["2 1", "3 3", "1 1", "2 2"], 0,
            "Cada objeto tem ==o seu próprio n==. c somou duas vezes; d, uma."),
        "investigar": P('''
class Contador:
    def __init__(self):
        self.n = 0

    def somar():
        self.n += 1

Contador().somar()
''', ["Dá TypeError", "Soma 1", "Dá NameError", "Nada acontece"], 0,
            "O Python ==sempre passa o objeto como primeiro argumento==. Sem o parâmetro self, sobra um argumento: TypeError.", erro="TypeError"),
        "exercicio": E("Complete a classe `Conta` com os métodos `depositar(valor)` e `sacar(valor)`. Se não houver saldo, `sacar` mostra `Saldo insuficiente` e não muda nada. O resto do código já está no editor.",
                       [([], "Saldo insuficiente\nAna: 70")],
                       ["depositar: self.saldo += valor.", "sacar: if valor > self.saldo: mostra a mensagem; else: self.saldo -= valor."],
                       '''
class Conta:
    def __init__(self, titular):
        self.titular = titular
        self.saldo = 0

    def depositar(self, valor):
        self.saldo += valor

    def sacar(self, valor):
        if valor > self.saldo:
            print("Saldo insuficiente")
        else:
            self.saldo -= valor

c = Conta("Ana")
c.depositar(100)
c.sacar(30)
c.sacar(200)
print(f"{c.titular}: {c.saldo}")
''', inicial='class Conta:\n    def __init__(self, titular):\n        self.titular = titular\n        self.saldo = 0\n\n    # escreva depositar e sacar aqui\n\nc = Conta("Ana")\nc.depositar(100)\nc.sacar(30)\nc.sacar(200)\nprint(f"{c.titular}: {c.saldo}")',
                       deve=[r"def depositar\(self", r"def sacar\(self"]),
        "desafio": E("Crie a classe `Estoque` com um dicionário `itens` e os métodos `entrada(item, qtd)`, `saida(item, qtd)` (devolve `True` se deu certo, `False` se não havia o bastante) e `relatorio()` (mostra `cabo: 8` em ordem alfabética). O uso está no editor.",
                     [([], "False\nTrue\ncabo: 8\nsensor: 5")],
                     ["entrada: self.itens[item] = self.itens.get(item, 0) + qtd.", "saida: se self.itens.get(item, 0) < qtd, return False; senão, desconte e return True."],
                     '''
class Estoque:
    def __init__(self):
        self.itens = {}

    def entrada(self, item, qtd):
        self.itens[item] = self.itens.get(item, 0) + qtd

    def saida(self, item, qtd):
        if self.itens.get(item, 0) < qtd:
            return False
        self.itens[item] -= qtd
        return True

    def relatorio(self):
        for item in sorted(self.itens):
            print(f"{item}: {self.itens[item]}")

e = Estoque()
e.entrada("cabo", 10)
e.entrada("sensor", 5)
e.entrada("cabo", 2)
print(e.saida("sensor", 7))
print(e.saida("cabo", 4))
e.relatorio()
''', inicial='# crie a classe Estoque aqui\n\ne = Estoque()\ne.entrada("cabo", 10)\ne.entrada("sensor", 5)\ne.entrada("cabo", 2)\nprint(e.saida("sensor", 7))\nprint(e.saida("cabo", 4))\ne.relatorio()',
                     deve=[r"class Estoque", r"def relatorio\(self"]),
    },
    {
        "id": "10.3", "bloco": 10, "titulo": "__str__ e __repr__",
        "termos": ["__str__", "__repr__", "dunder"],
        "video": [],
        "cartao": "Sem ajuda, `print(objeto)` mostra algo feio como `<__main__.Sensor object at 0x7f...>`. Defina `__str__(self)` devolvendo um texto: ==o print passa a usar ele==. `__repr__` é a versão para programadores, usada quando o objeto aparece **dentro de uma lista**. Nomes com dois sublinhados dos dois lados são **métodos especiais**: o Python chama sozinho.",
        "exemplo": C('''
class Sensor:
    def __init__(self, codigo, vazao):
        self.codigo = codigo
        self.vazao = vazao

    def __str__(self):
        return f"Sensor {self.codigo}: {self.vazao} L/h"

    def __repr__(self):
        return f"Sensor('{self.codigo}', {self.vazao})"

s = Sensor("S1", 130)
print(s)
print([s, Sensor("S2", 95)])
'''),
        "prever": P('''
class Item:
    def __init__(self, nome):
        self.nome = nome

    def __str__(self):
        return "Item " + self.nome.upper()

print(Item("cabo"))
''', ["Item CABO", "Item cabo", "cabo", "<Item object>"], 0,
            "O print ==chama o __str__ sozinho== e mostra o texto que ele devolve."),
        "investigar": P('''
class Item:
    def __init__(self, nome):
        self.nome = nome

    def __str__(self):
        return "Item " + self.nome

texto = str(Item("x"))
print(len(texto))
''', ["6", "1", "4", "Dá erro"], 0,
            "str(objeto) **também usa o __str__**: o texto é \"Item x\", com 6 caracteres."),
        "exercicio": E("A classe `Cliente` está no editor. Acrescente o `__str__` para que `print(c)` mostre `Ana (Itu) - plano Pro`.",
                       [(["Ana", "Itu", "Pro"], "Ana (Itu) - plano Pro")],
                       ["def __str__(self): return f\"...\" com self.nome, self.cidade e self.plano.", "O __str__ devolve o texto com return; quem mostra é o print."],
                       '''
class Cliente:
    def __init__(self, nome, cidade, plano):
        self.nome = nome
        self.cidade = cidade
        self.plano = plano

    def __str__(self):
        return f"{self.nome} ({self.cidade}) - plano {self.plano}"

c = Cliente(input("Nome? "), input("Cidade? "), input("Plano? "))
print(c)
''', inicial='class Cliente:\n    def __init__(self, nome, cidade, plano):\n        self.nome = nome\n        self.cidade = cidade\n        self.plano = plano\n\nc = Cliente(input("Nome? "), input("Cidade? "), input("Plano? "))\nprint(c)',
                       deve=[r"def __str__\(self\)", r"print\(c\)"]),
        "desafio": E("Crie a classe `Leitura(sensor, valor)` com `__repr__` no formato `Leitura('S1', 120)`. Transforme a lista `dados` em objetos, mostre a lista inteira e depois a lista só das leituras acima de 100.",
                     [([], "[Leitura('S1', 120), Leitura('S2', 95), Leitura('S3', 101)]\n[Leitura('S1', 120), Leitura('S3', 101)]")],
                     ["Monte a lista com um for e append(Leitura(sensor, valor)).", "Num segundo for, junte numa lista nova as que têm l.valor > 100."],
                     '''
class Leitura:
    def __init__(self, sensor, valor):
        self.sensor = sensor
        self.valor = valor

    def __repr__(self):
        return f"Leitura('{self.sensor}', {self.valor})"

dados = [("S1", 120), ("S2", 95), ("S3", 101)]
leituras = []
for sensor, valor in dados:
    leituras.append(Leitura(sensor, valor))
print(leituras)
altas = []
for l in leituras:
    if l.valor > 100:
        altas.append(l)
print(altas)
''', inicial='dados = [("S1", 120), ("S2", 95), ("S3", 101)]', deve=[r"def __repr__\(self\)"]),
    },
    {
        "id": "10.4", "bloco": 10, "titulo": "Atributo da classe",
        "termos": ["class attribute", "instance attribute", "shared"],
        "video": [],
        "cartao": "Um atributo criado **direto na classe**, fora do __init__, é ==compartilhado por todos os objetos==: `class Sensor:` e embaixo `limite = 500`. Serve para constantes e contadores (`Sensor.total += 1` no __init__). Já `self.codigo` é de cada objeto. Leia e mude o da classe pelo nome dela: `Sensor.limite`.",
        "exemplo": C('''
class Sensor:
    limite = 500
    total = 0

    def __init__(self, codigo):
        self.codigo = codigo
        Sensor.total += 1

    def alerta(self, vazao):
        return vazao > Sensor.limite

a = Sensor("S1")
b = Sensor("S2")
print("Criados:", Sensor.total)
print(a.alerta(620), b.alerta(300))
print(a.limite)
'''),
        "prever": P('''
class C:
    n = 0

    def __init__(self):
        C.n += 1

C()
C()
C()
print(C.n)
''', ["3", "1", "0", "Dá erro"], 0,
            "Cada objeto criado ==soma 1 no mesmo contador==, que é da classe."),
        "investigar": P('''
class C:
    cor = "azul"

a = C()
b = C()
a.cor = "verde"
print(a.cor, b.cor, C.cor)
''', ["verde azul azul", "verde verde verde", "azul azul azul", "verde verde azul"], 0,
            "a.cor = ... cria um atributo **só no objeto a**, que ==esconde o da classe==. b e a classe continuam azuis."),
        "exercicio": E("Crie a classe `Pedido` com o atributo de classe `proximo = 1`. Cada pedido novo recebe `self.numero` com o valor de `Pedido.proximo`, que então aumenta 1. Crie um pedido para cada cliente da lista e mostre `Pedido 1: AgroVale`.",
                       [([], "Pedido 1: AgroVale\nPedido 2: Rio Azul\nPedido 3: Sítio Sol")],
                       ["No __init__: self.numero = Pedido.proximo e depois Pedido.proximo += 1.", "Guarde também self.cliente e mostre f\"Pedido {p.numero}: {p.cliente}\"."],
                       '''
class Pedido:
    proximo = 1

    def __init__(self, cliente):
        self.cliente = cliente
        self.numero = Pedido.proximo
        Pedido.proximo += 1

clientes = ["AgroVale", "Rio Azul", "Sítio Sol"]
for nome in clientes:
    p = Pedido(nome)
    print(f"Pedido {p.numero}: {p.cliente}")
''', inicial='clientes = ["AgroVale", "Rio Azul", "Sítio Sol"]', deve=[r"Pedido\.proximo\s*\+=\s*1"]),
        "desafio": E("Crie a classe `Sensor` com o atributo de classe `limite = 500` e o método `status(vazao)`, que devolve `ALERTA` acima do limite e `normal` no resto. Pergunte uma vazão (inteiro) e mostre `Com limite 500: normal`. Depois mude o limite **da classe** para 100 e mostre `Com limite 100: ALERTA`.",
                     [(["300"], "Com limite 500: normal\nCom limite 100: ALERTA"), (["50"], "Com limite 500: normal\nCom limite 100: normal")],
                     ["Dentro do método, compare com Sensor.limite.", "Sensor.limite = 100 muda para todos os sensores de uma vez."],
                     '''
class Sensor:
    limite = 500

    def status(self, vazao):
        if vazao > Sensor.limite:
            return "ALERTA"
        return "normal"

s = Sensor()
vazao = int(input("Vazão? "))
print(f"Com limite {Sensor.limite}: {s.status(vazao)}")
Sensor.limite = 100
print(f"Com limite {Sensor.limite}: {s.status(vazao)}")
''', deve=[r"Sensor\.limite\s*=\s*100"]),
    },
    {
        "id": "10.5", "bloco": 10, "titulo": "Herança",
        "termos": ["inheritance", "subclass", "override"],
        "video": [(1, 11681, "Inheritance")],
        "cartao": "`class SensorVazao(Sensor):` cria uma classe **filha**, que ==herda tudo da mãe== (atributos e métodos). A filha pode acrescentar métodos ou **sobrescrever** (escrever de novo) os que quiser. Use quando a frase \"é um\" faz sentido: um sensor de vazão é um sensor. Uma classe que não precisa de nada novo usa `pass`, que significa \"nada aqui\".",
        "exemplo": C('''
class Sensor:
    def __init__(self, codigo):
        self.codigo = codigo

    def descrever(self):
        return f"{self.codigo}: sensor genérico"

    def ligar(self):
        return f"{self.codigo} ligado"

class SensorVazao(Sensor):
    def descrever(self):
        return f"{self.codigo}: mede vazão em L/h"

class SensorReserva(Sensor):
    pass

s = SensorVazao("S7")
print(s.ligar())
print(s.descrever())
print(SensorReserva("S9").descrever())
'''),
        "prever": P('''
class A:
    def oi(self):
        return "A"

    def tchau(self):
        return "tchau"

class B(A):
    def oi(self):
        return "B"

b = B()
print(b.oi(), b.tchau())
''', ["B tchau", "A tchau", "Dá AttributeError", "B"], 0,
            "oi foi sobrescrito em B. tchau ==não existe em B, então vem da mãe==."),
        "investigar": P('''
class Animal:
    def som(self):
        return "..."

class Pato(Animal):
    pass

print(Pato().som())
''', ["...", "Dá AttributeError", "Nada aparece", "None"], 0,
            "Pato não escreveu nada, mas **herdou som() de Animal**."),
        "exercicio": E("A classe `Conta` está no editor. Crie `ContaEmpresa(Conta)`, que sobrescreve `sacar`: a empresa pode ficar negativa até -500. Passando disso, mostre `Limite excedido` e não mude nada.",
                       [([], "-300\nLimite excedido\n-300")],
                       ["Na filha, def sacar(self, valor): e confira self.saldo - valor < -500.", "Se passar do limite, a mensagem; senão, self.saldo -= valor."],
                       '''
class Conta:
    def __init__(self, titular, saldo):
        self.titular = titular
        self.saldo = saldo

    def sacar(self, valor):
        if valor > self.saldo:
            print("Saldo insuficiente")
        else:
            self.saldo -= valor

class ContaEmpresa(Conta):
    def sacar(self, valor):
        if self.saldo - valor < -500:
            print("Limite excedido")
        else:
            self.saldo -= valor

c = ContaEmpresa("AgroVale", 100)
c.sacar(400)
print(c.saldo)
c.sacar(300)
print(c.saldo)
''', inicial='class Conta:\n    def __init__(self, titular, saldo):\n        self.titular = titular\n        self.saldo = saldo\n\n    def sacar(self, valor):\n        if valor > self.saldo:\n            print("Saldo insuficiente")\n        else:\n            self.saldo -= valor\n\n# crie ContaEmpresa aqui\n\nc = ContaEmpresa("AgroVale", 100)\nc.sacar(400)\nprint(c.saldo)\nc.sacar(300)\nprint(c.saldo)',
                       deve=[r"class ContaEmpresa\(Conta\)"]),
        "desafio": E("Crie `Funcionario(nome, salario)` com o método `bonus()` (10% do salário) e `Gerente(Funcionario)`, que sobrescreve `bonus()` com 20%. Percorra a `equipe` do editor e mostre `Ana: bônus R$ 300.00`.",
                     [([], "Ana: bônus R$ 300.00\nBia: bônus R$ 1000.00\nCaio: bônus R$ 250.00")],
                     ["O for chama p.bonus() e cada objeto usa a sua versão: isso se chama polimorfismo.", "Mostre com f\"{p.nome}: bônus R$ {p.bonus():.2f}\"."],
                     '''
class Funcionario:
    def __init__(self, nome, salario):
        self.nome = nome
        self.salario = salario

    def bonus(self):
        return self.salario * 0.10

class Gerente(Funcionario):
    def bonus(self):
        return self.salario * 0.20

equipe = [Funcionario("Ana", 3000), Gerente("Bia", 5000), Funcionario("Caio", 2500)]
for p in equipe:
    print(f"{p.nome}: bônus R$ {p.bonus():.2f}")
''', inicial='# crie Funcionario e Gerente aqui\n\nequipe = [Funcionario("Ana", 3000), Gerente("Bia", 5000), Funcionario("Caio", 2500)]',
                     deve=[r"class Gerente\(Funcionario\)"]),
    },
    {
        "id": "10.6", "bloco": 10, "titulo": "super(): aproveitar a mãe",
        "termos": ["super", "extend", "constructor"],
        "video": [(1, 11681, "Inheritance")],
        "cartao": "Quando a filha precisa de um __init__ com dados a mais, chame o da mãe com `super().__init__(...)` e depois acrescente: `self.bateria = bateria`. ==Sem isso, os atributos da mãe nunca são criados==. super() também serve para completar um método: `return super().descrever() + \" (bateria)\"`.",
        "exemplo": C('''
class Sensor:
    def __init__(self, codigo):
        self.codigo = codigo
        self.leituras = []

class SensorBateria(Sensor):
    def __init__(self, codigo, bateria):
        super().__init__(codigo)
        self.bateria = bateria

s = SensorBateria("S9", 80)
print(s.codigo, s.bateria, s.leituras)
'''),
        "prever": P('''
class A:
    def nome(self):
        return "A"

class B(A):
    def nome(self):
        return super().nome() + "B"

print(B().nome())
''', ["AB", "B", "BA", "A"], 0,
            "super().nome() ==roda a versão da mãe== (\"A\"), e a filha completa com \"B\"."),
        "investigar": P('''
class A:
    def __init__(self):
        self.x = 1

class B(A):
    def __init__(self):
        self.y = 2

b = B()
print(b.x)
''', ["Dá AttributeError", "1", "2", "None"], 0,
            "O __init__ de B **substituiu** o de A e ==não chamou o super()==: o x nunca foi criado.", erro="AttributeError"),
        "exercicio": E("A classe `Cliente(nome, cidade)` está no editor. Crie `ClientePremium(Cliente)` com o dado extra `desconto`, usando `super().__init__`. Pergunte nome, cidade e desconto (inteiro) e mostre `Ana (Itu) - desconto 15%`.",
                       [(["Ana", "Itu", "15"], "Ana (Itu) - desconto 15%")],
                       ["def __init__(self, nome, cidade, desconto): super().__init__(nome, cidade) e depois self.desconto = desconto.",
                        "print(f\"{c.nome} ({c.cidade}) - desconto {c.desconto}%\")"],
                       '''
class Cliente:
    def __init__(self, nome, cidade):
        self.nome = nome
        self.cidade = cidade

class ClientePremium(Cliente):
    def __init__(self, nome, cidade, desconto):
        super().__init__(nome, cidade)
        self.desconto = desconto

c = ClientePremium(input("Nome? "), input("Cidade? "), int(input("Desconto? ")))
print(f"{c.nome} ({c.cidade}) - desconto {c.desconto}%")
''', inicial='class Cliente:\n    def __init__(self, nome, cidade):\n        self.nome = nome\n        self.cidade = cidade',
                       deve=[r"super\(\)\.__init__\("]),
        "desafio": E("A classe `Sensor` está no editor. Crie `SensorBateria(Sensor)` com o dado extra `bateria` e sobrescreva `descrever()` usando `super()`: `S1 (AgroVale) - bateria 80%`, e acrescente ` BAIXA` quando a bateria for menor que 20. Mostre os dois sensores do editor.",
                     [([], "S1 (AgroVale) - bateria 80%\nS2 (Rio Azul) - bateria 15% BAIXA")],
                     ["texto = super().descrever() + f\" - bateria {self.bateria}%\".", "if self.bateria < 20: texto += \" BAIXA\""],
                     SENSOR_BASE + '''

class SensorBateria(Sensor):
    def __init__(self, codigo, cliente, bateria):
        super().__init__(codigo, cliente)
        self.bateria = bateria

    def descrever(self):
        texto = super().descrever() + f" - bateria {self.bateria}%"
        if self.bateria < 20:
            texto += " BAIXA"
        return texto

print(SensorBateria("S1", "AgroVale", 80).descrever())
print(SensorBateria("S2", "Rio Azul", 15).descrever())
''', inicial=SENSOR_BASE + '\n\n# crie SensorBateria aqui\n\nprint(SensorBateria("S1", "AgroVale", 80).descrever())\nprint(SensorBateria("S2", "Rio Azul", 15).descrever())',
                     deve=[r"super\(\)\.descrever\(\)", r"super\(\)\.__init__\("]),
    },
    {
        "id": "10.7", "bloco": 10, "titulo": "isinstance e composição",
        "termos": ["isinstance", "composition", "has-a"],
        "video": [],
        "cartao": "`isinstance(obj, Classe)` responde se o objeto é daquela classe **ou de uma filha**. Também aceita vários: `isinstance(x, (int, float))`. **Composição** é um objeto guardar outros: ==um Cliente tem uma lista de Sensores==. Regra prática: herança para \"é um\", composição para \"tem um\". No dia a dia, composição aparece muito mais.",
        "exemplo": C('''
class Sensor:
    def __init__(self, codigo, vazao):
        self.codigo = codigo
        self.vazao = vazao

class Cliente:
    def __init__(self, nome):
        self.nome = nome
        self.sensores = []

    def adicionar(self, sensor):
        self.sensores.append(sensor)

    def vazao_total(self):
        total = 0
        for s in self.sensores:
            total += s.vazao
        return total

c = Cliente("AgroVale")
c.adicionar(Sensor("S1", 120))
c.adicionar(Sensor("S2", 80))
print(c.nome, len(c.sensores), c.vazao_total())
print(isinstance(c.sensores[0], Sensor), isinstance(c, Sensor))
'''),
        "prever": P('''
class A:
    x = 1

class B(A):
    y = 2

b = B()
print(isinstance(b, A), isinstance(A(), B))
''', ["True False", "False False", "True True", "False True"], 0,
            "Um B ==também é um A== (é filho). Mas um A não é um B."),
        "investigar": P('''
class Sensor:
    def __init__(self, codigo):
        self.codigo = codigo

class Cliente:
    def __init__(self):
        self.sensores = [Sensor("S1"), Sensor("S2")]

c = Cliente()
print(c.sensores[1].codigo)
''', ["S2", "S1", "Dá erro", "Sensor"], 0,
            "Leia da esquerda para a direita: o cliente, ==a lista dele, a posição 1, o código daquele sensor==."),
        "exercicio": E("Escreva `somar_numeros(itens)`, que soma só os itens que são `int` ou `float` e ignora o resto. Com a lista do editor, mostre `Soma: 15.5`.",
                       [([], "Soma: 15.5")],
                       ["Percorra a lista e use if isinstance(x, (int, float)):.", "Note que \"7\" é texto: fica de fora."],
                       '''
def somar_numeros(itens):
    total = 0
    for x in itens:
        if isinstance(x, (int, float)):
            total += x
    return total

itens = [10, "x", 2.5, "7", 3]
print("Soma:", somar_numeros(itens))
''', inicial='itens = [10, "x", 2.5, "7", 3]', deve=[r"isinstance\("]),
        "desafio": E("A classe `Item(nome, preco, qtd)` está no editor. Crie a classe `Pedido`, que **tem** uma lista de itens, com `adicionar(item)` e `total()`. Monte o pedido com os 3 itens do editor e mostre `3 itens, total R$ 173.20`.",
                     [([], "3 itens, total R$ 173.20")],
                     ["No __init__ do Pedido: self.itens = []. adicionar faz o append.", "total() soma item.preco * item.qtd de cada item."],
                     '''
class Item:
    def __init__(self, nome, preco, qtd):
        self.nome = nome
        self.preco = preco
        self.qtd = qtd

class Pedido:
    def __init__(self):
        self.itens = []

    def adicionar(self, item):
        self.itens.append(item)

    def total(self):
        soma = 0
        for item in self.itens:
            soma += item.preco * item.qtd
        return soma

p = Pedido()
p.adicionar(Item("sensor", 49.9, 2))
p.adicionar(Item("cabo", 12.5, 4))
p.adicionar(Item("luva", 7.8, 3))
print(f"{len(p.itens)} itens, total R$ {p.total():.2f}")
''', inicial='class Item:\n    def __init__(self, nome, preco, qtd):\n        self.nome = nome\n        self.preco = preco\n        self.qtd = qtd\n\n# crie a classe Pedido aqui\n\np = Pedido()\np.adicionar(Item("sensor", 49.9, 2))\np.adicionar(Item("cabo", 12.5, 4))\np.adicionar(Item("luva", 7.8, 3))\nprint(f"{len(p.itens)} itens, total R$ {p.total():.2f}")',
                     deve=[r"class Pedido", r"def total\(self\)"]),
    },
    {
        "id": "10.8", "bloco": 10, "titulo": "@property e o _ de uso interno",
        "termos": ["property", "encapsulation", "decorator"],
        "video": [],
        "cartao": "Um atributo que começa com `_` (ex.: `self._saldo`) avisa: ==uso interno, não mexa de fora==. É só um combinado entre programadores. Com `@property` em cima de um método, ele **vira um atributo de leitura**: `c.saldo`, sem parênteses, calculado na hora. !!Sem um jeito de gravar, mudar de fora dá AttributeError!! (`c.saldo = 10`): quem muda o saldo são os métodos, que validam.",
        "exemplo": C('''
class Conta:
    def __init__(self, titular):
        self.titular = titular
        self._saldo = 0

    @property
    def saldo(self):
        return self._saldo

    def depositar(self, valor):
        if valor <= 0:
            raise ValueError("depósito precisa ser positivo")
        self._saldo += valor

c = Conta("Ana")
c.depositar(50)
print(c.saldo)
'''),
        "prever": P('''
class Retangulo:
    def __init__(self, l, a):
        self.l = l
        self.a = a

    @property
    def area(self):
        return self.l * self.a

r = Retangulo(3, 4)
r.l = 5
print(r.area)
''', ["20", "12", "Dá erro", "None"], 0,
            "A property ==é calculada toda vez que é lida==, então já usa o l novo: 5 × 4."),
        "investigar": P('''
class Conta:
    def __init__(self):
        self._saldo = 0

    @property
    def saldo(self):
        return self._saldo

c = Conta()
c.saldo = 100
''', ["Dá AttributeError", "O saldo vira 100", "O _saldo vira 100", "Nada acontece"], 0,
            "A property só sabe **ler**. Ninguém escreveu como gravar: ==o saldo fica protegido==.", erro="AttributeError"),
        "exercicio": E("Crie a classe `Sensor` com a lista interna `_leituras`, o método `registrar(valor)` (lança `ValueError(\"leitura negativa\")` se o valor for menor que 0) e a property `media` (0 se não houver leituras). O uso está no editor.",
                       [([], "Recusado: leitura negativa\nMédia: 120.0")],
                       ["`@property` e embaixo `def media(self):`, com `if len(self._leituras) == 0: return 0`.", "registrar: if valor < 0: raise ValueError(...); senão, append."],
                       '''
class Sensor:
    def __init__(self):
        self._leituras = []

    def registrar(self, valor):
        if valor < 0:
            raise ValueError("leitura negativa")
        self._leituras.append(valor)

    @property
    def media(self):
        if len(self._leituras) == 0:
            return 0
        return sum(self._leituras) / len(self._leituras)

s = Sensor()
s.registrar(100)
s.registrar(140)
try:
    s.registrar(-5)
except ValueError as e:
    print("Recusado:", e)
print("Média:", s.media)
''', inicial='# crie a classe Sensor aqui\n\ns = Sensor()\ns.registrar(100)\ns.registrar(140)\ntry:\n    s.registrar(-5)\nexcept ValueError as e:\n    print("Recusado:", e)\nprint("Média:", s.media)',
                       deve=[r"@property", r"self\._leituras"]),
        "desafio": E("Crie a classe `Termometro` com `_celsius` e as properties `celsius` e `fahrenheit` (`celsius * 9 / 5 + 32`), e o método `ajustar(delta)`, que soma ao `_celsius`. Pergunte a temperatura (decimal), mostre `25.0 °C = 77.0 °F`, ajuste em -5 e mostre de novo.",
                     [(["25"], "25.0 °C = 77.0 °F\n20.0 °C = 68.0 °F"), (["0"], "0.0 °C = 32.0 °F\n-5.0 °C = 23.0 °F")],
                     ["Duas properties, cada uma com @property em cima.", "print(f\"{t.celsius} °C = {t.fahrenheit} °F\")"],
                     '''
class Termometro:
    def __init__(self, celsius):
        self._celsius = celsius

    @property
    def celsius(self):
        return self._celsius

    @property
    def fahrenheit(self):
        return self._celsius * 9 / 5 + 32

    def ajustar(self, delta):
        self._celsius += delta

t = Termometro(float(input("Temperatura? ")))
print(f"{t.celsius} °C = {t.fahrenheit} °F")
t.ajustar(-5)
print(f"{t.celsius} °C = {t.fahrenheit} °F")
''', deve=[r"@property[\s\S]*@property"]),
    },
    {
        "id": "10.9", "bloco": 10, "titulo": "@dataclass e exceção própria",
        "termos": ["dataclass", "custom exception", "from import"],
        "video": [],
        "cartao": "`from dataclasses import dataclass` traz **uma peça** de um módulo (mais no bloco 12). Com `@dataclass` em cima da classe, basta listar os campos com tipo (`sensor: str`): ==o Python escreve o __init__, o __repr__ e a comparação por você==. **Exceção própria** é uma classe filha de um erro: `class LeituraInvalida(ValueError):` com uma docstring dentro. Assim o except pode pegar exatamente o seu erro.",
        "exemplo": C('''
from dataclasses import dataclass

@dataclass
class Leitura:
    sensor: str
    valor: float

class LeituraInvalida(ValueError):
    """Leitura fora da faixa aceita."""

def conferir(leitura):
    if leitura.valor < 0:
        raise LeituraInvalida(f"{leitura.sensor}: valor negativo")
    return leitura

print(Leitura("S1", 120.0))
try:
    conferir(Leitura("S2", -3.0))
except LeituraInvalida as e:
    print("Problema:", e)
'''),
        "prever": P('''
from dataclasses import dataclass

@dataclass
class P:
    x: int
    y: int = 0

print(P(3), P(1, 2) == P(1, 2))
''', ["P(x=3, y=0) True", "P(3, 0) False", "P(x=3) True", "Dá erro"], 0,
            "O repr pronto mostra ==nome=valor de cada campo==, com o padrão do y. E dois objetos com os mesmos dados são iguais."),
        "investigar": P('''
class ErroDoApp(ValueError):
    """Erro do app."""

try:
    raise ErroDoApp("x")
except ValueError:
    print("pegou")
''', ["pegou", "Dá ErroDoApp", "x", "Dá ValueError"], 0,
            "ErroDoApp ==é filho de ValueError==, então um except ValueError também pega ele."),
        "exercicio": E("Crie a dataclass `Produto` com `nome: str`, `preco: float` e `qtd: int = 0`. Pergunte nome e preço, crie o produto e mostre ele com print.",
                       [(["cabo", "12.5"], "Produto(nome='cabo', preco=12.5, qtd=0)")],
                       ["from dataclasses import dataclass no topo e @dataclass em cima da classe.", "Produto(nome, float(preco)): o qtd usa o padrão."],
                       '''
from dataclasses import dataclass

@dataclass
class Produto:
    nome: str
    preco: float
    qtd: int = 0

p = Produto(input("Nome? "), float(input("Preço? ")))
print(p)
''', deve=[r"@dataclass", r"qtd:\s*int\s*=\s*0"]),
        "desafio": E("Crie a exceção `EstoqueInsuficiente(Exception)` e a função `retirar(estoque, item, qtd)`, que lança essa exceção com a mensagem `só há 5 sensor` quando falta. Pergunte item e quantidade (inteiro) e mostre `Retirado. Sobram 2 sensor` ou `Erro: só há 5 sensor`. Item que não existe: `Erro: item desconhecido` (KeyError).",
                     [(["sensor", "3"], "Retirado. Sobram 2 sensor"), (["sensor", "9"], "Erro: só há 5 sensor"), (["bomba", "1"], "Erro: item desconhecido")],
                     ["class EstoqueInsuficiente(Exception): com uma docstring dentro.", "Dois except: EstoqueInsuficiente as e e KeyError."],
                     '''
class EstoqueInsuficiente(Exception):
    """Não há quantidade suficiente no estoque."""

def retirar(estoque, item, qtd):
    if estoque[item] < qtd:
        raise EstoqueInsuficiente(f"só há {estoque[item]} {item}")
    estoque[item] -= qtd

estoque = {"sensor": 5, "cabo": 12}
item = input("Item? ")
qtd = int(input("Quantidade? "))
try:
    retirar(estoque, item, qtd)
    print(f"Retirado. Sobram {estoque[item]} {item}")
except EstoqueInsuficiente as e:
    print("Erro:", e)
except KeyError:
    print("Erro: item desconhecido")
''', inicial='estoque = {"sensor": 5, "cabo": 12}', deve=[r"class EstoqueInsuficiente\(Exception\)", r"raise EstoqueInsuficiente"]),
    },
]

TESTE = [
    P('class A:\n    def __init__(self, n):\n        self.n = n\n    def dobro(self):\n        return self.n * 2\n\nprint(A(4).dobro())', ["8", "4", "Dá TypeError", "None"], 0, "O método usa o n guardado no objeto.", conceito="10.2"),
    P('class A:\n    def __str__(self):\n        return "oi"\n\nprint(A())', ["oi", "A", "<A object>", "Dá erro"], 0, "O print usa o __str__.", conceito="10.3"),
    P('class A:\n    def f(self):\n        return 1\n\nclass B(A):\n    def g(self):\n        return 2\n\nb = B()\nprint(b.f() + b.g())', ["3", "2", "Dá AttributeError", "1"], 0, "B herda f de A.", conceito="10.5"),
    P('class A:\n    def __init__(self):\n        self.x = 1\n\nclass B(A):\n    def __init__(self):\n        super().__init__()\n        self.y = 2\n\nb = B()\nprint(b.x + b.y)', ["3", "Dá AttributeError", "2", "1"], 0, "O super() criou o x.", conceito="10.6"),
    P('class A:\n    pass\n\nclass B(A):\n    pass\n\nprint(isinstance(B(), A))', ["True", "False", "Dá erro", "None"], 0, "Um B também é um A.", conceito="10.7"),
]

PROJETO = {
    "id": "p10", "bloco": 10, "pasta": "projeto-10-sensores", "arquivo": "sensores.py",
    "titulo": "Classe Sensor (monitoramento de água)",
    "resumo": "O coração de um sistema de monitoramento: sensores como objetos, que guardam leituras, recusam dados ruins e geram o relatório.",
    "conceitos": ["classes", "métodos e @property", "__str__", "exceção própria"],
    "pedido": [
        "Crie a exceção `LeituraInvalida(ValueError)` e a classe `Sensor(codigo, limite)`, com a lista interna `_leituras`.",
        "`registrar(valor)` lança `LeituraInvalida(\"leitura negativa\")` para valores negativos. As properties `media` (0 sem leituras) e `alerta` (True se a maior leitura passar do limite). O `__str__` devolve `S1: 3 leituras, média 120.0, ALERTA` (ou `ok` no lugar de ALERTA).",
        "Pergunte quantos sensores e, para cada um, código e limite. Depois leia `codigo valor` até `fim`: código desconhecido mostra `Sensor desconhecido: S9`; valor que não é número mostra `Valor inválido: abc`; leitura negativa mostra `Recusado: leitura negativa`. No fim, `=== RELATÓRIO ===` e um print de cada sensor, na ordem de cadastro.",
    ],
    "modelo_saida": C('''
Recusado: leitura negativa
Sensor desconhecido: S9
Valor inválido: abc
=== RELATÓRIO ===
S1: 2 leituras, média 115.0, ok
S2: 1 leituras, média 620.0, ALERTA
'''),
    "inicial": C('''
# Projeto 10: Classe Sensor (monitoramento de água)
# Mapa 5Qs
# ENTRADA: os sensores (código e limite) e depois "codigo valor" até fim
# FAZER: guardar as leituras de cada sensor e avaliar o alerta
# RESTRIÇÕES: leitura negativa é recusada; nada pode quebrar o programa
# RESULTADO: as mensagens e o relatório do LEIAME.md
# PASSOS:
# 1. class LeituraInvalida(ValueError) e class Sensor com __init__, registrar,
#    as properties media e alerta, e o __str__
# 2. ler os sensores e guardar num dicionário {codigo: Sensor}
# 3. ler as leituras com try/except (ValueError cobre os dois casos!)
# 4. imprimir o relatório

'''),
    "solucao": C('''
class LeituraInvalida(ValueError):
    """Leitura que não pode existir."""


class Sensor:
    def __init__(self, codigo, limite):
        self.codigo = codigo
        self.limite = limite
        self._leituras = []

    def registrar(self, valor):
        if valor < 0:
            raise LeituraInvalida("leitura negativa")
        self._leituras.append(valor)

    @property
    def media(self):
        if len(self._leituras) == 0:
            return 0
        return sum(self._leituras) / len(self._leituras)

    @property
    def alerta(self):
        return len(self._leituras) > 0 and max(self._leituras) > self.limite

    def __str__(self):
        status = "ALERTA" if self.alerta else "ok"
        return f"{self.codigo}: {len(self._leituras)} leituras, média {self.media:.1f}, {status}"


sensores = {}
qtd = int(input("Quantos sensores? "))
for i in range(qtd):
    codigo = input("Código? ")
    limite = float(input("Limite? "))
    sensores[codigo] = Sensor(codigo, limite)

while True:
    linha = input("Leitura (codigo valor) ou fim? ")
    if linha == "fim":
        break
    partes = linha.split()
    codigo = partes[0]
    if codigo not in sensores:
        print("Sensor desconhecido:", codigo)
        continue
    try:
        sensores[codigo].registrar(float(partes[1]))
    except LeituraInvalida as e:
        print("Recusado:", e)
    except ValueError:
        print("Valor inválido:", partes[1])

print("=== RELATÓRIO ===")
for s in sensores.values():
    print(s)
'''),
    "casos": [
        {"entradas": ["2", "S1", "500", "S2", "500", "S1 100", "S1 -4", "S2 620", "S9 50", "S1 abc", "S1 130", "fim"],
         "esperado": ["Recusado: leitura negativa", "Sensor desconhecido: S9", "Valor inválido: abc", "=== RELATÓRIO ===",
                      "S1: 2 leituras, média 115.0, ok", "S2: 1 leituras, média 620.0, ALERTA"]},
        {"entradas": ["1", "S5", "80", "fim"], "esperado": ["=== RELATÓRIO ===", "S5: 0 leituras, média 0.0, ok"]},
    ],
}

MINI = [
    M("m10-1", 10, 1, "Carteira de créditos de SMS", "Uma classe com saldo, histórico e regras: o jeito de modelar um plano de cliente.", "10.2", E(
        "Crie a classe `Carteira(cliente)` com `saldo` (começa em 0), a lista `historico` e os métodos `comprar(qtd)` e `usar(qtd)`. `usar` sem saldo mostra `Saldo insuficiente` e não registra nada. Cada operação que deu certo entra no histórico como `+100` ou `-30`. Leia comandos `comprar 100` / `usar 30` até `fim` e mostre `AgroVale: saldo 70` e `Histórico: +100 -30`.",
        [(["AgroVale", "comprar 100", "usar 30", "usar 500", "fim"], "Saldo insuficiente\nAgroVale: saldo 70\nHistórico: +100 -30"),
         (["Lago", "fim"], "Lago: saldo 0\nHistórico: vazio")],
        ["comprar: self.saldo += qtd e self.historico.append(f\"+{qtd}\").",
         "No fim, \" \".join(c.historico) ou \"vazio\" se a lista estiver vazia."],
        '''
class Carteira:
    def __init__(self, cliente):
        self.cliente = cliente
        self.saldo = 0
        self.historico = []

    def comprar(self, qtd):
        self.saldo += qtd
        self.historico.append(f"+{qtd}")

    def usar(self, qtd):
        if qtd > self.saldo:
            print("Saldo insuficiente")
        else:
            self.saldo -= qtd
            self.historico.append(f"-{qtd}")

c = Carteira(input("Cliente? "))
while True:
    linha = input("Comando (ou fim)? ")
    if linha == "fim":
        break
    partes = linha.split()
    qtd = int(partes[1])
    if partes[0] == "comprar":
        c.comprar(qtd)
    elif partes[0] == "usar":
        c.usar(qtd)
print(f"{c.cliente}: saldo {c.saldo}")
if len(c.historico) > 0:
    print("Histórico:", " ".join(c.historico))
else:
    print("Histórico: vazio")
''', deve=[r"class Carteira", r"def usar\(self"])),
    M("m10-2", 10, 2, "Frota de sensores", "Tipos diferentes de sensor, cada um com a sua regra de alerta, tratados do mesmo jeito.", "10.6", E(
        "Crie `Sensor(codigo, valor)` com `status()` que devolve `ok`, e as filhas `SensorVazao` (ALERTA acima de 500) e `SensorPressao` (ALERTA abaixo de 2 ou acima de 6), cada uma com a sua `unidade` (`L/h` e `bar`) passada ao `super().__init__`. Leia linhas `tipo codigo valor` (`vazao S1 620`) até `fim`; tipo desconhecido mostra `Tipo desconhecido: nivel`. No fim, mostre cada sensor `S1: 620.0 L/h - ALERTA` e `Alertas: 1 de 3`.",
        [(["vazao S1 620", "pressao P1 4.5", "nivel N1 3", "pressao P2 1.2", "fim"],
          "Tipo desconhecido: nivel\nS1: 620.0 L/h - ALERTA\nP1: 4.5 bar - ok\nP2: 1.2 bar - ALERTA\nAlertas: 2 de 3"),
         (["fim"], "Alertas: 0 de 0")],
        ["Sensor.__init__(self, codigo, valor, unidade). A filha: def __init__(self, codigo, valor): super().__init__(codigo, valor, \"L/h\").",
         "No relatório, chame s.status(): cada objeto usa a regra da sua classe."],
        '''
class Sensor:
    def __init__(self, codigo, valor, unidade):
        self.codigo = codigo
        self.valor = valor
        self.unidade = unidade

    def status(self):
        return "ok"

class SensorVazao(Sensor):
    def __init__(self, codigo, valor):
        super().__init__(codigo, valor, "L/h")

    def status(self):
        if self.valor > 500:
            return "ALERTA"
        return "ok"

class SensorPressao(Sensor):
    def __init__(self, codigo, valor):
        super().__init__(codigo, valor, "bar")

    def status(self):
        if self.valor < 2 or self.valor > 6:
            return "ALERTA"
        return "ok"

frota = []
while True:
    linha = input("tipo codigo valor (ou fim)? ")
    if linha == "fim":
        break
    tipo, codigo, valor = linha.split()
    if tipo == "vazao":
        frota.append(SensorVazao(codigo, float(valor)))
    elif tipo == "pressao":
        frota.append(SensorPressao(codigo, float(valor)))
    else:
        print("Tipo desconhecido:", tipo)
alertas = 0
for s in frota:
    print(f"{s.codigo}: {s.valor} {s.unidade} - {s.status()}")
    if s.status() == "ALERTA":
        alertas += 1
print(f"Alertas: {alertas} de {len(frota)}")
''', deve=[r"class SensorVazao\(Sensor\)", r"class SensorPressao\(Sensor\)", r"super\(\)\.__init__\("])),
    M("m10-3", 10, 3, "Fila de chamados", "A fila de suporte por ordem de chegada, com chamados como dataclass e erro próprio para a fila vazia.", "10.9", E(
        "Crie a dataclass `Chamado(numero: int, cliente: str, assunto: str)`, a exceção `FilaVazia(Exception)` e a classe `Fila` com `abrir(cliente, assunto)` (numera a partir de 1 e devolve o chamado) e `atender()` (tira o primeiro da fila ou lança `FilaVazia(\"nenhum chamado na fila\")`). Comandos até `fim`: `abrir;cliente;assunto` mostra `Aberto #1`; `atender` mostra `Atendendo #1 AgroVale: vazamento` ou `Aviso: nenhum chamado na fila`. No fim, `Na fila: 1`.",
        [(["abrir;AgroVale;vazamento", "abrir;Rio Azul;senha", "atender", "fim"], "Aberto #1\nAberto #2\nAtendendo #1 AgroVale: vazamento\nNa fila: 1"),
         (["atender", "abrir;Lago;leitura", "atender", "atender", "fim"], "Aviso: nenhum chamado na fila\nAberto #1\nAtendendo #1 Lago: leitura\nAviso: nenhum chamado na fila\nNa fila: 0")],
        ["Na Fila: self.chamados = [] e self.proximo = 1. atender usa self.chamados.pop(0).",
         "Com a dataclass, c.numero, c.cliente e c.assunto já existem. O except FilaVazia as e mostra o aviso."],
        '''
from dataclasses import dataclass

@dataclass
class Chamado:
    numero: int
    cliente: str
    assunto: str

class FilaVazia(Exception):
    """A fila não tem chamados."""

class Fila:
    def __init__(self):
        self.chamados = []
        self.proximo = 1

    def abrir(self, cliente, assunto):
        c = Chamado(self.proximo, cliente, assunto)
        self.chamados.append(c)
        self.proximo += 1
        return c

    def atender(self):
        if len(self.chamados) == 0:
            raise FilaVazia("nenhum chamado na fila")
        return self.chamados.pop(0)

fila = Fila()
while True:
    linha = input("Comando (ou fim)? ")
    if linha == "fim":
        break
    if linha == "atender":
        try:
            c = fila.atender()
            print(f"Atendendo #{c.numero} {c.cliente}: {c.assunto}")
        except FilaVazia as e:
            print("Aviso:", e)
    else:
        partes = linha.split(";")
        c = fila.abrir(partes[1], partes[2])
        print(f"Aberto #{c.numero}")
print("Na fila:", len(fila.chamados))
''', deve=[r"@dataclass", r"class FilaVazia\(Exception\)", r"raise FilaVazia"])),
]

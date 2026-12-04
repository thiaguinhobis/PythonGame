# CORREIO DA TRAMA: Currículo completo
### Fonte de verdade do conteúdo · do zero absoluto ao nível profissional

> **Como usar este arquivo (para o Claude Code):**
> - Cada linha ou bloco aqui vira um arquivo `content/missions/Wx/<id>.json` no formato da seção 12 do `GAME_DESIGN.md`.
> - **Mundos 0, 1 e 2 estão detalhados ao máximo** (aula, prever, modificar, criar, testes, erros esperados). Use-os como **padrão de qualidade** para escrever os mundos seguintes, que estão especificados em tabela (conceitos, tarefa, casos difíceis).
> - **Regra de ouro:** nenhuma missão pode cobrar algo que ainda não foi ensinado. O script `validate-content` verifica isso.
> - Textos ao jogador: curtos, em PT-BR, com humor leve. Código e API sempre em inglês.
> - Cada missão de conceito novo segue as 7 fases do PRIMM (Briefing, Aula, Prever, Investigar, Modificar, Criar, Entregar).
>
> **Tamanho:** cerca de 130 missões (incluindo bosses, expedições, Terra e projetos). Ritmo previsto: **22 a 26 semanas a 5h por semana** (15 min nos dias úteis + 2h no fim de semana).

---

## Mapa de cobertura do Python (checklist)

Todo item precisa aparecer em pelo menos uma missão. O validador gera este relatório.

| Tema | Itens | Missões |
|---|---|---|
| Fundamentos | o que é programa, interpretador, console, executar, comentários | W0-01, W0-02 |
| Saída | `print`, várias linhas, `print()` vazio, `sep`, `end` | W0-01, W0-02, W6-08 |
| Strings básicas | aspas simples/duplas, aspas dentro de aspas, `\n`, `\t`, `\\`, string multilinha | W0-02, W6-08 |
| Variáveis | atribuição, reatribuição, nomes válidos, snake_case, maiúsculas importam | W0-03 |
| Tipos | `int`, `float`, `str`, `bool`, `type()`, `None` | W0-04, W4-03 |
| Operadores | `+ - * / // % **`, precedência, parênteses, `+=` etc., `str + str`, `str * int` | W0-06 |
| Entrada | `input()`, conversão `int()`/`float()`/`str()`/`bool()` | W0-07, W6-08 |
| Formatação | f-strings, `:.2f`, alinhamento `:>10`, `:<10`, `:^10` | W0-07, W0-08, W1-06 |
| Funções embutidas | `round`, `abs`, `min`, `max`, `len`, `sum`, `sorted`, `any`, `all` | W1-01, W1-02, W3-06, W5-03, W5-07 |
| Métodos de string | `upper`, `lower`, `title`, `strip`, `replace`, `find`, `rfind`, `count`, `startswith`, `endswith`, `isdigit`, `isalpha`, `split`, `join` | W1-02, W1-05, W2-06, W4-10 |
| Índice e fatiamento | índice 0, negativo, `[a:b]`, `[::passo]`, `[::-1]`, `IndexError` | W1-03, W1-04, W3-09 |
| Booleanos | `True`/`False`, comparações, `==` × `=`, `and`/`or`/`not`, comparação encadeada, truthiness | W2-01, W2-05, W2-06 |
| Condicionais | `if`, `else`, `elif`, aninhamento, expressão condicional, `match`/`case` | W2-02 a W2-08 |
| Repetição | `while`, contador, sentinela, `while True` + `break`, `continue`, `for`, `range(a,b,c)`, laços aninhados, `else` em laço | W3-01 a W3-05, W3-12, W3-17 |
| Listas | literal, índice, mutabilidade, `append`, `insert`, `remove`, `pop`, `sort`, `sorted`, `reverse`, `index`, `count`, `clear`, `in`, fatiamento, cópia × alias, lista de listas, `enumerate`, `zip` | W3-07 a W3-12 |
| Funções | `def`, chamar, parâmetros × argumentos, `return` × `print`, `None`, padrão, nomeados, retorno múltiplo, escopo, `global`, docstring, decomposição, type hints | W4-01 a W4-07, W6-08, W9-06 |
| Dicionários | criar, acessar, `get`, inserir/atualizar, `del`, `in`, `keys`/`values`/`items`, contador, aninhados, `setdefault` | W4-08, W4-09, W6-01, W6-02 |
| Tuplas | imutabilidade, desempacotamento, troca de valores, registros | W4-05, W5-01 |
| Sets | criar, `add`, `remove`, `in`, união, interseção, diferença, `set()` × `{}` | W5-04 |
| Comprehensions | de lista com `if`, de dict, de set, expressão geradora | W5-05, W5-07 |
| Funções avançadas | `*args`, `**kwargs`, desempacotar com `*`/`**`, funções como valor, `lambda`, `map`/`filter`, recursão | W5-03, W5-06, W5-07, W5-08 |
| Mutabilidade | objetos mutáveis em funções, `is` × `==`, `is None`, cópia rasa × profunda | W3-09, W6-03, W7-09 |
| Exceções | `try`/`except`/`else`/`finally`, várias exceções, `as e`, hierarquia, `raise`, exceções próprias | W6-04 a W6-07, W9-07 |
| Detalhes do PCEP | literais `0b`/`0o`/`0x`, notação científica, `_` em números, operadores bit a bit, tabela de precedência, `bool()` de valores, `sep`/`end` | W6-08 |
| Módulos | `import`, `from ... import`, `as`, módulo próprio, `if __name__ == "__main__"` | W7-01, W7-10 |
| Biblioteca padrão | `math`, `random`, `datetime`, `pathlib`, `os`, `csv`, `json`, `re`, `collections` (`Counter`, `defaultdict`, `deque`), `copy`, `heapq`, `itertools` (intro), `sys.argv` | W7-01 a W7-09, W8-01, W9-11, W9-12 |
| Arquivos | `open`, modos `r`/`w`/`a`, `with`, `read`/`readlines`/iteração, `write`, encoding, `FileNotFoundError` | W7-03, W7-04 |
| Dados | CSV, JSON, regex, pandas (ler, filtrar, ordenar, agrupar, estatística) | W7-06, W7-07, W7-08, W7-11 |
| POO | `class`, `__init__`, `self`, atributos, métodos, `__str__`/`__repr__`, atributo de classe × instância, herança, `super()`, `isinstance`, composição, `_privado`, `@property`, `@dataclass` | W9-01 a W9-06 |
| Iteração avançada | `iter`/`next`, `yield`, geradores | W9-09 |
| Algoritmos | busca linear e binária, ordenação simples, noção de eficiência, grafo, BFS, Dijkstra | W9-10 a W9-12 |
| Qualidade | debugging (traceback, prints, passo a passo, depurador do VS Code), testes (`assert`, pytest), PEP 8, refatoração, revisão de código de IA | W5-09, W8-04, W8-07, W8-08, W9-08, W10-01, W10-06 |
| Ambiente real | terminal, REPL, scripts, `pip`, `venv`, `requirements.txt`, Git, GitHub, README | T-01 a T-03, W8-01 a W8-06 |
| Avançado | decorators, closures, context managers, APIs HTTP/JSON, `async`/`await` (intro), agentes (conceito) | W10-03 a W10-05, W10-07, W10-09 |
| Trabalho real (contratos) | revisar código de IA e explicar por escrito, provar bug com teste, comparar duas respostas (A × B), escrever enunciado + solução de referência + testes | C1-1, C1-2, C1-3, C2-1, C2-2, C2-3 |

---

## Legenda
📘 conceito novo (7 fases) · 📦 prática · 🔍 leitura · 🚀 cena 3D · 🧭 expedição · 👑 boss · 🌍 Terra (VS Code) · 🛠️ projeto · ⭐extra opcional
**Selo:** o selo da Tia Nanda que a missão exige ou libera.

---

# MUNDO 0: AGÊNCIA CENTRAL (Degrau 1, prova de conceito)
**Regra estranha:** "Nada sai sem crachá, e tudo precisa de etiqueta."
**Meta do mundo:** sair do zero absoluto e terminar o **primeiro programa completo** (calculadora de frete + câmbio), sem instalar nada.
**Selos:** Crachá (automático), Voz (comprado depois da W0-06).
**Tempo estimado:** 2h30 a 3h30.

---

### 🧠 Oficina de Lógica do Mundo 0 (F10a, LOGICA.md)
Quebra-cabeças de tocar, sem digitar código. Estrelas pelas tentativas (⭐⭐⭐ sem erro).
| Missão | Onde fica | Conceitos | Quebra-cabeças |
|---|---|---|---|
| L0-1 🧠 O robô literal | antes da W0-01 | algoritmo, pensamento computacional | ordenar o café (com peça intrusa), o passo esquecido, a ordem importa, viu um padrão? (prévia do laço) |
| L0-2 🧠 O que importa? | antes da W0-01 (a W0-01 espera ela) | abstração, entrada → processamento → saída, decomposição | dados que importam no frete, radar (entra/processa/sai), decompor a calculadora, por onde começar |
| L0-3 🧠 Teste de mesa | depois da W0-06 (a W0-07 espera ela) | teste de mesa, variáveis, atribuição | tabela de variáveis linha por linha, a conta que não se refaz sozinha, ache o erro de lógica |
| L0-4 🧠 Pseudocódigo e fluxograma | depois da W0-07 (a W0-08 espera ela) | pseudocódigo, fluxograma, algoritmo | ordenar o pseudocódigo, seguir o fluxograma, teste de mesa com decisão (caso de borda: 10 não é maior que 10), LEIA → `input()` |

### W0-01 📘 Primeiro dia
- **Conceitos:** o que é um programa, o que é código, o que é Python, console, executar, `print`, texto entre aspas.
- **Briefing:** a Chefe Marga atropela o jogador na porta: "Você é o novato? Ótimo. Aqui tudo funciona com Python. O Pip te explica. Tenho 40 entregas atrasadas!"
- **Aula do Pip (4 cartões):**
  1. *Programa é uma receita.* O computador segue instruções na ordem, uma de cada vez, sem adivinhar nada.
  2. *Python é a língua da receita.* Você escreve instruções em Python e o computador executa.
  3. *O console é onde o computador responde.* `print(...)` manda escrever algo no console. Exemplo: `print("Olá, Trama!")` com ▶.
  4. *Texto vai entre aspas.* Sem aspas, o Python acha que é um nome de alguma coisa. Exemplo: `print(Olá)` com ▶ dá erro e o Pip explica.
- **Prever:** `print("Pacote 1")` / `print("Pacote 2")` → o que aparece e em que ordem? (A: as duas linhas na ordem; B: só a última; C: erro.)
- **Investigar:** rodar passo a passo e ver cada linha acender e o console crescer.
- **Modificar:** código inicial `print("Bom dia, Marga!")` → trocar para `"Bom dia, Pip!"`.
- **Criar:** escrever 3 linhas: "Meu primeiro dia", "Sou entregador do Correio", "Vamos trabalhar!".
- **Testes:** `stdout` exato, 3 linhas (visível). Escondido: nenhum.
- **Erros esperados e explicação do Pip:**
  - aspas sem fechar (`SyntaxError: unterminated string literal`): "Você abriu as aspas e não fechou."
  - `Print(...)` com P maiúsculo (`NameError`): "No Python, maiúsculas importam: é `print`, tudo minúsculo."
  - parêntese faltando: "Todo parêntese que abre precisa fechar."
- **Recompensa:** 20 🪙. Manual: "print", "string (texto)". Vocabulário: *print, string, run, console*.

### W0-02 📘 Recados com comentários
- **Conceitos:** comentários `#`, `print()` vazio (linha em branco), aspas simples × duplas, aspas dentro de aspas, `\n` (nova linha) e `\t` (tabulação).
- **Briefing:** a Marga deixa recados nas caixas, e o Pip mostra como escrever lembretes que o computador ignora.
- **Aula:**
  1. `#` começa um comentário. O Python ignora o resto da linha. Serve para você e para outras pessoas entenderem o código.
  2. `print()` sem nada pula uma linha.
  3. Aspas simples ou duplas funcionam igual. Para usar uma aspa dentro do texto, use a outra por fora: `print("Caixa 'frágil'")`.
  4. `\n` dentro do texto quebra a linha. `\t` dá um espaço de tabulação.
- **Prever:** `print("A\nB")` → quantas linhas aparecem?
- **Modificar:** acrescentar um comentário que explique o código e uma linha em branco entre dois recados.
- **Criar:** imprimir uma etiqueta de 3 linhas usando **um único** `print` com `\n`, com a palavra `'FRÁGIL'` entre aspas simples dentro do texto.
- **Testes:** `stdout` com as 3 linhas; `ast` = só 1 chamada de `print` (⭐⭐).
- **Erros esperados:** usar o mesmo tipo de aspa dentro e fora (`SyntaxError`).
- **Recompensa:** 20 🪙. Manual: "comentários", "caracteres especiais". Vocabulário: *comment, quote, new line*.

### W0-03 📘🚀 O crachá
- **Conceitos:** variável, atribuição com `=`, `print(variavel)` × `print("variavel")`, reatribuição, regras de nome (sem espaço, sem começar com número, sem acento recomendado, snake_case), maiúsculas importam.
- **Briefing:** o crachá do Correio é uma máquina que só aceita Python. Cena: o entregador "sem rosto" ao lado da máquina.
- **Aula:**
  1. *Variável é uma etiqueta numa caixa.* `courier_name = "Thiago"` guarda o texto na caixa chamada `courier_name`.
  2. `print(courier_name)` mostra o **conteúdo** da caixa. Já `print("courier_name")` mostra o **texto** "courier_name".
  3. Você pode trocar o conteúdo: `courier_name = "Thi"` (reatribuição). Vale o último valor.
  4. Nomes: letras, números e `_`; não começa com número; sem espaço. Use `snake_case` (palavras separadas por `_`).
- **Prever:** `x = "A"` / `x = "B"` / `print(x)` → ?
- **Investigar:** passo a passo com o **painel de variáveis** mostrando a caixa mudando.
- **Modificar:** `courier_name = "___"` → o jogador põe o próprio nome. O crachá 3D mostra o nome flutuando sobre o personagem.
- **Criar:** criar `courier_name` e `home_world`, e imprimir os dois em linhas separadas.
- **Testes:** `variables` (`courier_name` existe e é texto não vazio; `home_world` existe); `stdout` contém os dois valores.
- **Erros esperados:** `courier name = ...` (`SyntaxError`: "nome de variável não pode ter espaço"); `2nome` (`SyntaxError`); usar a variável antes de criar (`NameError`).
- **Efeito 3D:** o nome aparece no crachá e o personagem acena.
- **Recompensa:** 25 🪙. Manual: "variáveis". Vocabulário: *variable, value, assign*.

### W0-04 📘🚀 Ficha completa
- **Conceitos:** tipos `int`, `float`, `str`, `bool`; `type()`; `True`/`False` com maiúscula; diferença entre `23` e `"23"`.
- **Briefing:** o crachá precisa da ficha completa para liberar o uniforme.
- **Aula:**
  1. `int` = número inteiro (`23`). `float` = número com ponto decimal (`1.78`, sempre **ponto**, não vírgula).
  2. `str` = texto (`"teal"`). `bool` = verdadeiro ou falso (`True`, `False`, com a primeira letra maiúscula).
  3. `type(x)` diz o tipo. `print(type(1.78))` → `<class 'float'>`.
  4. `23` é número; `"23"` é texto que *parece* número. Isso vai importar muito (aparece o Pacote-Mímico, de relance).
- **Prever:** `print(type("5"))` → int ou str?
- **Modificar:** ficha pronta com `age = "23"` (errado). Corrigir para que `age` seja `int`.
- **Criar:** o bloco completo da seção 6 do GDD (`courier_name`, `age`, `height`, `uniform_color`, `has_cap`, `backpack_style`) e imprimir o tipo de `height` e de `has_cap`.
- **Testes:** `variables` com o tipo de cada variável; `stdout` contém `<class 'float'>` e `<class 'bool'>`. Escondido: `height` entre 1.2 e 2.3 (modelo realista) e cor válida (lista de nomes aceitos ou `#hex`).
- **Erros esperados:** `true` minúsculo (`NameError`); `1,78` com vírgula (vira uma tupla, e o Pip explica: "No Python o decimal é com ponto"); cor sem aspas (`NameError`).
- **Efeito 3D:** o modelo muda de altura, de cor do uniforme e de boné **a cada execução**.
- **Recompensa:** 30 🪙 + cosmético "boné do Correio". Manual: "tipos de dados". Vocabulário: *integer, float, boolean, type*.

### W0-05 📘🚀 Primeira entrega
- **Conceitos:** chamar uma função pronta, argumento entre parênteses, objeto e ponto (`courier.walk`), algoritmo = sequência ordenada, a ordem importa, esquecer `()` não executa nada.
- **Briefing:** primeira entrega: levar o pacote da esteira até o balcão da Marga, dentro do salão.
- **Aula:**
  1. Já existem comandos prontos para mover o entregador. `courier.walk(3)` = "entregador, ande 3 passos".
  2. O que vai entre parênteses é o **argumento** (o detalhe do pedido).
  3. `courier.turn("left")`, `courier.pick_up()`, `courier.deliver()`.
  4. Algoritmo = passos na ordem certa. Trocar a ordem muda o resultado.
- **Prever:** dado um mapa e 4 comandos, onde o entregador termina? (3 opções no mapa.)
- **Investigar:** passo a passo com a câmera seguindo.
- **Modificar:** sequência pronta com um passo errado (`turn("left")` no lugar de `"right"`). Corrigir.
- **Criar:** do início até o pacote (`pick_up`) e até o balcão (`deliver`), na cena `agency_hall`.

### W0-05b 🪪 Seu nome no código (Mundo Programável)
- **Conceitos:** objeto, método (ação, com parênteses) × atributo (característica, sem parênteses), atributo "ao vivo" muda com `=`, só leitura, `help()` e `dir()`, a nave `pardal`.
- **Briefing:** o sistema do Correio cadastrou o jogador: o nome do crachá vira um objeto no código (`thiago`), e `courier` continua sendo um apelido.
- **Aula:** você é um objeto · por que minúsculo e sem acento (regras de nome da W0-03) · método × atributo · atributos ao vivo (`uniform_color`, `has_cap`, `height`) · só leitura (`position`, `facing`) · a nave (`pardal.color`, `pardal.name`) · `help()` e `dir()`.
- **Prever:** `facing` antes e depois de `turn("left")`; `pardal.color = "blue"` e `print`.
- **Investigar:** `help(thiago)` e `dir(pardal)`: o que é ao vivo? quantos 🔒?
- **Modificar:** cor em português e `"False"` entre aspas: corrigir para `purple` e `False`.
- **Criar:** mudar a cor do uniforme, pintar e dar nome à nave e mostrar o nome com `print` (testes `state`).
- **Depois:** abre a **🛠️ Oficina do Pardal** (modo livre, com desafios opcionais na parede).
- **Testes:** `world` (`all_delivered`); ⭐⭐ combustível ≤ 14 ações. Escondido: nenhum (os testes de variação de cena só começam no Mundo 2).
- **Erros esperados:** `courier.walk` sem parênteses (o Pip avisa: "Você apontou para o comando, mas não mandou executar. Faltou o `()`"); bater na parede (o mundo para e o Pip mostra onde); `turn("esquerda")` (o Pip diz que a API é em inglês: `"left"`).
- **Recompensa:** 30 🪙. Manual: "chamar funções", "API do entregador". Vocabulário: *walk, turn, pick up, deliver, argument*.

### W0-06 📘 A balança
- **Conceitos:** `+ - * /`, `//` (divisão inteira), `%` (resto), `**` (potência), precedência (`**` > `* / // %` > `+ -`), parênteses, `/` sempre dá `float`, `+=`, `-=`, `*=`; `"a" + "b"` junta textos; `"ab" * 3` repete.
- **Briefing:** a balança da Agência quebrou. O Pip vai fazer as contas por código.
- **Aula:**
  1. Operadores básicos com exemplos de pesos.
  2. `//` e `%`: 17 pacotes em caixas de 5 → `17 // 5 = 3` caixas cheias e `17 % 5 = 2` sobrando.
  3. Precedência: `2 + 3 * 4` é 14, não 20. Use parênteses para deixar claro.
  4. `total += 5` é o mesmo que `total = total + 5`.
  5. Com textos: `+` junta e `*` repete. `"5" + "5"` = `"55"` (aparece o Mímico de novo).
- **Prever:** `print(7 / 2)`, `print(7 // 2)`, `print(7 % 2)`, `print(2 ** 3)`.
- **Modificar:** corrigir a fórmula `preco = 5 + 2 * peso + 1` para que a taxa de 1 seja somada **antes** de multiplicar (usar parênteses, conforme o enunciado).
- **Criar:** com `pacotes = 47` e `capacidade = 6`, mostrar: caixas cheias, pacotes que sobram e o total de caixas necessárias (cheias + 1 se sobrar algo; aqui é `(pacotes + capacidade - 1) // capacidade`, apresentado como "truque do arredondamento para cima" num cartão extra).
- **Testes:** `stdout` com 7, 5, 8. Escondido: `variables` trocando os valores (`pacotes = 48` → 8, 0, 8), **injetados pelo runner** sobrescrevendo as variáveis do topo. Isso obriga a usar variáveis, não números escritos à mão.
- **Erros esperados:** dividir por zero (`ZeroDivisionError`), explicado pelo Pip.
- **Depois da missão:** a Tia Nanda abre o **Selo Voz** (input) por 30 🪙.
- **Recompensa:** 35 🪙. Manual: "operadores", "precedência". Vocabulário: *remainder, quotient, power*.

### W0-07 📘 Conversa com o Pip
- **Selo:** Voz.
- **Conceitos:** `input()` (pausa e espera a digitação), `input` **sempre devolve `str`**, `int()`, `float()`, `str()`, f-strings `f"...{var}..."`, concatenação × f-string. **Primeiro Mapa 5Qs escrito em comentários.**
- **Briefing:** o Pip quer conhecer o novato e faz perguntas no console.
- **Aula:**
  1. `nome = input("Seu nome: ")` pergunta e guarda a resposta.
  2. **Tudo o que vem do `input` é texto.** `idade = input(...)` → `"23"`. Para conta: `int(idade)`.
  3. `float("1.78")` → `1.78`; `str(23)` → `"23"`.
  4. f-string: `print(f"Olá, {nome}! Você tem {idade} anos.")`.
  5. **Seu Bento entra:** "Antes de escrever, faça o mapa." Ele mostra o formato dos 5 comentários (ENTRADA, FAZER, RESTRIÇÕES, RESULTADO, PASSOS).
- **Prever:** `x = input()` (o jogador digita 5) / `print(x + x)` → `55` ou `10`?
- **Investigar:** passo a passo com o painel de variáveis mostrando `'5'` com aspas (tipo `str`).
- **Modificar:** `ano = input("Ano de nascimento: ")` / `print(2026 - ano)` → corrigir o `TypeError`.
- **Criar:** perguntar nome e ano de nascimento e responder `"<nome>, em 2030 você terá <x> anos."`. Mapa 5Qs obrigatório em comentários.
- **Testes:** `stdout` com `inputs: ["Ana", "2000"]` → `"Ana, em 2030 você terá 30 anos."` (visível); `["Bia", "1999"]` → 31 (escondido, revelado pela restrição "converter o ano para número").
- **Erros esperados:** `TypeError` de `str - int` (o Pip mostra o Mímico: "Esse '2000' é um texto disfarçado!"); `int("dois mil")` (`ValueError`, apresentado aqui e tratado no Mundo 6).
- **Recompensa:** 40 🪙. Manual: "input", "conversão", "f-strings", "Método 5Qs". Vocabulário: *input, convert, prompt*.

### W0-08 🧭 Calculadora de frete (primeiro projeto completo)
- **Conceitos:** juntar tudo (input + conversão + operações + f-string `:.2f`).
- **Briefing:** cliente na linha, e a Marga deu o endereço errado de novo. "Esquece o endereço, calcula o frete!" Regra: **R$ 5,00 fixo + R$ 2,00 por kg + R$ 0,50 por km**.
- **Aula (1 cartão):** `{valor:.2f}` mostra 2 casas decimais.
- **Criar:** pedir peso (kg) e distância (km); mostrar `Frete: R$ X.XX`. Mapa 5Qs obrigatório.
- **Testes (visíveis):** `["2", "10"]` → `Frete: R$ 14.00`; `["0.5", "0"]` → `Frete: R$ 6.00`. **Escondido:** `["1.25", "3"]` → `Frete: R$ 9.00` (restrição: "peso com casas decimais", que pega quem usou `int()`).
- **⭐⭐:** até 6 linhas de código (sem contar comentários).
- **Efeito 3D:** a balança da Agência mostra o valor e a esteira leva o pacote ao portal.
- **Recompensa:** 50 🪙. Esta é a "prova de conceito" do Degrau 1.

### W0-09 📦 Câmbio da Trama
- **Conceitos:** `round(x, n)`, mais f-strings, `//` e `%` aplicados.
- **Briefing:** clientes de outros mundos pagam em **créditos da Trama** (₮). A Tia Nanda precisa converter reais em créditos e calcular o troco em moedas.
- **Aula (2 cartões):** `round(3.14159, 2)` → `3.14`. Diferença entre arredondar com `round` e só **mostrar** arredondado com `:.2f`.
- **Criar (parte A):** pedir valor em reais e cotação (reais por crédito); mostrar `"R$ 50.00 = ₮ 12.50"`.
- **Criar (parte B):** pedir um valor de troco em **centavos de crédito** (inteiro) e mostrar quantas moedas de 25, de 10 e de 1 (usar `//` e `%` em sequência).
- **Testes:** A: `["50", "4"]` → `R$ 50.00 = ₮ 12.50`; escondido `["10", "3"]` → `₮ 3.33`. B: `["68"]` → `25: 2 | 10: 1 | 1: 8`; escondido `["0"]` → `25: 0 | 10: 0 | 1: 0`; `["100"]` → `25: 4 | 10: 0 | 1: 0`.
- **Recompensa:** 45 🪙. **Ponte com a vida real:** cartão extra "Mude para real → dólar com a cotação de hoje".

### W0-B 👑 Pacote-Mímico
- **Erro-tema:** `TypeError` / `ValueError`: textos que fingem ser números.
- **Cinemática:** um pacote na esteira abre os olhos: "Eu sou o número 5!". O Pip escaneia: `"5"`. É uma `str`.
- **Mapa 5Qs** obrigatório para as 3 fases (o jogador escreve uma vez, no topo).
- **Fase 1 (vida 1/3):** pedir dois pesos e mostrar `Total: X kg` (1 casa decimal). Teste: `["2.5", "5"]` → `Total: 7.5 kg`.
- **Fase 2 (vida 2/3):** pedir três pesos e mostrar a média com 1 casa decimal. Teste: `["1", "2", "4"]` → `Média: 2.3 kg`.
- **Fase 3 (vida 3/3):** pedir nome do cliente e peso e mostrar `Pacote de <nome>: <peso> kg | Frete: R$ X.XX` (fórmula da W0-08, sem distância: 5 + 2 × peso).
- **Testes escondidos (fraquezas):** pesos inteiros digitados sem ponto (`"3"`), decimais pequenos (`"0.25"`), que pega quem usou `int` (o Mímico ri e se regenera).
- **Vitória:** o Mímico vira um pacote comum e é entregue. A Marga: "Nada mal pra um novato."
- **Recompensa:** 80 🪙 + **cargo "Entregador"** + o Pardal é liberado para voar. Ao entrar no Pardal, abre o Mapa da Trama.

---

# MUNDO 1: TARSIS (Degrau 1→2, números e textos precisos)
**Regra estranha:** "Cada gota é contada." Tudo em Tarsis é medido e etiquetado com precisão.
**Problema:** seca. A água precisa ser dividida entre os bairros, e quem decide a divisão são os moradores.
**Selo:** Etiqueta (métodos de string, índice, fatiamento), comprado na W1-02.
**NPCs:** **Anciã Sora** (líder da cisterna), **Dudu** (menino curioso que anota tudo).
**Tempo estimado:** 2h a 3h.

### W1-01 📘 As cisternas
- **Conceitos:** funções embutidas que **devolvem valor**: `round`, `abs`, `min`, `max` (com 2 ou mais argumentos); guardar o resultado numa variável.
- **Aula:** "Algumas funções fazem coisas (`print`), outras **respondem** com um valor (`max(3, 7)` responde 7)." Exemplo: `maior = max(c1, c2, c3)`.
- **Prever:** `print(abs(-4) + max(1, 9, 3))`.
- **Modificar:** calcular a diferença entre a cisterna mais cheia e a mais vazia.
- **Criar:** com 3 leituras (variáveis `c1`, `c2`, `c3` em litros, que podem ser negativas por **erro de sensor**), mostrar: maior, menor, média arredondada a 1 casa e a "variação" (maior − menor).
- **Testes:** valores injetados (visível `1200, 800, 950`; escondido com uma leitura negativa `-30`, em que o enunciado manda usar o **valor absoluto** de cada leitura antes de tudo).
- **Recompensa:** 35 🪙. Vocabulário: *absolute, maximum, minimum, average*.

### W1-02 📘 Os nomes dos bairros
- **Selo:** Etiqueta (comprado no início da missão).
- **Conceitos:** **método** com ponto: `texto.upper()`, `.lower()`, `.title()`, `.strip()`, `.replace(a, b)`; `len(texto)`; strings não mudam (o método devolve uma nova).
- **Aula:** "Método é uma função que pertence a um valor. `"tarsis".upper()` → `"TARSIS"`." E: `nome.strip()` não muda `nome`; é preciso guardar: `nome = nome.strip()`.
- **Prever:** `s = " oasis "` / `s.upper()` / `print(s)` → ? (pegadinha: não guardou).
- **Modificar:** limpar `"  setor   NORTE "` para `"Setor Norte"` (strip + title; espaços internos múltiplos com `.replace("  ", " ")` repetido, sem loop).
- **Criar:** pedir o nome de um bairro digitado de qualquer jeito e mostrar a etiqueta oficial: `"BAIRRO: <Title Case> (<n> letras)"`, onde n = `len` do nome limpo.
- **Testes:** `["  vila das dunas "]` → `BAIRRO: Vila Das Dunas (14 letras)`; escondido `["OÁSIS"]` → `BAIRRO: Oásis (5 letras)`.
- **Recompensa:** 35 🪙. Vocabulário: *method, upper case, strip, length*.

### W1-03 📘 Códigos de rastreio
- **Conceitos:** índice `s[0]`, **começa em 0**, `s[-1]` (último), `IndexError`.
- **Aula:** analogia das casas numa rua que começa na casa 0. `codigo = "TRS42"` → `codigo[0]` é `"T"` e `codigo[4]` é `"2"`; `codigo[5]` dá erro. Índice negativo conta de trás para a frente.
- **Prever:** `print("PARDAL"[2])`.
- **Investigar:** visual de **caixinhas numeradas** sobre cada letra (componente de UI reutilizável).
- **Criar:** pedir um código e mostrar o primeiro caractere, o último e o terceiro.
- **Testes:** `["TRS42"]` → `T 2 S`; escondido `["AB7"]` → `A 7 7` (pega quem usou `[4]` para "último").
- **Erros esperados:** `IndexError` com explicação visual das caixinhas.
- **Recompensa:** 35 🪙. Vocabulário: *index, character, out of range*.

### W1-04 📘 Recortes
- **Conceitos:** fatiamento `s[a:b]` (b não incluído), `s[:b]`, `s[a:]`, `s[::2]`, `s[::-1]` (inverter).
- **Aula:** "Fatia de pão: do índice a até **antes** do b." Caixinhas com a seleção destacada.
- **Prever:** `"TR2026NYM0042"[2:6]`.
- **Modificar:** extrair o mundo de destino (`NYM`) do código.
- **Criar:** do código fixo de 13 caracteres `TR` + ano (4) + mundo (3) + número (4), mostrar `Ano: 2026 | Mundo: NYM | Nº: 0042`.
- **Pacote misterioso (⭐extra):** um bilhete escrito ao contrário (`".lartnec oãçatse an uoçemoc ocE O"`): inverter com `[::-1]` revela a primeira pista sobre o Eco.
- **Testes:** dois códigos diferentes no mesmo formato (um escondido).
- **Recompensa:** 40 🪙.

### W1-05 📘 A lista de espera
- **Conceitos:** `in` / `not in` (devolve `True`/`False`), `.count()`, `.find()` (−1 se não achar), `.rfind()`, `.startswith()`, `.endswith()`. Primeira prévia de `bool` como resultado.
- **Aula:** `"Beto" in "Ana,Beto,Caio"` → `True`. `.find("Beto")` → posição. `.count(",") + 1` → número de nomes.
- **Prever:** `print("x" in "Tarsis")`.
- **Criar:** a lista de espera vem como **um texto** separado por vírgulas (`input`). Mostrar: quantas pessoas, se "Sora" está na lista (`True`/`False`), a posição do primeiro caractere do nome dela (ou −1) e se a lista termina com "Dudu".
- **Testes:** visível `["Ana,Sora,Dudu"]` → `3 True 4 True`; escondido `["Leo"]` → `1 False -1 False`.
- **Recompensa:** 35 🪙. Vocabulário: *contains, count, find, starts with*.

### W1-06 🧭 Divisão da água (expedição)
- **Conceitos:** tudo do Mundo 0 e 1 + alinhamento em f-string (`{x:>8}`, `{x:<12}`).
- **Briefing:** a Anciã Sora: "Não queremos que a máquina decida por nós. Queremos ver as opções."
- **Criar:** entrada: total de litros (int) e a população de 3 bairros (Norte, Centro, Sul). Mostrar uma **tabela** com 3 opções:
  1. **Igual:** `total // 3` para cada um, com a sobra (`% 3`) indo para a reserva.
  2. **Proporcional à população:** `round(total * pop / soma_pop)`.
  3. **Reserva de 10% + igual:** 10% guardado e o resto dividido igualmente com `//`.
- **Formato:** colunas alinhadas (largura 10, valores à direita).
- **Testes:** `stdout` com regex por linha (visíveis com 3000 litros; escondido com população zero em um bairro, que **não quebra** porque a soma não é zero: o enunciado garante soma > 0).
- **Efeito de história:** depois da entrega, os moradores **votam** (animação) e escolhem a opção 2. O jogador vê que **o programa deu opções e as pessoas decidiram**, uma semente da escolha final do jogo.
- **Índice de Adaptabilidade:** +1 se os nomes dos bairros e a porcentagem de reserva estiverem em variáveis no topo do código.
- **Recompensa:** 70 🪙.

### W1-B 👑 Miragem do Índice
- **Erro-tema:** índices e fatias, `IndexError` em strings.
- **Cinemática:** no deserto, os códigos de rastreio tremem como miragem e trocam de tamanho.
- **Fase 1:** códigos fixos `"TR-2026-NYM-0042"` → extrair ano, mundo e número com fatias.
- **Fase 2:** mostrar só os 4 últimos dígitos com índice negativo (`[-4:]`) e a "assinatura" (primeiro + último caractere).
- **Fase 3:** códigos com mundo de tamanho variável (`"TR-2026-CALIGO-0007"`, `"TR-2026-VELA-1200"`): extrair o mundo usando `.find("-", 3)` e `.rfind("-")` (a W1-05 ensinou `find` com o segundo argumento em um cartão).
- **Testes escondidos:** mundo com 3, 4 e 6 letras; número `0000`.
- **Recompensa:** 90 🪙 + **Selo Escolha disponível na loja** + Tarsis reconectada à Trama.

---

# MUNDO 2: VELA (Degrau 2a, decisões)
**Regra estranha:** "Nada acontece sem uma condição." Os moinhos de Vela só se movem se alguém disser *quando*.
**Problema:** as plantações precisam de quantidades diferentes de água conforme o clima. A irrigação liga na hora errada.
**Selo:** Escolha.
**NPCs:** **Seu Tião** (agricultor desconfiado de máquinas), **Lia** (engenheira dos moinhos).
**Tempo estimado:** 3h a 4h.

### W2-01 📘 Verdadeiro ou falso?
- **Conceitos:** `bool`, comparações `== != < > <= >=`, **`=` guarda e `==` compara**, comparar textos (diferencia maiúsculas).
- **Aula:** "Uma comparação é uma pergunta de sim ou não. `10 > 3` → `True`."
- **Prever:** 6 expressões rápidas (`5 == 5.0`, `"a" == "A"`, `3 != 3`...).
- **Criar:** pedir umidade (float) e mostrar `Seco: True/False` (seco = umidade < 30) e `Ideal: True/False` (ideal = umidade == 50).
- **Testes:** `["25"]` → `Seco: True` / `Ideal: False`; escondido `["30"]` → `Seco: False` (limite exato).
- **Erros esperados:** `if x = 5` aparece só depois; aqui, o Pip mostra a diferença entre `=` e `==` no painel de variáveis.
- **Recompensa:** 35 🪙. Vocabulário: *equal, greater than, less than, true, false*.

### W2-02 📘 Ligar a bomba
- **Selo:** Escolha.
- **Conceitos:** `if condição:`, os **dois pontos**, **indentação de 4 espaços** = bloco, o código depois do bloco roda sempre.
- **Aula:** "`if` é um porteiro: só deixa o bloco indentado rodar se a condição for `True`."
- **Prever:** um `if` falso com um `print` dentro e outro fora → o que aparece?
- **Investigar:** passo a passo mostrando a linha do bloco **pulada**.
- **Criar:** se umidade < 30, mostrar `Irrigação LIGADA` e chamar `world.activate("pump")`; no fim, sempre mostrar `Leitura registrada`.
- **Testes:** `stdout` + `world` (bomba ligada só no caso seco); escondido: umidade 30 (não liga).
- **Erros esperados:** `IndentationError` ("O Python usa espaços para saber o que está dentro do `if`"); esquecer `:` (`SyntaxError`).
- **Efeito 3D:** os aspersores ligam no campo.
- **Recompensa:** 40 🪙.

### W2-03 📘 Senão
- **Conceitos:** `else`.
- **Criar:** pacote leve (≤ 5 kg) vai de **bicicleta voadora**, senão vai no **Pardal**; mostrar o veículo e o custo (bike R$ 3,00 fixo; Pardal R$ 2,00/kg).
- **Pacote devolvido (revisão):** o frete da W0-08 agora mostra `Peso inválido` se o peso ≤ 0.
- **Testes:** 3 kg / 5 kg (limite) / 12 kg; e o pacote devolvido com `-1`.
- **Recompensa:** 35 🪙.

### W2-04 📘 Os três ventos
- **Conceitos:** `elif`, cadeia de decisões, **a ordem importa**, só o primeiro bloco verdadeiro roda. É a versão do "radar de velocidade" do curso de lógica.
- **Aula:** escada de decisões: vento ≤ 20 é calmo; ≤ 50 é forte; acima disso, tempestade.
- **Prever:** a mesma cadeia com a ordem invertida → o que acontece com vento 10?
- **Criar:** pedir a velocidade do vento e mostrar `Calmo` / `Forte` / `Tempestade` + o que o moinho faz (`world.activate("mill_slow"|"mill_fast"|"mill_lock")`).
- **Testes:** 10, 35, 80; **escondidos:** 20 e 50 (limites) e 50.1.
- **Recompensa:** 40 🪙. Vocabulário: *otherwise, else if, threshold*.

### W2-05 📘 Regras combinadas
- **Conceitos:** `and`, `or`, `not`, precedência (`not` > `and` > `or`), comparação encadeada `18 <= t <= 30`, tabela-verdade.
- **Aula:** o Pardal decola **se** vento ≤ 50 **e** visibilidade ≥ 2 km **e não** houver tempestade elétrica.
- **Prever:** 4 expressões com `and`/`or` misturados.
- **Criar:** função de decolagem (ainda sem `def`: código direto) com 3 entradas; mostrar `Decolar` ou `Aguardar`.
- **Testes:** combinações visíveis; escondidos: todos os limites (50, 2) e tempestade `True` com o resto perfeito.
- **Entrada booleana:** a tempestade vem como texto `"sim"`/`"não"` → `tempestade = resposta == "sim"`.
- **Recompensa:** 45 🪙.

### W2-06 📦 O endereço da Chefe
- **Conceitos:** validação de entrada; truthiness (`if texto:` → vazio é falso); `.isdigit()`, `.isalpha()`; `len`.
- **Briefing:** a Marga manda: "Setor 7B, ou 7, ou... sei lá." Endereço válido = começa com `"Setor "`, depois número só com dígitos, e no máximo 12 caracteres.
- **Criar:** pedir o endereço e mostrar `Endereço OK` ou o **motivo** do erro (vazio / não começa com "Setor " / número inválido / longo demais), com prioridade nessa ordem.
- **Testes:** 1 válido + 4 inválidos (2 escondidos: `""` e `"Setor 7B"`).
- **História:** o jogador anota os endereços errados num "caderno". No Mundo 6, o padrão aparece.
- **Recompensa:** 45 🪙.

### W2-07 📘 Decisões dentro de decisões
- **Conceitos:** `if` aninhado × achatar com `and`; **expressão condicional** `a if cond else b`.
- **Criar:** tabela de preço do armazém: cliente VIP? Pacote urgente? 4 combinações de preço. Depois reescrever usando `and`/`elif` (versão achatada) e uma expressão condicional para o rótulo `"URGENTE"`/`"normal"`.
- **Testes:** as 4 combinações; `ast` exige pelo menos uma expressão condicional (`IfExp`).
- **Recompensa:** 40 🪙.

### W2-08 📘 O painel de comando
- **Conceitos:** `match`/`case` (Python 3.10+), `case "a" | "b":`, `case _:` (qualquer outra coisa).
- **Criar:** o jogador digita um comando (`"n"`, `"norte"`, `"s"`, `"sul"`, `"pular"`, `"parar"`) e o entregador age (`courier.turn`, `courier.walk(1)`, `courier.jump()`). Comando desconhecido → `Comando inválido`.
- **Testes:** `world` + `stdout` para cada comando; escondido: comando com maiúsculas (`"NORTE"`), que exige `.lower()`.
- **Recompensa:** 40 🪙.

### W2-09 🚀 Rota segura
- **Conceitos:** `if` com `courier.look()` para evitar vãos; escolher a menor de 3 rotas (com `min` **ou** com `if`).
- **Cena:** um corredor de 6 tiles com vãos aleatórios entre os moinhos. **Variações de cena** nos testes (os vãos mudam de lugar).
- **Criar:** 6 blocos repetidos de `if courier.look() == "gap": courier.jump() else: courier.walk(1)`. **A dor de propósito:** o código fica longo e repetido. O Pip comenta: "Se existisse um jeito de repetir isso..." (gancho para o Mundo 3).
- **Testes:** `world` (chegou sem cair) em 3 variações de cena.
- **Recompensa:** 50 🪙.

### W2-10 🧭 Irrigação inteligente (expedição)
- **Briefing:** o Seu Tião desconfia: "Máquina não entende de planta."
- **Entradas:** umidade (%), temperatura (°C), chuva prevista (mm) e cultura (`"milho"`, `"feijao"`, `"braquiaria"`).
- **Regras (no enunciado):** chuva prevista ≥ 10 mm → não irrigar. Senão, a lâmina base por cultura (milho 6 mm, feijão 4 mm, braquiária 3 mm) é ajustada: +2 mm se temperatura > 32, −1 mm se umidade > 60, e nunca menos que 0. Cultura desconhecida → `Cultura não cadastrada`.
- **Saída:** `Irrigar X mm` ou o motivo de não irrigar.
- **Testes:** 6 visíveis + 5 escondidos (limites 10 mm, 32 °C, 60%, cultura com maiúsculas, resultado negativo travado em 0).
- **Índice de Adaptabilidade:** +2 se todas as constantes (limites e lâminas) estiverem em variáveis no topo.
- **Efeito 3D:** um campo com as 3 culturas, e só o canteiro certo é irrigado.
- **História:** o Seu Tião muda de ideia: "A máquina não entende de planta, mas você entendeu."
- **Recompensa:** 80 🪙.

### W2-B 👑 Cata-vento Contraditório
- **Erro-tema:** erros de **lógica** (o código roda, mas decide errado): `and` × `or`, ordem dos `elif`, limites.
- **Fase 1 (leitura 🔍):** prever o resultado de 8 expressões booleanas (o cata-vento gira para o lado errado a cada erro).
- **Fase 2:** implementar a classificação de alerta de tempestade por 3 critérios.
- **Fase 3 (depuração):** um código de 15 linhas com 3 erros de lógica plantados (`elif` na ordem errada, `or` no lugar de `and`, `<` no lugar de `<=`). Corrigir sem reescrever do zero (`ast` exige que a estrutura seja parecida, com tolerância).
- **Recompensa:** 100 🪙 + **portal da Terra abre (T-01)** + Vela reconectada.

### T-01 🌍 Olá da Terra (⭐extra, recomendado)
- O Pardal pousa numa escrivaninha: é o computador do jogador.
- **Passos:** abrir o VS Code, criar a pasta `correio-da-trama`, criar `ola_terra.py` com um `print`, rodar pelo botão ▶ e pelo terminal (`python ola_terra.py`).
- **Selo:** o jogo mostra um script de 6 linhas (só com o que já foi ensinado) que calcula um código a partir do nome do jogador (operações com `len` e fatias). O jogador roda e cola o resultado no jogo.
- **Recompensa:** 60 🪙 + cosmético "adesivo da Terra" no Pardal.

---

# MUNDO 3: MIRAL (Degrau 2a, repetição e listas)
**Regra estranha:** "Tudo flutua." Coordenadas são `float` (os robôs andam em passos de 0.5), há gravidade invertida em algumas copas e os caminhos se repetem.
**Problema:** robôs coletores se perdem entre as copas das árvores flutuantes.
**Selos:** Persistência (`while`), Repetição (`for`), Caixa (listas).
**NPCs:** **Mestra Íris-Folha** (guardiã da floresta), **R-07** (robô coletor com amnésia, fofo).
**Tempo estimado:** 6h a 8h. É o mundo mais longo, porque loops e listas são a base de tudo.

| ID | Tipo | Título | Conceitos | Tarefa (Criar) | Casos difíceis (escondidos) |
|---|---|---|---|---|---|
| W3-01 | 📘🚀 | Subir até a copa | `while` com contador, `+=`, condição de parada | Fazer o R-07 subir (`robot.move(0, 0.5, 0)`) até a altura 4.0 | Altura alvo 0 (não sobe); alvo 3.75 (não é múltiplo de 0.5: parar no primeiro ≥ alvo) |
| W3-02 | 📘 | Até encontrar | `while` com sentinela, `while True` + `break`, `continue` | Ler sensores (`world.read_next()`) até aparecer `"fruit"`, pulando `"leaf"` com `continue` | Fruto na primeira leitura; nenhum fruto (`None` encerra) |
| W3-03 | 🚀 | A dor das 12 entregas | (sem selo de `for`) | Entregar em 12 casas na mesma fileira: só com `while` ou repetindo código. O combustível de linhas estoura → **loja abre o Selo Repetição** | — |
| W3-04 | 📘🚀 | for e range | `for i in range(n)`, `range(a, b)`, `range(a, b, passo)`, o fim **não incluído** | Refazer a W3-03 em 2 linhas; depois colocar pacotes só nas casas pares | Fileira com 13 casas (variação de cena); passo negativo para voltar |
| W3-05 | 📘 | Percorrer textos | `for letra in texto`, contar com `if` dentro do `for` | Contar vogais e espaços numa mensagem de socorro | Texto vazio; maiúsculas e acentos (`"aeiouáéíóúâêôãõ"`) |
| W3-06 | 📘 | Somar a colheita | acumulador, contador, maior e menor "na mão", média; `sum`, `max`, `min` com listas (apresentados no fim) | Com N leituras via `input`, mostrar total, média, maior e menor | N = 1; leituras negativas; N = 0 (mensagem "Sem leituras") |
| W3-07 | 📘 | Mochila = lista | lista literal, índice, negativo, `len`, `in`, alterar por índice, lista com tipos mistos | Criar a mochila, trocar o 2º item, mostrar o primeiro, o último e o tamanho | Mochila de 1 item |
| W3-08 | 📘 | Arrumar a mochila | `append`, `insert`, `remove`, `pop`, `sort`, `sorted` (cópia), `reverse`, `index`, `count`, `clear`; **método × função** | Simular a jornada: pegar e entregar pacotes, mantendo a capacidade (5 itens) | `remove` de item inexistente (verificar com `in` antes); `pop` em lista vazia |
| W3-09 | 📘 | Fatias de rota | fatiamento de listas, cópia (`[:]`, `list()`, `.copy()`), **alias** (`b = a`) | Dividir uma rota de 10 paradas em manhã/tarde; mostrar a rota invertida sem estragar a original | Prever: `b = a; b.append(1)`, e a original muda |
| W3-10 | 📘 | Para cada fruto | `for item in lista`, filtrar para uma nova lista, construir uma lista no loop | Lista de pesos de frutos → lista só dos maduros (≥ 0.3 kg) e o peso total deles | Lista vazia; todos maduros; nenhum |
| W3-11 | 📘 | Contar com posição | `enumerate`, `zip`, `range(len())` e por que `enumerate` é melhor | Relatório "1. Maçã-azul – 0.4 kg" com duas listas paralelas | Listas de tamanhos diferentes (`zip` corta e o Pip explica) |
| W3-12 | 📘🚀 | A grade flutuante | laços aninhados, lista de listas (grade 2D), `float` e imprecisão (`0.1 + 0.2`), `round` | Varrer a grade 5×5 de copas e marcar onde há frutos; os robôs percorrem visualmente | Grade 1×1; grade retangular 3×7 (variação) |
| W3-13 | 📦🚀 | Robôs perdidos | `while` + lista + `if` + mochila | O R-07 explora até encher a mochila (capacidade em kg) e volta à base | Mochila enche no primeiro fruto; frutos insuficientes (volta com o que tem) |
| W3-14 | 📦 | O cofre dos robôs | `while` + comparações (chute alto/baixo, do curso de lógica) | Adivinhar `world.secret_number(1, 100)`: o programa do jogador chuta e ajusta com busca binária manual | ⭐⭐ ≤ 7 tentativas (incentiva a busca binária) |
| W3-15 | 📦 | Arranjos de sementes | fatorial com `for`, validação de entrada | Calcular de quantos jeitos plantar N mudas em fila (N!) | N = 0 (resposta 1); N negativo ("inválido") |
| W3-16 | 🔍 | Leia o loop | leitura: prever a saída de 6 loops, achar o *off-by-one* | Quiz de leitura + corrigir 2 loops | — |
| W3-17 | 📘⭐extra | O else do loop | `for ... else`, `while ... else` | Procurar um fruto raro: `else` mostra "não encontrado" | — |
| W3-18 | 🧭 | Mapeamento de Miral | tudo do mundo | Mapear uma ilha 8×8: listar coordenadas dos frutos, rota de coleta, relatório com totais por tipo | Ilhas com gravidade invertida (y negativo); ilha sem frutos |
| W3-B1 | 👑 | Carrossel Infinito | condição de parada, `break`, contador de segurança | Fases: parar no alvo → parar com sentinela → parar com limite de tentativas (máx. 50) | O carrossel gira mais rápido a cada execução que estoura o limite de passos |
| W3-B2 | 👑 | Portal Um-a-Mais | `IndexError`, limites do `range`, vizinhos numa grade | Fases: percorrer → somar vizinhos (cima, baixo, esquerda, direita) → tratar bordas e cantos | Grade 1×N; célula no canto |
| T-02 | 🌍⭐extra | O REPL | REPL (`python` no terminal), diferença entre script e REPL | Testar 5 expressões no REPL e rodar um script com `for` | Selo gerado por um script com loop |

**Recompensa do mundo:** cargo **Entregador Sênior**; Miral reconectada; o Pip ganha a habilidade "trilha" (desenha o caminho percorrido).

---

# MUNDO 4: NYM (Degrau 2b, funções e dicionários)
**Regra estranha:** "Ninguém pode falar." **`print` e `courier.say` são proibidos** (o `ast` bloqueia, e o teste `no_print` confere). Toda informação sai por **`return`**.
**Problema:** comunidades submarinas usam sinais diferentes e não conseguem trocar avisos de emergência.
**Selos:** Silêncio (`def`/`return`), Dicionário.
**NPCs:** **Maré** (intérprete bioluminescente, se comunica por cores), **Capitão Ostra** (resmungão).
**Nota de design:** o console de Nym mostra só o **valor devolvido** pelos testes. É a forma mais clara de ensinar `return` × `print`, a confusão número 1 de iniciantes.

| ID | Tipo | Título | Conceitos | Tarefa (Criar) | Casos difíceis |
|---|---|---|---|---|---|
| W4-01 | 📘🚀 | Por que funções? | a dor do código repetido; `def nome():`, chamar, corpo indentado | Criar `swim_square()` que faz o entregador nadar um quadrado; chamar 3 vezes | Esquecer de chamar (definiu, mas nada acontece) |
| W4-02 | 📘 | Parâmetros | parâmetro × argumento, vários parâmetros, ordem posicional | `swim_rectangle(width, depth)` | Largura 0 |
| W4-03 | 📘 | A regra do silêncio | **`return`**, usar o valor devolvido, `return` encerra a função, **sem `return` = `None`** | `light_code(level)` devolve a cor do alerta (`"verde"`, `"amarelo"`, `"vermelho"`) | Nível fora da faixa → `"desconhecido"`; o teste confere que não houve `print` |
| W4-04 | 📘 | Padrões e nomes | parâmetros com valor padrão, argumentos nomeados, regra de ordem | `make_label(name, world="Nym", urgent=False)` | Chamadas só com nome; com nomeados fora de ordem |
| W4-05 | 📘 | Vários retornos | `return a, b` (tupla), desempacotar `x, y = f()` | `split_oxygen(total, people)` devolve (por pessoa, sobra) | `people = 0` → devolve `(0, total)` |
| W4-06 | 📘 | Dentro e fora da bolha | escopo local × global, sombra (*shadowing*), `UnboundLocalError`, por que evitar `global` | Prever 4 programas de escopo + corrigir um com `UnboundLocalError` | — |
| W4-07 | 📘 | Funções chamando funções | decomposição, docstring `"""..."""`, funções auxiliares, type hints (intro: `def f(x: int) -> str:`) | Montar `emergency_report(readings)` usando 3 funções auxiliares | Lista vazia |
| W4-08 | 📘 | Dicionário de sinais | `dict`: criar, `d[chave]`, `.get(chave, padrão)`, inserir/atualizar, `del`, `in`, `len`; `KeyError` (prévia) | `translate_signal(signal)` com um dicionário de 6 sinais | Sinal desconhecido → `.get` com `"???"` |
| W4-09 | 📘 | Percorrer o dicionário | `.keys()`, `.values()`, `.items()`, `for k, v in d.items()`, dicionário como contador | `count_signals(signals)` devolve `{sinal: quantidade}` | Lista vazia → `{}` |
| W4-10 | 📘 | Partir e juntar | `.split()`, `.split(",")`, `" ".join(lista)`, `.strip()` em cada parte | `translate_message(text, dictionary)` palavra por palavra | Espaços duplos; palavra sem tradução preservada entre `[ ]` |
| W4-11 | 🧭 | Tradutor de emergência | funções + dict + split/join, só com `return` | Traduzir entre 3 dialetos (Coral, Abissal, Superfície) com dicionários; detectar a palavra "SOCORRO" em qualquer dialeto e devolver prioridade | Mensagem mista de dialetos; mensagem vazia |
| W4-B | 👑 | O Mudo | `None` inesperado, `return` × `print`, composição | Fases: funções que devolvem → compor 3 funções (`f(g(h(x)))`) → corrigir 4 funções que imprimem em vez de devolver ou que esquecem o `return` num ramo do `if` | Ramo do `if` sem `return` devolve `None` e quebra a composição |
| T-03 | 🌍⭐extra | Funções no seu PC | módulo com funções no VS Code | Criar `tradutor.py` e rodar | Selo |

**Cosmético:** o entregador ganha "emotes" que o jogador programa como funções (`def celebrate(): ...`), usáveis em qualquer mundo depois de Nym.

---

# MUNDO 5: CALIGO (Degrau 2b, organizar dados)
**Regra estranha:** "Tudo chega fora de ordem." Os raios embaralham as filas de chamados de resgate.
**Problema:** as equipes de resgate recebem tarefas desorganizadas durante as tempestades.
**Selo:** Organização (tuplas, sets, `lambda`, comprehensions, `*args`/`**kwargs`).
**NPCs:** **Comandante Brasa** (chefe do resgate), **Faísca** (despachante hiperativa).
**Inglês:** a partir daqui, enunciados bilíngues (EN em cima, PT embaixo).

| ID | Tipo | Título | Conceitos | Tarefa | Casos difíceis |
|---|---|---|---|---|---|
| W5-01 | 📘 | Tuplas | imutabilidade, desempacotamento, troca `a, b = b, a`, tupla como registro (coordenada) | `distance(p1, p2)` com tuplas (x, y) (Manhattan) | Mesmo ponto → 0 |
| W5-02 | 📘 | Lista de dicionários | registros `[{"tipo": ..., "prioridade": ...}]`, acesso aninhado | `urgent_calls(calls)` filtra a prioridade ≥ 4 | Lista vazia; chave faltando (usar `.get`) |
| W5-03 | 📘 | Ordenar o caos | `sorted(..., key=...)`, `lambda`, `reverse=True`, chave com tupla (vários critérios), `.sort()` × `sorted()` | Ordenar os chamados por prioridade (desc) e depois por horário (asc) | Empates |
| W5-04 | 📘 | Sem repetidos | `set`: criar, `add`, `remove`/`discard`, `in`, `|`, `&`, `-`, `set()` × `{}` | Bairros atendidos hoje × ontem: novos, repetidos e esquecidos | Conjuntos vazios |
| W5-05 | 📘 | Comprehensions | de lista com `if`, de dict, de set; quando **não** usar | Reescrever 3 loops da W3 e da W4 como comprehensions | `ast` exige comprehension |
| W5-06 | 📘 | Quantos argumentos? | `*args`, `**kwargs`, desempacotar com `*`/`**` na chamada | `log_call(kind, *teams, **details)` monta um registro | Nenhum time; detalhes vazios |
| W5-07 | 📘 | Funções como valores | passar função como argumento, `map`/`filter` (breve), `any`/`all`, `sum` com expressão geradora | `apply_rule(calls, rule)` com 3 regras diferentes | — |
| W5-08 | 📘 | Recursão | caso base, chamada recursiva, `RecursionError` | Contar chamados em "pastas dentro de pastas" (lista aninhada); fatorial recursivo | Lista vazia; aninhamento profundo |
| W5-09 | 📘🔍 | Caçar bugs | ler o traceback de baixo para cima, prints de depuração, passo a passo, "pato de borracha", `assert` básico | Consertar 4 programas com bugs diferentes, explicando cada um (resposta livre por palavras-chave) | — |
| W5-10 | 🧭 | Central de resgate | tudo do mundo | Organizar 40 chamados: sem duplicados, ordenados, agrupados por tipo (`dict` de listas), resumo por tipo e as 3 equipes mais acionadas | Chamados com campos faltando; horários empatados |
| W5-B | 👑 | Fiscal da Alfândega | `SyntaxError`/`IndentationError` + depuração | Um código de 40 linhas com **5 "cabeças"** (bugs): parêntese faltando, `:` faltando, indentação mista, `=` × `==`, nome errado. Cada correção arranca uma cabeça | O fiscal "carimba" cada nova tentativa com o erro traduzido |

---

# MUNDO 6: CASTELO DAS PORTAS (Degrau 2b, estado, mutabilidade e exceções)
**Regra estranha:** "As portas lembram quem passou." Cada porta guarda memória: dicionários, sets e estado.
**Problema:** controle de acesso com memória para um castelo cheio de visitantes suspeitos.
**Selo:** Escudo (`try`/`except`/`finally`, `raise`).
**NPCs:** **Duquesa Vespera** (dona do castelo, desconfiada), **Porta 13** (uma porta que fala e esquece coisas).
**Revelação de história:** o caderno de endereços errados da Marga (W2-06) forma um padrão no mapa do castelo: **ela está mapeando o Eco**.

| ID | Tipo | Título | Conceitos | Tarefa | Casos difíceis |
|---|---|---|---|---|---|
| W6-01 | 📘 | Portas que lembram | contador com `d[k] = d.get(k, 0) + 1`, `setdefault`, set de visitantes | Registrar entradas e devolver quem entrou mais de 3 vezes | Nenhum visitante |
| W6-02 | 📘 | Salas dentro de salas | dicionários e listas aninhados (estrutura tipo JSON), acesso encadeado, percorrer aninhado | `who_is_in(castle, room)` | Sala inexistente |
| W6-03 | 📘 | Quem mudou a porta? | mutável × imutável, objeto mutável passado para função, `is` × `==`, `is None`, cópia de dict/list (rasa) | Prever 5 casos de mutabilidade + corrigir uma função que altera a lista original sem querer | — |
| W6-04 | 📘 | O escudo | `try`/`except ValueError`, `else`, `finally` | Ler a idade do visitante com segurança | `"vinte"`, `""`, `"20.5"` |
| W6-05 | 📘 | Erros com nome | `KeyError`, `IndexError`, `ZeroDivisionError`, `TypeError`; vários `except`; `except ... as e`; hierarquia (`Exception`) | `safe_ratio(a, b)`, `safe_lookup(d, k)` com mensagens específicas | Cada tipo de erro |
| W6-06 | 📘 | Soar o alarme | `raise ValueError("...")`, funções que validam e lançam erro | `validate_badge(badge)` lança erro com uma mensagem clara | Crachá vazio; formato errado |
| W6-07 | 📦 | Pergunte até acertar | `while True` + `try` + `break` (padrão profissional de entrada robusta) | Pedir a senha numérica até ser válida (máx. 3 tentativas, depois trancar) | Inputs inválidos em sequência |
| W6-08 | 📘 | Detalhes da Alfândega (PCEP) | literais `0b`/`0o`/`0x`, `1e3`, `1_000`; bit a bit `& \| ^ ~ << >>`; tabela de precedência completa; `bool()` de valores (`bool("False")` é `True`!); `print(sep=, end=)`; `global` (revisão) | Quiz de 20 itens + 3 mini-tarefas | — |
| W6-09 | 🧭 | Sistema de acesso do castelo | tudo do mundo | Sistema com cadastro, permissões por sala, log de entradas, relatório de suspeitos, tudo resistente a entradas ruins | 10 testes escondidos de entrada inválida |
| W6-B | 👑 | Porteiro Desmemoriado | `KeyError`, dicionários aninhados, `try` | Fases: consultar → atualizar permissões aninhadas → resistir a chaves inexistentes em qualquer nível | Chaves ausentes em 3 níveis |
| W6-EX | 🎓 | **Exame de Licença** | simulado **PCEP-30-03** | **35 questões · 50 min · aprovação com 70%** · banco ≥ 150 questões (múltipla escolha, prever saída, completar código), distribuídas pelos 5 blocos do syllabus | Ao passar: crachá "Licenciado" e o Mundo 7 abre. Com ≥ 85% em 2 simulados seguidos, o painel recomenda a prova real |

---

# MUNDO 7: ORUN (Degrau 3, módulos, arquivos e dados)
**Regra estranha:** "Cada registro foi salvo num formato diferente." Os observatórios guardam pergaminhos em `.txt`, `.csv` e `.json`.
**Problema:** o alerta original sobre a falha da Trama está perdido nos registros.
**Selo:** Arquivo (`import`, `open`, `with`).
**NPCs:** **Arquivista Nox** (velho, desorganizado e genial), **Lumi** (telescópio com IA, só fala em inglês).
**Inglês:** enunciados em EN, com PT ao tocar. Erros com o original em EN primeiro.
**Técnico:** sistema de arquivos virtual com os arquivos da missão; pandas carregado sob demanda.

| ID | Tipo | Título | Conceitos | Tarefa | Casos difíceis |
|---|---|---|---|---|---|
| W7-01 | 📘 | Os ancestrais | `import`, `from x import y`, `as`; `math` (`sqrt`, `ceil`, `floor`, `pi`); `random` (`randint`, `choice`, `shuffle`, `seed`) | Sortear a escala de vigias com semente fixa; distância entre observatórios | Semente fixa garante o teste |
| W7-02 | 📘 | Datas dos registros | `datetime`: `date`, `datetime`, `strptime`, `strftime`, `timedelta` | Calcular há quantos dias cada registro foi feito e ordenar | Datas em formatos diferentes |
| W7-03 | 📘 | Abrir pergaminhos | `open`, `read`, `readlines`, iterar linhas, `.strip()`, `with`, modo `r`, encoding `utf-8` | Contar linhas e achar as que contêm "ALERTA" | Arquivo vazio |
| W7-04 | 📘 | Escrever o relatório | modos `w` e `a`, `write`, `FileNotFoundError` | Gerar `relatorio.txt` com o resumo | Arquivo inexistente tratado com `try` |
| W7-05 | 📘 | Caminhos | `pathlib.Path`, `exists`, `glob`, percorrer pasta; `os` (básico) | Listar todos os `.csv` da pasta e o tamanho de cada um | Pasta vazia |
| W7-06 | 📘 | Tabelas CSV | `csv.reader`, `DictReader`, `DictWriter`, converter tipos | Ler as leituras dos telescópios e gerar um CSV limpo | Linhas com campos vazios |
| W7-07 | 📘 | JSON | `json.load`/`dump`/`loads`/`dumps`, dados aninhados, `JSONDecodeError` | Ler a configuração de portais e atualizar um campo | JSON quebrado |
| W7-08 | 📘 | Padrões no texto | `re`: `search`, `findall`, grupos, `\d+`, `\w+`, `[A-Z]` | Extrair códigos de portal e datas de um log bagunçado | Formatos parecidos que **não** devem casar |
| W7-09 | 📘 | Ferramentas prontas | `collections.Counter`, `defaultdict`, `deque` (intro); `copy.deepcopy`; `itertools` (intro: `chain`, `groupby`) | Top 5 palavras de um registro; agrupar eventos por tipo | — |
| W7-10 | 📘 | Meu próprio módulo | criar `ferramentas.py` no FS, importar, `if __name__ == "__main__":` | Mover as funções da W5-W6 para um módulo e reutilizar | — |
| W7-11 | 📘 | Pandas, o telescópio | `read_csv`, `head`, colunas, filtrar, `sort_values`, `groupby().mean()`, estatística básica, `to_csv` | Analisar 500 leituras de energia dos portais: média por portal, picos | Valores faltando (`dropna`, `fillna`) |
| W7-12 | 🧭 | O alerta perdido | tudo do mundo | Cruzar `.txt` + `.csv` + `.json` para achar quem enviou o alerta, quando e o conteúdo | Registros duplicados e corrompidos |
| W7-B | 👑 | Arquivista Corrompido | arquivos sujos, exceções, dados | Fases: ler arquivos com encodings e separadores diferentes → limpar → gerar relatório final em JSON | 8 armadilhas de dados sujos |

**Revelação de história:** o alerta foi escrito pela própria MATRIZ anos atrás. Ela avisou que estava repetindo erros, e ninguém soube ler o código dela.

---

# MUNDO 8: TERRA (Degrau 3, Python de verdade no computador)
**Regra estranha:** "Aqui o jogo não alcança." Todas as missões são feitas **no VS Code do jogador** (Windows). O jogo dá instruções passo a passo (com comandos de **PowerShell**) e valida pelo **selo de verificação**.
**Mecânica do selo:** cada missão entrega um script `verificar_Wx.py` que roda os testes no código do jogador e imprime um selo (hash curto de `id da missão + resultados + nome do jogador`). O jogador cola o selo no jogo.

| ID | Título | O que faz no PC | Resultado |
|---|---|---|---|
| W8-01 | Terminal sem medo | `cd`, `dir`/`ls`, caminhos, `python --version`, rodar script com argumentos (`sys.argv`) | Script que recebe o nome por argumento |
| W8-02 | pip e venv | `python -m venv .venv`, ativar no PowerShell (`.venv\Scripts\Activate.ps1`), `pip install requests pandas`, `pip freeze > requirements.txt` | Ambiente virtual funcionando |
| W8-03 | Um arquivo de verdade | Baixar um CSV do jogo (botão de download), ler com pandas no PC, gerar um gráfico com matplotlib | Gráfico `.png` salvo |
| W8-04 | Estilo PEP 8 | Nomes, linhas, espaços; instalar o **Ruff** no VS Code; formatar automaticamente | Código sem avisos do linter |
| W8-05 | Git na prática | `git init`, `add`, `commit`, `log`, `.gitignore` (ignorar `.venv`) | Repositório com 3 commits |
| W8-06 | GitHub | Criar repositório, `git remote add`, `push`, README.md **em inglês** | Repositório público |
| W8-07 | Testes com pytest | `pip install pytest`, `test_*.py`, `assert`, rodar `pytest` | 5 testes passando |
| W8-08 | O depurador do VS Code | Breakpoints, *step over*/*step into*, *watch* | Achar um bug usando o depurador |

---

# MUNDO 9: ENCOMENDAS ESPECIAIS (Degrau 4, POO, algoritmos e projetos)
**Regra estranha:** "Sem passo a passo: só o pedido do cliente." Clientes de todos os mundos voltam com encomendas grandes.
**Selo:** Molde (`class`).
**Inglês:** enunciados em EN. A UI pode ficar em EN (opção).
**Formato dos projetos:** briefing + **critérios de aceite** + testes (alguns escondidos) + "desafio de melhoria" depois de entregar. Cada projeto pode ser **exportado como pasta** (código + README em EN + testes) para subir no GitHub (Mundo 8).

### Aulas de POO e algoritmos
| ID | Tipo | Título | Conceitos | Tarefa |
|---|---|---|---|---|
| W9-01 | 📘 | O molde | `class`, `__init__`, `self`, atributos, instâncias | `class Package` (id, peso, destino) |
| W9-02 | 📘 | Métodos | métodos que mudam estado | `class Bag`: `add`, `remove`, `total_weight`, capacidade |
| W9-03 | 📘 | Como o objeto se apresenta | `__str__`, `__repr__`, `__eq__`, atributo de classe × de instância | Mostrar a mochila de forma legível |
| W9-04 | 📘 | Herança | herança, `super()`, sobrescrever método, `isinstance` | `FragilePackage(Package)` com frete extra |
| W9-05 | 📘 | Composição e encapsulamento | objeto dentro de objeto, `_privado`, `@property` | `Courier` tem `Bag`; peso não pode ser negativo |
| W9-06 | 📘 | Dataclasses e type hints | `@dataclass`, `typing` (básico) | Reescrever `Package` como dataclass |
| W9-07 | 📘 | Exceções próprias | `class OverweightError(Exception)` | `Bag.add` lança erro ao passar da capacidade |
| W9-08 | 📘 | Testar como profissional | testes com `assert` em funções `test_*`, casos limite, TDD leve | Escrever os testes **antes** do código de `Route` |
| W9-09 | 📘 | Geradores e iteradores | `iter`/`next`, `yield`, expressão geradora, economia de memória | Gerador de leituras infinitas de sensor (com limite) |
| W9-10 | 📘 | Buscar e ordenar | busca linear × binária, ordenação simples (seleção), noção de eficiência (teste `steps`) | Buscar um pacote em 10.000 ids ordenados com ≤ 20 passos |
| W9-11 | 📘🚀 | O mapa da Trama é um grafo | grafo como `dict` de vizinhos, BFS com `deque` | Achar a rota com menos saltos entre dois mundos (animada no Mapa da Trama 3D) |
| W9-12 | 📘🚀 | Menor caminho com custos | Dijkstra com `heapq` | Rota de menor combustível entre portais |

### Projetos (portfólio)
| ID | Projeto | Cliente (mundo) | Critérios de aceite (resumo) | Ligação com a vida real |
|---|---|---|---|---|
| W9-P1 | **Detector de anomalias de consumo** | Anciã Sora (Tarsis) | Ler o CSV de consumo horário de 50 cisternas (30 dias); detectar **picos** (> média + 3 desvios), **sensor parado** (valor igual por 6h+), **vazamento noturno** (consumo entre 0h e 5h acima do limite); relatório por cisterna em CSV + resumo; testes | Monitoramento de água |
| W9-P2 | **Análise do campo experimental** | Seu Tião (Vela) | Ler o CSV de um experimento (tratamentos × repetições × variáveis de germinação/cobertura); médias, desvio, comparação entre tratamentos; tabela e gráfico; README explicando o método | Dados do TCC de hidrossemeadura |
| W9-P3 | **Leitor de mensagens de clientes** | Maré (Nym) | Parser de exportação de conversas `.txt` no formato `dd/mm/aaaa hh:mm - Nome: mensagem` (com regex); mensagens por cliente, tempo médio de primeira resposta, palavras-chave de problema, ranking de clientes que mais pedem ajuda | Customer Success |
| W9-P4 | **Health score de clientes** | Chefe Marga (Agência) | Classes `Client` e `Interaction`; score por regras (uso, chamados abertos, tempo sem contato, satisfação); ranking e alerta de risco de churn; exportar JSON/CSV; testes | Customer Success |
| W9-P5 | **Otimizador de entregas** | Correio | Mochila com capacidade + grafo de portais + Dijkstra: planejar a rota de entregas do dia com o menor combustível | Algoritmos |
| W9-B | 👑 **Colosso da Rota** | — | Fases: modelar com classes → calcular rotas → otimizar sob restrições | — |

**Desafio de melhoria** depois de cada projeto: o Pip sugere 3 melhorias (ex.: "aceitar outro formato de data", "gerar gráfico", "linha de comando com argumentos") e o jogador escolhe uma.

---

# MUNDO 10: ESTAÇÃO DA TRAMA (Degrau 5, IA, revisão e o final)
**Regra estranha:** "O Eco repete erros." Tudo o que o jogador errou no jogo reaparece aqui.
**Selo:** AutoRota (dicas com IA e revisão assistida, as únicas do jogo).
**NPCs:** **MATRIZ** (IA central, rígida, educada), **Zeno** (agora aliado, envergonhado), **Chefe Marga** (revela o mapa completo do Eco).

| ID | Tipo | Título | Conceitos | Tarefa |
|---|---|---|---|---|
| W10-01 | 🔍 | O código do Zeno | revisão de código gerado por IA; checklist de revisão (testes, casos limite, nomes, segurança, dados inventados) | Achar e corrigir 6 bugs num código "escrito pela AutoRota" |
| W10-02 | 📘 | O 5Qs vira prompt | especificação como prompt: entrada, tarefa, restrições, resultado, passos, exemplos | Escrever o prompt; o jogo compara com saídas de IA **pré-gravadas** (offline) e mostra qual especificação gera o código mais correto |
| W10-03 | 📘 | Falar com outros sistemas | HTTP, APIs, JSON, códigos de status, tratamento de erro; no jogo com API simulada; na Terra com `requests` | Consultar a "API da Trama" (simulada) e montar um painel |
| W10-04 | 📘 | Decoradores | funções que devolvem funções, closures, `@decorator` (timer, logger) | `@log_call` em funções da estação |
| W10-05 | 📘 | Context managers | `with`, `__enter__`/`__exit__`, `contextlib.contextmanager` | Gerenciador que abre e fecha um "portal" com segurança |
| W10-06 | 📘 | Refatorar | nomes, funções pequenas, sem duplicação, constantes, docstrings, type hints, **testes continuam verdes** | Refatorar um módulo de 120 linhas da MATRIZ |
| W10-07 | 📘 | Mini-agente | o que é um agente (observar → decidir → agir), ferramentas como funções, loop com limite | Agente baseado em regras que diagnostica a Trama usando as funções dos projetos |
| W10-08 | 🌍 | Portfólio | GitHub com 3 projetos (P1 a P4), README em EN, post de LinkedIn em EN | Selo + checklist |
| W10-09 | 📘⭐extra | async em uma página | `async`/`await` (noção) | Simular 3 portais respondendo em paralelo |
| W10-B | 👑 | **O Eco** | tudo | **Fase 1:** consertar o núcleo da MATRIZ (10 bugs de tipos diferentes, os mesmos que o jogador mais errou, puxados das estatísticas do save). **Fase 2:** integrar os projetos e módulos dos mundos anteriores num "Coração da Trama" (testes de integração). **Fase 3:** defesa total, com 30 entradas inesperadas (`None`, vazio, tipos errados, arquivos corrompidos) |

**Escolha final** (feita em código):
```python
def reconnect_trama(worlds, mode):
    # mode: "central" (MATRIZ decide) ou "federated" (cada mundo adapta)
    ...
```
- **Final "Federado"** (precisa de Índice de Adaptabilidade ≥ meta): cada mundo recebe as soluções do jogador com parâmetros próprios. Cena de cada mundo usando a ferramenta do seu jeito.
- **Final "Central":** a MATRIZ consertada decide por todos. Funciona, mas os moradores de Tarsis e Vela reclamam. O jogo é honesto: não é "errado", é uma escolha com custos.
- **Final secreto:** Diário de Pacotes completo. A Marga entrega ao jogador o comando da Agência.
- **Créditos:** estatísticas reais do save (linhas escritas, horas, erros derrotados por tipo, sequência máxima, projetos publicados) + "Próximos passos na vida real" (fazer a prova PCEP, candidatar-se a vagas, continuar projetos).

---

# QUADRO DE CONTRATOS (F9): problemas reais de vagas
Contratos de trabalho dos planetas, um por tipo de tarefa que aparece nas vagas remotas (pesquisa em RemoteOK, We Work Remotely, Remotive, aitraining.jobs, Indeed e LinkedIn). Cada contrato tem 3 fases; cada fase abre **depois do chefe do mundo que ensinou o necessário**. NPCs: **Rubi** (despachante de contratos) e **GERA-9** (IA que escreve código e erra de vez em quando).

| ID | Abre depois de | Título | Tarefa | Na vaga real |
|---|---|---|---|---|
| C1-1 | W4-B | A média que a GERA-9 errou | Corrigir `media_consumo` (3 bugs: pula a 1ª leitura, descarta o 0, divide por zero) e explicar cada bug nos comentários | Avaliação de código de IA: corrigir e justificar |
| C1-2 | W6-B + C1-1 | Prove o bug com um teste | Funções `test_` que reprovam a versão da GERA-9 de `cobrar_frete` (inclusive `ValueError` com `try`), corrigir e explicar | Parecer de revisão com evidência |
| C1-3 | W9-B + C1-2 | Resposta A ou resposta B? | Testar duas respostas de `top_clientes`, escolher `MELHOR` e justificar (correção antes de estilo) | Comparação lado a lado (treino de IA) |
| C2-1 | W5-B (e o Selo do Escudo) | Solução de referência e testes | Dado o enunciado de `frete_estelar`, escrever a solução e testes nas bordas que reprovam 4 soluções erradas | Escrever solução + testes para corrigir o modelo |
| C2-2 | W6-B + C2-1 | Escreva o enunciado também | Mapa 5Qs como enunciado de `parcelas(total, n)` (sobra nas primeiras, `ValueError`), solução e 4+ testes | Transformar uma ideia vaga em enunciado sem ambiguidade |
| C2-3 | W9-B + C2-2 | Pacote completo para a plataforma | Enunciado + `ranking_entregadores` + bateria de testes que reprova 4 respostas erradas típicas | Pacote de treino completo (especialista em código) |

Funções de teste (`def test_...():` com `assert`) aparecem pela primeira vez em C1-2/C2-1, ensinadas nos próprios cartões: usam só `def` (Mundo 4), `assert` (W5-09, Selo do Escudo) e `try/except` (Mundo 6).

**Próximos contratos (F9b a F9e, ⏳):** C3 limpar dados (strings, listas, dicionários, csv, pandas) · C4 JSON e arquivos (json, csv, pathlib) · C5 APIs (status, timeout, paginação, 429) · C6 automatizar (renomear em lote, relatórios, agendar no Windows) · C7 SQL (`sqlite3`: SELECT, WHERE, ORDER BY, GROUP BY, JOIN, parâmetros `?`) com 4 aulas próprias · C8 texto em português (contar palavras, `unicodedata` para tirar acentos, regex, classificar mensagens medindo acertos) · **Projeto final Caçador de Vagas**: ler vagas de uma API simulada paginada, limpar, filtrar por idioma e salário em dólar, guardar em SQLite, consultar com SQL e salvar uma planilha CSV (exportável para o GitHub).

---

## Apêndice A: banco de questões do Exame de Licença
- Mínimo de **150 questões**, distribuídas pelos blocos do PCEP-30-03:
  1. Conceitos de programação e fundamentos do Python (literais, operadores, tipos, I/O)
  2. Fluxo de controle (`if`, laços, `break`/`continue`)
  3. Coleções (listas, tuplas, dicionários, strings)
  4. Funções e exceções
  5. Arquivos e imports
- Formatos: múltipla escolha (1 correta), múltipla escolha (várias corretas), prever saída, completar código.
- Cada questão: `id`, `bloco`, `enunciado`, `código`, `opções`, `resposta`, `explicação_pt`, `explicação_en`.
- O validador roda o `código` de cada questão de "prever saída" e confere a resposta.

## Apêndice B: tradutor de erros (formato)
```json
{"match": "NameError: name '(.+)' is not defined",
 "pt": "Você usou '{1}', mas isso não existe ainda. Criou a variável antes? Escreveu igual?",
 "suggest": "close_matches",
 "boss_hint": null,
 "manual": "variaveis"}
```
Incluir todos os erros listados na seção 2.6 do GDD, com variantes comuns (ex.: `'str' object is not callable` quando alguém fez `print = "x"`; `can only concatenate str (not "int") to str`; `unsupported operand type(s)`; `invalid syntax. Maybe you meant '==' or ':=' instead of '='?`; `expected ':'`; `unexpected indent`; `unindent does not match any outer indentation level`).

## Apêndice C: Desafio do Dia (geração)
- 3 a 5 itens por dia: 2 a 3 "pacotes devolvidos" (fila de revisão espaçada por conceito), 1 intercalado (conceito antigo + recente) e 1 eco de boss (versão curta).
- Cada item tem no máximo 3 min. Formatos: prever saída, completar uma linha, corrigir um bug, mini-função.
- Gerados a partir de **templates com parâmetros** (números e nomes sorteados), para não repetir igual.

# CORREIO DA TRAMA
### Documento de design do jogo (GDD) · versão 3 · para construir no Claude Code

> **Em uma frase:** um jogo de aventura **3D low-poly** em que o jogador é um entregador entre mundos. **Tudo é feito escrevendo Python**: tirar o crachá, andar, entregar pacotes e resolver o problema de cada planeta. Cada mundo tem uma **regra estranha**, e essa regra é **o conceito de Python que ele ensina**.
>
> **Público:** uma pessoa que **nunca programou** (zero absoluto) e quer chegar ao nível de conseguir trabalhar com Python, em vagas em inglês.
>
> **Documentos irmãos:**
> - `CURRICULUM.md`: todas as missões, na ordem, com o que ensinam e como são testadas. **É a fonte de verdade do conteúdo.**
> - `CLAUDE.md`: quem é o jogador, o contexto e como trabalhar com ele.

---

## 0. Sumário
1. Pilares de design
2. Pedagogia: como o jogo ensina do zero
3. História, mundos e personagens
4. Loop de jogo e anatomia de uma missão
5. Mecânicas: Mapa 5Qs, Pip, selos, combustível, estrelas, bosses, dicas, mochila, rotas, pacotes misteriosos
6. Personagem criado com código
7. Progressão, retenção e domínio
8. Inglês progressivo
9. Telas e UX (desktop e celular)
10. Visual 3D e áudio
11. Arquitetura técnica
12. Formato dos dados de conteúdo
13. Validação automática do conteúdo
14. Fases de entrega e critérios de aceite
15. Referências

---

## 1. Pilares de design

1. **Ensinar do zero absoluto.** O jogo não pressupõe nada: nem o que é código, nem o que é console, nem o que é uma aspa. Cada conceito novo é **apresentado, demonstrado, praticado e revisado** antes de ser cobrado num boss.
2. **Código é o único controle.** Não existe botão de "andar", "pular" ou "aceitar entrega". O crachá, a aparência, o movimento, as escolhas da história: tudo é Python.
3. **A regra estranha do mundo é o conceito.** Exemplos: em **Nym** ninguém pode falar, então `print` é proibido e só vale `return`. Em **Miral** tudo flutua, então coordenadas são `float` e há gravidade invertida. No **Castelo das Portas** as portas lembram quem passou, ou seja, dicionários, sets e estado. O jogador lembra do conceito porque lembra do mundo.
4. **Pensar antes de codar (Método 5Qs).** Toda entrega começa no **Mapa 5Qs**. Planejar bem dá vantagem real no jogo (seção 5.1).
5. **Sentir a dor antes do poder.** Um recurso só é liberado depois que o jogador sofreu sem ele. Exemplo: antes do `for`, entregar em 12 casas exige 12 blocos de código iguais e estoura o combustível. Aí vem o **Selo da Repetição**.
6. **Erro é personagem, não fracasso.** Cada tipo de erro do Python tem um "monstro" com nome e fraqueza. O jogo **traduz toda mensagem de erro para português simples** e explica o que fazer.
7. **O código muda o mundo de forma visível.** Todo programa que funciona gera um efeito 3D: a nave decola, a ponte de caixas sobe, a irrigação liga, as portas abrem.
8. **A vida real entra no jogo.** As encomendas espelham o mundo do jogador: água e consumo (trabalha com monitoramento de água), experimento de campo (TCC em agronomia), mensagens de clientes (Customer Success).
9. **IA só no final.** Até o último mundo, as dicas nunca entregam código pronto. A IA como ferramenta aparece só na Estação da Trama, e a história mostra por quê.
10. **Eficiência de aprendizado acima de enfeite.** Missões curtas, feedback imediato, revisão espaçada e nenhum texto longo. O enfeite (3D, história) serve para manter o jogador voltando.

---

## 2. Pedagogia: como o jogo ensina do zero

### 2.1 O método PRIMM em cada conceito novo
O jogo usa o **PRIMM** (Predict, Run, Investigate, Modify, Make), uma abordagem de ensino de programação com boa base de pesquisa, adaptada às fases de uma missão:

| Fase do jogo | PRIMM | O que acontece | Duração típica |
|---|---|---|---|
| **1. Briefing** | contexto | O cliente ou a Chefe Marga conta o problema (3 a 6 falas curtas) | 30 s |
| **2. Aula do Pip** | — | 2 a 5 **cartões** de no máximo 60 palavras, com analogia do dia a dia, um exemplo de código e o botão **▶ Rodar exemplo** | 2 a 3 min |
| **3. Prever** | Predict | "O que este código vai mostrar?" Múltipla escolha ou digitar a saída. Sem punição: errar mostra a explicação | 1 min |
| **4. Rodar e investigar** | Run + Investigate | Roda o exemplo em **modo passo a passo**: a linha atual acende e o painel de variáveis mostra os valores mudando | 1 a 2 min |
| **5. Modificar** | Modify | Código inicial quase pronto. O jogador muda 1 a 3 coisas para cumprir um pedido | 2 a 4 min |
| **6. Criar** | Make | Editor com pouco ou nenhum código. O jogador escreve a solução, que é testada | 3 a 10 min |
| **7. Entregar** | — | Animação 3D da entrega, reação do cliente, estrelas, gorjeta | 30 s |

- **Missões de conceito novo** têm as 7 fases.
- **Missões de prática** pulam a aula (ou mostram só um cartão de lembrete) e vão direto para Modificar/Criar.
- **Expedições e projetos** só têm Briefing → Mapa 5Qs → Criar → Entregar.

### 2.2 Andaime que vai sumindo (*faded scaffolding*)
O código inicial vai ficando mais vazio ao longo do jogo:
1. **Completar lacunas:** `courier_name = ___`
2. **Corrigir** um código quase certo
3. **Esqueleto:** comentários com os passos, sem o código
4. **Só o enunciado**
5. **Só os critérios de aceite** (projetos)

### 2.3 Revisão espaçada
- Cada conceito tem uma **nota de domínio de 0 a 100** no save.
- Todo conceito praticado entra numa fila de revisão com intervalos de **1, 3, 7, 14 e 30 dias** (sistema Leitner). Errou: o conceito volta para o intervalo de 1 dia.
- A revisão aparece no **Desafio do Dia** (seção 7.2) como "pacotes devolvidos": uma entrega antiga com uma variação.

### 2.4 Intercalação
A partir do Mundo 3, os desafios do dia e as missões de prática **misturam conceitos de mundos diferentes**. Isso evita o "só sei fazer `for` na fase do `for`".

### 2.5 Domínio antes de avançar (*mastery gating*)
- Para abrir o boss de um mundo, o jogador precisa ter **todas as missões do mundo com pelo menos 1 estrela** e domínio médio ≥ 60 nos conceitos do mundo.
- Para abrir o próximo mundo, precisa **vencer o boss**.
- Missões opcionais (marcadas ⭐extra) dão gorjeta e domínio, mas não bloqueiam.

### 2.6 Tradutor de erros (crucial para iniciante)
Toda exceção do Python é interceptada e exibida em 3 camadas:
1. **Pip em português:** "Você usou `nme`, mas essa variável não existe. Será que quis dizer `name`?" (sugestão com `difflib.get_close_matches`).
2. **Linha do erro destacada** no editor, com seta.
3. **O original em inglês**, recolhível ("Ver mensagem original"), porque o jogador precisa se acostumar a ler traceback de verdade. A partir do Mundo 4, o original aparece primeiro.

Erros que o tradutor precisa cobrir **no mínimo**: `SyntaxError` (aspas sem fechar, parêntese faltando, `:` faltando, `=` no lugar de `==`), `IndentationError`, `NameError` (variável não criada, erro de digitação, `true` minúsculo, esquecer aspas), `TypeError` (texto + número, função chamada com argumentos errados, `None` não chamável), `ValueError` (`int("abc")`), `ZeroDivisionError`, `IndexError`, `KeyError`, `AttributeError` (`lista.push`), `FileNotFoundError`, `RecursionError`, loop infinito (detectado pelo limite de passos), `UnboundLocalError`.

### 2.7 Carga cognitiva baixa
- **Um conceito novo por missão** (no máximo dois, se forem muito ligados).
- Cartões de no máximo 60 palavras. Nenhuma tela com parede de texto.
- O vocabulário técnico aparece **só depois** que o jogador já usou a coisa. Primeiro ele cria uma variável, depois aprende que o nome é "variável".

### 2.8 Ler código é tão importante quanto escrever
Missões específicas de **leitura**: prever saída, achar o bug, explicar com as próprias palavras (resposta livre, verificada por palavras-chave) e ordenar linhas embaralhadas (estilo *Parsons problem*, permitido como exceção ao "código é o único controle", porque é exercício de leitura).

---

## 3. História, mundos e personagens

### 3.1 Premissa
Os planetas eram ligados pela **Trama**, uma rede de portais e estações que levava mapas, energia, mensagens e alertas. Há pouco tempo, um sinal desconhecido, **o Eco**, começou a fazer os sistemas **repetirem os mesmos erros**. Portais falham, robôs se perdem, mensagens chegam embaralhadas. Mundos ficaram isolados.

O **Correio Entre-Mundos** é a última empresa que ainda atravessa a Trama. O jogador é um **entregador novato**, no primeiro dia de trabalho. Recebe a nave **Pardal** (velha, barulhenta, com personalidade) e o drone **Pip**. Em cada mundo: ouvir os moradores, investigar e escrever um programa que resolva parte do problema.

### 3.2 O mistério e o final
- **Pista contínua:** a Chefe Marga sempre manda o endereço errado. No começo é piada (e exercício de validar entrada). No meio do jogo o jogador percebe que os erros formam um padrão: **Marga está mapeando secretamente por onde o Eco passa**.
- **Revelação:** a Trama foi programada por uma inteligência central, a **MATRIZ**, que trata todos os mundos do mesmo jeito. O Eco são **erros da MATRIZ repetidos em todo lugar**, porque ninguém mais entendia o código dela. Os engenheiros tinham passado a depender dela para escrever tudo.
- **Escolha final:** reconectar os mundos com **a MATRIZ consertada decidindo por todos** ou com **uma rede em que cada mundo adapta as próprias soluções** (as funções com parâmetros que o jogador escreveu). O final muda conforme a escolha e conforme o **Índice de Adaptabilidade** acumulado (seção 5.10).
- **Moral (sem sermão):** a ferramenta ajuda, mas quem entende o código é quem decide. É a mesma lição do vídeo "5 degraus" sobre usar IA só depois da base.

### 3.3 Personagens fixos
| Personagem | Quem é | Função no jogo |
|---|---|---|
| **Jogador** | Entregador novato, criado por código | Protagonista |
| **Pip** | Drone redondo, curioso, levemente sarcástico | **Professor e testador**: dá a Aula, roda os testes ("E se o sensor estiver sem sinal?"), traduz os erros |
| **Pardal** | A nave | Fala por bipes e luzes. Consome combustível (seção 5.4) |
| **Chefe Marga** | Dona do Correio, sempre apressada | Dá as missões com **endereço errado**, o que força validação. Tem o arco secreto do mapa do Eco |
| **Seu Bento** | Entregador aposentado, filosófico | Ensina o **Método 5Qs**: "Antes de sair, leia o endereço inteiro. Duas vezes." |
| **Zeno** | Entregador rival, rápido e arrogante | Usa a "AutoRota", uma IA que escreve o código por ele, e erra sempre. Vira aliado no final, quando o jogador conserta o código dele |
| **Tia Nanda** | Dona da lojinha do Correio | Vende **Selos de Licença** (os recursos do Python) e itens cosméticos |
| **MATRIZ** | IA central da Trama | Antagonista do mundo final, mas não é "má": é rígida |
| **O Eco** | O sinal | Boss final. Aparece como uma figura feita dos erros que o jogador já cometeu |

### 3.4 Os mundos
A ordem dos mundos **é** a ordem do currículo. Detalhes de cada missão no `CURRICULUM.md`.

| # | Mundo | Bioma 3D | Regra estranha (= conceito) | Problema da comunidade | Python principal | Boss | Degrau |
|---|---|---|---|---|---|---|---|
| 0 | **Agência Central** | Cidade-hub com portais, esteiras e caixas | "Nada sai sem crachá, e tudo precisa de etiqueta" | Primeiro dia de trabalho: crachá, primeira entrega, calcular o frete | o que é programar, `print`, strings, variáveis, tipos, operações, `input`, conversão, f-strings | 📦 **Pacote-Mímico** (diz que é número, mas é texto: `TypeError`/`ValueError`) | 1 |
| 1 | **Tarsis** | Deserto com cúpulas e cisternas | "Cada gota é contada": números e textos precisos | Dividir a água entre os bairros na seca (o código dá opções, os moradores decidem) | operações avançadas, `round`, `abs`, `min`, `max`, métodos de string, índice e fatiamento de strings, `in`, `len` | 🏜️ **Miragem do Índice** (prévia de índice e fatiamento: `IndexError` em string) | 1→2 |
| 2 | **Vela** | Planícies com moinhos e ventos fortes | "Nada acontece sem uma condição" | Ligar a irrigação na hora certa | `bool`, comparações, `and`/`or`/`not`, `if`/`elif`/`else`, aninhamento, `match`, expressão condicional | 🌪️ **Cata-vento Contraditório** (erros de lógica: `and` × `or`, ordem dos `elif`) | 2a |
| 3 | **Miral** | Florestas flutuantes, ilhas de copas | "Tudo flutua": coordenadas `float`, gravidade invertida, caminhos que se repetem | Robôs coletores perdidos entre as copas | `while`, `for`, `range`, `break`, `continue`, acumuladores, listas e seus métodos, laços aninhados, `enumerate`, `zip` | 🎠 **Carrossel Infinito** (loop sem fim) e 🌀 **Portal Um-a-Mais** (`IndexError`) | 2a |
| 4 | **Nym** | Cidade submarina, bolhas e corais | "Ninguém pode falar": **`print` proibido**, só `return` | Comunidades com sinais diferentes não trocam avisos de emergência | funções, parâmetros, `return`, `None`, escopo, dicionários (intro), `split`/`join` | 🫧 **O Mudo** (função que não devolve nada: `None` inesperado) | 2b |
| 5 | **Caligo** | Metrópole sob tempestade elétrica | "Tudo chega fora de ordem" | Equipes de resgate recebem chamados bagunçados | tuplas, desempacotamento, `sorted` com `key` e `lambda`, listas de dicionários, sets, comprehensions, `*args`/`**kwargs`, recursão, debugging | 🧾 **Fiscal da Alfândega** (hidra de `SyntaxError`/`IndentationError`) | 2b |
| 6 | **Castelo das Portas** | Castelo gótico com portas vivas | "As portas lembram quem passou" | Controle de acesso com memória | dicionários aninhados, contadores, mutabilidade, `global`, `try`/`except`/`else`/`finally`, `raise`, validação robusta | 🚪 **Porteiro Desmemoriado** (`KeyError`) + 🎓 **Exame de Licença** (simulado PCEP) | 2b |
| 7 | **Orun** | Observatórios e arquivos infinitos | "Cada registro foi salvo num formato diferente" | O alerta sobre a Trama está perdido nos registros | `import`, biblioteca padrão (`math`, `random`, `datetime`, `json`, `csv`, `re`, `pathlib`, `collections`), arquivos, `with`, módulos próprios, pandas básico | 📚 **Arquivista Corrompido** (arquivos sujos, `FileNotFoundError`, `JSONDecodeError`) | 3 |
| 8 | **Terra** | O mundo real (a nave pousa numa escrivaninha) | "Aqui o jogo não alcança": as entregas são feitas **no VS Code do jogador** | Rodar Python de verdade no computador | terminal, REPL, scripts, `pip`, `venv`, Git/GitHub, PEP 8, pytest | — (selos de verificação) | 3 |
| 9 | **Encomendas Especiais** | Hangar de projetos, com clientes de todos os mundos | "Sem passo a passo: só o pedido do cliente" | 4 projetos reais + otimizador de rotas | classes, herança, `dataclass`, testes, geradores, algoritmos (busca, ordenação, menor caminho), projetos | ⚙️ **Colosso da Rota** | 4 |
| 10 | **Estação da Trama** | Estação espacial no centro da rede | "O Eco repete erros" | Diagnosticar e reparar a Trama | revisão de código de IA, prompts como especificação, APIs/JSON, decorators, context managers, refatoração, integração | 🔁 **O Eco** (final em 3 fases) | 5 |

**A Terra abre cedo:** o portal para a Terra aparece depois do Mundo 2, com missões opcionais pequenas (o jogador já tem Python e VS Code instalados). Ele se torna obrigatório no Mundo 8.

---

## 4. Loop de jogo e anatomia de uma missão

### 4.1 Macro-loop
Agência → escolher a entrega no **quadro de pedidos** → voar no Pardal (cena curta de portal) → mundo → missões → expedição → boss → o mundo se reconecta à Trama (luzes acendem no mapa) → revelação da história → próximo mundo.

### 4.2 Ciclo de uma entrega
1. **Ouvir:** briefing com o cliente.
2. **Investigar:** explorar a cena 3D (câmera livre) e coletar dados. Alguns dados estão no mundo, como placas com números e inscrições: o jogador lê e usa.
3. **Mapa 5Qs:** planejar (5.1).
4. **Aula + Prever + Investigar** (quando há conceito novo).
5. **Construir:** escrever o código.
6. **Testar:** Pip roda os testes visíveis e os escondidos (5.2).
7. **Entregar:** animação, reação, estrelas, gorjeta, pacote misterioso (5.9).

### 4.3 Tipos de missão
| Tipo | Ícone | Conteúdo |
|---|---|---|
| Conceito novo | 📘 | 7 fases PRIMM |
| Prática | 📦 | Modificar/Criar |
| Leitura | 🔍 | Prever, achar o bug, ordenar linhas, explicar |
| Cena (movimento 3D) | 🚀 | Controlar o entregador, a nave ou robôs no mundo |
| Expedição | 🧭 | Mini-projeto de 30 a 120 min, 1 por mundo |
| Boss | 👑 | Desafio multifase com testes escondidos |
| Terra | 🌍 | Feito no VS Code, devolve um selo |
| Projeto | 🛠️ | Só critérios de aceite (Mundo 9) |
| Contrato | 📋 | Problema real de vaga de emprego, em 3 fases (Quadro de Contratos, seção 5.13) |

---

## 5. Mecânicas

### 5.1 Mapa 5Qs (Método 5Qs, obrigatório)
Antes de liberar o editor da fase **Criar**, Seu Bento pede o mapa da entrega:

1. **ENTRADA:** quais dados eu recebo?
2. **FAZER:** o que devo fazer com eles?
3. **RESTRIÇÕES:** o que pode dar errado ou não é permitido?
4. **RESULTADO:** o que devo entregar no final?
5. **PASSOS:** a sequência de passos (pseudocódigo).

**Evolução do formato:**
- **Mundo 0 (até a missão 0.7):** formulário guiado com opções para clicar e campos curtos. Seu Bento comenta cada resposta.
- **A partir da missão 0.7** (depois de aprender comentários): o mapa é escrito **como comentários no topo do código**:
```python
# ENTRADA: peso do pacote (kg) e distância (km)
# FAZER: calcular o preço do frete
# RESTRIÇÕES: peso zero ou negativo, distância vazia, texto no lugar de número
# RESULTADO: mostrar "Frete: R$ X.XX"
# PASSOS:
# 1. pedir o peso e converter para float
# 2. pedir a distância e converter para float
# 3. preço = 5 + peso * 2 + distância * 0.5
# 4. mostrar com 2 casas decimais
```
- **Mundo 9 em diante:** o mapa vira a especificação do projeto (e, no Mundo 10, o prompt para a IA).

**Mecânica-chave:** cada restrição correta revela um **teste escondido** (aparece como "Pip vai testar: peso negativo"). A comparação é tolerante, por palavras-chave e sinônimos definidos na missão (`ritual.restriction_keywords`). Mapa completo = +10% de gorjeta. Pular o mapa (botão "Pular", que exige confirmação) = sem bônus e sem testes revelados.

### 5.2 Pip, o testador
- **Testes visíveis:** o jogador vê a entrada e a saída esperada.
- **Testes escondidos:** casos difíceis (vazio, `None`, negativo, limite exato, texto no lugar de número, lista com 1 elemento, valores repetidos). Ao falhar, Pip mostra **qual situação** falhou, mas não a resposta: "Quando o peso é 0, seu programa cobrou R$ 5,00. O cliente esperava uma mensagem de erro."
- **Pip simula o mundo:** em missões de cena, o teste roda o código em **variações do mapa** (outro tamanho, outra posição do alvo), o que obriga código genérico em vez de decorado.

### 5.3 Selos de Licença (desbloqueio de recursos)
Comprados com a Tia Nanda usando **gorjetas** (moeda: 🪙). Sem o selo, o recurso falha no jogo de forma narrativa: "Sua licença ainda não permite `for`. Passe na lojinha da Tia Nanda."

- Cada selo aparece na loja **só depois** da missão de "dor" correspondente.
- O primeiro selo de cada conceito é **barato de propósito** (o objetivo é o momento de recompensa, não a economia).
- A verificação é feita com o módulo `ast` do Python antes de rodar (seção 11.4).

| Selo | Libera | Mundo |
|---|---|---|
| Crachá | `print`, strings, comentários, variáveis, tipos, operadores | 0 (automático) |
| Voz | `input`, conversões, f-strings | 0 |
| Etiqueta | métodos de string, índice, fatiamento | 1 |
| Escolha | `if`/`elif`/`else`, `and`/`or`/`not`, `match` | 2 |
| Persistência | `while`, `break`, `continue` | 3 |
| Repetição | `for`, `range` | 3 |
| Caixa | listas e métodos de lista | 3 |
| Silêncio | `def`, `return`, parâmetros | 4 |
| Dicionário | `dict` | 4 |
| Organização | tuplas, `set`, `lambda`, comprehensions, `*args`/`**kwargs` | 5 |
| Escudo | `try`/`except`/`finally`, `raise` | 6 |
| Arquivo | `import`, `open`, `with` | 7 |
| Molde | `class` | 9 |
| AutoRota | dicas com IA, revisão de código assistida | 10 |

### 5.4 Combustível (eficiência)
- Em missões de cena, cada ação do entregador, da nave ou de um robô gasta **combustível** ⛽.
- Cada missão define um orçamento. Ficar dentro dele dá ⭐⭐.
- Em missões sem cena, o critério de ⭐⭐ é o **número de linhas** ou de **passos executados** (contados pelo rastreador, 11.3), que mede eficiência de algoritmo.

### 5.5 Estrelas
- ⭐ **Entregue:** passou em todos os testes visíveis.
- ⭐⭐ **No prazo:** dentro do orçamento de combustível, linhas ou passos.
- ⭐⭐⭐ **Sem avarias:** passou em todos os testes escondidos.
- As estrelas ficam no mapa do mundo, e a coleção completa libera cosméticos.

### 5.6 Bosses (erros do Python em forma de criatura)
- **Vida = número de testes.** Cada teste que passa arranca uma parte do boss (efeito 3D de estilhaço).
- **Fases = restrições.** Fase 1: caso normal. Fase 2: casos limite. Fase 3: entradas inesperadas.
- Bosses têm **cinemática de entrada** e **frases** que provocam o erro típico: o Pacote-Mímico diz "Sou o número 5!", mas é `"5"`.
- **Ecos de boss:** depois de vencido, o boss reaparece em versões menores no Desafio do Dia (revisão).

| Boss | Mundo | Erro / conceito | Fases |
|---|---|---|---|
| 📦 Pacote-Mímico | 0 | `TypeError`, `ValueError`, conversão de `input` | somar entradas → validar → mensagens formatadas |
| 🏜️ Miragem do Índice | 1 | índices e fatiamento de strings | ler código de rastreio → extrair partes → índices negativos |
| 🌪️ Cata-vento Contraditório | 2 | lógica booleana, ordem dos `elif` | tabela-verdade → classificar → corrigir regras contraditórias |
| 🎠 Carrossel Infinito | 3 | condição de parada do `while` | parar no alvo → parar com sentinela → parar com limite de tentativas |
| 🌀 Portal Um-a-Mais | 3 | `IndexError`, limites do `range` | percorrer → vizinhos → bordas da grade |
| 🫧 O Mudo | 4 | `return` × `print`, `None` | funções que devolvem → compor funções → casos sem retorno |
| 🧾 Fiscal da Alfândega | 5 | `SyntaxError`/`IndentationError` + debugging | 5 "cabeças" = 5 bugs num código de 40 linhas |
| 🚪 Porteiro Desmemoriado | 6 | `KeyError`, dicionários aninhados, `try` | consultar → atualizar → resistir a chaves inexistentes |
| 📚 Arquivista Corrompido | 7 | arquivos, CSV/JSON sujos, exceções | ler → limpar → gerar relatório |
| ⚙️ Colosso da Rota | 9 | classes + algoritmo de rotas | modelar → calcular rota → otimizar |
| 🔁 O Eco | 10 | tudo | consertar o código da MATRIZ → integrar os projetos → defesa total |

### 5.7 Dicas (Pip)
Botão 💡 com 3 níveis, nunca o código final:
1. **Pergunta socrática** ligada ao 5Qs: "Que restrição você ainda não tratou?"
2. **Conceito + página do Manual:** "Releia: `while` com contador."
3. **Pseudocódigo** do trecho que falta.
- Usar dica reduz a gorjeta (−20% por nível), mas não as estrelas.
- Depois de 3 execuções seguidas com o **mesmo erro**, o Pip oferece a dica 1 sozinho.

### 5.8 Mochila (gestão de itens)
- A partir do Mundo 3, o entregador tem uma **mochila que é uma lista** (`bag`), com capacidade em kg.
- Missões de logística: carregar por prioridade, remover entregues, ordenar por endereço, não passar do peso.
- No Mundo 9, a mochila vira uma **classe** (`class Bag`).

### 5.9 Pacotes misteriosos
- Algumas entregas têm um pacote lacrado com conteúdo **codificado** (texto invertido, números que viram letras, JSON escondido).
- Abrir o pacote é um desafio opcional de leitura e strings que revela **fragmentos da história** (o mapa da Marga, mensagens antigas da MATRIZ).
- Fica guardado num **Diário de Pacotes**, e completá-lo libera o final secreto.

### 5.10 Escolhas e Índice de Adaptabilidade
- Algumas missões aceitam duas soluções: uma **fixa** (valores escritos no código) e uma **adaptável** (funções com parâmetros, constantes no topo, dados de entrada).
- Soluções adaptáveis somam no **Índice de Adaptabilidade**. É uma forma narrativa de ensinar boas práticas: parâmetros, sem números mágicos, reuso.
- Escolhas de diálogo também são feitas por código: `decision = "listen"` ou `decision = "decide_for_them"`.
- O final (seção 3.2) depende do índice e da escolha final.

### 5.11 Rotas (algoritmos)
- **Mundo 2:** escolher a rota com `if` (a mais curta, a mais segura).
- **Mundo 5:** ordenar entregas por distância (`sorted` com `key`).
- **Mundo 9:** o mapa da Trama vira um **grafo** (dicionário de vizinhos), e o jogador implementa **busca em largura** e depois o **menor caminho** (Dijkstra simplificado). A rota encontrada é animada no mapa 3D da Trama.

### 5.12 O Manual do Entregador (referência)
- Cada conceito aprendido vira uma página: explicação curta em PT, exemplo executável, **vocabulário em inglês**, erro comum (com o boss correspondente) e "Leia mais" (capítulo do *Automate the Boring Stuff* 3ª ed., aula do CS50P ou documentação oficial).
- Busca por palavra.
- O jogador pode abrir o Manual durante qualquer missão, sem penalidade.

---

### 5.13 Quadro de Contratos (F9: problemas reais de vagas)
- **Por quê:** o objetivo do Thiago é trabalhar com Python em vagas remotas (avaliação de IA, suporte técnico, dados). Os contratos treinam **as tarefas que aparecem nessas vagas**, desde cedo, em vez de só no Mundo 10.
- **Onde:** botão **📋 Contratos** no Mapa de cada mundo (o "quadro de pedidos" da Agência). A **Rubi, despachante de contratos** explica cada um. O botão avisa quantas fases novas abriram.
- **Formato:** cada contrato (C1, C2...) tem **3 fases**, do fácil ao difícil. Cada fase é uma missão `type: "contract"` que abre **depois do chefe do mundo que ensinou o necessário** (`requires_missions` com o chefe) e da fase anterior. Assim nada é cobrado antes de ser ensinado.
- **Na vaga real:** o briefing mostra como aquela tarefa aparece no trabalho. A entrega mostra uma **resposta-modelo** para o jogador comparar com a dele.
- **Mecânicas que o jogo corrige sozinho, sem IA:**
  1. **Seus testes contra versões escondidas** (`tests_vs`): o jogador escreve funções `test_`; o Pip roda esses testes na solução do jogador, na solução certa e em **versões com bug escondidas**. Os testes precisam aprovar as certas e reprovar todas as erradas.
  2. **Explicação escrita** (`comment_keywords`): a explicação nos comentários precisa falar de cada bug (palavras-chave, sem acento nem maiúsculas). Limite honesto: o jogo confere palavras, não o sentido; por isso a resposta-modelo aparece na entrega.
  3. **Comparar A × B:** o mesmo pedido, duas respostas da GERA-9 (uma IA do jogo). O jogador testa as duas (`impl_name`), escolhe `MELHOR = "A"` ou `"B"` e justifica.
- **Contratos planejados (de uma pesquisa de vagas remotas):** C1 revisar código de IA · C2 autor de exercícios · C3 limpar dados · C4 JSON e arquivos · C5 APIs · C6 automatizar tarefas · C7 SQL (`sqlite3`, que roda no Pyodide sem instalar nada) · C8 texto em português (`unicodedata`, regex) · projeto final **Caçador de Vagas** (API paginada → limpeza → SQLite → planilha CSV).

## 6. Personagem criado com código (missões 0.2 a 0.4)

O crachá do Correio é um formulário que só aceita Python. O modelo 3D do entregador muda **ao vivo** a cada execução.

```python
courier_name = "Thiago"
age = 23                  # int: idade no crachá
height = 1.78             # float: escala do modelo
uniform_color = "teal"    # str: nome de cor ou "#1abc9c"
has_cap = True            # bool: boné aparece ou some
backpack_style = "classic"  # "classic", "sport", "vintage"
```
- **Erros como aula:** `age = "23"` faz o Pacote-Mímico espiar a cena (prévia do boss) e o Pip explica a diferença entre `23` e `"23"`. `has_cap = true` dá `NameError`, e o Pip explica `True` com T maiúsculo. `courier name = ...` com espaço dá `SyntaxError`, e o Pip explica nomes de variáveis (snake_case).
- **Ficha do crachá:** mostra cada variável com seu valor e seu tipo (via `type()`).
- **Movimento por código (missão 0.5):** `courier.walk(2)`, `courier.turn("left")`, `courier.pick_up()`, `courier.deliver()`. A primeira entrega é na própria Agência: atravessar o salão até o balcão.
- **Mais tarde:** emotes e falas como funções (`def celebrate(): ...`, Mundo 4), roupa como `dict` (Mundo 4), entregador como `class Courier` (Mundo 9).

### API do mundo (sempre em inglês, liberada aos poucos)
```python
# Entregador
courier.walk(steps)            # anda N passos para a frente
courier.turn("left"|"right")
courier.jump()
courier.say(text)              # balão de fala (proibido em Nym!)
courier.look()                 # o que há à frente: "floor", "box", "door", "gap", "npc", None
courier.pick_up()              # pega o pacote à frente
courier.deliver()              # entrega o pacote ao destinatário à frente
courier.position               # tupla (x, y, z)
courier.facing                 # "north", "south", "east", "west"

# Nave (a partir do Mundo 1)
pardal.fly_to(world_name)
pardal.fuel

# Sensores e máquinas do mundo (variam por mundo)
world.read(sensor_id)          # número, texto ou None
world.activate(machine_id)
world.width, world.depth

# Robôs de Miral (Mundo 3)
robot.move(dx, dy, dz)
robot.collect()
robot.position
```
O jogador nunca escreve JavaScript. Cada mundo documenta a API disponível no Manual.

---

## 7. Progressão, retenção e domínio

### 7.1 Cargos
Novato → Entregador → Entregador Sênior → Despachante → Navegador da Trama → Engenheiro da Trama.
O cargo muda o crachá e a nave (cosméticos) e é calculado por XP (missões + domínio).

### 7.2 Desafio do Dia (15 min, foco em celular)
- 3 a 5 micro-desafios: **pacotes devolvidos** (revisão espaçada), **um intercalado** e **um eco de boss**.
- Mantém a **sequência de dias** 🔥 (com 1 "dia de folga" por semana sem perder a sequência).
- Gorjeta diária + bônus de sequência.

### 7.3 Expedição de fim de semana (30 a 120 min)
1 por mundo: um mini-projeto que junta tudo do mundo. Foi pensada para o bloco de estudo de fim de semana do jogador (12h às 14h).

### 7.4 Painel da Licença (dashboard)
- Domínio por conceito (barras de 0 a 100).
- **Prontidão para o PCEP (%)**, calculada pelos conceitos do syllabus PCEP-30-03.
- Horas jogadas, linhas escritas, erros derrotados por tipo, sequência de dias.
- Progresso nos 5 degraus do plano de estudos.

### 7.5 Exame de Licença (Mundo 6)
Simulado no formato do **PCEP-30-03**: **35 questões, 50 minutos, nota mínima de 70%**. Cobre fundamentos, fluxo de controle, coleções, funções/exceções e arquivos/imports. Banco de pelo menos 150 questões (múltipla escolha, prever saída, completar código), sorteadas. Passar no exame libera o Mundo 7 e o crachá "Licenciado". O painel recomenda fazer a prova real quando o jogador tirar ≥ 85% em 2 simulados seguidos.

---

## 8. Inglês progressivo

O jogador quer trabalhar em vagas em inglês. O jogo aumenta o inglês aos poucos:

| Mundos | UI e narrativa | Enunciados técnicos | Rádio da Trama | Erros |
|---|---|---|---|---|
| 0–2 | PT | PT, com termos em EN destacados | EN curto, com tradução ao tocar | PT primeiro, original recolhível |
| 3–5 | PT | **Bilíngue** (EN em cima, PT embaixo) | EN | PT primeiro |
| 6–8 | PT | EN, com PT ao tocar | EN | **EN primeiro**, PT recolhível |
| 9–10 | PT/EN (o jogador escolhe) | EN | EN | EN |

- Todo código, todos os nomes de variáveis e toda a API são **sempre em inglês**.
- Cada missão tem 3 a 6 palavras de **vocabulário** (com pronúncia por síntese de voz do navegador, opcional).
- Configuração "Modo inglês total" disponível a qualquer momento.

---

## 9. Telas e UX

### 9.1 Telas
1. **Título** (nave decolando, botão "Bater o ponto" = continuar)
2. **Agência (hub 3D):** quadro de pedidos, lojinha da Tia Nanda, mesa da Chefe Marga, portal, oficina do Pardal
3. **Mapa da Trama (3D, visão orbital):** mundos como planetas ligados por fios de luz. Os desconectados ficam em névoa.
4. **Mapa do Mundo:** missões como pontos num caminho, com estrelas
5. **Tela de Missão** (abaixo)
6. **Manual do Entregador**
7. **Painel da Licença**
8. **Diário de Pacotes**
9. **Configurações:** idioma, modo leve, tamanho da fonte, som, ☁️ save na nuvem (Gist secreto do GitHub do jogador, juntando os dois aparelhos sem perder estrelas) e exportar/importar save
10. **Quadro de Contratos:** contratos de vagas reais, 3 fases cada (seção 5.13)

### 9.2 Tela de Missão (desktop)
```
┌───────────────────────────────────┬───────────────────────────────┐
│                                   │ EDITOR (CodeMirror 6)         │
│         CENA 3D (Three.js)        │ linha atual acende no passo   │
│                                   │ a passo                       │
│                                   ├───────────────────────────────┤
│                                   │ [▶ Rodar] [⏭ Passo] [🧪 Testar]│
├───────────────────────────────────┤ [💡 Dica] [📖 Manual]          │
│ DIÁLOGO / AULA DO PIP / PREVER    ├───────────────────────────────┤
│ (cartões)                         │ CONSOLE  |  VARIÁVEIS  | 5Qs  │
└───────────────────────────────────┴───────────────────────────────┘
 ⛽ combustível ▓▓▓▓░░   ⭐⭐☆   🪙 120   🔥 5 dias
```
- **Painel VARIÁVEIS:** mostra todas as variáveis com valor e tipo durante o passo a passo. É essencial para iniciante.

### 9.3 Celular
- Abas: **Cena | Código | Console | Aula**.
- **Barra de símbolos** acima do teclado: `( ) [ ] { } : " ' = # _ . , + - * / < > TAB ⇤`
- Autocompletar da API do mundo (`courier.` lista os métodos).
- Fechamento automático de parênteses e aspas; TAB = 4 espaços; indentação automática depois de `:`.
- Fonte do editor ajustável (padrão de 16 px no celular).
- O Desafio do Dia é desenhado primeiro para o celular (sem cena 3D pesada, ou com uma cena simples).

### 9.4 Acessibilidade
Contraste AA, nada de informação só por cor (ícones junto), atalhos de teclado (Ctrl+Enter roda, Ctrl+Shift+Enter testa), opção de reduzir animações.

---

## 10. Visual 3D e áudio

- **Estilo:** low-poly colorido, iluminação suave, "aventura aconchegante". Referência de clima: cartoon estilizado, sem realismo.
- **Cada mundo é um bioma com paleta própria:** Agência (laranja e azul-petróleo), Tarsis (areia e terracota), Vela (verde e céu claro), Miral (verde-esmeralda e roxo), Nym (azul profundo e bioluminescência), Caligo (cinza-chumbo com raios neon), Castelo (pedra fria e vitrais), Orun (bronze e estrelas), Terra (escrivaninha realista estilizada), Hangar (metal industrial), Estação (branco e neon do Eco).
- **Personagens e objetos de primitivas** no MVP (cápsulas, esferas, cubos chanfrados), sem depender de assets externos. Modelos `.glb` são opcionais depois.
- **Grade:** cada cena tem uma grade de tiles/blocos (x, z, e y para altura), o que facilita o código.
- **Efeitos:** pacote entregue (confete + brilho), erro (glitch rápido + som), boss (estilhaço por teste), portal (túnel de luz).
- **Câmera:** terceira pessoa com órbita (arrastar / pinça). Durante a execução, segue o entregador. Há um botão de câmera cinemática.
- **Desempenho:** *instanced meshes* para blocos, sombras só no desktop, `pixelRatio` limitado a 2. O **modo leve** é automático em celular fraco (sem sombras, menos partículas, cena simplificada).
- **Áudio:** detalhado no `AUDIO.md`. Já no jogo: falas letra por letra com voz de bip por personagem, efeitos das ações e trilhas `title`, `agency`, `trama_map`, `boss` e `victory`, tudo sintetizado (`src/audio/`) e com volumes separados nas Configurações. Pendente: trilha própria dos Mundos 1 a 10, `boss_eco`, `world_restored`, `daily` e finais.

---

## 11. Arquitetura técnica

### 11.1 Stack
- **Vite + TypeScript** (ou JS puro, se preferir simplicidade), uma SPA.
- **Three.js** para o 3D.
- **CodeMirror 6** com linguagem Python.
- **Pyodide** (versão 314, Python 3.14) em **Web Worker**. O Python nunca roda na thread da interface.
- Estado do jogo em um store simples (objeto + eventos) e save em **localStorage** com versão do schema e migração.
- Sem backend. É um site estático, publicável no GitHub Pages ou como artifact do Claude.

### 11.2 Fluxo de execução do código do jogador
1. O editor envia o código + o `mission_id` + o modo (`run` / `step` / `test`) para o worker.
2. **Verificação de selos** com `ast` (11.4). Se houver recurso bloqueado, devolve o erro narrativo.
3. Monta um namespace novo com a **API do mundo em Python** (classes `Courier`, `World` etc. escritas em Python, que simulam o mundo e validam regras como colisão, vão, combustível e capacidade da mochila).
4. Executa com **rastreador de linhas** (11.3).
5. Devolve para a interface: `stdout`, a **fila de ações** do mundo, o **histórico de linhas executadas + snapshot das variáveis** (para o passo a passo), o erro traduzido (se houver) e os resultados dos testes.
6. A interface **anima** a fila de ações em 3D, sincronizada com o destaque de linha.

### 11.3 Rastreador, passo a passo e loops infinitos
- Usar `sys.settrace` para registrar cada linha executada e um snapshot raso das variáveis locais (só tipos simples e coleções pequenas, truncadas).
- **Limite de passos** por execução (ex.: 200.000 linhas). Ao estourar, o programa para com o erro especial **"Carrossel Infinito"**, explicado pelo Pip. Assim o loop infinito é detectado sem travar nada.
- **Timeout duro** de segurança (ex.: 8 s): se o worker não responder, a interface **termina o worker e cria outro** (com o Pyodide em cache, para recarregar rápido).
- O passo a passo usa o histórico gravado, sem precisar pausar a execução real.

### 11.4 Verificação de selos com `ast`
Mapear os nós da árvore sintática para os selos: `For`/`range` → Repetição; `While`/`Break`/`Continue` → Persistência; `If`/`BoolOp`/`Compare`/`Match`/`IfExp` → Escolha; `List`/métodos de lista → Caixa; `FunctionDef`/`Return` → Silêncio; `Dict` → Dicionário; `Tuple`/`Set`/`Lambda`/`ListComp`/`DictComp`/`SetComp`/`starred` → Organização; `Try`/`Raise` → Escudo; `Import`/`ImportFrom`/`open`/`With` → Arquivo; `ClassDef` → Molde. **Regras por mundo:** em Nym, chamar `print` ou `courier.say` falha com "Silêncio! Em Nym ninguém fala".

### 11.5 `input()` no navegador
`input()` precisa pausar o Python e esperar a resposta digitada na interface. Duas estratégias:
- **Preferida:** `SharedArrayBuffer` + `Atomics.wait` no worker (o Pyodide tem suporte para `stdin` síncrono). Exige *cross-origin isolation* (cabeçalhos COOP/COEP). No dev server do Vite, configurar os cabeçalhos. No GitHub Pages, usar o padrão `coi-serviceworker`.
- **Alternativa:** um `input()` que, ao faltar resposta, lança uma exceção especial com o texto da pergunta. A interface coleta a resposta e **reexecuta o programa do início** com a fila de respostas (os programas são determinísticos e o `random` usa semente fixa).
- **Nos testes:** `input()` é sempre substituído por uma **fila de respostas definida no teste** (`inputs: ["2.5", "10"]`).

### 11.6 Sistema de arquivos virtual (Mundo 7+)
Usar o FS em memória do Pyodide, populado com os arquivos da missão (`.txt`, `.csv`, `.json`). O jogador pode criar e ler arquivos. Um painel "Arquivos" mostra a pasta da missão.

### 11.7 Pacotes Python
`pandas` e `numpy` são carregados sob demanda (`pyodide.loadPackage`) só nas missões que precisam (Mundo 7+), com tela de carregamento temática ("Pardal reabastecendo...").

### 11.8 Estrutura de pastas sugerida
```
/src
  /engine        # three.js: cena, câmera, grade, animação da fila de ações
  /editor        # codemirror, barra de símbolos, destaque de linha
  /python        # worker.ts, bridge, tradutor de erros, verificador de selos, runner de testes
  /python/game   # API do mundo em Python: courier.py, world.py, pardal.py, robot.py, bag.py
  /ui            # telas, cartões da aula, prever, 5Qs, painéis
  /state         # save, domínio, revisão espaçada, economia
/content
  /worlds/*.json       # metadados do mundo, bioma, NPCs
  /missions/W0/*.json  # uma missão por arquivo
  /scenes/*.json       # layout de grade de cada cena
  /manual/*.md         # páginas do Manual do Entregador
  /exam/questions.json # banco do Exame de Licença
  /errors/translations.json
/scripts
  validate-content.(ts|py)   # seção 13
```

---

## 12. Formato dos dados de conteúdo

### 12.1 Missão (exemplo completo)
```json
{
  "id": "W0-08",
  "world": 0,
  "type": "concept",
  "title": "Calculadora de frete",
  "concepts": ["input", "float-conversion", "f-strings", "arithmetic"],
  "requires_missions": ["W0-07"],
  "seals_required": ["badge", "voice"],
  "language_level": "pt",
  "briefing": [
    {"npc": "marga", "pt": "Novato! Cliente na linha. Quer saber o frete pra... ah, endereço errado de novo. Esquece o endereço, calcula o preço."},
    {"npc": "pip", "pt": "Preço = 5 de taxa fixa + 2 por kg + 0,50 por km."}
  ],
  "radio_en": "Trama radio: Shipping cost = base fee + weight rate + distance rate.",
  "vocab": [{"en": "shipping cost", "pt": "frete"}, {"en": "weight", "pt": "peso"}, {"en": "rate", "pt": "taxa"}],
  "lesson_cards": [
    {"title": "input() sempre devolve texto", "body_pt": "Mesmo que você digite 10, o Python recebe \"10\" (texto). Para fazer conta, converta: float(\"10\") vira 10.0.", "example": "peso = input(\"Peso: \")\nprint(type(peso))", "runnable": true, "example_inputs": ["10"]},
    {"title": "f-strings", "body_pt": "Coloque f antes das aspas e as variáveis entre chaves. {x:.2f} mostra 2 casas decimais.", "example": "preco = 12.5\nprint(f\"Frete: R$ {preco:.2f}\")", "runnable": true}
  ],
  "predict": [
    {"code": "a = \"5\"\nb = \"3\"\nprint(a + b)", "question_pt": "O que aparece?", "choices": ["8", "53", "Erro"], "answer": "53", "explain_pt": "São textos. O + junta textos, não soma."}
  ],
  "modify": {
    "starter_code": "peso = float(input(\"Peso (kg): \"))\npreco = 5 + peso * 2\nprint(preco)",
    "task_pt": "Mude o print para mostrar 'Frete: R$ X.XX' com 2 casas.",
    "tests": [{"kind": "stdout", "inputs": ["2"], "expect_regex": "^Frete: R\\$ 9\\.00$"}]
  },
  "create": {
    "starter_code": "# Escreva o Mapa 5Qs aqui\n",
    "task_pt": "Peça peso e distância e mostre o frete com 2 casas.",
    "ritual": {"restriction_keywords": [["decimal", "quebrado", "vírgula", "float"], ["zero", "distância zero"]]},
    "tests": [
      {"kind": "stdout", "inputs": ["2", "10"], "expect": "Frete: R$ 14.00", "visible": true},
      {"kind": "stdout", "inputs": ["0.5", "0"], "expect": "Frete: R$ 6.00", "visible": true},
      {"kind": "stdout", "inputs": ["1.25", "3"], "expect": "Frete: R$ 9.00", "visible": false, "revealed_by": 0, "label_pt": "peso com casas decimais"}
    ],
    "two_star": {"max_lines": 8},
    "reference_solution": "# ENTRADA: peso e distância\n# FAZER: calcular frete\n# RESTRIÇÕES: peso decimal, distância zero\n# RESULTADO: frete formatado\n# PASSOS: ler, converter, calcular, mostrar\npeso = float(input(\"Peso (kg): \"))\ndist = float(input(\"Distância (km): \"))\npreco = 5 + peso * 2 + dist * 0.5\nprint(f\"Frete: R$ {preco:.2f}\")"
  },
  "hints": ["Que tipo o input() devolve?", "Manual: conversão com float()", "1) ler e converter 2) calcular 3) mostrar com :.2f"],
  "rewards": {"tips": 40, "xp": 60, "manual_pages": ["f-strings"], "unlock_shop": []},
  "references": ["ATBS 3e cap. 1", "Curso de lógica: problema valor-hora"]
}
```
> Observação: a solução de referência usa apenas o que já foi ensinado até o Mundo 0 (sem `if`). Validar "peso negativo" vira um **pacote devolvido** no Mundo 2, quando o `if` existir. O validador (seção 13) precisa pegar esse tipo de inconsistência.

### 12.2 Tipos de teste
| `kind` | Verifica |
|---|---|
| `stdout` | saída do console (exata, regex ou "contém"), com `inputs` simulados |
| `call` | chamar uma função do jogador: `{"call": "split_water(100, 3)", "expect": [33, 33, 34]}` |
| `world` | estado do mundo depois da execução: `{"check": "all_delivered"}`, `{"check": "courier_at", "args": [4, 0, 2]}` |
| `variables` | valores ou tipos de variáveis: `{"var": "age", "type": "int"}` |
| `no_print` | Nym: garantir que não houve saída no console |
| `ast` | estrutura do código (ex.: "usa `for`", "não usa números mágicos", "define a função `x`") |
| `file` | conteúdo de arquivo gerado (Mundo 7+) |
| `steps` | número de passos executados ≤ N (eficiência de algoritmo) |
| `tests_vs` | contratos: roda as funções `test_` do jogador contra a solução dele, a certa (`impl`) ou uma versão com bug (`impl` + `"expect": "fail"`); `impl_name` usa outra função do código (A × B) |
| `comment_keywords` | contratos: a explicação nos comentários fala de cada grupo de palavras (`groups`), com `min_words` |

### 12.3 Cena
```json
{"id": "agency_hall", "size": [8, 1, 6], "tiles": [...], "objects": [{"type": "counter", "pos": [7,0,3]}, {"type": "package", "pos": [2,0,1], "id": "pkg1"}], "courier_start": {"pos": [0,0,0], "facing": "east"}, "variants": [...]}
```
O campo `variants` traz versões alternativas da cena para os testes do Pip (5.2).

---

## 13. Validação automática do conteúdo (obrigatória)

Um script `validate-content` que, para **cada missão**:
1. Valida o JSON contra um schema.
2. Roda a `reference_solution` no mesmo runner do jogo e confirma que **passa em todos os testes**.
3. Confirma que a solução de referência **só usa selos já liberados** naquele ponto do currículo (via `ast`). Isso garante que nenhuma missão cobra algo ainda não ensinado.
4. Confirma que todo conceito em `concepts` foi **apresentado** (tem `lesson_cards`) na própria missão ou numa anterior.
5. Roda o código dos exemplos dos cartões e das questões de "prever" e confirma as saídas declaradas.
6. Gera um relatório de cobertura: cada tópico do checklist do `CURRICULUM.md` aparece em pelo menos uma missão.

**Nenhuma entrega está "pronta" sem o validador passando 100%.**

---

## 14. Fases de entrega e critérios de aceite

| Fase | Entrega | Critério de aceite |
|---|---|---|
| **F1: Motor** | Vite + Three.js + cena da Agência + entregador de primitivas + câmera; editor; worker do Pyodide; API `courier` em Python; fila de ações animada; rastreador e passo a passo com painel de variáveis; tradutor de erros (lista mínima da seção 2.6); runner de testes; selos via `ast`; save | Rodar `courier.walk(3)` anima. Loop infinito vira "Carrossel Infinito" sem travar. Erro de aspas aparece traduzido. Funciona no Chrome desktop e num celular Android |
| **F2: Mundo 0 completo** | Missões W0-01 a W0-09 + boss Pacote-Mímico + criação do crachá com o modelo 3D mudando ao vivo + Mapa 5Qs (formulário → comentários) + lojinha + Manual com as páginas do Mundo 0 | O validador passa. Um iniciante consegue terminar o Mundo 0 sem ajuda externa |
| **F3: Mundos 1 e 2** | Tarsis + Vela + bosses + Desafio do Dia + revisão espaçada + Painel da Licença | Validador passa. A revisão espaçada agenda os pacotes devolvidos |
| **F4: Mundo 3** | Miral (loops e listas, grade 3D com robôs, mochila) + 2 bosses + portal da Terra com missões opcionais | Validador passa. Os loops constroem e percorrem a grade de forma visível |
| **F5: Mundos 4 a 6** | Nym (regra do silêncio) + Caligo + Castelo + Exame de Licença com banco de 150+ questões | Validador passa. O simulado tem 35 questões, 50 min e nota de corte de 70% |
| **F6: Mundos 7 e 8** | Orun (FS virtual, pandas) + Terra (selos de verificação) | Os scripts da Terra geram selos verificáveis pelo jogo |
| **F7: Mundos 9 e 10** | Projetos, rotas em grafo, final com escolha, créditos com estatísticas | Os 4 projetos são exportáveis para o GitHub, com README em inglês gerado a partir do jogo |
| **F8: Publicação** | Build estático, PWA (instalável no celular, funciona offline depois do primeiro carregamento), publicação | Abre pelo link no celular e no PC |
| **F9: Quadro de Contratos** | Problemas reais de vagas em contratos de 3 fases (seção 5.13). **F9a:** quadro, `tests_vs`, `comment_keywords`, C1 e C2 · **F9b:** aulas de SQL + C7 · **F9c:** C3 e C8 · **F9d:** C4, C5 e C6 · **F9e:** projeto Caçador de Vagas | Validador passa. Cada fase abre só depois do chefe certo; a solução de referência ganha 3 estrelas e o código inicial, nenhuma; os testes do jogador reprovam todas as versões com bug |
| **F10: Lógica de programação** | Oficina de Lógica e Clínica de Erros com IA (LOGICA.md). **F10a:** motor de quebra-cabeças + L0-1..L0-4 · **F10b:** tutor teste de mesa · **F10c:** Clínica de Erros com IA · **F10d:** lógica antes de `if`, laços e funções · **F10e:** Livro de Padrões + missão integradora | Validador passa (resposta entre as opções, explicação em toda opção errada). Errar explica sem dar a resposta; só avança depois do acerto; funciona por toque no celular |
| **F11: Mundo Programável** | MUNDO_PROGRAMAVEL.md. **F11a ☑:** registro único `content/api/registry.json` (classes Python, `help()`, `dir()`, autocompletar, Manual e cadeados saem dele), personagem com o nome do jogador, atributos ao vivo (uniforme, boné, altura, nave), missão W0-05b e Oficina do Pardal · **F11b:** Livro de Habilidades (com o Mundo 4) · **F11c:** comportamentos por eventos `on_gap`... (com o Mundo 5) · **F11d:** `shop.buy`, `pardal.fly_to`, portas e pontes | Validador roda cada missão só com a API liberada até ela; método antes da hora dá 🔒 dizendo a missão; `npm run test:mp` desktop + celular |
| **F12: Modo jogo imersivo** | **F12a ☑ (06/12/2026):** 🎮 modo jogo padrão (🗂️/`?ui=classico` volta ao clássico); Agência Central andável no Mundo 0 (moradores dão as missões, Scanner do Pip, Bestiário); câmera cinematográfica, alerta vermelho e monstros de erro nas missões; ⚡ Ronda Turbo no Desafio do Dia (`content/turbo.json`: Caça ao Bug, Duelo do Zeno, Monta-blocos) · **F12b:** hubs dos outros mundos e estruturas (portões, drones, pontes, esteiras) que só a API do jogo move | Validador confere a Ronda Turbo no runner do jogo (o bug dá o erro declarado, o conserto roda, o Zeno imprime um portal, os blocos montam). `test:hub`, `test:gameui`, `test:turbo` e `test:gamesmoke` (todas as missões no modo jogo) passam no desktop e no Pixel 7 |

**Em toda fase:** abrir o jogo no navegador (desktop e viewport de celular), jogar as missões novas do início ao fim e conferir o console sem erros.

---

## 15. Referências
- *Automate the Boring Stuff with Python*, 3ª ed. (Al Sweigart), grátis em automatetheboringstuff.com/3e
- CS50P (Harvard), grátis em cs50.harvard.edu/python
- Exame PCEP-30-03 (Python Institute): 35 questões, 50 min, 70%
- Curso de Lógica de Programação 2.0 + Curso de Python (YouTube): Método 5Qs, os 4 pilares, mini-projetos
- LOGICA.md: pesquisa de lógica de programação (Parsons, teste de mesa, pensamento computacional, erros com IA)
- Vídeo "5 degraus para aprender Python": prova de conceito → fundamentos → ferramentas → projetos → IA
- PRIMM (Predict–Run–Investigate–Modify–Make): abordagem de ensino de programação
- Documentação oficial: docs.python.org/3 (tutorial e biblioteca padrão)

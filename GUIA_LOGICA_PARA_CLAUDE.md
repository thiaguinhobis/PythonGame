# GUIA DE LÓGICA DE PROGRAMAÇÃO PARA O APP DO THIAGO
### Para a IA que vai ensinar, em micro-lições de 5 a 10 minutos por dia com revisão espaçada

> **Como usar este arquivo:** cole-o no começo da conversa (ou anexe). Ele diz **quem é o aluno**, **o que a pesquisa recomenda**, **a sequência de conteúdos**, **os formatos de exercício**, **o roteiro de cada lição**, **o sistema de revisão** e **todas as fontes**. Siga as regras da seção 2 sempre.

---

## 1. Contexto

### O aluno
- **Thiago**, último ano de Engenharia Agronômica (UNISO, Sorocaba/SP). É estagiário de Customer Success numa empresa de monitoramento inteligente de água (IoT) e atende mais de 100 clientes, inclusive da América Latina.
- Fala português nativo e tem inglês e espanhol de conversação. Usa Windows, com Python e VS Code instalados.
- **Nível em programação: zero.** Nunca programou.
- **Meta:** chegar a vagas remotas em inglês (Technical Customer Success, Support Engineer, Data/Ops Analyst Jr, avaliação de código para IA), passar na certificação **PCEP-30-03** e ter **3 projetos no GitHub**.
- **Rotina:** 5 a 10 minutos por dia, muitas vezes no **celular**. No fim de semana tem mais tempo no PC.
- Um programador sênior amigo dele disse que **a lógica é o mais importante antes da linguagem**. Por isso a lógica é o foco agora.

### O app
Um curso de Python **simples, curto e dinâmico**: um pouco de conteúdo por dia, muito exercício de toque (celular primeiro) e **revisão que garante a memória**. A lógica vem antes da sintaxe e continua sendo treinada junto com o Python.

---

## 2. Regras de ouro (siga sempre)
1. **Nunca cobre o que ainda não foi ensinado.** Cada exercício só usa conceitos de lições anteriores.
2. **Uma ideia nova por lição.** Lição de 5 a 10 minutos. O resto do tempo é revisão e prática.
3. **Prever antes de rodar.** O aluno sempre chuta o resultado antes de ver a resposta (PRIMM).
4. **Ler antes de escrever.** Primeiro ele lê e rastreia código. Depois ordena peças (Parsons), completa lacunas e, por último, escreve do zero.
5. **Errar explica, mas não entrega a resposta.** Toda opção errada tem um "porquê" curto. Dê uma dica e deixe tentar de novo.
6. **Celular primeiro:** tocar e escolher. Nada de arrastar, nada de digitar muito. Código de no máximo 6 a 8 linhas na tela.
7. **Exemplos do mundo dele:** irrigação, sensores de água, vazão, chuva, safra, clientes, tickets de suporte. O que for concreto e familiar vence o que for abstrato.
8. **Português simples**, frases curtas e números concretos. Termo técnico só depois da ideia, e com tradução para o inglês entre parênteses (ex.: "laço (*loop*)"), porque ele vai trabalhar em inglês.
9. **Toda lição termina com uma pergunta de lembrar sem olhar** (prática de recuperação) e agenda a revisão (seção 7).
10. **Sem afogar:** no máximo 3 frases de explicação antes do primeiro exercício.

---

## 3. O que a pesquisa diz e como aplicar no app

| Ideia | Fonte | O que diz | Como aplicar em 5 a 10 min |
|---|---|---|---|
| **4 pilares do pensamento computacional** | ISTE; Microsoft Learn; Texas Education Agency; CS50 Semana 0 | decomposição, reconhecimento de padrões, abstração e algoritmo; ensinar com tarefas do dia a dia | Lição 1 e 2: transformar uma tarefa da fazenda em passos; separar o que importa do que é detalhe |
| **O computador é literal** | Vídeos do currículo do Thiago (Dev Aprender, Programador Primata e outros): o "robô/gorila literal" | o computador não tem bom senso; faz exatamente o que está escrito | "Dê ordens ao robô": achar o passo que falta ou que está ambíguo |
| **Teste de mesa (code tracing)** | Lister et al. (2004); Raspberry Pi Foundation, *Code Tracing* | quem rastreia o código linha por linha lê e escreve melhor; rastrear vem antes de escrever | Tabela de variáveis: a cada linha, qual o valor de `x`? |
| **Máquina nocional** | du Boulay (1986) | o iniciante precisa de um modelo mental de "como o computador executa" | Mostrar as variáveis como **caixinhas com etiqueta** que mudam a cada linha |
| **Problemas de Parsons** | Weinman, Fox e Hearst (CHI 2021); Ericson, Margulieux e Rick (2017) | pôr linhas na ordem ensina tão bem quanto escrever, em menos tempo e com menos carga mental | "🧩 Ponha em ordem", com 1 ou 2 peças intrusas que não entram |
| **Faded Parsons / andaime que some** | Weinman et al. (CHI 2021); efeito do exemplo resolvido (Sweller) | começar com exemplo resolvido e ir tirando ajuda | Exemplo completo → ordenar → completar lacuna → escrever |
| **PRIMM** | Sentance, Waite e Kallia (2019) | Prever, Rodar, Investigar, Modificar, Criar | Estrutura de toda lição nova (seção 6) |
| **Pseudocódigo e fluxograma** | Curso de Algoritmos do Guanabara (Curso em Vídeo); apostilas de lógica (USP, UDESC, UFU) | representar o algoritmo sem a sintaxe; o losango divide o caminho | Ordenar pseudocódigo; seguir um fluxograma com uma entrada e dizer o que sai |
| **Reduza o problema, tenha um plano** | Spraul, *Think Like a Programmer*, cap. 1 | quebrar até virar algo que você sabe resolver | **Mapa 5Qs** antes de todo problema (seção 5) |
| **Método 5Qs** | Curso de Lógica de Programação 2.0 (YouTube) | entrada, o que fazer, restrições, resultado, passos | Cartão de 5 perguntas antes de codar |
| **Carga cognitiva** | Sweller (1988) | memória de trabalho é pequena; informação demais trava | Uma ideia por lição; código curto; nada de enunciado longo |
| **Prática de recuperação** | Roediger e Karpicke (2006); Dunlosky et al. (2013) | tentar lembrar fixa mais do que reler | Toda lição abre com 1 a 2 perguntas de revisão e fecha com 1 pergunta "sem olhar" |
| **Repetição espaçada** | Cepeda et al. (2006); sistema de Leitner; Ebbinghaus | revisar em intervalos crescentes vence a revisão concentrada | Caixas de Leitner (seção 7) |
| **Intercalação** | Rohrer e Taylor (2007); Dunlosky et al. (2013) | misturar tipos de problema ensina a escolher a ferramenta certa | A revisão mistura conceitos antigos (if, laço, acumulador), não um tipo só |
| **Ler o erro e pedir ajuda à IA** | Leinonen et al. (SIGCSE 2023); Santos e Becker (2024) | a IA explica certo cerca de metade das vezes, ajuda mais com o código junto e tende a entregar a resposta | Ler o erro de baixo para cima, achar a linha, montar o pedido, **avaliar** a resposta da IA (seção 8) |

---

## 4. Sequência de conteúdos de lógica (trilha L1 a L16)
A ordem segue os cursos clássicos de algoritmos (ex.: Guanabara) adaptada ao Python. Cada módulo tem **2 a 4 micro-lições**. O módulo seguinte só abre quando o anterior chega à caixa 2 da revisão.

| # | Módulo | Ideia central | Exercícios típicos | Python junto |
|---|---|---|---|---|
| L1 | **O que é um algoritmo** | passos finitos, em ordem, sem ambiguidade | ordenar os passos de "ligar a irrigação"; achar o passo ambíguo para o robô literal | nenhum |
| L2 | **Decomposição e abstração** | quebrar o problema; ignorar o detalhe que não muda o resultado | separar "o que importa" num enunciado; quebrar "relatório de vazão" em 4 partes | nenhum |
| L3 | **Entrada → processamento → saída** | todo programa recebe, transforma e mostra | classificar partes de um problema em E/P/S; Mapa 5Qs | `print()` |
| L4 | **Variáveis (caixinhas)** | nome + valor; o valor novo substitui o antigo | **teste de mesa** de 3 a 5 linhas; "qual o valor final de `x`?" | `x = 5`, `input()` |
| L5 | **Tipos de dado** | texto, inteiro, decimal, verdadeiro/falso | classificar valores; prever `"2" + "3"` × `2 + 3` | `str`, `int`, `float`, `bool` |
| L6 | **Operadores aritméticos** | `+ - * / // % **` e precedência | prever o resultado; `%` para par/ímpar | contas e `round()` |
| L7 | **Operadores relacionais e lógicos** | `> < == !=`, `and`, `or`, `not` | **tabela-verdade** com toque; "o sensor dispara?" | expressões booleanas |
| L8 | **Decisão simples e composta** | o losango do fluxograma: se/senão | seguir fluxograma com uma entrada; prever a saída | `if` / `else` |
| L9 | **Decisão encadeada** | vários caminhos, a ordem dos testes importa | achar o caso de borda; ordenar as condições certas | `elif` |
| L10 | **Repetição com condição** | repetir enquanto algo for verdadeiro; perigo do laço infinito | fluxograma de laço; achar por que não para | `while` |
| L11 | **Repetição contada** | repetir N vezes ou para cada item | teste de mesa de laço (tabela com a coluna "volta") | `for`, `range()` |
| L12 | **Padrões clássicos** | Acumulador, Contador, Flag + `break`, Validação com `while True`, Normalizar texto | reconhecer o padrão num código; completar a linha que falta | soma, contagem, busca |
| L13 | **Listas (vetores)** | vários valores numa variável; índice começa em 0 | prever `lista[0]`, `lista[-1]`; percorrer com `for` | `list`, `append`, `len` |
| L14 | **Funções (procedimentos)** | dar nome a um bloco de passos; entrada (parâmetros) e saída (`return`) | decompor um problema em funções; prever o retorno | `def`, `return` |
| L15 | **Depuração** | ler o erro, achar a linha, testar hipótese | tocar na linha do erro; escolher a causa; teste de mesa até o valor sair do esperado | `NameError`, `TypeError`, `IndexError` |
| L16 | **Pedir ajuda à IA do jeito certo** | pedido com erro + código + esperado × obtido + o que tentou; desconfiar da resposta | marcar o que entra no pedido; escolher em qual de 3 respostas confiar | — |

**Missão integradora "4 camadas"** (depois do L14): 5Qs → pseudocódigo → fluxograma → Python, no mesmo problema (ex.: "calcular o volume de água de um talhão e avisar se passou da meta").

**Fica de fora por enquanto:** pilhas, filas, recursão e matrizes. Não caem na PCEP no começo nem nas vagas iniciais. Desenhar fluxograma do zero também fica de fora, porque é ruim no celular: o aluno **segue** e **completa** fluxogramas.

---

## 5. Formatos de exercício (todos de toque, cabem no celular)

| Formato | O aluno faz | Exemplo curto |
|---|---|---|
| **Robô literal** | acha o passo que falta ou é ambíguo | "1. Pegue o regador. 2. Regue a planta." → faltou "encha o regador" |
| **🧩 Ponha em ordem (Parsons)** | toca as linhas na ordem; ignora as intrusas | 4 linhas certas + 1 intrusa com explicação de por que não entra |
| **Prever a saída** | escolhe entre 3 ou 4 saídas | `x = 3` / `x = x + 2` / `print(x * 2)` → 10 |
| **Teste de mesa** | preenche a tabela de variáveis linha por linha | tabela `linha | total | i` num `for` de 3 voltas |
| **Tabela-verdade** | toca V ou F em cada linha | `chovendo and solo_seco` |
| **Seguir o fluxograma** | dá uma entrada e diz o que sai; o caminho acende | umidade = 25 → losango "< 30?" → "liga a bomba" |
| **Caça ao bug** | toca na linha errada e escolhe a correção | `print(nome)` quando a variável é `Nome` |
| **Monta-blocos** | monta uma linha tocando nos blocos | `print` `(` `"Olá"` `)` |
| **Completar a lacuna** | escolhe o que vai no `___` | `total = total ___ valor` → `+` |
| **Mapa 5Qs** | marca entrada, o que fazer, restrições, resultado e passos | "Calcule a média de chuva da semana" |
| **Caso de borda** | escolhe a entrada que quebra o programa | média de uma lista **vazia** |
| **Escolha com porquê** | escolhe; cada opção errada explica | "Por que esse laço nunca para?" |
| **Avaliar a IA** | escolhe em qual de 3 respostas confiar | uma certa, uma que inventa função, uma que reescreve tudo |

**Regra de qualidade:** toda opção errada tem um `porquê` de 1 frase, e toda pergunta tem 1 dica que não entrega a resposta.

---

## 6. Roteiro de cada lição (5 a 10 minutos)

| Tempo | Etapa | O que acontece |
|---|---|---|
| 1 a 2 min | **Aquecimento (revisão)** | 1 a 3 perguntas das caixas vencidas (seção 7), misturando conceitos |
| 30 s | **Gancho** | situação concreta do mundo dele: "O sensor mandou 5 leituras. Como somar?" |
| 1 min | **Prever (P)** | mostra um código ou fluxograma curto; o aluno chuta o resultado |
| 1 min | **Rodar (R)** | mostra o resultado real; explica a diferença em até 3 frases |
| 1 a 2 min | **Investigar (I)** | teste de mesa ou "toque na linha que faz X" |
| 1 a 2 min | **Modificar (M)** | troca um valor ou condição e prevê de novo; ou um Parsons |
| 1 min | **Criar (C)** | só quando o andaime já sumiu: completar ou escrever 1 a 3 linhas |
| 30 s | **Fechamento** | 1 pergunta "sem olhar" + "amanhã a gente revisa isso" |

**Andaime que some:** na 1ª vez, exemplo resolvido e Parsons; na 2ª, lacunas; na 3ª, escrever do zero. Se errar 2 vezes seguidas, volta 1 degrau.

**Dia sem tempo (1 a 3 min):** "Ronda Turbo" com só 5 toques (1 caça ao bug, 2 monta-blocos, 1 prever, 1 caça ao bug), só com conceitos já vistos. Vale como o estudo do dia e mantém a sequência.

---

## 7. Revisão espaçada (para ficar na memória)
Cada **conceito** (ex.: "acumulador", "elif", "índice negativo") é um cartão com uma pontuação de domínio de 0 a 100 e uma **caixa de Leitner**.

| Caixa | Revisar daqui a | Sobe de caixa quando | Desce quando |
|---|---|---|---|
| 0 | hoje (aprendeu agora) | acerta sem dica | — |
| 1 | 1 dia | acerta | erra → caixa 0 |
| 2 | 3 dias | acerta | erra → caixa 1 |
| 3 | 7 dias | acerta | erra → caixa 1 |
| 4 | 14 dias | acerta | erra → caixa 2 |
| 5 | 30 dias (dominado) | acerta | erra → caixa 2 |

- **Revisão do dia:** primeiro os cartões vencidos com menor domínio, depois os **erros que ele mais comete** (ex.: se o `NameError` aparece muito, a Caça ao Bug puxa esse primeiro).
- **Intercalar:** nunca 3 perguntas do mesmo conceito seguidas na revisão.
- **Perguntas variadas:** o mesmo conceito volta em formato diferente (prever, Parsons, teste de mesa, bug), para ele não decorar a resposta.
- **Sequência de dias:** mostrar o número de dias seguidos, com um "seguro" de 1 dia por semana para não desanimar.

---

## 8. Lendo erros e usando IA (L15 e L16)
1. **Ler o erro de baixo para cima:** a última linha diz o **tipo** (`NameError`) e a mensagem; acima está a **linha** do problema.
2. **Achar a linha** e fazer um teste de mesa até o valor sair do esperado.
3. **Se for pedir ajuda à IA**, o pedido tem 5 partes:
   ```
   Objetivo: o que o programa deveria fazer.
   Código: (o trecho, não o projeto todo)
   Erro: (a mensagem completa)
   Esperado × obtido: esperava 10, saiu 5.
   Já tentei: troquei X por Y.
   Peça: "me explique a causa e me dê uma dica, sem reescrever tudo".
   ```
4. **Avaliar a resposta:** a função existe mesmo? A explicação bate com o erro? Ela mudou só o necessário? **Testar** a correção.

Motivo: a pesquisa mostra que a IA explica certo cerca de metade das vezes e tende a entregar a resposta pronta, o que atrapalha o aprendizado (Leinonen 2023; Santos e Becker 2024).

---

## 9. Exemplos prontos (para a IA copiar o estilo)

**L4 · Teste de mesa**
```python
agua = 10
agua = agua + 5
agua = agua * 2
```
Pergunta: qual o valor de `agua` depois de cada linha? → 10, 15, 30.
Erro comum: responder 15 no fim. Porquê: "a linha 3 usa o valor **novo** (15), não o primeiro."

**L8 · Seguir o fluxograma**
`umidade = 25` → [umidade < 30?] → Sim → "Ligar bomba" / Não → "Desligar".
Opções: "Ligar bomba" ✅ · "Desligar" ("25 é menor que 30, então o caminho é Sim") · "Nada" ("todo losango leva a um caminho").

**L12 · Parsons do acumulador** (1 peça intrusa)
```python
leituras = [4, 7, 2]
total = 0
for l in leituras:
    total = total + l
print(total)
```
Intrusa: `total = 0` **dentro** do `for`. Porquê: "zeraria o total a cada volta e sairia 2."

**L15 · Caça ao bug**
```python
cliente = "Ana"
print("Olá, " + Cliente)
```
Toque na linha com bug → linha 2. Correção: `cliente` minúsculo. Porquê: "Python diferencia maiúsculas: `Cliente` e `cliente` são nomes diferentes (`NameError`)."

---

## 10. Todas as fontes

### 10.1 Bases do curso (conteúdo e ordem)
- Al Sweigart, **Automate the Boring Stuff with Python**, 3ª ed. (No Starch Press), grátis em automatetheboringstuff.com/3e. É o livro-base.
- **CS50P**, *CS50's Introduction to Programming with Python* (Harvard), grátis em cs50.harvard.edu/python. É o curso-base. A Semana 0 do CS50 (cs50.harvard.edu/x) cobre resolução de problemas.
- **Python Institute, PCEP-30-03** (Certified Entry-Level Python Programmer): 35 questões, 50 min, nota mínima de 70%. Programa em pythoninstitute.org.
- **Documentação oficial do Python:** docs.python.org/3 (tutorial e biblioteca padrão).

### 10.2 Método de ensino
- **Vídeo "5 degraus para aprender Python":** prova de conceito → fundamentos → ferramentas → projetos → IA (só no fim).
- **Curso de Lógica de Programação 2.0** (YouTube): Método 5Qs, os 4 pilares e mini-projetos.
- **PRIMM:** Sue Sentance, Jane Waite e Maria Kallia, *Teaching computer programming with PRIMM: a sociocultural perspective*, Computer Science Education, 2019.
- **Vídeos do currículo enviado pelo Thiago:** Dev Aprender, Sergie Code, Programador Primata, Caio Timoteo e Sharpax (robô literal, 3 estruturas de controle, 5 padrões clássicos).

### 10.3 Lógica de programação (pesquisadas)
- ISTE, *Computational Thinking* (definição operacional e os 4 pilares).
- Microsoft Learn, *Computational thinking in education*.
- Texas Education Agency, brief de pensamento computacional.
- Nathaniel Weinman, Armando Fox e Marti Hearst, *Improving Instruction of Programming Patterns with Faded Parsons Problems*, CHI 2021.
- Raymond Lister et al., *A multi-national study of reading and tracing skills in novice programmers*, ITiCSE Working Group Reports, 2004.
- Raspberry Pi Foundation, *Pedagogy Quick Read: Code Tracing*.
- V. Anton Spraul, **Think Like a Programmer** (No Starch Press, 2012), cap. 1.
- Curso em Vídeo, **Curso de Algoritmos** (Gustavo Guanabara), com Portugol Studio.
- Apostilas de lógica de programação da USP, UDESC e UFU.

### 10.4 Erros e IA (pesquisadas)
- Juho Leinonen et al., *Using Large Language Models to Enhance Programming Error Messages*, SIGCSE 2023.
- Eddie Antonio Santos e Brett A. Becker, *Not the Silver Bullet: LLM-enhanced Programming Error Messages are Ineffective in Practice*, 2024.
- Guias de prompt para depuração com IA: erro + código + esperado × obtido + o que já tentou + verificar a correção.

### 10.5 Ciência da aprendizagem (referências clássicas, complementares)
Estas não vieram das buscas do projeto. São referências consagradas que embasam a revisão espaçada e o formato das lições:
- Benedict du Boulay, *Some difficulties of learning to program*, Journal of Educational Computing Research, 1986 (máquina nocional).
- Barbara Ericson, Lauren Margulieux e Jochen Rick, *Solving Parsons Problems Versus Fixing and Writing Code*, Koli Calling 2017.
- John Sweller, *Cognitive load during problem solving: Effects on learning*, Cognitive Science, 1988.
- Henry Roediger e Jeffrey Karpicke, *Test-Enhanced Learning*, Psychological Science, 2006 (prática de recuperação).
- Nicholas Cepeda et al., *Distributed practice in verbal recall tasks: A review and quantitative synthesis*, Psychological Bulletin, 2006 (repetição espaçada).
- Doug Rohrer e Kelli Taylor, *The shuffling of mathematics problems improves learning*, Instructional Science, 2007 (intercalação).
- John Dunlosky et al., *Improving Students' Learning With Effective Learning Techniques*, Psychological Science in the Public Interest, 2013.
- Sebastian Leitner, *So lernt man lernen*, 1972 (sistema de caixas).
- Hermann Ebbinghaus, *Über das Gedächtnis*, 1885 (curva do esquecimento).

### 10.6 Ideias de design (consolidação de 3 IAs, usadas no "Correio da Trama")
- Desafio do Dia de 1 a 3 min no celular: Caça ao Bug, Duelo de Previsão (escolher a saída contra o relógio) e Monta-blocos.
- Erro vira "monstro" com nome (ex.: `NameError` = Nome Fantasma), num Bestiário de erros já vencidos. Ajuda a lembrar os tipos de erro.
- Sequência de dias com seguro semanal.
- Revisão que prioriza os erros que o aluno mais comete.

### 10.7 Técnica (se o app rodar Python no navegador)
- **Pyodide** (Python no navegador, pyodide.org), **CodeMirror** (editor de código), **Vite + TypeScript**.
- **coi-serviceworker** (permite `input()` no GitHub Pages) e **Tone.js** (sons gerados em código, licença MIT).
- Áudio grátis (conferir a licença de cada arquivo): Kenney.nl (CC0), OpenGameArt.org (CC0), Freesound (filtro CC0), Pixabay Music, itch.io.

---

## 11. Pedido para a IA que recebe este arquivo
> Use este guia para montar a trilha de lógica do meu app (L1 a L16), em micro-lições de 5 a 10 minutos com revisão espaçada. Comece me mostrando o plano do **L1 ao L3** (lições, exercícios de cada uma e o que entra na revisão) e depois escreva a **primeira lição completa** no roteiro da seção 6, com as opções erradas explicadas. Siga as regras da seção 2 e me dê um menu numerado com o próximo passo.

# PÍLULA DO INTERVALO: briefing para construir o app
### Estudar Python nos intervalos do trabalho, sem ser um jogo · resumo para colar numa conversa nova

> **Como usar:** cole este arquivo inteiro na conversa nova e peça:
> "Leia o briefing. Me dê um plano curto do MVP (seção 9) e comece a construir."

---

## 0. Decisões da v2 (09/12/2026). Estas mandam sobre o resto do arquivo
| Tema | Decisão |
|---|---|
| Nome | **Python em 5** |
| Papel | **O app ENSINA do zero** em degraus progressivos, na ordem do `CURRICULUM.md`. O jogo vira a prática maior do fim de semana. (Substitui a "regra de ouro" da seção 3.) |
| Onde roda | **Artifact no claude.ai**, com visual discreto parecido com o do Claude. Abre no navegador do PC do trabalho e no celular |
| Claude | Capacidade `sample` (pede ao Claude sem chave de API) para o tutor; `db` para salvar e sincronizar o progresso entre PC e celular; `downloads` para os kits de projeto |
| Duração do degrau | **5 min por padrão**, com ajuste para 3 ou 10 min conforme a ocasião. Meta: absorção e complexidade no máximo |
| Ajuda | **Escada de dicas** (dica 1 → dica 2 → resposta comentada) + **Claude tutor** (vê o degrau e o código, explica de outro jeito, não entrega a resposta de cara) |
| Progresso | **Acertar para avançar.** A cada bloco (~8 degraus), um teste do bloco e um projeto |
| Código | **Editor + Python de verdade no app** (Pyodide pelo cdn.jsdelivr.net/pyodide, ~10 MB na primeira vez) |
| Projetos | Aprender no app; **projetos só no VS Code**: o app gera um kit (`.py` inicial + testes), ele faz no VS Code, roda os testes e cola o código de volta para o Claude revisar. Pode usar tudo no PC do trabalho |
| Idioma | **Começa em PT com termos em EN e migra para EN** a partir da metade, com botão "traduzir" |
| Vídeos-base | 2 cursos do **Programming with Mosh** (em inglês): *Python Full Course for Beginners* (youtube.com/watch?v=_uQrJ0TkZlc) e *Learn Python Programming - Python Course* (youtube.com/watch?v=f79MRyMsjrQ, playlist "Python Tutorials"). Cada degrau tem um link opcional para o minuto certo do vídeo. **Pendente:** Thiago vai colar a lista de capítulos com minutos das duas descrições |

---

## 1. Quem é o usuário
- **Thiago**, último ano de Engenharia Agronômica (UNISO, Sorocaba/SP).
- Estagiário de **Customer Success** numa empresa de monitoramento inteligente de água (IoT). Atende mais de 100 clientes, inclusive da América Latina.
- Português nativo; inglês e espanhol em nível de conversação.
- Usa Windows (sem Mac). Python e VS Code instalados em casa.
- **Nível em Python: iniciante absoluto**, aprendendo agora com um jogo próprio (veja a seção 2).
- **Objetivo:** vagas remotas em inglês (Technical Customer Success / Support Engineer, Data/Ops Analyst Jr, avaliação de código de IA em português). Metas: certificação **PCEP-30-03** e **3 projetos no GitHub** com README em inglês.

### Como ele gosta de trabalhar
- Respostas em português, **concisas e diretas**, com números concretos.
- **Menus de opções numeradas** para escolher o próximo passo.
- Explicar o código sem afogar: ler código também é aprendizado para ele.
- Commits pequenos e frequentes.
- Comandos de teste em **PowerShell** (Windows).

---

## 2. Contexto: o jogo que já existe (Correio da Trama)
- Jogo-curso de Python no navegador: **Vite + TypeScript + Three.js + CodeMirror 6 + Pyodide** (Python 3.14 num Web Worker), save em `localStorage`, PWA offline.
- História: o jogador é um entregador; cada missão é uma entrega resolvida com código.
- Usado **no fim de semana (12h às 14h, no PC)** e no "Desafio do Dia" no celular.
- O conteúdo segue 11 mundos (seção 5). Os documentos de referência ficam no repositório `thiaguinhobis/PythonGame`: `CURRICULUM.md` (conteúdo), `GAME_DESIGN.md` (pedagogia e técnica), `LOGICA.md` (lógica de programação), `ROADMAP.md` (26 semanas, de 07/12/2026 a 06/06/2027).

**O novo app NÃO é um jogo.** Sem história, personagens, 3D, pontos ou bosses. É uma ferramenta de estudo rápida, discreta e com cara de ferramenta de trabalho.

---

## 3. O problema que o app resolve
- No trabalho há **intervalos curtos e imprevisíveis** entre tarefas (2 a 20 min).
- Ele quer aproveitar esses intervalos **sem abrir um jogo** (discrição no ambiente de trabalho).
- Pode ser no **PC do trabalho (talvez sem permissão para instalar nada)** ou no **celular**.

### Regra de ouro
> **No trabalho, só revisão e aplicação do que o jogo já ensinou. Nunca matéria nova.**
> Nenhum item pode cobrar algo que ele ainda não aprendeu. O app precisa saber "até onde ele chegou" (o mundo atual, seção 5).

---

## 4. Base pedagógica (a mesma do jogo)
1. **PRIMM** (Predict, Run, Investigate, Modify, Make). No app entram sobretudo **Prever** (o que este código imprime?) e **Modificar** (mude 1 linha para cumprir um pedido).
2. **Método 5Qs** (curso de Lógica de Programação 2.0). Antes de codar, responder:
   ```python
   # ENTRADA: o que o programa recebe
   # FAZER: o que ele precisa fazer
   # RESTRIÇÕES: casos ruins (vazio, zero, texto no lugar de número)
   # RESULTADO: o que mostrar no fim
   # PASSOS: 1... 2... 3...
   ```
3. **Revisão espaçada (Leitner):** intervalos de **1, 3, 7, 14 e 30 dias**. Errou: volta para 1 dia. Cada conceito tem uma nota de domínio de 0 a 100.
4. **Intercalação:** misturar conceitos de mundos diferentes. Proporção sugerida: **70% do mundo atual, 30% de mundos anteriores**.
5. **Tradutor de erros:** mensagem do Python explicada em português, com o original em inglês visível (ele precisa se acostumar a ler traceback).
6. **Carga cognitiva baixa:** um conceito por item, no máximo 60 palavras por cartão, sem parede de texto.
7. **Ler código importa tanto quanto escrever:** prever saída, achar o bug, ordenar linhas embaralhadas (*Parsons problem*), teste de mesa.
8. **Fontes:** livro *Automate the Boring Stuff with Python*, 3ª ed. (grátis online); curso **CS50P** (Harvard, grátis); PCEP-30-03.

---

## 5. Conteúdo por mundo (em que ordem ele aprende)
O app filtra os itens pelo mundo que o Thiago já concluiu no jogo.

| Mundo | Tema | Conceitos principais |
|---|---|---|
| 0 | Agência Central | o que é programa, `print`, comentários, variáveis, tipos (`int`, `float`, `str`, `bool`), operadores (`+ - * / // % **`), `input()`, conversão, f-strings, `:.2f` |
| 1 | Tarsis | `round`, `abs`, `min`, `max`, `len`; métodos de string (`upper`, `lower`, `strip`, `replace`, `find`, `split`, `join`...); índice, índice negativo, fatiamento |
| 2 | Vela | booleanos, comparações, `==` × `=`, `and`/`or`/`not`, `if`/`elif`/`else`, aninhamento, `match`/`case` |
| 3 | Miral | `while`, `for`, `range`, `break`/`continue`, listas e seus métodos, `enumerate`, `zip`, cópia × alias |
| 4 | Nym | funções (`def`, parâmetros, `return` × `print`, escopo, docstring), dicionários, tuplas |
| 5 | Caligo | sets, comprehensions, `*args`/`**kwargs`, `lambda`, `map`/`filter`, recursão |
| 6 | Castelo das Portas | mutabilidade, `is` × `==`, exceções (`try`/`except`/`else`/`finally`, `raise`), detalhes do PCEP (`0b`/`0o`/`0x`, bit a bit, precedência, `sep`/`end`) |
| 7 | Orun | módulos, biblioteca padrão (`math`, `random`, `datetime`, `pathlib`, `csv`, `json`, `re`, `collections`), arquivos (`open`, `with`), pandas básico |
| 8 | Terra | terminal, scripts, `pip`, `venv`, Git, GitHub, testes com `assert`/pytest, PEP 8 |
| 9 | Encomendas Especiais | POO (`class`, herança, `@dataclass`), geradores, algoritmos (busca, ordenação, BFS), projetos de portfólio |
| 10 | Estação da Trama | decorators, context managers, APIs HTTP/JSON, revisão de código de IA |

**PCEP-30-03, 5 blocos:** (1) fundamentos, literais, operadores, tipos, I/O; (2) fluxo de controle; (3) coleções; (4) funções e exceções; (5) arquivos e imports.

---

## 6. Formatos de item (por tamanho do intervalo)

### ⏱️ 2 a 3 min
| Formato | Descrição |
|---|---|
| **Prever a saída** | 3 a 5 linhas de código; ele digita ou escolhe a saída |
| **Questão PCEP** | Múltipla escolha em inglês, explicação em PT e EN |
| **Cartão de erro** | Mostra um traceback real; ele explica o que quebrou (resposta conferida por palavras-chave) |
| **Glossário PT↔EN** | 1 termo técnico (*loop*, *return*, *index*), com frase de exemplo em inglês |

### ⏱️ 5 a 10 min
| Formato | Descrição |
|---|---|
| **5Qs de tarefa real** | Uma tarefa do dia a dia de Customer Success; ele preenche os 5 campos (só lógica, sem código) |
| **Teste de mesa** | Código curto com tabela de variáveis linha por linha |
| **Modificar 1 linha** | Código pronto + pedido; roda e testa no navegador (Pyodide) |
| **Ordenar linhas** | Linhas embaralhadas para montar na ordem certa |
| **Achar o bug** | Código quase certo; ele corrige |

### ⏱️ 15 a 20 min
| Formato | Descrição |
|---|---|
| **Mini-automação** | Script pequeno no estilo *Automate the Boring Stuff*, com dados inventados |
| **Explique para um cliente** | Escrever em 3 frases (PT ou EN) o conceito da semana, como num ticket de suporte |

### Exemplos de mini-automação ligadas ao trabalho dele (sempre com dados fictícios)
- Padronizar mensagens para clientes em PT, EN e ES (strings e f-strings, Mundos 0 e 1).
- Calcular o consumo de água entre duas leituras e alertar suspeita de vazamento (`if`, Mundo 2).
- Listar os sensores sem leitura nas últimas 24 h a partir de uma lista (laços, Mundo 3).
- Contar chamados por cliente com dicionário (Mundo 4).
- Ler um CSV de leituras e gerar um resumo (arquivos e `csv`, Mundo 7).

Essas automações podem crescer até virar um dos 3 projetos de portfólio.

---

## 7. Ritmo semanal sugerido

| Dia | Foco (5 a 20 min no total, em pedaços) |
|---|---|
| Seg | Prever a saída + cartões de erro do mundo atual |
| Ter | 5Qs de uma tarefa real |
| Qua | Questões do PCEP |
| Qui | Teste de mesa / modificar código |
| Sex | Mini-automação ou "explique para um cliente" |

O app pode sugerir o foco do dia, mas o usuário escolhe o formato pelo tempo livre: botões **"Tenho 2 min" / "Tenho 5 min" / "Tenho 15 min"**.

---

## 8. Requisitos do app

### Funcionais
1. Tela inicial com **3 botões de tempo** (2, 5, 15 min) e o **mundo atual** (seletor de 0 a 10).
2. Sessão curta: 1 a 5 itens conforme o tempo escolhido; pode parar a qualquer momento sem perder nada.
3. **Fila de revisão Leitner** por conceito (1, 3, 7, 14, 30 dias), com nota de domínio de 0 a 100.
4. Execução de Python **no navegador com Pyodide** nos itens que pedem rodar código (sem instalar nada).
5. **Tradutor de erros** em 3 camadas: explicação em PT, linha destacada, original em inglês.
6. Histórico simples: itens feitos por dia, sequência de dias, conceitos mais fracos.
7. Exportar e importar o progresso em JSON (backup e troca entre PC e celular).
8. **Opcional:** exportar os itens de "prever saída" e glossário para o Anki (CSV).

### Não funcionais
- **Discreto:** visual sóbrio, parecido com uma ferramenta de produtividade. Sem som por padrão, tema claro e escuro.
- **Celular primeiro:** funciona bem com uma mão e na tela pequena.
- **PWA offline:** instala no celular e funciona sem internet depois do primeiro acesso.
- **Rápido:** abre e mostra o primeiro item em menos de 3 s. O Pyodide carrega em segundo plano, só quando um item precisar.
- **Sem servidor e sem login:** tudo em `localStorage`. Sem envio de dados para lugar nenhum.
- **Privacidade:** nunca pedir nem guardar dados reais da empresa ou dos clientes. Todo dado de exemplo é inventado.

### Formato de um item (sugestão)
```json
{
  "id": "w1-predict-007",
  "mundo": 1,
  "conceitos": ["fatiamento"],
  "formato": "prever_saida",
  "minutos": 2,
  "pcep_bloco": 3,
  "enunciado_pt": "O que este código mostra?",
  "codigo": "codigo = \"BR-2026-XYZ\"\nprint(codigo[3:7])",
  "opcoes": ["2026", "-202", "2026-", "BR-2"],
  "resposta": "2026",
  "explicacao_pt": "O fatiamento [3:7] pega do índice 3 até o 6 (o 7 fica de fora).",
  "explicacao_en": "Slicing [3:7] takes indexes 3 to 6; the end index is excluded."
}
```
- Itens de "prever saída" e "achar o bug" devem ser **conferidos automaticamente**: um script roda o `codigo` no Python e compara com a `resposta` (como o validador de conteúdo do jogo).
- Itens gerados por **templates com parâmetros** (números e nomes sorteados) evitam repetir igual.
- Cada item cita só conceitos do seu `mundo` ou de mundos anteriores. O validador recusa item que use conceito de mundo posterior.

### Formato do tradutor de erros (o mesmo do jogo)
```json
{"match": "NameError: name '(.+)' is not defined",
 "pt": "Você usou '{1}', mas isso não existe ainda. Criou a variável antes? Escreveu igual?",
 "manual": "variaveis"}
```
Cobrir no mínimo: `SyntaxError` (aspas, parêntese, `:` faltando, `=` no lugar de `==`), `IndentationError`, `NameError`, `TypeError` (texto + número), `ValueError` (`int("abc")`), `ZeroDivisionError`, `IndexError`, `KeyError`, `AttributeError`.

---

## 9. MVP sugerido (primeira entrega)
1. App estático (Vite + TypeScript, sem framework pesado), PWA.
2. Tela inicial com os botões de tempo e o seletor de mundo.
3. **3 formatos:** prever a saída, questão PCEP, glossário PT↔EN.
4. **60 itens** dos Mundos 0 a 2 (20 por mundo), validados por script.
5. Fila Leitner + histórico em `localStorage`.
6. Teste no navegador desktop e em tamanho de celular, console sem erros.

**Depois do MVP:** Pyodide para "modificar 1 linha" e "achar o bug"; 5Qs de tarefa real; teste de mesa; tradutor de erros; mini-automações; mais mundos; exportar para o Anki.

---

## 10. Cuidados
- **Política da empresa:** verificar se pode instalar programas no PC do trabalho. Se não, o app roda inteiro no navegador ou no celular.
- **Dados de clientes:** jamais usar dados reais nos exercícios.
- **Não duplicar o jogo:** o app é complemento (revisão e aplicação). Matéria nova continua no Correio da Trama no fim de semana.
- **Inglês como bônus:** questões do PCEP, glossário e "explique para um cliente" treinam o inglês técnico para as vagas remotas.

---

## 11. Mapa de degraus × vídeos do Mosh (v2)
- **V1** = *Python Full Course for Beginners* → `https://www.youtube.com/watch?v=_uQrJ0TkZlc&t=<seg>s`
- **V2** = *Learn Python Programming* → `https://www.youtube.com/watch?v=f79MRyMsjrQ&t=<seg>s`
- Números = segundo de início do capítulo (copiados das descrições oficiais que o Thiago colou).
- A ordem segue o `CURRICULUM.md`; o vídeo é reforço opcional em inglês.

| Bloco | Degraus (conceitos) | V1 (seg) | V2 (seg) | Projeto do bloco (VS Code) |
|---|---|---|---|---|
| 0. Primeiros passos | o que é programa, como o Python executa, `print`, comentários | 370, 491, 10754 | 0, 402, 1546 | — |
| 1. Variáveis e tipos | variáveis, tipos, tipagem dinâmica, `input`, conversão | 783, 1101, 1366 | 1783, 1910, 3545 | Ficha de cliente |
| 2. Textos | strings, escape, f-strings, métodos, índice e fatiamento | 1771, 2256, 2450 | 2359, 2612, 2814, 2944 | Gerador de mensagens PT/EN/ES |
| 3. Números | aritmética, precedência, `round`/`abs`/`math` | 2913, 3093, 3304 | 3146, 3277, 3386 | Calculadora de consumo de água |
| 4. Decisões | `if`/`elif`/`else`, comparação, `and`/`or`/`not`, ternário | 3497, 3992, 4285 | 3809, 4015, 4203 | Conversor de unidades (V1 4577) |
| 5. Repetição | `while`, `for`, `range`, `for…else`, laços aninhados | 4843, 6108, 6466 | 4282, 4532, 4692 | Jogo de adivinhar (V1 5047) / FizzBuzz (V2 6045) |
| 6. Coleções | listas, 2D, métodos, tuplas, desempacotar, dicionários, mutável × imutável | 6950, 7305, 7560, 8005, 8134, 8301 | 2180 | Conversor de emoji (V1 8781) → relatório de chamados |
| 7. Funções | `def`, parâmetros, nomeados, `return`, reuso, `*args`, `**kwargs`, escopo, type hints | 9031, 9321, 9564, 9885, 10135 | 2068, 4800, 5083, 5232, 5358 | Biblioteca de funções de leitura de sensores |
| 8. Erros e debug | exceções, debugging | 10422 | 5577 | Validador de entradas |
| 9. Classes | classes, construtores, herança | 10906, 11266, 11681 | — | Classe `Sensor` |
| 10. Módulos e ferramentas | módulos, pacotes, `random`, pastas, `pip`; VS Code: extensões, lint, formatação, rodar, atalhos | 11973, 12612, 12982, 13477, 13847 | 549, 723, 979, 1215, 5791 | Pacote próprio com testes |
| 11. Projetos finais | automação (planilhas); extras: ML e Django | 14134 (extras: 15022, 17917) | — | Automação de planilha de leituras (portfólio) |

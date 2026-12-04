# LÓGICA DE PROGRAMAÇÃO: a Oficina de Lógica e a Clínica de Erros
### Fase F10 · complemento do GAME_DESIGN.md e do CURRICULUM.md

> **Por quê:** um programador sênior amigo do Thiago disse que a coisa mais importante antes da linguagem é a lógica, e que no começo isso faltou para ele. O jogo já tinha Prever, Investigar e o Mapa 5Qs, mas não treinava a lógica **sem a linguagem**, nem ensinava a ler erros com IA.

## 1. O que a pesquisa diz (e o que aplicamos)
| Fonte | O que diz | Como entra no jogo |
|---|---|---|
| 4 pilares do pensamento computacional (ISTE, Microsoft Learn, CS50) | decomposição, padrões, abstração e algoritmo; ensinar com tarefas do dia a dia | L0-1 (algoritmo, padrões) e L0-2 (abstração, decomposição) |
| Problemas de Parsons (CHI 2021, Ericson e colegas) | pôr linhas na ordem ensina tão bem quanto escrever código, com menos carga mental, e os alunos preferem | quebra-cabeça "🧩 Ponha em ordem", com peças intrusas |
| Teste de mesa / code tracing (Lister 2004; Raspberry Pi Foundation) | quem rastreia o código no papel lê melhor; saber rastrear vem antes de escrever | L0-3 (tabela de variáveis linha por linha) |
| Pseudocódigo e fluxograma (cursos de algoritmos: Guanabara, apostilas de universidades) | representar o algoritmo sem a sintaxe; o losango divide o caminho | L0-4 (ordenar pseudocódigo, seguir fluxograma, caso de borda) |
| Think Like a Programmer (Spraul) | "reduza o problema" até saber resolver; sempre tenha um plano | cartões de decomposição e o Mapa 5Qs |
| Vídeos do currículo enviado pelo Thiago (Dev Aprender, Sergie Code, Programador Primata, Caio Timoteo, Sharpax) | 5Qs, "gorila literal" (computador sem bom senso), 3 estruturas de controle, 5 padrões clássicos | L0-1 ("o robô literal") e o plano F10d/F10e |
| Erros com IA (Leinonen 2023; Santos e Becker; guias de prompt de depuração) | a IA explica certo cerca de metade das vezes, ajuda mais com o código junto e tende a entregar a resposta; o bom pedido tem erro + código + esperado × obtido + o que já tentou | Clínica de Erros (F10c): ler o erro antes, montar o pedido e avaliar a resposta da IA |

## 2. O motor (`src/ui/logic.ts`)
Etapa nova **Lógica** (`"logic"` na missão) com quebra-cabeças de **tocar** (celular primeiro, nada de arrastar):

| Tipo | O que o jogador faz |
|---|---|
| `order` | toca nas peças na ordem certa; peças intrusas explicam por que não entram |
| `table` | preenche o teste de mesa ou a tabela-verdade (seletores) |
| `flow` | segue o fluxograma com uma entrada e diz o que sai; o caminho acende |
| `choice` | escolhe; toda opção errada explica o porquê (`wrong_pt`) |
| `lines` | toca na linha certa (ex.: a linha do erro numa mensagem do Python) |
| `prompt` | marca o que entra num bom pedido de ajuda para a IA |
| `ai` | escolhe em qual de 3 respostas de IA dá para confiar |

**Regras:** errar explica sem dar a resposta e mostra a dica; o "Próximo" só libera depois do acerto. Missão só de lógica (`type: "logic"`): ⭐⭐⭐ sem erro, ⭐⭐ até 3 erros, ⭐ resolvido. O validador exige resposta entre as opções, `wrong_pt` em toda opção errada e setas do fluxograma válidas.

## 3. Fases
- **F10a ☑ Oficina de Lógica do Mundo 0:** L0-1 o robô literal · L0-2 o que importa? · L0-3 teste de mesa · L0-4 pseudocódigo e fluxograma. Obrigatórias no caminho (a W0-01 espera a L0-2, a W0-07 espera a L0-3 e a W0-08 espera a L0-4).
- **F10b ☐ Tutor teste de mesa:** quando um teste falha sem erro do Python, "🔍 Investigar com o Pip": perguntas do 5Qs + tabela das variáveis linha por linha montada da execução + "em que linha o valor saiu do esperado?". Nunca entrega o código.
- **F10c ☐ Clínica de Erros com IA:** um caso por mundo (a partir da W0-07): ler o erro de baixo para cima, achar a linha, montar o pedido, avaliar 3 respostas de IA (uma certa, uma que inventa função, uma que reescreve tudo), corrigir e testar.
- **F10d ☐ Lógica antes de cada estrutura:** tabela-verdade e fluxograma de decisão (Mundo 2), fluxograma de laço e teste de mesa do acumulador (Mundo 3), decomposição em funções (Mundo 4).
- **F10e ☐ Livro de Padrões + missão integradora:** Acumulador, Contador, Flag + `break`, Validação com `while True`, Normalizar texto; missão "4 camadas" (5Qs → pseudocódigo → fluxograma → Python) no Mundo 4.

**Fica de fora (de propósito):** duplicar as missões 1 a 6 do currículo enviado (já existem com o tema do jogo: frete W0-08, maior W2-01, radar W2-04, soma W3-06, fatorial W3-15, adivinho W3-14); desenhar fluxograma do zero (ruim no celular); pilhas e filas (não caem na PCEP nem nas vagas iniciais).

## 4. Fontes
- ISTE, *Computational Thinking*; Microsoft Learn, *Computational thinking in education*; Texas Education Agency, brief de pensamento computacional.
- Weinman, Fox e Hearst, *Improving Instruction of Programming Patterns with Faded Parsons Problems* (CHI 2021).
- Lister et al., *A multi-national study of reading and tracing skills in novice programmers* (2004); Raspberry Pi Foundation, *Pedagogy Quick Read: Code Tracing*.
- V. Anton Spraul, *Think Like a Programmer* (No Starch Press), cap. 1.
- Leinonen et al., *Using Large Language Models to Enhance Programming Error Messages* (SIGCSE 2023); Santos e Becker, *Not the Silver Bullet* (2024).
- Curso em Vídeo, *Curso de Algoritmos* (Gustavo Guanabara); apostilas de lógica (USP, UDESC, UFU).
- Currículo enviado pelo Thiago: Dev Aprender, Sergie Code, Programador Primata, Caio Timoteo e Sharpax.

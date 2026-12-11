# Lógica de programação no Python em 5

O seu sênior tem razão: a lógica é o que se transfere para qualquer linguagem. Por isso o app ensina lógica **junto** com o Python, e não como uma matéria separada. Cada conceito de Python vem com a ideia de lógica por trás dele, e cada projeto começa pelo Mapa 5Qs antes do código.

## 1. Os 4 pilares (o que é "pensar como programador")
1. **Decomposição:** quebrar o problema em partes que você sabe resolver.
2. **Padrões:** perceber que um problema novo é parecido com um que você já resolveu.
3. **Abstração:** separar o que importa do que é detalhe.
4. **Algoritmo:** passos finitos, em ordem e sem ambiguidade. O computador é literal e faz só o que está escrito.

## 2. Trilha L1 a L16 (do guia do Correio da Trama), encaixada nos blocos

| Lógica | Ideia | Entra no app | Como já aparece hoje |
|---|---|---|---|
| L1 Algoritmo | passos em ordem, sem ambiguidade | Bloco 0 | 0.1 e 0.2 (ordem das linhas) |
| L2 Decomposição e abstração | quebrar; ignorar o detalhe | Bloco 0 | Mapa 5Qs dos projetos |
| L3 Entrada → processamento → saída | todo programa recebe, transforma e mostra | Bloco 1 | 1.6 e os mini-projetos com input() |
| L4 Variáveis e teste de mesa | caixinhas que mudam a cada linha | Bloco 1 | 1.2 (mudar o valor) |
| L5 Tipos | texto × número | Blocos 0 e 1 | 0.3, 1.4 e 1.7 |
| L6 Operadores aritméticos | `+ - * / // % **` | Bloco 3 | 3.1 a 3.4 (contas, resto, ordem) |
| L7 Relacionais e lógicos, tabela-verdade | `> == and or not` | Bloco 4 | 4.1, 4.5 e 4.8 |
| L8–L9 Decisão e fluxograma | o losango divide o caminho | Bloco 4 | 4.2 a 4.7 e 4.10 |
| L10–L11 Repetição e teste de mesa de laço | while, for, a coluna "volta" | Bloco 5 | 5.1 a 5.8 |
| L12 Padrões clássicos | acumulador, contador, flag, validação | Blocos 5, 6 e 9 | 5.2, 5.9, 6.5 e 9.5 (perguntar até vir certo) |
| L13 Listas | vários valores, índice 0 | Bloco 6 | 6.1 a 6.9 (índice já em 2.7) |
| L14 Funções e decomposição | dar nome a um bloco de passos | Bloco 7 | 7.1 a 7.3 e 7.9 (decompor) |
| L15 Depuração | ler o erro, achar a linha | Todos | tradutor de erros + mini-projeto m0-3 |
| L16 Pedir ajuda à IA do jeito certo | erro + código + esperado × obtido | Todos | tutor que dá pistas sem a resposta; 9.1 ensina a ler o erro |

Depois do bloco 7 a lógica segue nos dados e na organização: dicionários e agrupamento (bloco 8), erros previstos com try/raise/assert (bloco 9), objetos que guardam estado (bloco 10), testes automáticos e Git (bloco 15).

**Missão integradora "4 camadas"** (depois do bloco 7): 5Qs → pseudocódigo → fluxograma → Python, num problema só.

## 3. O que vou acrescentar ao app (do guia)
1. **🧩 Ponha em ordem (Parsons):** tocar nas linhas na ordem certa, com 1 peça intrusa que explica por que não entra. Ensina tão bem quanto escrever, com menos carga mental (Weinman et al., CHI 2021).
2. **Teste de mesa:** "qual o valor de `x` depois de cada linha?". Quem rastreia código lê e escreve melhor (Lister et al., 2004).
3. **Caça ao bug:** tocar na linha errada e escolher a correção.
4. **Seguir o fluxograma:** dar uma entrada e dizer o que sai (a partir do bloco 4).
5. **Ronda Turbo:** 5 toques em 1 a 3 minutos, só com o que você já viu, para o dia sem tempo.
6. **Avaliar a IA:** escolher em qual de 3 respostas confiar (uma certa, uma que inventa função, uma que reescreve tudo).

**O que o guia tem e o app já faz melhor:** no lugar das caixas de Leitner, o app usa o FSRS (ver MEMORIA.md).

## 4. Vídeos do YouTube (pesquisados em 11/12/2026)

**Para seguir do começo ao fim (escolha um):**
| Vídeo | Canal | Duração | Views | Por quê |
|---|---|---|---|---|
| [Curso de Algoritmos #01 a #13](https://www.youtube.com/watch?v=8mei6uVttho) | Curso em Vídeo (Guanabara) | ~30 min cada | 6,9 mi (aula 1) | O clássico brasileiro, base do guia; aulas curtas cabem no intervalo |
| [Curso Lógica de Programação Completo + Desafios](https://www.youtube.com/watch?v=iF2MdbrTiBM) | Dev Aprender | 3 h | 3,5 mi | Muita prática; já está no seu currículo |
| [Curso de Lógica e Algoritmos em 4 horas](https://www.youtube.com/watch?v=6OxA9er9VFo) | Victor Lima | 4 h | 127 mil | Exercícios do zero |
| [Curso Completo com Português Estruturado](https://www.youtube.com/watch?v=XzkZO2qjgec) | Bóson Treinamentos | 8,6 h | 245 mil | O mais completo em pseudocódigo |
| [Curso de Lógica de Programación desde cero](https://www.youtube.com/watch?v=TdITcVD64zI) | MoureDev (espanhol) | 7,5 h | 1,1 mi | Treina o seu espanhol junto |

**Aulas avulsas do Guanabara (para o degrau certo):**
[#02 Primeiro algoritmo](https://www.youtube.com/watch?v=M2Af7gkbbro) · [#03 Entrada e operadores](https://www.youtube.com/watch?v=RDrfZ-7WE8c) · [#04 Operadores relacionais e lógicos](https://www.youtube.com/watch?v=Ig4QZNpVZYs) · [#07 Condicionais 1](https://www.youtube.com/watch?v=_g05aHdBAEY) · [#08 Condicionais 2](https://www.youtube.com/watch?v=7gGFHzqh4d8) · [#09 Repetição 1](https://www.youtube.com/watch?v=U5PnCt58Q68) · [#10 Repetição 2](https://www.youtube.com/watch?v=fP49L1i_-HU) · [#13 Funções](https://www.youtube.com/watch?v=-nNx7e8GzHQ)

**Técnicas específicas:**
- Teste de mesa: [Softblue](https://www.youtube.com/watch?v=Atcfaafvs4M) (14 min) · [com condicional](https://www.youtube.com/watch?v=EMOV4g05jdY) (5 min)
- Pseudocódigo e fluxograma: [Professora Nattane](https://www.youtube.com/watch?v=vmieTLOKAIc) (8 min) · [Fluxograma e programação estruturada](https://www.youtube.com/watch?v=kcic0UK-MMY) (9 min)
- Pensamento computacional: [em 4 minutos](https://www.youtube.com/watch?v=pRpjYrdb9UY) · [Decomposição, Bóson](https://www.youtube.com/watch?v=ERiJnQvHOiA) (22 min)
- Por onde começar: [Attekita Dev](https://www.youtube.com/watch?v=gMxQ8vxH9Vk) (13 min, 900 mil views)

**Em inglês (para as vagas internacionais):**
- [CS50x 2025, Lecture 0: resolução de problemas](https://www.youtube.com/watch?v=2WtPyqwTLKM) (Harvard, 2 h). A Semana 0 do curso-base.
- [Algorithms and Data Structures, full course](https://www.youtube.com/watch?v=8hly31xKli0) (freeCodeCamp, 5,4 h). Para os blocos 9 e 18.
- [Data Structures and Algorithms in Python](https://www.youtube.com/watch?v=pkYVOmU3MgA) (freeCodeCamp, 12,5 h). Para entrevistas, mais tarde.
- Big-O: [em 100 segundos](https://www.youtube.com/watch?v=g2o22C3CRfU) e [em 6 minutos](https://www.youtube.com/watch?v=XMUe3zFhM5c).

**Recomendação:** siga o Curso de Algoritmos do Guanabara, uma aula por semana, no ritmo dos blocos do app. Os vídeos em inglês entram depois do bloco 7.

## 5. Como o app vai medir a sua lógica (modelo do aluno)
- Cada formato de lógica (teste de mesa, Parsons, caça ao bug, fluxograma) vira uma **habilidade com domínio próprio** no BKT, além do domínio por degrau. Assim o app sabe se você erra o **Python** (sintaxe) ou o **raciocínio** (ordem, rastrear valores).
- Sinal mais forte de lógica: acertar o **mini-projeto de primeira, sem dica**. Esse dado já está no registro (tentativas, dicas e se viu a solução).
- No projeto de ML (PROJETO_ML.md), dá para comparar: o seu domínio em teste de mesa prevê o seu acerto nos mini-projetos? Se prever, a lógica é o gargalo certo a treinar.

## Fontes
- Guia de lógica do Correio da Trama (enviado pelo Thiago) e as fontes dele: ISTE; Weinman, Fox e Hearst (CHI 2021); Lister et al. (2004); Raspberry Pi Foundation; du Boulay (1986); Spraul, *Think Like a Programmer*; Sentance et al. (2019, PRIMM); Leinonen et al. (SIGCSE 2023); Santos e Becker (2024).
- Vídeos: buscas no YouTube feitas em 11/12/2026 (links acima).

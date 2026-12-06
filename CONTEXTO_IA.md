# Correio da Trama: resumo do projeto (para conversar com outra IA)

> Use este arquivo como contexto. Quero ajuda para **pensar em ideias novas** para o jogo (mecânicas, missões, retenção, visual, pedagogia), respeitando as restrições do fim do arquivo.

## 1. O que é
- **Um jogo 3D de navegador que ensina Python do zero até o nível de emprego júnior.**
  - Funciona no PC e no celular, inclusive instalado como app (PWA) e offline.
  - Está publicado no GitHub Pages.
- **Para quem:** eu, Thiago, um iniciante absoluto em programação.
  - Sou estudante de Agronomia e estagiário de Customer Success numa empresa de IoT de água.
  - Falo português, com inglês e espanhol de conversação.
- **Objetivos:**
  - passar na certificação **PCEP-30-03**;
  - ter **3 projetos no GitHub** com README em inglês;
  - conseguir uma vaga remota em inglês: Technical CS/Support Engineer, Data/Ops Analyst Jr ou avaliação de código para IA.
- **Rotina que o jogo precisa caber:**
  - dias de semana: 15 a 20 min, quase sempre no celular (Desafio do Dia);
  - fim de semana: das 12h às 14h, no PC (missões longas e projetos).

## 2. Base pedagógica
- **5 degraus:** prova de conceito → fundamentos → ferramentas → projetos → IA (a IA só entra no fim).
- **PRIMM** em todo conceito novo: Prever → Rodar → Investigar → Modificar → Criar.
  - O andaime vai sumindo aos poucos.
  - Tem revisão espaçada, intercalação e domínio antes de avançar.
- **Mapa 5Qs**, preenchido antes de codar: entrada, o que fazer, restrições, resultado, passos.
- **Tradutor de erros:** cada erro do Python vira um "monstro" com uma explicação em português.
  - Exemplos: 🎠 Carrossel Infinito (loop sem fim), 📦 Pacote-Mímico (TypeError).
- **Inglês progressivo:** a API do jogo é em inglês e cada missão traz um bloco de vocabulário.
- **Regra de ouro: nenhuma missão cobra algo que ainda não foi ensinado.** Um validador automático confere isso.
- **Referências:** *Automate the Boring Stuff* (3ª ed.) e CS50P.

## 3. História e personagens
- **A premissa:**
  - Os planetas são ligados pela **Trama**, uma rede de portais.
  - Um sinal, **o Eco**, faz os sistemas repetirem os mesmos erros.
  - Eu sou um **entregador novato** do Correio Entre-Mundos, com a nave **Pardal** e o drone **Pip**.
- **Personagens:**
  - **Pip:** professor e testador, levemente sarcástico; ele traduz os erros.
  - **Chefe Marga:** sempre manda o endereço errado. Na verdade está mapeando o Eco em segredo.
  - **Seu Bento:** ensina o Método 5Qs.
  - **Zeno:** o rival que usa uma IA ("AutoRota") e erra sempre. Vira aliado no final.
  - **Tia Nanda:** a loja de Selos e cosméticos.
  - **MATRIZ:** a IA central e rígida.
  - **O Eco:** o boss final.
- **Final com escolha:**
  - Opção 1: a MATRIZ consertada decide por todos.
  - Opção 2: cada mundo adapta as próprias soluções.
  - O resultado depende do "Índice de Adaptabilidade".
  - A moral: quem entende o código é quem decide.

## 4. Mundos (a ordem dos mundos = a ordem do currículo)

| # | Mundo | Regra estranha (= conceito) | Python principal |
|---|---|---|---|
| 0 | Agência Central | "Nada sai sem crachá" | `print`, strings, variáveis, tipos, `input`, conversão, f-strings |
| 1 | Tarsis (deserto) | "Cada gota é contada" | operações, `round`/`min`/`max`, métodos de string, fatiamento |
| 2 | Vela (ventos) | "Nada acontece sem condição" | `bool`, `if`/`elif`/`else`, `and`/`or`/`not`, `match` |
| 3 | Miral (floresta flutuante) | "Caminhos que se repetem" | `while`, `for`, `range`, listas, `enumerate`, `zip` |
| 4 | Nym (submarino) | "**`print` proibido**, só `return`" | funções, parâmetros, escopo, dicionários (intro) |
| 5 | Caligo (tempestade) | "Tudo chega fora de ordem" | tuplas, `sorted`+`lambda`, sets, comprehensions, recursão |
| 6 | Castelo das Portas | "As portas lembram" | dicionários aninhados, `try`/`except`, `raise` + **Exame de Licença** (simulado PCEP) |
| 7 | Orun (arquivos) | "Cada registro num formato" | `import`, biblioteca padrão, arquivos, json/csv, pandas básico |
| 8 | Terra | "Aqui o jogo não alcança" | terminal, VS Code de verdade, pip, venv, Git/GitHub, pytest |
| 9 | Encomendas Especiais | "Sem passo a passo" | classes, dataclass, testes, algoritmos, projetos de portfólio |
| 10 | Estação da Trama | "O Eco repete erros" | revisar código de IA, prompts como especificação, APIs, decorators |

**Total hoje: 154 missões.** Cada mundo tem missões normais e um boss. Além delas, há 4 missões de Lógica, 6 fases de Contratos e 5 projetos (P1 a P5).

## 5. Anatomia de uma missão
- **Etapas:** Briefing (diálogo com voz "bip por letra") → Aula (cartões) → Prever (quiz) → Investigar (ler código pronto) → Modificar → Mapa 5Qs → Criar → Entregar.
- **A cena 3D reage ao código:**
  - `thiago.walk(2)` faz o personagem andar;
  - pacotes são entregues;
  - balões de fala aparecem.
- **Testes automáticos dão de 1 a 3 estrelas.** Combustível mede a eficiência e gorjetas (🪙) servem de moeda.
- **Passo a passo:** roda linha por linha, mostrando as variáveis.
- **Dicas em 3 níveis:** reduzem a gorjeta, mas nunca as estrelas.

## 6. Sistemas que já existem
- **Mundo Programável:**
  - O personagem tem o nome do jogador no código (`thiago.uniform_color = "orange"`).
  - A nave é um objeto (`pardal.color`, `pardal.name`).
  - `help()` e `dir()` funcionam de verdade.
  - O autocompletar só mostra o que já foi ensinado; o resto aparece com 🔒 "liberado na missão X".
  - Atributos "ao vivo" mudam a cena e ficam salvos.
- **Oficina do Pardal:** sandbox livre com "desafios da parede" opcionais.
- **Oficina de Lógica:** quebra-cabeças antes do código.
  - Ordenar passos, teste de mesa, tabela-verdade, fluxograma, achar o erro, escrever um prompt.
- **Selos de Licença:** recursos do Python "comprados" na loja (crachá, etiqueta etc.). Uma checagem por `ast` garante que o jogador só usa o que tem.
- **Retenção:**
  - Desafio do Dia (celular);
  - revisão espaçada de conceitos;
  - Painel da Licença (dashboard de domínio);
  - cargos;
  - pacotes misteriosos.
- **Quadro de Contratos:** problemas inspirados em vagas reais, com mutantes nos testes e explicação escrita.
- **Exame de Licença:** banco com mais de 150 questões no formato PCEP (35 questões, 50 min, 70% para passar).
- **Manual do Entregador:** referência que cresce com o progresso; uma parte é gerada automaticamente da API.
- **Mapa estelar 3D:** cinemática da nave viajando entre planetas.
- **Áudio:** trilhas por mundo, efeitos e vozes bip por letra.
- **Salvamento:**
  - save local;
  - sincronização opcional na nuvem (via GitHub Gist);
  - exportar e importar o save.
- **Modo Avaliador (`?dev=1`):** libera tudo para um amigo dev testar, com um save separado.
- **🎮 Modo jogo (padrão desde 06/12/2026; `?ui=classico` volta ao clássico):**
  - A Agência Central do Mundo 0 é andável: os moradores dão as missões, Scanner do Pip, Bestiário dos erros.
  - Nas missões: câmera cinematográfica, alerta vermelho e o monstro do erro aparece na cena.
  - ⚡ Ronda Turbo no Desafio do Dia (Caça ao Bug, Duelo do Zeno, Monta-blocos), 1 a 3 min no celular.
  - A cena 3D ocupa a tela inteira.
  - Missão, código e console viram janelinhas que abrem quando a etapa pede.
  - No PC dá para arrastar as janelas; no celular elas são gavetas que sobem de baixo.
  - O botão 🗂️/🎮 troca de modo a qualquer hora.

## 7. Tecnologia
- **Stack:** Vite + TypeScript + Three.js (3D low-poly) + **Pyodide** (Python de verdade rodando no navegador, num Web Worker) + CodeMirror (editor).
- **Conteúdo:** todo em JSON (missões, cenas, Manual, loja, contratos, registro da API).
  - Um validador roda cada missão de verdade: solução, testes, pré-requisitos, nada cobrado antes de ser ensinado.
- **Testes:** testes do runtime Python, testes de revisão e testes de ponta a ponta com Playwright, no desktop e no Android emulado.
- **Deploy:** GitHub Actions publica no GitHub Pages a cada push.

## 8. O que está planejado ou em aberto
- Tutor de teste de mesa (F10b) e "Clínica de Erros" com IA (F10c).
- Aba de dúvidas com IA: **adiada**.
- Livro de Habilidades (Mundo 4: funções que o jogador escreve viram poderes no jogo).
- Eventos (Mundo 5: `on_...`, callbacks).
- Hubs andáveis dos outros mundos e portas/pontes que só a API do jogo abre.
- Esperando o feedback do amigo dev.

## 9. Restrições para qualquer ideia nova
1. **Nunca cobrar um conceito antes de ensiná-lo**, respeitando a ordem dos mundos acima.
2. Tem que caber em **15 min no celular** (dias de semana) ou em **2 h no PC** (fim de semana).
3. Sem servidor próprio: tudo roda no navegador (site estático). IA externa só no final do jogo (degrau 5).
4. O jogo precisa me deixar **empregável**: PCEP, GitHub, inglês técnico, leitura de código e depuração.
5. Divertido e "jogo de verdade", não uma apostila com botões.
6. Personagens, arte e mundo são originais (nada copiado de jogos existentes).

## 10. Perguntas para pensar comigo
- Que mecânicas deixariam o jogo mais viciante sem atrapalhar o aprendizado?
- Como deixar o Desafio do Dia no celular mais gostoso (formatos curtos, de 1 a 3 min)?
- Que missões ligariam Python ao meu trabalho real (IoT de água, sensores, suporte a clientes, planilhas)?
- Como treinar inglês técnico de entrevista dentro do jogo?
- Ideias de projetos de portfólio que impressionem um recrutador de vaga remota.
- Como usar o "modo jogo" (cena em tela cheia + janelinhas) para criar momentos mais cinematográficos?

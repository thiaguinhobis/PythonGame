# CHECKLIST: Correio da Trama

> **Para retomar o trabalho** (pessoa ou Claude): leia este arquivo, depois o `ROADMAP.md`. Continue pelo primeiro item ☐ da fase atual.
> **Regra:** um item só vira ☑ depois de validado: testes automáticos passando (`npm run check`) **e** o jogo aberto no navegador (desktop e celular), conferido com o teste de ponta a ponta (`npm run test:e2e`) ou capturas de tela. Cada item validado ganha um commit.
>
> Comandos de validação:
> - `npm run check`: tipos do TypeScript + testes do runtime Python + validador de conteúdo
> - `npm run build` e `npx vite preview --port 4173` e depois `npm run test:e2e`: jogo no Chromium, desktop 1366×800 e Android (Pixel 7)

Legenda: ☑ feito e validado · ☐ a fazer · 🔶 parcial (ver nota)

---

## F1: Motor (concluída em 03/12/2026)
- ☑ Vite + TypeScript + Three.js, servido localmente (Pyodide 314 sem CDN)
- ☑ Worker do Pyodide (o Python nunca roda na thread da interface)
- ☑ Timeout duro de 8 s que encerra e recria o worker (e2e: laço preso numa função embutida)
- ☑ API `courier` em Python: walk, turn, jump, say, look, pick_up, deliver, position, facing
- ☑ Fila de ações animada em 3D, sincronizada com a linha acesa no editor
- ☑ Rastreador `sys.settrace` + limite de 200.000 passos → "Carrossel Infinito"
- ☑ Passo a passo com painel de variáveis (globais e locais de função)
- ☑ Tradutor de erros: lista mínima da seção 2.6 (32 casos testados) + 3 camadas (PT, linha, original EN)
- ☑ Runner de testes: stdout, variables (com injeção), world, ast, call, no_print, steps; estrelas ⭐/⭐⭐/⭐⭐⭐
- ☑ Selos de Licença via `ast` (erro narrativo da Tia Nanda)
- ☑ Save no localStorage com versão e migração
- ☑ Editor: destaque de linha, erro marcado, Ctrl+Enter, autocompletar de `courier.`, barra de símbolos no celular
- ☑ Validador de conteúdo (itens 1, 2, 3, 4 e 5 da seção 13)
- ☑ Critérios de aceite: walk(3) anima · Carrossel Infinito sem travar · erro de aspas traduzido · Chrome desktop + Android (emulado)

## Visual espacial + Mapa estelar (pedido do Thiago em 03/12/2026)
- ☑ Cena da missão no tema espacial indie: ilha flutuante, pedras low-poly, cristais, plantas alienígenas, asteroides, planeta com anel, bloom
- ☑ Astronauta chibi (capacete com visor e olhos de LED que piscam, jetpack com chama no pulo), Pip novo, nave Pardal estacionada, Marga de headset
- ☑ Mapa estelar: os 11 mundos como planetas numa espiral até a Estação; tocar mostra nome, bioma, problema, regra, Python e chefe; mundos bloqueados escuros, em névoa e com 🔒
- ☑ Cinemática de viagem: embarcar na nave → decolar → viajar (linhas de velocidade) → o planeta cresce → mergulho → a nave pousa na ilha e o entregador pula (botão Pular; movimento reduzido pula tudo)
- ☑ Validado no desktop e no celular (e2e: 7 verificações novas do mapa e da viagem), console sem erros; botão 🗺️ Mapa volta da missão

## F2: Mundo 0 completo (concluída em 03/12/2026, era a Semana 2 do roadmap)
- ☑ Fluxo PRIMM na Tela de Missão: Briefing → Aula (cartões com ▶ Rodar exemplo) → Prever → Investigar (passo a passo) → Modificar → Criar → Entregar (e2e passa por todas as etapas das 10 missões)
- ☑ Mapa 5Qs: formulário guiado (W0-01 a W0-06) → comentários no topo do código (a partir da W0-07); restrições revelam testes escondidos (validador confere que todo `revealed_by` pode ser revelado; e2e: resposta errada ganha comentário do Seu Bento na W0-04 e o Seu Bento barra a entrega sem mapa na W0-07)
- ☑ Crachá 3D: as variáveis da W0-03/W0-04 mudam o modelo ao vivo (nome flutuando, altura, cor, boné, mochila) (e2e confere o nome "Thiago" na cena)
- ☑ Missões W0-01, W0-02, W0-03, W0-04, W0-05, W0-06, W0-07, W0-08, W0-09 (W0-09 em Parte A e Parte B)
- ☑ Boss W0-B Pacote-Mímico (3 fases, vida = testes mostrados como corações; vitória dá o cargo Entregador e liga o Mundo 1 no Mapa da Trama)
- ☑ Lojinha da Tia Nanda: Selo da Voz por 30 🪙 depois da W0-06 (e2e compra antes da W0-07)
- ☑ Manual do Entregador: 17 páginas do Mundo 0, com busca sem acento (e2e: "float" acha ≥ 2 páginas)
- ☑ Gorjetas, XP, estrelas no mapa do mundo; boss abre só com todas as missões com ≥ 1 estrela (e2e termina com as 10 missões com estrelas e 🪙 384)
- ☑ Validador: relatório de cobertura do checklist do CURRICULUM.md (item 6; `npm run validate -- --cobertura` mostra tudo)
- ☑ Validador 100% + e2e jogando W0-01 → W0-B no desktop e no celular (`scripts/e2e-world0.mjs`, agora dentro de `npm run test:e2e`), console sem erros

## F3: Mundos 1 e 2 (Semana 5 do roadmap) ☑ concluída 03/12/2026
- ☑ Domínio por conceito (0 a 100) no save, alimentado pelas missões e pelo Desafio do Dia
- ☑ Revisão espaçada Leitner (1, 3, 7, 14, 30 dias; errou volta para 1 dia) que agenda os pacotes devolvidos
- ☑ Desafio do Dia (celular primeiro): 3 a 5 itens gerados de templates com parâmetros (pacotes devolvidos + intercalado + eco de boss), sequência 🔥 com 1 folga por semana, gorjeta diária + bônus
- ☑ Painel da Licença: barras de domínio por conceito, prontidão PCEP (%), horas, linhas, erros derrotados por tipo, sequência, 5 degraus
- ☑ Boss só abre com domínio médio ≥ 60 nos conceitos do mundo (seção 2.5)
- ☑ Mundo 1 Tarsis: W1-01 a W1-06 + boss W1-B Miragem do Índice, Selo Etiqueta, caixinhas de índice, Manual do Mundo 1
- ☑ Mundo 2 Vela: W2-01 a W2-10 + boss W2-B Cata-vento Contraditório, Selo Escolha, máquinas animadas (bomba, moinhos), variações de cena, Manual do Mundo 2
- ☑ Validador: templates do Desafio do Dia (cada combinação de parâmetros roda e as alternativas erradas são diferentes da certa)
- ☑ Validador 100% + e2e: Desafio do Dia, Painel e os Mundos 1 e 2 jogados no desktop e no celular, console sem erros
- Evidência: `npm run check` (typecheck, 115 testes do runtime, 39 da revisão, validador 100% com 29 missões e 77 templates diários) e `npm run test:e2e` (Desafio do Dia + Mundos 0, 1 e 2 jogados no desktop 1366×800 e no Pixel 7, console sem erros, boss bloqueado com domínio 50)

## F4: Mundo 3 Miral + portal da Terra (Semana 7 do roadmap) ☑ concluída 03/12/2026
- ☑ Motor: robô R-07 (`robot.move/goto/collect/mark/home`, posição em float), `world.read_next()`, `world.grid()`, `world.fruit_spots()`, `world.guess()`; novas checagens de teste (posição, frutos marcados/colhidos, peso, chutes, entregas)
- ☑ Cena 3D: tema floresta, robô com hélice, frutos por tipo, marcas brilhantes, cofre com mostrador e luz, câmera segue o robô
- ☑ Mundo 3 Miral: W3-01 a W3-18 (while, break/continue, for/range, acumuladores, listas, métodos, fatias, enumerate/zip, laços aninhados, float/round, for-else), W3-17 extra
- ☑ Chefes: W3-B1 Carrossel Infinito (não reconecta) e W3-B2 Portal Um-a-Mais (rank Entregador Sênior, abre o Mundo 4)
- ☑ Selos Persistência, Repetição e Caixa na lojinha; selos de tupla (desempacotar = Repetição, `return a, b` = Silêncio)
- ☑ Portal da Terra: missões T-01 (Mundo 2) e T-02 (Mundo 3) opcionais; o jogo roda o script com o nome digitado e confere o código do VS Code
- ☑ Manual do Mundo 3 (19 páginas) + Desafio do Dia do Mundo 3 (26 templates, ecos dos dois chefes)
- ☑ Validador 100% + e2e: Mundos 0, 1, 2 (com T-01) e 3 (com T-02) jogados no desktop e no celular, console sem erros; prints das cenas W3-03/12/13/14/18 conferidos
- Evidência: `npm run check` (typecheck, 122 testes do runtime, 39 da revisão, validador 100% com 103 templates diários e 1057 execuções) e `npm run test:e2e` (agora com o Mundo 3)

## F5: Mundos 4 a 6 + Exame de Licença (Semanas 10 a 12 do roadmap) ☑ concluída 03/12/2026
- ☑ Motor de Nym: regra do silêncio (`print` bloqueado nas missões `silent`, Guarda do Silêncio), console "↩️ Valores devolvidos" (sondas), testes de função com `expect_error` (raise esperado), checagem `min_walked`, temas 3D oceano/tempestade/castelo
- ☑ Mundo 4 Nym: W4-01 a W4-11 (def, parâmetros, return × print, None, padrão, retorno múltiplo, escopo, decomposição, dicionários, métodos, split/join), chefe O Mudo (Selo Organização, Entregador Pleno), T-03 extra
- ☑ Mundo 5 Caligo: W5-01 a W5-10 (tuplas, dados aninhados, sorted/key/lambda, sets, comprehensions, *args/**kwargs, funções de ordem superior, recursão, depuração, erros de sintaxe), chefe Fiscal da Alfândega (Selo Escudo); enunciados bilíngues (🇬🇧 Request + 📦 Pedido)
- ☑ Mundo 6 Castelo das Portas: W6-01 a W6-09 (contadores/setdefault, JSON aninhado, mutabilidade, try/except/else/finally, tipos de exceção, raise, entrada robusta, detalhes PCEP com 20 previsões, sistema de acesso com 10 testes de entrada ruim), chefe Porteiro Desmemoriado
- ☑ Exame de Licença (W6-EX): banco com 186 questões (fund 38, flow 46, coll 54, func 48; 4 formatos), 35 por prova na proporção do PCEP (6/10/9/10), 50 min, 70% para passar, revisão dos erros em PT e EN, crachá Licenciado, histórico; o exame (não o chefe) reconecta o Mundo 7; Painel recomenda a prova real com 85%+ em 2 simulados seguidos
- ☑ Manual: Mundo 4 (14 páginas), Mundo 5 (11), Mundo 6 (12); Desafio do Dia: 42 templates novos com ecos do Mudo, do Fiscal e do Porteiro
- ☑ Validador 100%: 86 missões, 145 templates (1431 execuções), banco do exame conferido rodando cada questão de prever/completar (202 execuções), conceitos do exame ensinados antes do W6-EX, parâmetro `$x` sem valor
- ☑ e2e: Mundos 4, 5 e 6 jogados no desktop e no celular (com o console de valores devolvidos e o simulado inteiro: tempo esgotado, aprovação, crachá, Mundo 7, recomendação), console sem erros; prints do oceano, da tempestade, do castelo e do exame conferidos
- Evidência: `npm run check` (typecheck, 130 testes do runtime, 39 da revisão, validador 100%) e `npm run test:e2e` (Mundos 0 a 6)

## F6: Mundos 7 e 8, Orun + Terra (Semanas 15 a 21 do roadmap) ☑ concluída 03/12/2026
- ☑ Motor de Orun: aba Arquivos (sistema de arquivos virtual por missão, criar/ler/escrever, download), `import` de módulos do próprio jogador (marcadores `# ===== arquivo: x.py =====`), pandas carregado sob demanda, pedidos só em inglês a partir do Mundo 7 (EN-first), mensagem de erro com o original em inglês primeiro
- ☑ Mundo 7 Orun: W7-01 a W7-12 (arquivos, with, CSV, JSON, os/pathlib, módulos, regex, datas, pandas, relatório para cliente, pedido em inglês da MATRIZ) + chefe Arquivista Corrompido (Selo Arquivo)
- ☑ Motor da Terra: script de verificação que confere o PC do Thiago e só então mostra o selo (sem vazar o selo no código), aula antes da Terra, download de arquivo, missão comum que reconecta o próximo mundo
- ☑ Mundo 8 Terra: W8-01 a W8-08 (terminal, venv/pip, matplotlib, Ruff/PEP 8, Git, GitHub, pytest, depurador); sem chefe, W8-08 reconecta o Mundo 9
- ☑ Manual: Mundo 7 (13 páginas) e Mundo 8 (8 páginas); botão Rodar exemplo usa todos os selos do jogador; Desafio do Dia: 16 templates do Mundo 7 (o Mundo 8 é no PC, sem desafio de celular)
- ☑ Validador 100%: 107 missões, 161 templates (1610 execuções), exame conferido (202 execuções)
- ☑ e2e: Mundos 0 a 8 jogados no desktop e no celular (791 checagens ✅, 0 ❌, console sem erros), com aba Arquivos, pandas, download do CSV e selos da Terra
- Evidência: `npm run check` (typecheck, 143 testes do runtime, 39 da revisão, validador 100%) e `npm run test:e2e` (Mundos 0 a 8)

## F7: Mundos 9 e 10, projetos, rotas e final (Semana 18 do roadmap) ☑ concluída 03/12/2026
- ☑ Motor: melhorias opcionais de projeto (somam no Índice de Adaptabilidade), exportar projeto em .zip (README em inglês preenchido com o nome do Thiago, "How to run", código e testes pytest), rota do código desenhada no Mapa da Trama, Diário de Pacotes com fragmentos, final com escolha (`MODE`), créditos com estatísticas e próximos passos, chefe com "eco" dos erros mais vencidos (`echo_stats`)
- ☑ Selos novos: Molde (`class`/`yield`) e AutoRota (`async`/`await`), com relógio virtual de `asyncio` no navegador (o `sleep` não trava o celular)
- ☑ Mundo 9 Encomendas Especiais: W9-01 a W9-12 (classes, métodos, `__str__`, herança, composição, dataclasses, exceções próprias, testes, geradores, busca/ordenação, grafo e menor caminho) + projetos P1 a P5 (water-anomaly-detector, field-experiment-analysis, support-chat-analyzer e customer-health-score exportáveis; P5 Otimizador de entregas sem exportar) + chefe W9-B Colosso da Rota
- ☑ Mundo 10 Estação da Trama: W10-01 a W10-09 (revisar código de IA, prompt com Mapa 5Qs, APIs com novas tentativas, decoradores, context managers, refatorar, agente observar/decidir/agir, Portfólio na Terra, async) + chefe W10-B (3 fases) + final W10-F
- ☑ Pacotes misteriosos W1-M a W7-M (um por mundo, depois do chefe): fragmentos do mapa da Marga e LOGs da MATRIZ; abrir todos libera o final secreto
- ☑ Três finais: central, federado (Adaptabilidade ≥ 3) e secreto (todos os pacotes)
- ☑ Manual: Mundo 9 e Mundo 10 (9 páginas); Desafio do Dia: Mundo 10 com 20 templates
- ☑ Validador 100%: 143 missões, 208 templates (1997 execuções), exame 186 questões (202 execuções), 34 temas do CURRICULUM cobertos
- ☑ e2e: Mundos 0 a 10 jogados no desktop e no celular (1049 checagens ✅, 0 ❌, console sem erros), com .zip exportado aberto em Python, rota no mapa, final federado + secreto (desktop) e central (Android)
- Evidência: `npm run check` (typecheck, 149 testes do runtime, 49 da revisão, validador 100%) e `npm run test:e2e`

## F8: Publicação, PWA (Semana 21 do roadmap) ☑ concluída 03/12/2026
- ☑ Manifesto do app (`public/manifest.webmanifest`) e ícones 192/512/maskable/Apple gerados por código
- ☑ Service worker gerado no build (`scripts/build-sw.mjs`): guarda o jogo, o Pyodide e a biblioteca do Python (16 MB) na primeira visita; pacotes do Mundo 7 (pandas) guardados quando usados; página sempre busca a versão nova primeiro quando há internet
- ☑ Botão "📲 Instalar" no Mapa da Trama quando o navegador oferece instalar
- ☑ ⚙️ Configurações (seção 9.1): letra do código, menos animação, exportar/importar save (levar o progresso do celular para o PC). Idioma e som ficam de fora: o jogo é em português com pedidos em inglês e ainda não tem sons
- ☑ Rótulos do Mapa da Trama não se encavalam no celular
- ☑ Publicação: `.github/workflows/deploy.yml` (GitHub Pages a cada push na `main`, roda `npm run check` antes); README com o passo a passo
- ☑ e2e PWA (`npm run test:pwa`): manifesto e ícones, service worker controlando a página, botão Instalar, exportar → importar save, e SEM INTERNET a missão abre e o Python roda, no desktop e no Android (26 ✅); sanidade com o service worker ativo (e2e básico + Mundos 0 e 10: 211 ✅, 0 ❌)
- ☑ GitHub Pages ligado pelo Thiago em 03/12/2026: https://thiaguinhobis.github.io/PythonGame/ (conferido no PC e no celular: Python roda, mapa e ☁️ abrem, console sem erros)

## F9a: Quadro de Contratos com C1 e C2 (pedido do Thiago em 03/12/2026) ☑ concluída 03/12/2026
- ☑ Pesquisa de vagas remotas (feita pelo Thiago em outra conversa) virou o plano F9a a F9e: 8 contratos + projeto Caçador de Vagas (GDD 5.13, CURRICULUM "Quadro de Contratos")
- ☑ Tela 📋 Contratos no Mapa de cada mundo, com a Rubi; o botão avisa as fases novas; voltar da fase reabre o Quadro
- ☑ Tipo de missão `contract`: abre depois do chefe do mundo que ensinou o necessário e da fase anterior; briefing com "Na vaga real"; entrega com resposta-modelo
- ☑ Motor: `tests_vs` (os testes `test_` do jogador rodam contra a solução dele, a certa e versões com bug escondidas; laço infinito não trava) e `comment_keywords` (explicação nos comentários, sem acento/maiúsculas, ignora strings e o Mapa 5Qs)
- ☑ C1 Revisor de código da GERA-9: C1-1 corrigir e explicar (W4-B), C1-2 provar o bug com teste (W6-B), C1-3 comparar respostas A × B (W9-B)
- ☑ C2 Autor de exercícios: C2-1 solução + testes nas bordas (W5-B), C2-2 enunciado no Mapa 5Qs (W6-B), C2-3 pacote completo (W9-B)
- ☑ Validador: regras de contrato (chefe certo, fase anterior, resposta-modelo, código inicial sem estrela); 149 missões 100%
- ☑ e2e: checagem de estrelas agora lê só o placar (a legenda "⭐⭐⭐ sem avarias" fazia a checagem antiga passar sempre). Suíte inteira de novo: Mundos 0 a 10 + contratos, 1131 ✅, 0 ❌, console sem erros
- Evidência: `npm run check` (158 testes do runtime, 49 da revisão, validador 100%, 35 temas) e `npm run test:e2e` (inclui `npm run test:contracts`, 82 ✅)
- ☐ F9b (SQL), F9c (dados e texto), F9d (JSON, APIs, automação), F9e (Caçador de Vagas)

## Extra: ☁️ mesmo save no celular e no PC (pedido do Thiago em 03/12/2026) ☑ concluída 03/12/2026
- ☑ ⚙️ Configurações → "☁️ Mesmo save no celular e no PC": link que já abre o token do GitHub só com a caixa `gist`, campo do token e Conectar
- ☑ O save vai para um Gist secreto (`correio-da-trama-save.json`); o token fica numa chave separada do navegador (nunca entra no save exportado nem no Gist)
- ☑ Ao abrir, o jogo puxa o save da nuvem (desiste em 4 s sem sinal); enquanto joga, manda 20 s depois de cada mudança, ao sair da aba e quando a internet volta
- ☑ Juntar sem perder nada (`src/state/merge.ts`): melhor estrela de cada missão, selos/mundos/páginas somados, código e gorjetas do save mais recente, domínio pela prática mais recente (13 testes em `npm run test:review`, 62 ok)
- ☑ e2e com GitHub de mentira (`npm run test:cloud`, 17 ✅): token errado, PC cria o Gist, celular recebe o progresso do PC sem perder o dele, Sincronizar agora, PC puxa ao abrir, nuvem travada não trava o jogo, Desconectar; console sem erros nos dois aparelhos
- ☑ Sanidade: `npm run check`, `test:pwa`, e2e básico e contratos verdes

## Extra: 🔊 áudio (AUDIO.md, pedido do Thiago em 04/12/2026) ☑ concluída 04/12/2026
- ☑ `src/audio/`: mixer (canais de música, efeitos e vozes; acorda no 1º toque; pausa com a aba escondida), vozes, efeitos, trilhas e tocador com crossfade
- ☑ Diálogos letra por letra (`src/ui/dialogue.ts`) em briefing, Pip, aula de investigar, recado da Marga no mapa, Tia Nanda, Rubi e Desafio do Dia; tocar/Espaço/Enter completa a fala; o texto inteiro fica no HTML desde o começo
- ☑ Vozes da tabela 4.2 (Pip, Marga, Bento, Zeno, Nanda, Sora, Tião, R-07, Maré sem som, Brasa, Porta 13, Nox, MATRIZ, Eco e bosses com letras tremendo)
- ☑ Efeitos: rodar, passo a passo, erro, teste passou/falhou, pegar/entregar pacote, estrelas, moedas, carimbo da loja, golpe e queda do chefe, decolagem, Manual
- ☑ Trilhas: título (1ª vez no mapa) → Mapa da Trama, Agência (Mundo 0 e contratos), boss, vitória; calma ao escrever código, melodia volta ao rodar, ducking ao digitar
- ☑ 🔊 Configurações: geral, música, efeitos, vozes, silenciar, vozes on/off, velocidade do texto, reduzir sons repetitivos (salvo no save)
- ☑ Testes: 12 da marcação em `npm run test:review` (74 ok); `npm run test:audio` com 42 ✅ (desktop + Android, inclui as vozes de Marga, Pip e Bento; console sem erros)
- ☐ Próximos: trilha de cada mundo (1 a 10), `boss_eco`, `world_restored`, `daily`, finais, passos com som de chão, voz do jogador no crachá

## Extra: 🗺️ Mapa 5Qs mais claro (pedido do Thiago em 04/12/2026) ☑ concluída 04/12/2026
- ☑ Caixa "Por que existe o Mapa 5Qs?": é lógica de programação (pensar antes de escrever), 3 motivos (erro nº 1 de iniciante, teste escondido + 10% de moedas, prova/entrevista/chamado de cliente) e a máquina de café
- ☑ Cada pergunta mostra "Pergunta N de 5", o significado da etapa (💡) e o exemplo da máquina de café (☕); o pedido fica sempre à vista
- ☑ W0-01..06: perguntas reescritas em linguagem simples; toda escolha errada explica por que está errada (`wrong_pt`)
- ☑ Validador exige `wrong_pt` em escolha errada e rejeita alternativa contida em outra; Manual "Método 5Qs" explica o porquê
- ☑ Testes: validador 149 missões 100%; `npm run check` ok; e2e Mundo 0 74 ✅; test:audio 44 ✅; test:pwa 26 ✅; test:cloud 17 ✅ (desktop + Pixel 7, console sem erros); suíte completa test:e2e (Mundos 0 a 10 + contratos) 1136 ✅ e 0 ❌

## F10a: 🧠 Oficina de Lógica do Mundo 0 (pedido do Thiago em 04/12/2026) ☑ concluída 04/12/2026
- ☑ Pesquisa e desenho em LOGICA.md (fontes, o que entra e o que fica de fora); F10 na seção 14 do GDD; Oficina no CURRICULUM
- ☑ Motor `src/ui/logic.ts`: etapa Lógica com 7 tipos de toque (ordenar, tabela, fluxograma, escolha, linha, pedido para IA, avaliar IA); errar explica e mostra a dica; "Próximo" só depois do acerto; o retorno rola para a tela no celular
- ☑ L0-1 o robô literal, L0-2 o que importa?, L0-3 teste de mesa, L0-4 pseudocódigo e fluxograma; 3 conceitos novos; 3 páginas do Manual
- ☑ Caminho: L0-1 → L0-2 → W0-01 … W0-06 → L0-3 → W0-07 → L0-4 → W0-08; save antigo (W0-01 feita) continua jogando
- ☑ Validador: regras dos quebra-cabeças (resposta entre as opções, `wrong_pt` em toda opção errada, setas do fluxograma, peça intrusa diferente dos passos)
- ☑ Testes: `npm run test:logic` (erra de propósito em cada tipo, confere retorno, dica, estrelas e console, desktop + Pixel 7); e2e do Mundo 0 joga as 4 missões (82 ✅); test:logic 50 ✅; check, test:audio 44 ✅ e test:pwa 26 ✅

## F11a: 🪪 Mundo Programável (MUNDO_PROGRAMAVEL.md, pedido do Thiago em 04/12/2026) ☑ concluída 04/12/2026
- ☑ Registro único `content/api/registry.json`: objetos, métodos, atributos (ao vivo e só leitura), `unlocked_by`, doc e exemplo
- ☑ `api.py`: personagem com o nome do jogador (+ `courier` como apelido), 🔒 com a missão que ensina, nome errado com sugestão, valores conferidos, ação `set` (combustível 0), `help()` e `dir()` em português; o nome do jogador não pede o Selo da Etiqueta
- ☑ JS: `{me}` no texto das missões, cadeados pela ordem do currículo, autocompletar e páginas do Manual gerados do registro, cena e nave mudam ao vivo, `save.ship`
- ☑ W0-05b "Seu nome no código" (W0-06 espera por ela), cartão na W0-03, 2 conceitos e 1 página do Manual; teste `state`
- ☑ 🛠️ Oficina do Pardal: modo livre depois da W0-05b, código salvo, 📸 foto, 7 desafios da parede (cada um só aparece depois da missão que ensina o necessário)
- ☑ Validador roda cada missão só com a API liberada até ela; test:py +14; `npm run test:mp` (desktop + Pixel 7)
- ☐ Livro de Habilidades (Mundo 4) e eventos `on_gap`... (Mundo 5); `shop.buy`, `pardal.fly_to`, portas e pontes

## Extra: 🧪 Modo Avaliador (pedido do Thiago em 04/12/2026, para um amigo dev testar) ☑ concluída 04/12/2026
- ☑ `?dev=1` libera mundos, missões, selos, Manual e Oficina; pular etapas; botão "Colar a solução"; 9999 🪙
- ☑ Save separado (`correio-da-trama/save-dev`), sem nuvem; selo roxo com "Sair"; `npm run test:dev` (desktop + Pixel 7)

## Extra: 🎮 Modo jogo (protótipo, pedido do Thiago em 06/12/2026) ☑ protótipo no ar 06/12/2026, aguardando opinião
- ☑ `?ui=jogo` (lembrado no aparelho): cena 3D em tela cheia; Missão, Código e Console viram janelinhas que abrem quando a etapa pede
- ☑ Computador: janelas arrastáveis pelo título e redimensionáveis, doca no canto, Pip fala por cima da cena
- ☑ Celular: uma gaveta por vez, a câmera mira no pedaço livre da tela, a gaveta some durante a animação e volta depois
- ☑ Botão 🗂️/🎮 na missão troca de modo sem perder progresso; modo clássico intacto; `npm run test:gameui` (desktop + Pixel 7)
- ☑ Virou o padrão em 06/12/2026 (ciclo A–E das ideias das 3 IAs); `?ui=classico` ou 🗂️ voltam ao clássico

## Extra: 🎮 Ciclo A–E (ideias consolidadas das 3 IAs, pedido do Thiago em 06/12/2026) ☑ concluído 06/12/2026
- ☑ A: Agência Central andável (hub do Mundo 0): tocar no chão / WASD / joystick; moradores dão as missões (❗ na próxima); Tia Nanda, Quadro, Estante, nave = Oficina, portal = Mapa da Trama; 📋 Lista clássica continua; `npm run test:hub`
- ☑ A2: câmera cinematográfica nas missões (ombro ao programar, segue a ação ao rodar) e 🚨 alerta vermelho no erro
- ☑ B: 🔍 Scanner do Pip (atributos com tipo; perto da nave lê `pardal`; cadeado no que ainda não foi ensinado)
- ☑ C: 👾 monstros de erro na cena (somem com poeirinha quando o código roda) + Bestiário com encontrado/vencido
- ☑ D: ⚡ Ronda Turbo (Caça ao Bug, Duelo do Zeno 30 s, Monta-blocos); 29 itens conferidos pelo validador; vale o Desafio do Dia; `npm run test:turbo`
- ☑ E: modo jogo padrão; testes clássicos fixam `classico`; `npm run test:gamesmoke` abre todas as missões no modo jogo; seguro da sequência (🛡️ folga semanal) mostrado no resultado
- ☐ Hubs andáveis dos outros mundos (Tarsis, Vela...) e portas/pontes que só a API abre

---

## Decisões registradas
| Data | Decisão | Motivo |
|---|---|---|
| 03/12/2026 | `input()` reexecuta o programa com a fila de respostas | Funciona no GitHub Pages e no celular sem COOP/COEP |
| 03/12/2026 | Tema visual espacial indie; história, currículo e API do entregador continuam iguais | Pedido do Thiago |
| 03/12/2026 | Save v2 com `unlockedWorlds` (começa em [0]); `?m=ID` abre missão direto (testes) | Mapa precisa saber quais mundos estão ligados à Trama |
| 03/12/2026 | Tela do Mundo (ilha 3D + caminho de missões) entre o Mapa da Trama e a missão | A viagem pousa no planeta; dali se escolhe a missão, a loja e o Manual |
| 03/12/2026 | W0-09 dividida em Parte A e Parte B, cada uma com seu Mapa 5Qs em comentários | Missão longa demais para 15 min no celular |
| 03/12/2026 | Vida do boss = corações, um por teste de cada fase | Mostra o progresso sem esconder quais testes faltam |
| 03/12/2026 | Domínio ≥ 60 para liberar mundo fica para a F3 (junto com a revisão espaçada) | Precisa do Painel da Licença, que é da F3 |
| 03/12/2026 | `in` / `not in` pertencem ao Selo Etiqueta (não ao Escolha) | W1-05 usa `in` antes de o Selo Escolha existir |
| 03/12/2026 | Injeção dos testes troca só a PRIMEIRA atribuição de cada variável | Senão `c1 = abs(c1)` virava constante e o teste mentia |
| 03/12/2026 | W2-08 usa comandos curtos/longos (f/frente, e/esquerda...) e W2-09 é uma ponte de uma fileira com 3 variações | Cabe no celular e os vãos ficam visíveis |
| 03/12/2026 | Editor e códigos sem ligaduras de fonte | `>=` aparecia como `≥` e confundia quem digita |
| 04/12/2026 | Mapa 5Qs mantido e explicado (não removido) | É a parte de lógica de programação do jogo; o problema era a falta de explicação, não o método |
| 03/12/2026 | Visual original gerado por código (sem o pacote pago da ithappy usado como referência) | Licença: o pacote é comercial |
| 03/12/2026 | Exame de Licença cobre os blocos 1 a 4 do PCEP-30-03 (sem arquivos/imports) | A prova real só tem 4 blocos e arquivos/módulos são ensinados no Mundo 7, depois do exame |
| 03/12/2026 | No Mundo 6, quem reconecta o Mundo 7 é o Exame (o chefe tem `reconnects: false`) | Seção 7.5: passar no exame libera o Mundo 7 |
| 03/12/2026 | Aulas extras no Mundo 6: `pass` (W6-08) e `LookupError`/`except (A, B)` (W6-05) | São cobrados na PCEP e o exame não pode cobrar nada que não foi ensinado |
| 03/12/2026 | Enunciados em inglês (`task_en`) a partir do Mundo 5 | Treino para vagas remotas em inglês sem tirar o português |
| 03/12/2026 | Pacotes misteriosos W1-M a W7-M, um por mundo, liberados pelo chefe | Seção 6 (Diário de Pacotes) e final secreto; ficam fora do caminho do chefe |
| 03/12/2026 | Portfólio (W10-08) é missão da Terra no caminho principal; o final W10-F não tranca o chefe | O portfólio é a meta do curso; o final vem depois do chefe |
| 03/12/2026 | W9-B com `order` "W9-Z" | O chefe aparece depois dos projetos no mapa do mundo |
| 03/12/2026 | `asyncio` com relógio virtual no navegador | `sleep` real travaria o worker e o celular; no PC é o asyncio de verdade |
| 03/12/2026 | Projeto P5 sem exportar | Os 4 exportáveis já cobrem a meta de 3 no GitHub (CLAUDE.md) com folga; o P5 é treino de rotas |
| 03/12/2026 | Service worker próprio gerado no build (sem plugin) | Lista exata dos arquivos do Pyodide, sem dependência nova |
| 03/12/2026 | Save continua por navegador, com exportar/importar | Sem servidor nem conta: o jogo é um site estático no GitHub Pages |
| 04/12/2026 | Áudio com Web Audio API pura, sem Tone.js | Faz tudo o que o AUDIO.md 4.3 pede sem aumentar o download (importante no celular) |
| 03/12/2026 | Save na nuvem por Gist secreto do GitHub do próprio Thiago (token só `gist`) | Continua sem servidor nosso; ele já tem GitHub (Mundo 8) e o Gist guarda o histórico de versões |
| 03/12/2026 | Contratos são missões `type: "contract"` com `world` = mundo do chefe que libera; ficam fora do caminho do mundo e não trancam o chefe | Treinar tarefas de vaga desde o Mundo 4 sem mexer na progressão principal |
| 03/12/2026 | Explicação escrita corrigida por palavras-chave + resposta-modelo na entrega | Sem IA o jogo não avalia o sentido do texto; comparar com o modelo ensina o formato que os avaliadores pedem |
| 03/12/2026 | Funções `test_` ensinadas nos cartões de C1-2/C2-1 (antes do W9-08) | Usam só `def`, `assert` e `try/except`, já ensinados até o Mundo 6 |
| 04/12/2026 | Oficina de Lógica obrigatória no caminho do Mundo 0 (não opcional) | Lógica antes da linguagem; sem ela o boss não abre |
| 04/12/2026 | Aba de dúvidas inteligente (IA) adiada | Decisão do Thiago: fica para depois; as opções estudadas foram Claude com chave própria, botão "copiar pergunta" para a IA, busca offline no Manual |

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

## F2: Mundo 0 completo (Semana 2 do roadmap)
- ☐ Fluxo PRIMM na Tela de Missão: Briefing → Aula (cartões com ▶ Rodar exemplo) → Prever → Investigar (passo a passo) → Modificar → Criar → Entregar
- ☐ Mapa 5Qs: formulário guiado (W0-01 a W0-06) → comentários no topo do código (a partir da W0-07); restrições revelam testes escondidos
- ☐ Crachá 3D: as variáveis da W0-03/W0-04 mudam o modelo ao vivo (nome flutuando, altura, cor, antena, mochila)
- ☐ Missões W0-01, W0-02, W0-03, W0-04, W0-05, W0-06, W0-07, W0-08, W0-09
- ☐ Boss W0-B Pacote-Mímico (3 fases, vida = testes)
- ☐ Lojinha da Tia Nanda: Selo da Voz por 30 🪙 depois da W0-06
- ☐ Manual do Entregador: páginas do Mundo 0, com busca
- ☐ Gorjetas, XP, estrelas no mapa do mundo; boss abre só com todas as missões com ≥ 1 estrela
- ☐ Validador: relatório de cobertura do checklist do CURRICULUM.md (item 6)
- ☐ Validador 100% + e2e jogando W0-01 → W0-B no desktop e no celular

## F3 a F8
Ver `ROADMAP.md` e a seção 14 do `GAME_DESIGN.md`. Os itens detalhados entram aqui quando a fase começar.

---

## Decisões registradas
| Data | Decisão | Motivo |
|---|---|---|
| 03/12/2026 | `input()` reexecuta o programa com a fila de respostas | Funciona no GitHub Pages e no celular sem COOP/COEP |
| 03/12/2026 | Tema visual espacial indie; história, currículo e API do entregador continuam iguais | Pedido do Thiago |
| 03/12/2026 | Save v2 com `unlockedWorlds` (começa em [0]); `?m=ID` abre missão direto (testes) | Mapa precisa saber quais mundos estão ligados à Trama |
| 03/12/2026 | Visual original gerado por código (sem o pacote pago da ithappy usado como referência) | Licença: o pacote é comercial |

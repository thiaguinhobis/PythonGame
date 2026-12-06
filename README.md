# 📦 Correio da Trama

Jogo de aventura 3D low-poly que ensina Python do zero: tudo é feito escrevendo Python de verdade, que roda no navegador (Pyodide, Python 3.14).

Documentos do projeto: [CLAUDE.md](CLAUDE.md) · [GAME_DESIGN.md](GAME_DESIGN.md) · [CURRICULUM.md](CURRICULUM.md) · [ROADMAP.md](ROADMAP.md)

## Rodar no seu PC (Windows, PowerShell)

**Uma vez só:** instale o Node.js (o jogo usa ele para montar o site):

```powershell
winget install OpenJS.NodeJS.LTS
```

Feche e abra o PowerShell de novo. Depois baixe o projeto:

```powershell
git clone https://github.com/thiaguinhobis/PythonGame.git
cd PythonGame
git checkout claude/fervent-lamport-dtbwal
npm install
```

> **Erro "running scripts is disabled on this system"?** O PowerShell bloqueia scripts por padrão, e o `npm` é um script. Rode uma vez (só para o seu usuário, sem precisar de administrador):
>
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```
>
> Ou use `npm.cmd` no lugar de `npm` (ex.: `npm.cmd install`).

**Para jogar:**

```powershell
npm run dev
```

Abra http://localhost:5173 no Chrome.

**No celular (mesma rede Wi-Fi):** o `npm run dev` mostra uma linha `Network: http://192.168.x.x:5173`. Abra esse endereço no Chrome do celular. Se o Windows perguntar sobre o firewall, permita em "Redes privadas".

## Verificações (antes de dizer que uma fase está pronta)

```powershell
npm run check
```

Roda 4 coisas: checagem de tipos do TypeScript, os testes do runtime Python, os testes da revisão/projetos e o validador de conteúdo (seção 13 do GDD), que roda todas as missões, exemplos do Manual e templates do Desafio do Dia.

Teste no navegador (desktop + Android emulado), com o jogo já compilado:

```powershell
npm run build
npx vite preview --port 4173
```

E, em outro PowerShell: `npm run test:e2e` (joga os Mundos 0 a 10 no desktop e no Android) e `npm run test:pwa` (confere que o jogo instala e roda sem internet). Precisa do Playwright: `npx playwright install chromium`.

## 🧪 Modo Avaliador (para quem quer conhecer o jogo inteiro sem fazer o caminho)

Abra **https://thiaguinhobis.github.io/PythonGame/?dev=1**

- Todos os mundos, missões, selos, páginas do Manual e a Oficina do Pardal liberados; 9999 🪙.
- Dentro da missão dá para pular para qualquer etapa e há o botão **🧪 Colar a solução** nas etapas de código.
- Usa um **save separado** e não sincroniza com a nuvem: o progresso de quem joga de verdade nunca é tocado.
- Continua ligado enquanto a aba estiver aberta; para sair, toque em **Sair** no selo roxo (ou abra o link com `?dev=0`).
- Atalhos: `?dev=1&w=3` abre o Mundo 3; `?dev=1&m=W5-02` abre uma missão; `?dev=1&o=0` abre a Oficina; `?dev=1&d=1` o Desafio do Dia.

## 🎮 Modo jogo (padrão) e 🗂️ modo clássico

- **Modo jogo (padrão):** a Agência Central do Mundo 0 é uma praça 3D andável (toque no chão, WASD/setas ou joystick no celular). Os moradores dão as missões (❗ marca quem tem a próxima), a Tia Nanda vende Selos, o Quadro tem o Desafio do Dia e os Contratos, a Estante tem o Manual e o 👾 Bestiário, e a nave Pardal abre a Oficina. O 🔍 Scanner do Pip mostra os atributos com o tipo do Python (`thiago.uniform_color: str = "orange"`).
- **Nas missões:** a cena ocupa a tela inteira e a missão, o código e o console abrem em janelinhas. A câmera vai para trás do ombro quando você programa, segue a ação ao rodar e, se der erro, a cena fica vermelha e o monstro do erro aparece ao lado do entregador (some quando você conserta).
- **⚡ Ronda Turbo** (Desafio do Dia em 1 a 3 min, só toques): 🐞 Caça ao Bug, 🛸 Duelo de Previsão contra o Zeno e 🧱 Monta-blocos. Só cobra o que você já praticou e vale a sequência do dia.
- **Modo clássico:** o botão 🗂️ dentro da missão (ou o link `?ui=classico`) volta às listas e painéis de antes; o 🎮 (ou `?ui=jogo`) liga o modo jogo de novo. Fica lembrado no aparelho e o progresso é o mesmo nos dois modos.

## Jogar pelo link (GitHub Pages) e instalar no celular

O workflow `.github/workflows/deploy.yml` publica o jogo a cada push na `main`:

1. No GitHub: **Settings → Pages → Source: GitHub Actions** (uma vez só).
2. Junte este branch na `main` (pull request) ou rode o workflow à mão em **Actions → Publicar no GitHub Pages → Run workflow**.
3. O link fica `https://thiaguinhobis.github.io/PythonGame/`.

**No celular (Android, Chrome):** abra o link, espere o Python carregar uma vez e toque em **📲 Instalar** no topo do mapa (ou menu ⋮ → *Instalar app*). O jogo vira um ícone na tela inicial e abre sem internet: o service worker guarda o jogo e o Python no aparelho. Os pacotes grandes do Mundo 7 (pandas) ficam guardados depois da primeira vez que você os usar com internet.

**No iPhone (Safari):** botão Compartilhar → *Adicionar à Tela de Início*.

O progresso fica salvo no navegador. Para ter **o mesmo save no celular e no PC**, abra ⚙️ Configurações → ☁️, crie um token do GitHub só com a permissão `gist` (o link já vem pronto) e conecte nos dois aparelhos com o mesmo token: o save vai para um Gist secreto seu. Sem internet, use ⚙️ → Exportar/Importar save.

## Como o código está organizado

| Pasta | O que tem |
|---|---|
| `src/python/game/` | **O runtime em Python**: `world.py` (entregador e grade), `tracer.py` (passo a passo e "Carrossel Infinito"), `seals.py` (Selos de Licença via `ast`), `errors.py` (tradutor de erros), `testing.py` (Pip, o testador), `runtime.py` (junta tudo) |
| `src/python/` | `worker.ts` (o Python roda fora da tela, num Web Worker) e `bridge.ts` (timeout de 8 s que reinicia o worker travado) |
| `src/engine/` | Cena 3D com Three.js: modelos de primitivas e animação da fila de ações |
| `src/editor/` | Editor CodeMirror 6 e a barra de símbolos do celular |
| `src/ui/` | Tela de Missão (console, variáveis, testes, passo a passo) |
| `src/state/` | Save no `localStorage`, com versão e migração; `cloud.ts` + `merge.ts` sincronizam com um Gist |
| `src/pwa.ts` + `scripts/build-sw.mjs` | App instalável: registra o service worker gerado no build (lista de arquivos para jogar offline) e o botão 📲 Instalar |
| `content/` | Conteúdo do jogo em JSON: missões, cenas, traduções de erro |
| `scripts/` | Testes do runtime, validador de conteúdo e teste no navegador |

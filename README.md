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

Roda 3 coisas: checagem de tipos do TypeScript, 104 testes do runtime Python e o validador de conteúdo (seção 13 do GDD).

Teste no navegador (desktop + Android emulado), com o jogo já compilado:

```powershell
npm run build
npx vite preview --port 4173
```

E, em outro PowerShell: `npm run test:e2e` (precisa do Playwright: `npx playwright install chromium`).

## Como o código está organizado

| Pasta | O que tem |
|---|---|
| `src/python/game/` | **O runtime em Python**: `world.py` (entregador e grade), `tracer.py` (passo a passo e "Carrossel Infinito"), `seals.py` (Selos de Licença via `ast`), `errors.py` (tradutor de erros), `testing.py` (Pip, o testador), `runtime.py` (junta tudo) |
| `src/python/` | `worker.ts` (o Python roda fora da tela, num Web Worker) e `bridge.ts` (timeout de 8 s que reinicia o worker travado) |
| `src/engine/` | Cena 3D com Three.js: modelos de primitivas e animação da fila de ações |
| `src/editor/` | Editor CodeMirror 6 e a barra de símbolos do celular |
| `src/ui/` | Tela de Missão (console, variáveis, testes, passo a passo) |
| `src/state/` | Save no `localStorage`, com versão e migração |
| `content/` | Conteúdo do jogo em JSON: missões, cenas, traduções de erro |
| `scripts/` | Testes do runtime, validador de conteúdo e teste no navegador |

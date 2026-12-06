// Teste de ponta a ponta no navegador (Chromium + Playwright), desktop e celular Android emulado.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function session(label, contextOpts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(contextOpts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  const page = await ctx.newPage();
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  // 0. Mapa da Trama: planetas, card do problema, mundo bloqueado, viagem com "Pular"
  await page.goto(URL_);
  await page.waitForSelector(".planet-label");
  ok(`[${label}] mapa mostra os 11 mundos`, (await page.locator(".planet-label").count()) === 11);
  ok(`[${label}] só o Mundo 0 está liberado`, (await page.locator(".planet-label.locked").count()) === 10);
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-mapa.png` });
  await page.click('.planet-label[data-world="3"]');
  const locked = await page.textContent(".planet-card");
  ok(`[${label}] mundo bloqueado mostra o problema e o cadeado`, locked.includes("Problema") && locked.includes("Desconectado") && (await page.locator(".travel-btn").count()) === 0, locked);
  await page.click(".card-close");
  await page.click('.planet-label[data-world="0"]');
  ok(`[${label}] Mundo 0 tem botão Viajar`, (await page.locator(".travel-btn").count()) === 1);
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-card.png` });
  await page.click(".travel-btn");
  await page.waitForTimeout(1200);
  ok(`[${label}] cinemática começa (botão Pular visível)`, await page.isVisible(".skip-btn"));
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-viagem.png` });
  await page.click(".skip-btn");
  await page.waitForSelector(".mission-path .node", { timeout: 10000 });
  ok(`[${label}] viagem termina no mapa do Mundo 0`, await page.isVisible(".back-btn"));
  await page.click(".back-btn");
  await page.waitForSelector(".planet-label");
  ok(`[${label}] botão Trama volta ao mapa estelar`, (await page.locator(".mission-path").count()) === 0);

  // daqui para frente: a oficina do motor aberta direto
  await page.goto(URL_ + "?m=F1-SANDBOX");
  await page.waitForSelector(".py-status.ok", { timeout: 60000 });
  await page.evaluate(() => window.__game.go("create")); // pula o briefing: a oficina testa o motor
  ok(`[${label}] Python carregou`, true);

  const tab = async (t) => { if (mobile) await page.click(`.mobile-tabs [data-tab="${t}"]`); };
  const run = async (code, btn = "run") => {
    await tab("code");
    await page.evaluate((c) => window.__game.setCode(c), code);
    await page.click(`.tools-main .btn:has-text("${btn === "run" ? "Rodar" : btn === "test" ? "Testar" : "Passo"}")`);
  };
  const waitIdle = () => page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary").disabled, null, { timeout: 30000 });

  // 1. courier.walk(3) anima
  await run("courier.walk(3)");
  await page.waitForTimeout(300);
  const lit = await page.locator(".cm-run-line").count();
  ok(`[${label}] linha acende durante a animação`, lit === 1);
  await waitIdle();
  ok(`[${label}] combustível = 3`, (await page.textContent(".pills .pill")).includes("3"));
  if (SHOTS) { await tab("scene"); await page.screenshot({ path: `${SHOTS}/${label}-walk.png` }); }

  // 2. loop infinito
  const t0 = Date.now();
  await run("x = 0\nwhile True:\n    x = x + 1");
  await waitIdle();
  await tab("console");
  ok(`[${label}] loop infinito vira Carrossel Infinito`, (await page.textContent(".console")).includes("Carrossel Infinito"));
  ok(`[${label}] sem travar (${Date.now() - t0} ms)`, Date.now() - t0 < 9000);

  // 2b. laço dentro de uma função embutida (o rastreador não vê linhas): o timeout duro de 8 s mata e recria o worker
  const t1 = Date.now();
  await run("total = sum(range(10 ** 10))");
  await waitIdle();
  await tab("console");
  ok(`[${label}] timeout duro reinicia o Python (${Date.now() - t1} ms)`, (await page.textContent(".console")).includes("freio de mão") && Date.now() - t1 < 15000);
  await page.waitForSelector(".py-status.ok", { timeout: 60000 });
  await run('print("voltei")');
  await waitIdle();
  await tab("console");
  ok(`[${label}] Python funciona depois do reinício`, (await page.textContent(".console")).includes("voltei"));

  // 3. erro de aspas traduzido
  await run('print("Olá, Trama!)');
  await waitIdle();
  await tab("console");
  const cons = await page.textContent(".console");
  ok(`[${label}] erro de aspas traduzido`, cons.includes("abriu as aspas") && cons.includes("Linha 1"), cons);
  ok(`[${label}] linha do erro marcada no editor`, (await page.locator(".cm-error-line").count()) === 1);
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-erro.png` });

  // 4. input() pede resposta no console
  await run('nome = input("Seu nome: ")\nprint(f"Olá, {nome}!")');
  await page.waitForSelector(".console-input", { timeout: 15000 });
  await page.fill(".console-input", "Thiago");
  await page.press(".console-input", "Enter");
  await waitIdle();
  ok(`[${label}] input() funciona`, (await page.textContent(".console")).includes("Olá, Thiago!"));

  // 5. passo a passo com variáveis
  await run('x = "A"\nx = "B"\nprint(x)', "step");
  await page.waitForSelector(".tools-step:not([hidden])");
  if (mobile) await tab("console");
  await page.click('.tools-step .btn:has-text("Próximo")');
  await page.waitForTimeout(150);
  const vars = await page.textContent(".vars");
  ok(`[${label}] painel de variáveis no passo 2 mostra 'A'`, vars.includes("'A'"), vars);
  await page.click('.tools-step .btn:has-text("Fim")');
  await page.waitForTimeout(150);
  ok(`[${label}] fim do passo a passo mostra a saída`, (await page.textContent(".console")).includes("B"));
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-passo.png` });
  await page.click('.tools-step .btn:has-text("Sair")');

  // 6. testes da missão com a solução completa
  const sol = 'courier.walk(3)\ncourier.turn("left")\ncourier.walk(1)\ncourier.pick_up()\ncourier.turn("right")\ncourier.walk(3)\ncourier.turn("right")\ncourier.walk(2)\ncourier.deliver()\n';
  await page.evaluate(() => { window.__game.setSpeed(4); });
  await run(sol, "test");
  await waitIdle();
  await tab("console");
  ok(`[${label}] testes dão 3 estrelas`, (await page.textContent(".tests .big-stars")).trim() === "⭐⭐⭐");
  if (SHOTS) { await page.screenshot({ path: `${SHOTS}/${label}-testes.png` }); await tab("scene"); await page.screenshot({ path: `${SHOTS}/${label}-entregue.png` }); }

  // 7. save: o código continua lá depois de recarregar
  await page.reload();
  await page.waitForSelector(".cm-content");
  ok(`[${label}] save mantém o código`, (await page.evaluate(() => window.__game.getCode())).includes("courier.deliver()"));

  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await session("desktop", { viewport: { width: 1366, height: 800 }, deviceScaleFactor: 1 }, false);
await session("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nTudo certo!");
process.exit(fail ? 1 : 0);

// 🎮 Modo jogo (protótipo, ?ui=jogo) no navegador, no desktop e no Android emulado.
// Confere: a cena ocupa a tela inteira; erro acende o alerta e chama o monstro; a missão, o código e o console são janelinhas que abrem quando a etapa pede;
// a doca abre e fecha as janelas; dá para arrastar no computador; o botão 🗂️/🎮 troca de modo sem perder o progresso.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-gameui.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const KEY = "correio-da-trama/save";
const BEFORE = ["L0-1", "L0-2", "W0-01", "W0-02", "W0-03", "W0-04", "W0-05"];

let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function journey(label, opts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(opts);
  // começa no clássico (para preparar o save pela lista); depois o ?ui=jogo liga o modo jogo e o teste troca de modo
  await ctx.addInitScript(() => { if (!localStorage.getItem("correio-da-trama/ui")) localStorage.setItem("correio-da-trama/ui", "classico"); });
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-jogo-${n}.png` }); };
  const open = (w) => page.evaluate((k) => document.querySelector(`.pane[data-win="${k}"]`)?.classList.contains("open"), w);
  const idle = () => page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary")?.disabled, null, { timeout: 60000 });

  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  await page.evaluate(([k, ids]) => {
    const s = JSON.parse(localStorage.getItem(k));
    for (const id of ids) { s.stars[id] = 3; s.rewarded[id] = 3; }
    s.appearance = { name: "Thiago", uniformColor: "teal", hasCap: true, height: 1.75 };
    localStorage.setItem(k, JSON.stringify(s));
  }, [KEY, BEFORE]);

  // 1) entra na missão já no modo jogo
  await page.goto(URL_ + "?ui=jogo&m=W0-05b");
  await page.waitForSelector(".mission.game-ui .say .tw");
  ok(`[${label}] modo jogo liga com ?ui=jogo e não tem as 4 abas`, (await page.locator(".mobile-tabs").count()) === 0);
  const sceneBox = await page.locator(".pane-scene canvas").boundingBox();
  const vp = page.viewportSize();
  ok(`[${label}] a cena ocupa a tela inteira`, sceneBox && sceneBox.width >= vp.width - 2 && sceneBox.height >= vp.height * 0.9, JSON.stringify(sceneBox));
  ok(`[${label}] no briefing abre só a janela da missão`, (await open("lesson")) && !(await open("code")) && !(await open("console")));
  await page.waitForTimeout(800);
  await shot("1-briefing");

  // 2) etapa de escrever código: a janela do código abre sozinha
  await page.evaluate(() => window.__game.go("create"));
  await page.waitForTimeout(300);
  ok(`[${label}] na etapa Criar a janela do código abre sozinha`, await open("code"));
  if (mobile) ok(`[${label}] no celular é uma gaveta por vez`, !(await open("lesson")));
  else ok(`[${label}] no computador a missão continua aberta ao lado`, await open("lesson"));
  ok(`[${label}] Rodar e Testar ficam dentro da janela do código`, (await page.locator('.pane-code .tools-main .btn:has-text("Rodar")').count()) === 1);
  await page.waitForFunction(() => document.querySelector(".py-status")?.classList.contains("ok"), null, { timeout: 60000 });
  await shot("2-codigo");

  // 2b) erro: luz vermelha de alerta e o monstro do erro (Nome Fantasma) aparece ao lado do entregador
  await page.evaluate(() => window.__game.setCode('print(nome_errado)\n'));
  await page.click('.tools-main .btn:has-text("Rodar")');
  await idle();
  await page.waitForTimeout(700);
  ok(`[${label}] erro acende a luz vermelha de alerta`, (await page.locator(".scene-alert").count()) === 1);
  ok(`[${label}] o monstro do erro aparece na cena (NameError)`, (await page.evaluate(() => window.__game.monster())) === "NameError");
  await shot("2b-monstro");
  if (mobile) { ok(`[${label}] (celular) o erro abre a gaveta do console`, await open("console")); await page.click('.game-dock [data-win="code"]'); }

  // 3) rodar: a cena anda; a saída aparece no console (e o monstro é vencido)
  await page.evaluate(() => window.__game.setCode('thiago.uniform_color = "orange"\npardal.color = "gold"\npardal.name = "Bem-te-vi"\nthiago.walk(2)\nprint(pardal.name)\n'));
  await page.click('.tools-main .btn:has-text("Rodar")');
  if (mobile) {
    await page.waitForFunction(() => !document.querySelector(".pane.win.open"), null, { timeout: 15000 }).catch(() => {});
    await page.waitForTimeout(700);
    await shot("3-cena-tela-cheia");
  }
  await idle();
  await page.waitForTimeout(400);
  if (mobile) ok(`[${label}] depois da animação a gaveta do código volta`, await open("code"));
  else ok(`[${label}] com print, o console abre sozinho`, (await open("console")) && (await page.textContent(".console")).includes("Bem-te-vi"));
  ok(`[${label}] consertou: o monstro some e o alerta apaga`, (await page.evaluate(() => window.__game.monster())) === null && (await page.locator(".scene-alert").count()) === 0);
  ok(`[${label}] o Pip fala por cima da cena`, await page.isVisible(".pip-float"));
  await shot("4-rodou");

  // 4) testar: abre o console na aba Testes
  await page.click('.tools-main .btn:has-text("Testar")');
  await page.waitForSelector(".tests-continue", { timeout: 30000 });
  ok(`[${label}] Testar abre o console com os testes`, (await open("console")) && (await page.isVisible(".tests")));
  await shot("5-testes");

  // 5) doca: fecha e abre janelas
  await page.click('.game-dock [data-win="console"]');
  ok(`[${label}] a doca fecha a janela`, !(await open("console")));
  if (await open("lesson")) await page.click('.game-dock [data-win="lesson"]'); // no computador ela já estava aberta
  ok(`[${label}] a missão está fechada antes do clique`, !(await open("lesson")));
  await page.click('.game-dock [data-win="lesson"]');
  ok(`[${label}] a doca abre a janela da missão`, await open("lesson"));
  if (mobile) ok(`[${label}] (celular) abrir a missão fecha o código`, !(await open("code")));

  // 6) arrastar (computador)
  if (!mobile) {
    const head = page.locator('.pane[data-win="lesson"] .win-head');
    const b0 = await head.boundingBox();
    await page.mouse.move(b0.x + 60, b0.y + 12);
    await page.mouse.down();
    await page.mouse.move(b0.x + 260, b0.y + 160, { steps: 8 });
    await page.mouse.up();
    const b1 = await head.boundingBox();
    ok(`[${label}] dá para arrastar a janela pelo título`, Math.abs(b1.x - b0.x - 200) < 4 && Math.abs(b1.y - b0.y - 148) < 4, JSON.stringify([b0, b1]));
    await page.click('.pane[data-win="lesson"] .win-min');
    ok(`[${label}] o botão — minimiza a janela`, !(await open("lesson")));
    await shot("6-arrastou");
  }

  // 7) trocar de modo: 🗂️ volta ao clássico (o progresso continua), 🎮 volta ao jogo
  await page.click(".ui-toggle");
  await page.waitForSelector(".mission:not(.game-ui) .flow-steps li", { state: "attached" });
  ok(`[${label}] 🗂️ volta para o modo clássico`, (await page.locator(".mission.game-ui").count()) === 0 && (await page.locator(".mobile-tabs").count()) === 1);
  const prog = await page.evaluate((k) => JSON.parse(localStorage.getItem(k)).progress["W0-05b"]?.step, KEY);
  ok(`[${label}] o progresso da missão continua salvo`, prog === "create", prog);
  await page.click(".ui-toggle");
  await page.waitForSelector(".mission.game-ui");
  ok(`[${label}] 🎮 liga o modo jogo de novo e fica lembrado`, (await page.evaluate(() => localStorage.getItem("correio-da-trama/ui"))) === "jogo");
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nModo jogo funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

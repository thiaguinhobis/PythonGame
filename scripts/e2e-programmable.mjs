// 🪪 Mundo Programável (MUNDO_PROGRAMAVEL.md) no navegador, no desktop e no Android emulado.
// Confere: {me} vira o nome do jogador; atributos ao vivo mudam a cena e ficam salvos; método ainda não ensinado dá 🔒;
// autocompletar e Manual mostram só o que foi liberado; a Oficina do Pardal abre depois da W0-05b e os desafios da parede funcionam.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-programmable.mjs [url] [pasta-de-screenshots]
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
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-mp-${n}.png` }); };
  const tab = async (t) => { if (mobile) await page.click(`.mobile-tabs [data-tab="${t}"]`); };
  const getSave = () => page.evaluate((k) => JSON.parse(localStorage.getItem(k)), KEY);
  const setSave = (fn) => page.evaluate(([k, f]) => { const s = JSON.parse(localStorage.getItem(k)); new Function("s", f)(s); localStorage.setItem(k, JSON.stringify(s)); }, [KEY, fn]);
  const idle = () => page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary")?.disabled, null, { timeout: 60000 });

  // jogador que já fez até a W0-05, com o nome "Thiago Luz" no crachá → thiago_luz no código
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  await setSave(`for (const id of ${JSON.stringify(BEFORE)}) { s.stars[id] = 3; s.rewarded[id] = 3; } s.appearance = { name: "Thiago Luz", uniformColor: "teal", hasCap: true, height: 1.75 };`);
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] a W0-05b é a próxima missão`, (await page.getAttribute(".mission-path .node.current", "data-mission")) === "W0-05b");
  ok(`[${label}] a Oficina aparece trancada antes da W0-05b`, (await page.locator(".workshop-btn[disabled]").count()) === 1);

  // 1) a missão fala com o nome do jogador
  await page.goto(URL_ + "?m=W0-05b");
  await page.waitForSelector(".say .tw");
  await page.evaluate(() => window.__game.go("lesson"));
  await tab("lesson");
  await page.waitForTimeout(300);
  const lessonText = await page.textContent("body");
  ok(`[${label}] {me} vira thiago_luz no texto da missão`, lessonText.includes("thiago_luz") && !lessonText.includes("{me}"));

  // 2) cadeado: jump só na W2-08
  await page.evaluate(() => window.__game.go("create"));
  await tab("code");
  await page.evaluate(() => window.__game.setCode("thiago_luz.jump()\n"));
  await page.click('.tools-main .btn:has-text("Rodar")');
  await page.waitForSelector(".pip-error", { state: "attached" });
  const locked = await page.textContent(".pip-error");
  ok(`[${label}] método ainda não ensinado dá 🔒 e diz a missão`, locked.includes("🔒") && locked.includes("W2-08"), locked);
  await idle();

  // 3) autocompletar do registro: mostra o liberado, esconde o trancado
  await tab("code");
  await page.evaluate(() => window.__game.setCode(""));
  await page.click(".cm-content");
  await page.keyboard.type("thiago_luz.", { delay: 20 });
  await page.waitForSelector(".cm-tooltip-autocomplete", { timeout: 5000 }).catch(() => {});
  const labels = await page.$$eval(".cm-tooltip-autocomplete .cm-completionLabel", (els) => els.map((e) => e.textContent));
  ok(`[${label}] autocompletar mostra uniform_color e walk`, labels.includes("uniform_color") && labels.includes("walk"), JSON.stringify(labels));
  ok(`[${label}] autocompletar esconde jump (🔒 até a W2-08)`, !labels.includes("jump"), JSON.stringify(labels));
  await shot("autocompletar");
  await page.keyboard.press("Escape");

  // 4) atributos ao vivo: a cena muda e fica salvo; testes "state" dão as estrelas
  const code = 'thiago_luz.uniform_color = "orange"\npardal.color = "gold"\npardal.name = "Bem-te-vi"\nprint(pardal.name)\n';
  await page.evaluate((c) => window.__game.setCode(c), code);
  await page.click('.tools-main .btn:has-text("Rodar")');
  await idle();
  // o save é gravado 0,4 s depois (debounce)
  await page.waitForFunction((k) => JSON.parse(localStorage.getItem(k)).ship?.color === "gold", KEY, { timeout: 15000 }).catch(() => {});
  let s = await getSave();
  ok(`[${label}] uniform_color ao vivo fica salvo na aparência`, s.appearance.uniformColor === "orange", JSON.stringify(s.appearance));
  ok(`[${label}] pardal.color e pardal.name ficam salvos na nave`, s.ship?.color === "gold" && s.ship?.name === "Bem-te-vi", JSON.stringify(s.ship));
  await tab("scene");
  await page.waitForTimeout(500);
  await shot("cena-ao-vivo");
  await tab("code");
  await page.click('.tools-main .btn:has-text("Testar")');
  await page.waitForSelector(".tests-continue", { timeout: 30000 });
  s = await getSave();
  ok(`[${label}] W0-05b: a etapa Criar passa com os testes "state"`, (await page.textContent(".tests")).includes("deu nome para a nave"));
  await setSave(`s.stars["W0-05b"] = 3; s.rewarded["W0-05b"] = 3;`);

  // 5) Manual gerado do registro
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] depois da W0-05b a Oficina libera`, (await page.locator(".workshop-btn:not([disabled])").count()) === 1);
  await page.click(".manual-btn");
  await page.waitForSelector(".manual-list");
  const manual = await page.textContent(".manual-list");
  ok(`[${label}] Manual tem a página automática do personagem e da nave`, manual.includes("thiago_luz") && manual.includes("Pardal, a nave"), manual.slice(0, 300));
  await page.click('.manual-item:has-text("thiago_luz")');
  const pageText = await page.textContent(".manual-page");
  ok(`[${label}] página automática lista só o liberado`, pageText.includes("uniform_color") && !pageText.includes("jump()"), pageText.slice(0, 300));
  await shot("manual");
  await page.click(".modal-close");

  // 6) Oficina do Pardal: modo livre + desafio da parede
  await page.click(".workshop-btn");
  await page.waitForSelector(".ws-challenges li");
  ok(`[${label}] Oficina abre com desafios da parede`, (await page.locator(".ws-challenges li[data-challenge]").count()) >= 4);
  ok(`[${label}] desafio de loop ainda não aparece (precisa da W3-04)`, (await page.locator('[data-challenge="danca"]').count()) === 0);
  const tipsBefore = (await getSave()).tips;
  await page.waitForFunction(() => document.querySelector(".py-status")?.classList.contains("ok"), null, { timeout: 60000 });
  await page.evaluate(() => window.__game.setCode('pardal.color = "gold"\nprint(pardal.color)\n'));
  await page.click(".ws-run");
  await page.waitForSelector('.ws-challenges [data-challenge="pintura"].done', { timeout: 30000 });
  s = await getSave();
  ok(`[${label}] desafio cumprido vira ✅, rende 🪙 e fica salvo`, s.workshop?.done?.includes("pintura") && s.tips === tipsBefore + 5, JSON.stringify(s.workshop));
  ok(`[${label}] console da Oficina mostra a saída`, (await page.textContent(".ws-console")).includes("gold"));
  await page.evaluate(() => window.__game.setCode("thiago_luz.walk(1)\nthiago_luz.say('oi')\n"));
  await page.click(".ws-run");
  await page.waitForSelector(".ws-console .pip-error");
  ok(`[${label}] Oficina respeita os cadeados (say só na W4-01)`, (await page.textContent(".ws-console")).includes("W4-01"));
  await page.evaluate(() => window.__game.setCode('pardal.color = "blue"\nthiago_luz.has_cap = False\nthiago_luz.walk(2)\n'));
  await page.click(".ws-run");
  await page.waitForFunction(() => !window.__game.busy());
  await page.waitForTimeout(400);
  await shot("oficina");
  const reload = await getSave();
  ok(`[${label}] código da Oficina fica salvo`, String(reload.codes?.OFICINA ?? "").includes("pardal.color"));
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nMundo Programável funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

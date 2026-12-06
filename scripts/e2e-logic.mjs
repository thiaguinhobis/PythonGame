// 🧠 Oficina de Lógica (F10) no navegador, no desktop e no Android emulado.
// Confere: o caminho do Mundo 0 começa pela Oficina; quem já fez a W0-01 (save antigo) continua jogando;
// cada tipo de quebra-cabeça explica o erro (sem dar a resposta), mostra a dica e só libera o "Próximo" depois do acerto;
// as estrelas vêm das tentativas (⭐⭐⭐ sem erro, ⭐⭐ até 3 erros); console sem erros.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-logic.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { solvePuzzle } from "./lib/puzzles.mjs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const KEY = "correio-da-trama/save";
const LOGIC = ["L0-1", "L0-2", "L0-3", "L0-4"].map((id) => JSON.parse(readFileSync(`content/missions/W0/${id}.json`, "utf8")));

let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

/** Uma tentativa errada de propósito, do jeito de cada tipo. Devolve o texto do retorno. */
async function wrongTry(page, p) {
  if (p.kind === "order") {
    const d = p.distractors[0].text;
    await page.evaluate((t) => [...document.querySelectorAll(".pz-pool .pz-piece")].find((b) => b.textContent === t).click(), d);
    await page.click(".pz-check");
    await page.waitForSelector(".pz-feedback.bad");
    const txt = await page.textContent(".pz-feedback");
    await page.evaluate((t) => [...document.querySelectorAll(".pz-seq .pz-piece")].find((b) => b.textContent === t).click(), d); // devolve a peça
    return txt;
  }
  if (p.kind === "table") {
    const first = p.rows.flat().find((c) => typeof c === "object");
    await page.locator(".pz-cell").first().selectOption(first.options.find((o) => o !== first.answer));
    await page.click(".pz-check");
  } else {
    const wrong = p.choices.find((c) => c !== p.answer);
    await page.evaluate((a) => [...document.querySelectorAll(".pz-choice .btn.choice")].find((b) => b.textContent === a).click(), wrong);
  }
  await page.waitForSelector(".pz-feedback.bad");
  return page.textContent(".pz-feedback");
}

async function journey(label, opts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(opts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  const page = await ctx.newPage();
  page.setDefaultTimeout(20000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-logic-${n}.png`, fullPage: false }); };
  const tab = async (t) => { if (mobile) await page.click(`.mobile-tabs [data-tab="${t}"]`); };

  // 1) jogador novo: o caminho começa pela Oficina de Lógica
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] jogador novo: a 1ª missão liberada é a Oficina de Lógica 1`, (await page.getAttribute(".mission-path .node.current", "data-mission")) === "L0-1");
  ok(`[${label}] a W0-01 espera a Oficina (fica trancada)`, await page.locator('[data-mission="W0-01"].locked').count() === 1);
  ok(`[${label}] o ícone 🧠 marca as missões de lógica`, (await page.textContent('[data-mission="L0-1"] .node-icon')).includes("🧠"));
  await shot("caminho");

  // 2) save antigo (já fez a W0-01): continua jogando, e a Oficina aparece como próxima
  await page.evaluate((k) => { const s = JSON.parse(localStorage.getItem(k)); s.stars["W0-01"] = 3; s.rewarded["W0-01"] = 3; localStorage.setItem(k, JSON.stringify(s)); }, KEY);
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] save antigo: a W0-02 continua liberada`, await page.locator('[data-mission="W0-02"]:not(.locked)').count() === 1);
  ok(`[${label}] save antigo: a Oficina de Lógica 1 aparece como a próxima`, (await page.getAttribute(".mission-path .node.current", "data-mission")) === "L0-1");

  // 3) cada missão: erra uma vez de propósito, lê o retorno, resolve tudo, confere as estrelas
  for (const m of LOGIC) {
    await page.goto(URL_ + `?m=${m.id}`);
    await page.waitForSelector(".say .tw");
    await page.evaluate(() => window.__game.go("logic"));
    await tab("lesson");
    await page.waitForSelector(".puzzle");
    ok(`[${label}] ${m.id}: "Próximo/Continuar" começa travado`, await page.locator(".flow-foot .continue-btn[disabled]").count() === 1);
    const p0 = m.logic[0];
    const fb = await wrongTry(page, p0);
    const expectTxt = p0.kind === "order" ? p0.distractors[0].why_pt : p0.kind === "table" ? "não batem" : p0.wrong_pt[p0.choices.find((c) => c !== p0.answer)];
    ok(`[${label}] ${m.id} (${p0.kind}): o erro é explicado sem dar a resposta`, fb.includes(expectTxt.slice(0, 30)), fb);
    if (p0.hint_pt) ok(`[${label}] ${m.id}: depois do erro aparece a dica`, fb.includes(p0.hint_pt.slice(0, 25)), fb);
    await shot(`${m.id}-erro`);
    for (let i = 0; i < m.logic.length; i++) {
      await solvePuzzle(page, m.logic[i]);
      await page.waitForSelector(".puzzle.solved");
      const explain = await page.textContent(".pz-feedback.ok");
      if (!explain.includes(m.logic[i].explain_pt.slice(0, 30))) ok(`[${label}] ${m.id} quebra-cabeça ${i + 1}: mostra a explicação`, false, explain);
      if (i === 1 || m.logic[i].kind === "flow") await shot(`${m.id}-${i + 1}-${m.logic[i].kind}`);
      if (i < m.logic.length - 1) await page.click(".flow-foot .pz-next:not([disabled])");
    }
    const stars = JSON.parse(await page.evaluate((k) => localStorage.getItem(k), KEY)).stars[m.id];
    ok(`[${label}] ${m.id}: 1 erro = ⭐⭐ (as estrelas vêm das tentativas)`, stars === 2, String(stars));
    await page.click(".flow-foot .continue-btn:not([disabled])");
    await page.waitForFunction(() => window.__game.step() === "deliver");
    ok(`[${label}] ${m.id}: entrega com as recompensas`, (await page.textContent(".deliver")).includes("⭐⭐"));
  }

  // 4) jogar de novo sem errar sobe para ⭐⭐⭐
  const m = LOGIC[0];
  await page.goto(URL_ + `?m=${m.id}`);
  await page.waitForSelector(".say .tw");
  await page.evaluate(() => window.__game.go("logic"));
  await tab("lesson");
  for (let i = 0; i < m.logic.length; i++) {
    await solvePuzzle(page, m.logic[i]);
    await page.waitForSelector(".puzzle.solved");
    if (i < m.logic.length - 1) await page.click(".flow-foot .pz-next:not([disabled])");
  }
  const stars = JSON.parse(await page.evaluate((k) => localStorage.getItem(k), KEY)).stars[m.id];
  ok(`[${label}] ${m.id} de novo sem errar: ⭐⭐⭐`, stars === 3, String(stars));
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nOficina de Lógica funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

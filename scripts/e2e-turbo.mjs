// ⚡ Ronda Turbo (Desafio do Dia em 1 a 3 min) no navegador, no desktop e no Android emulado.
// Save de quem terminou os Mundos 0 a 3 e já esbarrou muito no NameError. Confere: o atalho no Desafio do Dia;
// a ronda tem Caça ao Bug, Monta-blocos e Duelo do Zeno; o primeiro bug é um NameError (ponto fraco);
// acertar e errar mostram a explicação; o fim vale o Desafio do Dia (sequência + gorjeta); console sem erros.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-turbo.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
import { readdirSync, readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

const pad = (n) => String(n).padStart(2, "0");
const d = new Date();
const TODAY = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const MS = ["W0", "W1", "W2", "W3"].flatMap((w) => readdirSync(`content/missions/${w}`).map((f) => JSON.parse(readFileSync(`content/missions/${w}/${f}`, "utf8"))));
const concepts = [...new Set(MS.flatMap((m) => m.concepts ?? []))];
const SAVE = {
  version: 3, codes: {}, seals: [...new Set(["badge", ...MS.flatMap((m) => m.seals_required ?? [])])], tips: 100, xp: 900, rank: "Entregador",
  unlockedWorlds: [0, 1, 2, 3, 4], stars: Object.fromEntries(MS.map((m) => [m.id, 3])), rewarded: Object.fromEntries(MS.map((m) => [m.id, 3])),
  progress: {}, manual: [], appearance: { name: "Thiago" },
  mastery: Object.fromEntries(concepts.map((c) => [c, { score: 60, box: 1, due: TODAY, seen: 1, last: TODAY }])),
  daily: { last: null, streak: 0, best: 0, offWeeks: [], history: {} },
  stats: { seconds: 3720, runs: 40, defeated: {}, met: { NameError: 9, TypeError: 2 } },
};

async function session(label, opts) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(opts);
  await ctx.addInitScript((s) => {
    if (!localStorage.getItem("correio-da-trama/save")) localStorage.setItem("correio-da-trama/save", s);
    localStorage.setItem("correio-da-trama/ui", "classico");
  }, JSON.stringify(SAVE));
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-turbo-${n}.png` }); };

  // atalho no Desafio do Dia
  await page.goto(URL_ + "?d=1");
  await page.waitForSelector(".turbo-btn");
  ok(`[${label}] o Desafio do Dia oferece a Ronda Turbo`, (await page.textContent(".turbo-btn")).includes("Ronda Turbo"));
  await page.click(".turbo-btn");
  await page.waitForSelector(".turbo-start");
  ok(`[${label}] a introdução avisa que vale o Desafio do Dia`, (await page.textContent(".daily-body")).includes("sequência"));
  ok(`[${label}] a ronda tem 5 desafios`, (await page.evaluate(() => window.__game.count())) === 5);
  await shot("0-intro");
  await page.click(".turbo-start");

  const kinds = [];
  for (let k = 0; k < 5; k++) {
    const it = await page.evaluate(() => window.__game.item());
    kinds.push(it.kind);
    const miss = k === 4; // o último erra de propósito
    if (it.kind === "bug") {
      if (k === 0) ok(`[${label}] o primeiro bug é um NameError (o erro que mais apareceu)`, ["bug-maiuscula", "bug-fstring-nome"].includes(it.id), it.id);
      await page.click(`.bug-line[data-line="${miss ? (it.bad === 0 ? 1 : 0) : it.bad}"]`);
      await page.waitForSelector(".bug-fixes:not([hidden])");
      if (k === 0) await shot("1-bug");
      await page.click(`.bug-fixes [data-fix="${it.right}"]`);
    } else if (it.kind === "zeno") {
      await page.waitForFunction(() => window.__game.item()?.answer, null, { timeout: 60000 });
      const ans = (await page.evaluate(() => window.__game.item())).answer;
      ok(`[${label}] o Zeno mostra 3 portais e a contagem de 30 s`, (await page.locator(".zeno-portal").count()) === 3 && (await page.isVisible(".zeno-bar")));
      await shot(`2-zeno-${k}`);
      const pick = miss ? (await page.$$eval(".zeno-portal", (bs) => bs.map((b) => b.dataset.portal))).find((p) => p !== ans) : ans;
      await page.click(`.zeno-portal[data-portal="${pick}"]`);
    } else {
      for (const t of miss ? [...it.tokens].reverse() : it.tokens) await page.locator(`.blocks-pool .chip[data-tok='${t.replaceAll("'", "\\'")}']`).first().click();
      ok(`[${label}] o Monta-blocos mostra a linha montada`, (await page.locator(".blocks-line .chip").count()) === it.tokens.length);
      await shot(`3-blocos-${k}`);
      await page.click(".blocks-check");
    }
    await page.waitForSelector(".daily-next");
    const fb = await page.textContent(".predict-feedback:not([hidden])");
    ok(`[${label}] item ${k + 1} (${it.kind}) ${miss ? "errado mostra 'Quase' ou 'Zeno ganhou'" : "certo mostra ✅"}`, miss ? /Quase|Zeno ganhou/.test(fb) : fb.includes("✅"), fb.slice(0, 160));
    await page.click(".daily-next");
  }
  ok(`[${label}] a ronda mistura os 3 minijogos`, ["bug", "zeno", "blocks"].every((x) => kinds.includes(x)), kinds.join(","));
  await page.waitForSelector(".turbo-summary");
  const sum = await page.textContent(".turbo-summary");
  ok(`[${label}] resultado 4/5 com tempo`, sum.includes("4/5") && sum.includes("⏱"), sum);
  ok(`[${label}] vale o Desafio do Dia: sequência 1 e gorjeta`, sum.includes("Sequência: 1") && sum.includes("🪙 +"), sum);
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem("correio-da-trama/save")));
  ok(`[${label}] o dia fica registrado no histórico`, saved.daily.history[Object.keys(saved.daily.history)[0]]?.right === 4);
  await shot("4-resultado");
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await session("desktop", { viewport: { width: 1280, height: 800 } });
await session("android", { ...devices["Pixel 7"] });
console.log(fail ? `\n${fail} falha(s)` : "\nRonda Turbo funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

// Desafio do Dia, Treino livre e Painel da Licença no navegador (desktop e Android emulado).
// Começa com um save de quem terminou o Mundo 0 e tem revisões vencidas hoje.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-daily.mjs [url] [pasta-de-screenshots]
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
const W0 = readdirSync("content/missions/W0").map((f) => JSON.parse(readFileSync(`content/missions/W0/${f}`, "utf8")));
const concepts = [...new Set(W0.flatMap((m) => m.concepts ?? []))];
const SAVE = {
  version: 3, codes: {}, seals: ["badge", "voice"], tips: 100, xp: 500, rank: "Entregador", unlockedWorlds: [0, 1],
  stars: Object.fromEntries(W0.map((m) => [m.id, 3])), rewarded: Object.fromEntries(W0.map((m) => [m.id, 3])),
  progress: { "W0-B": { step: "deliver", visited: [], mapDone: true, mapSkipped: false, revealed: [], hints: 0, phaseStars: [3, 3, 3] } },
  manual: [], appearance: {},
  mastery: Object.fromEntries(concepts.map((c, i) => [c, { score: 55 + (i % 4) * 5, box: 0, due: TODAY, seen: 0, last: TODAY }])),
  daily: { last: null, streak: 0, best: 0, offWeeks: [], history: {} },
  stats: { seconds: 3720, runs: 12, defeated: { SyntaxError: 2 } },
};

async function session(label, contextOpts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(contextOpts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  await ctx.addInitScript((s) => { if (!localStorage.getItem("correio-da-trama/save")) localStorage.setItem("correio-da-trama/save", s); }, JSON.stringify(SAVE));
  const page = await ctx.newPage();
  page.setDefaultTimeout(20000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-${n}.png` }); };

  // mapa estelar mostra o botão do desafio com as revisões vencidas
  await page.goto(URL_);
  await page.waitForSelector(".daily-btn");
  const btn = await page.textContent(".daily-btn");
  ok(`[${label}] botão do Desafio no mapa mostra as revisões vencidas (${btn.trim()})`, /\(\d+\)/.test(btn), btn);
  await page.click(".daily-btn");
  await page.waitForSelector(".daily-tag");
  const count = await page.evaluate(() => window.__game.count());
  ok(`[${label}] desafio tem 3 a 5 itens (${count})`, count >= 3 && count <= 5);
  const labels = [];
  const concepts = new Set();
  for (let i = 0; i < count; i++) {
    await page.waitForSelector(".daily-tag");
    const it = await page.evaluate(() => window.__game.item());
    labels.push(it.label);
    concepts.add(it.concept);
    if (it.kind === "predict") {
      await page.waitForSelector(".daily-card .btn.choice");
      const answer = await page.evaluate(() => window.__game.item().answer);
      // erra o primeiro de propósito (para ver o conceito voltar amanhã)
      // compara o texto inteiro do botão (a resposta "1" não pode casar com a opção "10")
      const choices = page.locator(".daily-card .btn.choice");
      const texts = (await choices.allTextContents()).map((t) => t.trim());
      const idx = i === 0 ? texts.findIndex((t) => t !== answer.trim()) : texts.indexOf(answer.trim());
      if (idx < 0) ok(`[${label}] item ${i + 1}: a resposta certa está entre as opções`, false, `${answer} / ${texts.join(" | ")}`);
      await choices.nth(Math.max(idx, 0)).click();
      await page.waitForSelector(".predict-feedback:not([hidden])");
      if (i === 0) await shot("prever");
    } else {
      await page.evaluate((c) => window.__game.setCode(c), i === 0 ? "print('errado')" : it.solution);
      await page.click('.daily-tools .btn:has-text("Testar")');
      if (i === 0) {
        await page.waitForSelector(".daily-out .test.bad");
        await page.click('.daily-tools .btn:has-text("Testar")');
        await page.waitForSelector(".give-up:not([hidden])");
        await page.click(".give-up");
      }
      await page.waitForSelector(".daily-next");
      if (i === 0 || i === 1) await shot(`codigo-${i}`);
    }
    await page.click(".daily-next");
  }
  ok(`[${label}] tem pacotes devolvidos, intercalado e eco do boss (${labels.join(", ")})`,
    labels.includes("returned") && labels.includes("interleaved") && labels.includes("echo"));
  await page.waitForSelector(".daily-summary");
  const sum = await page.textContent(".daily-summary");
  ok(`[${label}] resultado ${count - 1}/${count} com gorjeta do dia e sequência 🔥 1`, sum.includes(`${count - 1}/${count}`) && (sum.match(/📈|📉/g) ?? []).length === concepts.size && sum.includes("gorjeta do dia") && sum.includes("Sequência: 1"), sum);
  ok(`[${label}] o item errado volta amanhã`, sum.includes("📉"), sum);
  await shot("resultado");
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem("correio-da-trama/save")));
  ok(`[${label}] save: histórico do dia e gorjeta (${saved.tips} 🪙)`, saved.daily.history[saved.daily.last]?.total === count && saved.tips > 100);
  const moved = Object.values(saved.mastery).filter((m) => m.due > saved.daily.last).length;
  ok(`[${label}] revisão espaçada reagendou ${moved} conceito(s) (o desafio tinha ${concepts.size} diferentes)`, moved >= concepts.size);

  // Painel da Licença
  await page.click('.daily-summary .btn:has-text("Painel")');
  await page.waitForSelector(".panel-grid");
  const pcep = await page.textContent(".pcep-big");
  ok(`[${label}] Painel mostra a prontidão PCEP (${pcep})`, /\d+%/.test(pcep));
  ok(`[${label}] Painel mostra domínio do Mundo 0`, (await page.locator(".mastery-box .bar-row").count()) >= 20);
  ok(`[${label}] Painel mostra tempo e erros derrotados`, (await page.textContent(".panel-grid")).includes("1 h 2 min") && (await page.textContent(".panel-grid")).includes("SyntaxError: 2"));
  await shot("painel");
  await page.click(".modal-close");

  // voltar hoje: já fez; treino livre continua disponível
  await page.goto(URL_ + "?d=1");
  await page.waitForSelector(".train-btn");
  ok(`[${label}] desafio já feito hoje oferece o Treino livre`, (await page.textContent(".daily-body")).includes("já fez"));
  await page.click(".train-btn");
  await page.waitForSelector(".daily-tag");
  ok(`[${label}] treino livre abre itens`, (await page.textContent(".daily-tag")).length > 0 && (await page.textContent(".mission-title")).includes("Treino"));
  await page.click(".back-btn");
  await page.waitForSelector(".planet-label");

  // mundo: botões do desafio e do painel
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".world-actions .panel-btn");
  await page.click(".world-actions .panel-btn");
  ok(`[${label}] Painel abre pelo mapa do mundo`, await page.isVisible(".panel-grid"));
  await page.click(".modal-close");
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await session("desktop", { viewport: { width: 1366, height: 800 }, deviceScaleFactor: 1 }, false);
await session("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nDesafio do Dia e Painel ok nos dois aparelhos!");
process.exit(fail ? 1 : 0);

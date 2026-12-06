// F9: Quadro de Contratos no navegador, no desktop e no Android emulado.
// Confere os cadeados (cada fase abre depois do chefe certo), joga as 6 fases de C1 e C2 pela interface
// (briefing com "Na vaga real", aula, prever, criar com a solução de referência, entrega com explicação-modelo)
// e os retornos de quem erra: explicação faltando, teste fraco que deixa o bug passar.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-contracts.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
import { readdirSync, readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const load = (dir) => readdirSync(`content/missions/${dir}`).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`content/missions/${dir}/${f}`, "utf8")));
const CONTRACTS = load("C").sort((a, b) => a.id.localeCompare(b.id, "en", { numeric: true }));
const KEY = "correio-da-trama/save";

// save de quem terminou os mundos 0 até upTo-1 (mesmo formato do e2e-world)
function seedSave(upTo) {
  const before = Array.from({ length: upTo }, (_, w) => load(`W${w}`)).flat();
  const seals = new Set(["badge"]);
  for (const m of before) [...(m.seals_required ?? []), ...(m.unlocks_seals ?? [])].forEach((x) => seals.add(x));
  const far = "2099-01-01";
  return {
    version: 3, codes: {}, seals: [...seals], tips: 150, xp: 1000, rank: "Entregador", unlockedWorlds: Array.from({ length: upTo + 1 }, (_, i) => i),
    stars: Object.fromEntries(before.map((m) => [m.id, 3])), rewarded: Object.fromEntries(before.map((m) => [m.id, 3])),
    progress: Object.fromEntries(before.filter((m) => m.boss || m.parts).map((m) => [m.id, { step: "deliver", visited: [], mapDone: true, mapSkipped: false, revealed: [], hints: 0, phaseStars: (m.boss?.phases ?? m.parts).map(() => 3) }])),
    manual: [], appearance: { name: "Thiago" },
    mastery: Object.fromEntries(before.flatMap((m) => m.concepts ?? []).map((c) => [c, { score: 70, box: 2, due: far, seen: 1, last: far }])),
    daily: { last: null, streak: 0, best: 0, offWeeks: [], history: {} }, stats: { seconds: 0, runs: 0, defeated: {} },
  };
}

let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function journey(label, contextOpts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(contextOpts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  await ctx.addInitScript((s) => { if (!localStorage.getItem("correio-da-trama/save")) localStorage.setItem("correio-da-trama/save", s); }, JSON.stringify(seedSave(5)));
  const page = await ctx.newPage();
  page.setDefaultTimeout(20000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const tab = async (t) => { if (mobile) await page.click(`.mobile-tabs [data-tab="${t}"]`); };
  const cont = async () => { await tab("lesson"); await page.click(".flow-foot .continue-btn:not([disabled])"); };
  const step = () => page.evaluate(() => window.__game.step());
  const shot = async (name) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-${name}.png` }); };
  const phaseRow = (id) => page.locator(`.contract-phase[data-mission="${id}"]`);
  const test = async () => {
    await page.click('.tools-main .btn:has-text("Testar")');
    await page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary")?.disabled, null, { timeout: 30000 });
    await page.waitForSelector(".tests .test, .tests-continue, .tests li", { timeout: 30000 }).catch(() => {});
    const stars = await page.textContent(".tests .big-stars").catch(() => "");
    return { text: await page.textContent(".tests"), three: stars.trim() === "⭐⭐⭐" };
  };

  // 1) Mundos 0 a 4 vencidos: só C1-1 está aberta
  await page.goto(URL_ + "?w=4");
  await page.waitForSelector(".board-btn");
  ok(`[${label}] botão do Quadro avisa 1 contrato novo`, (await page.textContent(".board-btn")).includes("1 novo"));
  await page.click(".board-btn");
  await page.waitForSelector(".contract-list");
  ok(`[${label}] Quadro mostra os contratos C1 e C2 com 3 fases cada`, (await page.locator(".contract").count()) === 2 && (await page.locator(".contract-phase").count()) === 6);
  ok(`[${label}] C1-1 aberta depois do chefe do Mundo 4`, !(await phaseRow("C1-1").getAttribute("class")).includes("locked"));
  ok(`[${label}] C1-2 trancada até o chefe do Mundo 6`, (await phaseRow("C1-2").textContent()).includes("chefe do Mundo 6"));
  ok(`[${label}] C2-1 trancada até o chefe do Mundo 5`, (await phaseRow("C2-1").textContent()).includes("chefe do Mundo 5"));
  await shot("quadro");

  const play = async (m, { wrongFirst } = {}) => {
    await page.click(`.contract-phase[data-mission="${m.id}"] .contract-phase-btn`);
    await page.waitForSelector(".py-status.ok", { timeout: 60000 });
    await page.evaluate(() => window.__game.setSpeed(8));
    for (;;) {
      const s = await step();
      if (s === "briefing") {
        const job = await page.textContent(".job-box");
        ok(`[${label}] ${m.id}: briefing mostra "Na vaga real" (fase ${m.contract.phase} de 3)`, job.includes("Na vaga real") && job.includes(`fase ${m.contract.phase} de 3`), job);
        if (m.id === "C1-1") await shot("c1-1-briefing");
        await cont();
      } else if (s === "lesson") {
        for (let i = 0; i < m.lesson_cards.length; i++) {
          if (m.lesson_cards[i].example) {
            await page.click(".run-example");
            await page.waitForFunction(() => !document.querySelector(".card-out")?.textContent.includes("rodando"));
            const out = await page.textContent(".card-out");
            const want = m.lesson_cards[i].expect_output;
            if (want && !out.includes(want.split("\n")[0])) ok(`[${label}] ${m.id} cartão ${i + 1} roda o exemplo`, false, out);
          }
          if (i < m.lesson_cards.length - 1) await page.click(".flow-foot .continue-btn");
        }
        await cont();
      } else if (s === "predict") {
        for (let i = 0; i < m.predict.length; i++) {
          await page.locator(".btn.choice").filter({ hasText: m.predict[i].answer.split("\n")[0] }).first().click();
          await page.waitForSelector(".predict-feedback:not([hidden])");
          if (i < m.predict.length - 1) await page.click(".flow-foot .continue-btn");
        }
        await cont();
      } else if (s === "investigate") {
        await cont();
      } else if (s === "create") {
        await tab("code");
        if (wrongFirst) {
          await page.evaluate((c) => window.__game.setCode(c), wrongFirst.code);
          const t = await test();
          ok(`[${label}] ${m.id}: ${wrongFirst.why}`, t.text.includes(wrongFirst.expect) && !t.three, t.text.slice(0, 400));
          if (SHOTS && m.id === "C1-2") { await tab("console"); await shot("c1-2-teste-fraco"); await tab("code"); }
        }
        await page.evaluate((c) => window.__game.setCode(c), m.create.reference_solution);
        const t = await test();
        ok(`[${label}] ${m.id} criar: ⭐⭐⭐`, t.three, t.text.slice(0, 400));
        await page.click(".tests-continue");
      } else if (s === "deliver") {
        await tab("lesson");
        const txt = await page.textContent(".deliver");
        ok(`[${label}] ${m.id} entregue com 3 estrelas`, (await page.textContent(".deliver .big-stars")).trim() === "⭐⭐⭐", txt);
        if (m.contract.model_pt) {
          const model = await page.textContent(".model-box");
          ok(`[${label}] ${m.id}: entrega mostra a resposta-modelo para comparar`, model.includes(m.contract.model_pt.slice(0, 40)), model.slice(0, 120));
          if (m.id === "C1-1") await shot("c1-1-modelo");
        }
        // voltar leva de novo ao Quadro de Contratos
        await page.click('.topbar .back-btn');
        await page.waitForSelector(".contract-list");
        ok(`[${label}] ${m.id}: voltar reabre o Quadro com ⭐⭐⭐ na fase`, (await phaseRow(m.id).textContent()).includes("⭐⭐⭐"));
        return;
      } else throw new Error(`etapa inesperada ${s} em ${m.id}`);
    }
  };

  const byId = Object.fromEntries(CONTRACTS.map((m) => [m.id, m]));
  // C1-1: primeiro conserta o código mas esquece a explicação
  const noExplain = byId["C1-1"].create.reference_solution.split("\n").filter((l) => !l.startsWith("#")).join("\n");
  await play(byId["C1-1"], { wrongFirst: { code: noExplain, expect: "explicação", why: "código certo sem explicação escrita não leva 3 estrelas" } });

  // 2) agora com os Mundos 0 a 9 vencidos: as outras fases abrem
  const all = seedSave(10);
  await page.evaluate(([k, s]) => {
    const cur = JSON.parse(localStorage.getItem(k));
    s.stars = { ...s.stars, ...Object.fromEntries(Object.entries(cur.stars).filter(([id]) => id.startsWith("C"))) };
    localStorage.setItem(k, JSON.stringify(s));
  }, [KEY, all]);
  await page.goto(URL_ + "?w=9");
  await page.waitForSelector(".board-btn");
  ok(`[${label}] com os Mundos 5, 6 e 9 vencidos, o Quadro avisa contratos novos`, (await page.textContent(".board-btn")).includes("novo"));
  await page.click(".board-btn");
  await page.waitForSelector(".contract-list");
  ok(`[${label}] C1-3 trancada até terminar a C1-2`, (await phaseRow("C1-3").textContent()).includes("C1-2"));

  // C1-2: um teste só, que não prova nenhum bug
  const weak = byId["C1-2"].create.starter_code;
  await play(byId["C1-2"], { wrongFirst: { code: weak, expect: "passou nos seus", why: "teste fraco: a versão da GERA-9 passa e o Pip pede um caso novo" } });
  await play(byId["C1-3"]);
  await play(byId["C2-1"]);
  await play(byId["C2-2"]);
  await play(byId["C2-3"]);
  await shot("quadro-completo");
  ok(`[${label}] Quadro completo: 6 fases com ⭐⭐⭐`, (await page.locator(".contract-phase.done").count()) === 6);
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nContratos completos nos dois aparelhos!");
process.exit(fail ? 1 : 0);

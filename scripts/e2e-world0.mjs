// Jornada completa do Mundo 0 no navegador: joga W0-01 → W0-B clicando na interface de verdade,
// no desktop e no Android emulado. Em cada missão: briefing, aula (roda os exemplos), prever,
// investigar (passo a passo), modificar, Mapa 5Qs, criar (testa a solução de referência), entregar.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-world0.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
import { readdirSync, readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const DIR = "content/missions/W0";
const MISSIONS = readdirSync(DIR).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`${DIR}/${f}`, "utf8")))
  .sort((a, b) => a.id.localeCompare(b.id, "en", { numeric: true }));
let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function journey(label, contextOpts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(contextOpts);
  const page = await ctx.newPage();
  page.setDefaultTimeout(20000);
  page.on("dialog", (d) => d.accept());
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const tab = async (t) => { if (mobile) await page.click(`.mobile-tabs [data-tab="${t}"]`); };
  const cont = async () => { await tab("lesson"); await page.click(".flow-foot .continue-btn:not([disabled])"); };
  const step = () => page.evaluate(() => window.__game.step());
  const shot = async (name) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-${name}.png` }); };

  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] mapa do mundo mostra as 10 missões`, (await page.locator(".mission-path .node").count()) === MISSIONS.length);
  ok(`[${label}] só a W0-01 começa liberada`, (await page.locator(".mission-path .node:not(.locked)").count()) === 1);
  await shot("mundo");

  for (const m of MISSIONS) {
    // W0-07 exige o Selo da Voz: compra na lojinha da Tia Nanda
    if (m.id === "W0-07") {
      const lock = await page.textContent('[data-mission="W0-07"]');
      ok(`[${label}] W0-07 trancada até comprar o Selo da Voz`, lock.includes("Selo Voz"), lock);
      await page.click(".shop-btn");
      await page.click('.buy-btn[data-seal="voice"]');
      ok(`[${label}] comprou o Selo da Voz por 30 🪙`, (await page.textContent(".shop-item")).includes("Seu!"));
      await page.click(".modal-close");
    }
    if (m.id === "W0-B") {
      await page.click(".manual-btn");
      await page.fill(".manual-search", "float");
      const hits = await page.locator(".manual-item").count();
      ok(`[${label}] Manual com busca ("float" acha ${hits} páginas)`, hits >= 2);
      await page.click(".manual-item >> nth=0");
      ok(`[${label}] página do Manual abre`, await page.isVisible(".manual-page h3"));
      await page.click(".modal-close");
    }
    await page.click(`[data-mission="${m.id}"] .node-btn`);
    await page.waitForSelector(".py-status.ok", { timeout: 60000 });
    await page.evaluate(() => window.__game.setSpeed(8));
    const steps = await page.evaluate(() => window.__game.steps());
    const t0 = Date.now();

    for (;;) {
      const s = await step();
      if (s === "briefing") { await cont(); continue; }
      if (s === "lesson") {
        for (let i = 0; i < m.lesson_cards.length; i++) {
          const card = m.lesson_cards[i];
          if (card.example && card.runnable !== false) {
            await page.click(".run-example");
            await page.waitForFunction(() => !document.querySelector(".card-out")?.textContent.includes("rodando"));
            if (card.expect_output) {
              const out = await page.textContent(".card-out");
              if (!out.includes(card.expect_output.split("\n")[0])) ok(`[${label}] ${m.id} cartão ${i + 1} roda o exemplo`, false, out);
            }
          }
          if (m.id === "W0-01" && i === 3) await shot("w001-aula-erro");
          if (i < m.lesson_cards.length - 1) await page.click(".flow-foot .continue-btn");
        }
        await cont();
        continue;
      }
      if (s === "predict") {
        for (let i = 0; i < m.predict.length; i++) {
          const q = m.predict[i];
          await page.locator(".btn.choice").filter({ hasText: q.answer.split("\n")[0] }).first().click();
          await page.waitForSelector(".predict-feedback:not([hidden])");
          if (i < m.predict.length - 1) await page.click(".flow-foot .continue-btn");
        }
        await cont();
        continue;
      }
      if (s === "investigate") {
        await page.click('.flow-foot .btn:has-text("passo a passo")');
        await page.waitForSelector(".tools-step:not([hidden])");
        await page.click('.tools-step .btn:has-text("Fim")');
        await page.waitForTimeout(150);
        await page.click('.tools-step .btn:has-text("Sair")');
        await cont();
        continue;
      }
      if (s === "map") {
        const f = (m.create?.ritual ?? m.boss?.ritual).form;
        if (m.id === "W0-04") {
          // erra de propósito: o Seu Bento explica e a opção errada fica bloqueada
          await page.locator(".map-q .btn.choice").filter({ hasText: f.entrada.choices.find((c) => c !== f.entrada.answer) }).click();
          ok(`[${label}] Mapa 5Qs: resposta errada ganha comentário do Seu Bento`, await page.isVisible(".map-feedback .say.bento"));
        }
        for (const k of ["entrada", "fazer"]) {
          await page.locator(".map-q .btn.choice").filter({ hasText: f[k].answer }).click();
          await page.click(".map-next");
        }
        for (const [i, o] of f.restricoes.options.entries()) if (o.correct) await page.check(`#rq${i}`);
        await page.click('.map-q .btn:has-text("Conferir")');
        await page.click(".map-next");
        await page.locator(".map-q .btn.choice").filter({ hasText: f.resultado.answer }).click();
        await page.click(".map-next");
        for (const st of f.passos.steps) await page.locator(".btn.chip").filter({ hasText: st }).first().click();
        if (m.id === "W0-04") await shot("w004-mapa");
        await page.click(".map-next");
        await cont();
        continue;
      }
      if (s === "modify" || s === "create" || s.startsWith("phase")) {
        const stage = s === "modify" ? m.modify : s === "create" ? m.create : (m.boss?.phases ?? m.parts)[Number(s.slice(5))];
        // W0-07: primeiro testa sem o mapa, e o Seu Bento barra a entrega
        if (m.id === "W0-07" && s === "create") {
          await tab("code");
          await page.evaluate((c) => window.__game.setCode(c), stage.reference_solution.split("\n").filter((l) => !l.startsWith("#")).join("\n"));
          await page.click('.tools-main .btn:has-text("Testar")');
          await page.waitForSelector(".tests .say.bento");
          ok(`[${label}] W0-07: sem Mapa 5Qs em comentários o Seu Bento não deixa entregar`, (await page.textContent(".tests")).includes("Faltou"));
        }
        await tab("code");
        await page.evaluate((c) => window.__game.setCode(c), stage.reference_solution);
        if (m.badge && s === "create") {
          await page.click('.tools-main .btn:has-text("Rodar")');
          await page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary").disabled);
          await tab("scene");
          await page.waitForTimeout(400);
          const tag = await page.textContent(".name-tag");
          ok(`[${label}] ${m.id}: crachá 3D mostra o nome (${tag.trim()})`, tag.includes("Thiago") && await page.isVisible(".name-tag"));
          await shot(`${m.id}-cracha`);
        }
        await page.click('.tools-main .btn:has-text("Testar")');
        await page.waitForSelector(".tests-continue", { timeout: 30000 }).catch(() => {});
        const tests = await page.textContent(".tests");
        if (s !== "modify") ok(`[${label}] ${m.id} ${s}: ⭐⭐⭐`, tests.includes("⭐⭐⭐"), tests.slice(0, 300));
        else if (!(await page.isVisible(".tests-continue"))) ok(`[${label}] ${m.id} modificar passa`, false, tests.slice(0, 300));
        if (m.id === "W0-B" && s === "phase0") await shot("boss-fase1");
        await page.click(".tests-continue");
        continue;
      }
      if (s === "deliver") {
        await tab("lesson");
        const txt = await page.textContent(".deliver");
        ok(`[${label}] ${m.id} entregue com 3 estrelas (${steps.length} etapas, ${((Date.now() - t0) / 1000).toFixed(1)} s)`, txt.includes("⭐⭐⭐"), txt);
        if (m.id === "W0-06" || m.id === "W0-B") await shot(`${m.id}-entrega`);
        if (m.id === "W0-B") ok(`[${label}] boss dá o cargo de Entregador e reconecta o Mundo 1`, txt.includes("Entregador") && txt.includes("Mundo 1"), txt);
        await page.click('.flow-foot .btn:has-text("Mundo")');
        await page.waitForSelector(".mission-path .node");
        break;
      }
      throw new Error(`etapa desconhecida: ${s}`);
    }
  }
  const stars = await page.locator(".node.done").count();
  ok(`[${label}] mapa do mundo: as 10 missões com estrelas`, stars === MISSIONS.length, stars);
  const tips = await page.textContent(".tips-pill");
  ok(`[${label}] gorjetas acumuladas: ${tips.trim()}`, Number(tips.replace(/\D/g, "")) > 300, tips);
  await shot("mundo-fim");
  // o Mundo 1 aparece liberado no Mapa da Trama
  await page.click(".back-btn");
  await page.waitForSelector(".planet-label");
  ok(`[${label}] Mundo 1 liberado no Mapa da Trama`, (await page.locator('.planet-label[data-world="1"].locked').count()) === 0);
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 }, deviceScaleFactor: 1 }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nMundo 0 completo nos dois aparelhos!");
process.exit(fail ? 1 : 0);

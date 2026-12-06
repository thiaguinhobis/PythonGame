// Jornada completa de um mundo no navegador: joga todas as missões clicando na interface de verdade,
// no desktop e no Android emulado. Em cada missão: briefing, aula (roda os exemplos), prever,
// investigar (passo a passo), modificar, Mapa 5Qs, criar (testa a solução de referência), entregar.
// Mundos depois do 0 começam com um save de quem terminou os anteriores; os selos são comprados na lojinha.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-world.mjs [mundo] [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
import { readdirSync, readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { solvePuzzle } from "./lib/puzzles.mjs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const WORLD = Number(process.argv[2] ?? 0);
const URL_ = process.argv[3] ?? "http://localhost:4173/";
const SHOTS = process.argv[4] ?? null;
const SCENE_SHOTS = ["W2-04", "W2-09", "W2-10", "W3-03", "W3-12", "W3-13", "W3-14", "W3-18", "W4-01", "W5-01", "W5-B", "W6-01", "W6-B", "W7-01", "W7-11", "W7-B", "W9-01", "W9-B", "W10-01", "W10-B"];
const TERRA_SHOTS = ["W8-01", "W8-03"];
const load = (w) => readdirSync(`content/missions/W${w}`).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`content/missions/W${w}/${f}`, "utf8")))
  .sort((a, b) => (a.order ?? a.id).localeCompare(b.order ?? b.id, "en", { numeric: true }));
const MISSIONS = load(WORLD);
const SHOP = JSON.parse(readFileSync("content/shop.json", "utf8")).items;

// save de quem terminou os mundos anteriores (com 3 estrelas e domínio 70)
function seedSave(upTo, extra = {}) {
  const before = Array.from({ length: upTo }, (_, w) => load(w)).flat();
  const seals = new Set(["badge"]);
  for (const m of before) [...(m.seals_required ?? []), ...(m.unlocks_seals ?? [])].forEach((x) => seals.add(x));
  const far = "2099-01-01";
  return {
    version: 3, codes: {}, seals: [...seals], tips: 150, xp: 1000, rank: "Entregador", unlockedWorlds: Array.from({ length: upTo + 1 }, (_, i) => i),
    stars: Object.fromEntries(before.map((m) => [m.id, 3])), rewarded: Object.fromEntries(before.map((m) => [m.id, 3])),
    progress: Object.fromEntries(before.filter((m) => m.boss || m.parts).map((m) => [m.id, { step: "deliver", visited: [], mapDone: true, mapSkipped: false, revealed: [], hints: 0, phaseStars: (m.boss?.phases ?? m.parts).map(() => 3) }])),
    manual: before.flatMap((m) => m.rewards?.manual_pages ?? []), appearance: { name: "Thiago" },
    mastery: Object.fromEntries(before.flatMap((m) => m.concepts ?? []).map((c) => [c, { score: 70, box: 2, due: far, seen: 1, last: far }])),
    daily: { last: null, streak: 0, best: 0, offWeeks: [], history: {} }, stats: { seconds: 0, runs: 0, defeated: {} },
    ...extra,
  };
}
let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function journey(label, contextOpts, mobile, seed = WORLD > 0 ? seedSave(WORLD) : null, expectEnding = null) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ ...contextOpts, acceptDownloads: true });
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  if (seed) await ctx.addInitScript((s) => { if (!localStorage.getItem("correio-da-trama/save")) localStorage.setItem("correio-da-trama/save", s); }, JSON.stringify(seed));
  const improved = new Set();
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

  await page.goto(URL_ + `?w=${WORLD}`);
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] mapa do Mundo ${WORLD} mostra as ${MISSIONS.length} missões`, (await page.locator(".mission-path .node").count()) === MISSIONS.length);
  ok(`[${label}] só a primeira missão começa liberada`, (await page.locator(".mission-path .node:not(.locked)").count()) === 1);
  await shot("mundo");

  for (const m of MISSIONS) {
    // missão trancada por selo: compra na lojinha da Tia Nanda
    const lock = await page.textContent(`[data-mission="${m.id}"]`);
    if (lock.includes("Precisa do Selo")) {
      await page.click(".shop-btn");
      const bought = [];
      for (const seal of m.seals_required ?? []) {
        if (await page.locator(`.buy-btn[data-seal="${seal}"]`).count()) { await page.click(`.buy-btn[data-seal="${seal}"]`); bought.push(seal); }
      }
      await page.click(".modal-close");
      const after = await page.textContent(`[data-mission="${m.id}"]`);
      ok(`[${label}] ${m.id} trancada até comprar o selo (${bought.join(", ")}) na lojinha; depois abre`, bought.length > 0 && !after.includes("Precisa do Selo"), after);
    }
    if (m.id.endsWith("-B")) {
      await page.click(".manual-btn");
      const word = WORLD === 0 ? "float" : WORLD === 1 ? "fatia" : WORLD === 7 ? "csv" : WORLD === 9 ? "class" : WORLD === 10 ? "decorador" : "if";
      await page.fill(".manual-search", word);
      const hits = await page.locator(".manual-item").count();
      ok(`[${label}] Manual com busca ("${word}" acha ${hits} páginas)`, hits >= 1);
      await page.click(".manual-item >> nth=0");
      ok(`[${label}] página do Manual abre`, await page.isVisible(".manual-page h3"));
      await page.click(".modal-close");
    }
    if (m.exam) { await examJourney(page, label, shot); continue; }
    await page.click(`[data-mission="${m.id}"] .node-btn`);
    await page.waitForSelector(".py-status.ok", { timeout: 60000 });
    await page.evaluate(() => window.__game.setSpeed(8));
    const steps = await page.evaluate(() => window.__game.steps());
    const t0 = Date.now();

    for (;;) {
      const s = await step();
      if (s === "briefing") {
        if (m.boss?.echo_stats) {
          const echo = await page.textContent(".echo-box");
          ok(`[${label}] ${m.id}: o Eco mostra os erros mais repetidos do jogador`, echo.includes("O Eco aprendeu com você") && echo.includes("NameError"), echo);
          await shot(`${m.id}-eco`);
        }
        await cont();
        continue;
      }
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
          if (card.boxes && !(await page.isVisible(".lesson-card .index-boxes"))) ok(`[${label}] ${m.id} cartão ${i + 1} mostra as caixinhas`, false);
          if (m.id === "W1-04" && i === 0) await shot("w104-caixinhas");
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
      if (s === "logic") {
        // F10: resolve cada quebra-cabeça com as respostas do JSON (as tentativas erradas são testadas no e2e-logic)
        for (let i = 0; i < m.logic.length; i++) {
          await solvePuzzle(page, m.logic[i]);
          await page.waitForSelector(".puzzle.solved");
          if (i < m.logic.length - 1) await page.click(".flow-foot .pz-next");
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
      if (s === "modify" || s === "create" || s.startsWith("phase") || s.startsWith("improve")) {
        const stage = s === "modify" ? m.modify : s === "create" ? m.create : s.startsWith("improve") ? m.improvements[Number(s.slice(7))] : (m.boss?.phases ?? m.parts)[Number(s.slice(5))];
        // W0-07: primeiro testa sem o mapa, e o Seu Bento barra a entrega
        if (m.id === "W0-07" && s === "create") {
          await tab("code");
          await page.evaluate((c) => window.__game.setCode(c), stage.reference_solution.replaceAll("{me}", "courier").split("\n").filter((l) => !l.startsWith("#")).join("\n"));
          await page.click('.tools-main .btn:has-text("Testar")');
          await page.waitForSelector(".tests .say.bento");
          ok(`[${label}] W0-07: sem Mapa 5Qs em comentários o Seu Bento não deixa entregar`, (await page.textContent(".tests")).includes("Faltou"));
        }
        // Nym: print é barrado pelo Guarda do Silêncio e o Rodar mostra os valores devolvidos
        if (m.id === "W4-03" && s === "create") {
          await tab("code");
          await page.evaluate(() => window.__game.setCode('def light_code(level):\n    print("verde")\n'));
          await page.click('.tools-main .btn:has-text("Rodar")');
          await page.waitForSelector(".error-card, .err, .error", { timeout: 15000 }).catch(() => {});
          const errText = await page.textContent("body");
          ok(`[${label}] Nym: print vira o Guarda do Silêncio`, errText.includes("ninguém pode falar"));
        }
        await tab("code");
        await page.evaluate((c) => window.__game.setCode(c), stage.reference_solution.replaceAll("{me}", "courier"));
        if (m.silent && stage.probes && s === "create") {
          await page.click('.tools-main .btn:has-text("Rodar")');
          await page.waitForSelector(".probes", { timeout: 15000 });
          const pr = await page.textContent(".probes");
          ok(`[${label}] ${m.id}: console de Nym mostra os valores devolvidos`, stage.probes.every((c) => pr.includes(c)) && !pr.includes("💥"), pr.slice(0, 200));
          if (m.id === "W4-03") await shot("nym-console");
          await page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary").disabled);
        }
        if (m.badge && s === "create") {
          await page.click('.tools-main .btn:has-text("Rodar")');
          await page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary").disabled);
          await tab("scene");
          await page.waitForTimeout(400);
          const tag = await page.textContent(".name-tag");
          ok(`[${label}] ${m.id}: crachá 3D mostra o nome (${tag.trim()})`, tag.includes("Thiago") && await page.isVisible(".name-tag"));
          await shot(`${m.id}-cracha`);
        }
        // prints das cenas com máquinas (só quando pediu prints): roda respondendo os input() do 1º teste
        if (SHOTS && s === "create" && SCENE_SHOTS.includes(m.id)) {
          const answers = [...(stage.tests.find((x) => x.inputs)?.inputs ?? [])];
          await page.click('.tools-main .btn:has-text("Rodar")');
          for (const a of answers) {
            await page.waitForSelector(".input-row input");
            await page.fill(".input-row input", a);
            await page.press(".input-row input", "Enter");
          }
          await page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary").disabled);
          await tab("scene");
          await page.waitForTimeout(2500);
          await shot(`${m.id}-cena`);
          await tab("code");
        }
        // Orun: pasta da missão, pedido em inglês e pandas sob demanda
        if (WORLD === 7 && s === "create" && ["W7-03", "W7-04", "W7-11"].includes(m.id)) {
          ok(`[${label}] ${m.id}: pedido em inglês, português a um toque`, (await page.locator(".task-en").count()) === 1 && (await page.locator(".task-pt-toggle summary").count()) === 1);
          if (m.id === "W7-03") {
            await tab("console");
            await page.click('.out-tabs [data-out="files"]');
            ok(`[${label}] W7-03: aba Arquivos mostra a pasta antes de rodar`, (await page.locator('.file-item[data-file="pergaminhos/noite1.txt"]').count()) === 1);
          }
          await page.click('.tools-main .btn:has-text("Rodar")');
          await page.waitForFunction(() => !document.querySelector(".tools-main .btn.primary").disabled, null, { timeout: 90000 });
          const made = m.id === "W7-04" ? "relatorio.txt" : m.id === "W7-11" ? "resumo.csv" : null;
          if (made) {
            await tab("console");
            await page.click('.out-tabs [data-out="files"]');
            const item = page.locator(`.file-item[data-file="${made}"]`);
            ok(`[${label}] ${m.id}: aba Arquivos mostra ${made} marcado como novo`, (await item.count()) === 1 && (await item.textContent()).includes("novo"));
            await shot(`${m.id}-arquivos`);
          }
          await tab("code");
          if (m.id === "W7-11") ok(`[${label}] W7-11: pandas carregou e o programa rodou`, (await page.textContent(".console")).includes("leituras válidas"));
          // erro de propósito: a mensagem original em inglês vem primeiro
          if (m.id === "W7-03") {
            await page.evaluate(() => window.__game.setCode('open("sumiu.txt")\n'));
            await page.click('.tools-main .btn:has-text("Rodar")');
            await page.waitForSelector(".pip-error .original-first", { state: "attached" });
            await tab("console");
            ok(`[${label}] W7-03: erro mostra o original em inglês primeiro`, (await page.textContent(".pip-error .original-first")).includes("FileNotFoundError"));
            await shot("w703-erro-ingles");
            await tab("code");
            await page.evaluate((c) => window.__game.setCode(c), stage.reference_solution.replaceAll("{me}", "courier"));
          }
        }
        await page.click('.tools-main .btn:has-text("Testar")');
        await page.waitForSelector(".tests-continue", { timeout: 30000 }).catch(() => {});
        const tests = await page.textContent(".tests");
        // só o placar conta: a legenda "⭐⭐⭐ sem avarias" aparece sempre
        const placar = (await page.textContent(".tests .big-stars").catch(() => "")).trim();
        if (s !== "modify") ok(`[${label}] ${m.id} ${s}: ⭐⭐⭐`, placar === "⭐⭐⭐", tests.slice(0, 300));
        else if (!(await page.isVisible(".tests-continue"))) ok(`[${label}] ${m.id} modificar passa`, false, tests.slice(0, 300));
        if (m.id === "W0-B" && s === "phase0") await shot("boss-fase1");
        await page.click(".tests-continue");
        continue;
      }
      if (s === "terra") {
        // missão da Terra: o "jogador" roda o script no PC; aqui o próprio jogo calcula o código esperado
        if (m.terra.download) {
          const [dl] = await Promise.all([page.waitForEvent("download"), page.click(".terra-download")]);
          ok(`[${label}] ${m.id}: botão baixa ${m.terra.download.name}`, dl.suggestedFilename() === m.terra.download.name);
        }
        const code = await page.evaluate(() => window.__game.terraExpected("Thiago"));
        await page.fill(".terra-name", "Thiago");
        await page.fill(".terra-code", "codigo-errado");
        await page.click(".terra-check");
        await page.waitForSelector(".terra-result.bad");
        await page.fill(".terra-code", code);
        await page.click(".terra-check");
        await page.waitForSelector(".terra-result.ok");
        ok(`[${label}] ${m.id}: selo da Terra recusa código errado e aceita o certo (${code})`, true);
        if (TERRA_SHOTS.includes(m.id)) await shot(`${m.id}-terra`);
        await page.click(".flow-foot .continue-btn:not([disabled])");
        continue;
      }
      if (s === "deliver") {
        await tab("lesson");
        const txt = await page.textContent(".deliver");
        const entregue = (await page.textContent(".deliver .big-stars")).trim();
        ok(`[${label}] ${m.id} entregue com 3 estrelas (${steps.length} etapas, ${((Date.now() - t0) / 1000).toFixed(1)} s)`, entregue === "⭐⭐⭐", `${entregue} ${txt}`);
        if (m.id === "W0-06" || m.id === "W0-B") await shot(`${m.id}-entrega`);
        if (m.id === "W0-B") ok(`[${label}] boss dá o cargo de Entregador e reconecta o Mundo 1`, txt.includes("Entregador") && txt.includes("Mundo 1"), txt);
        else if (m.type === "boss" && m.reconnects !== false) ok(`[${label}] boss reconecta o Mundo ${WORLD + 1}`, txt.includes(`Mundo ${WORLD + 1}`), txt);
        if (m.fragment) {
          const frag = await page.textContent(".fragment-box");
          ok(`[${label}] ${m.id}: pacote aberto mostra o fragmento "${m.fragment.title}"`, frag.includes(m.fragment.title) && frag.includes("Diário de Pacotes"), frag);
          if (m.id === "W1-M") await shot("pacote-misterioso");
        }
        // Mundo 9: desafio de melhoria (1 de 3) e depois exportar o projeto para o GitHub
        if (m.improvements?.length && !improved.has(m.id)) {
          improved.add(m.id);
          const pick = improved.size % m.improvements.length;
          if (improved.size === 1) await shot(`${m.id}-melhorias`);
          await page.click(`.improve-btn[data-improve="${pick}"]`);
          continue;
        }
        if (m.improvements?.length) {
          const s2 = await page.evaluate(() => JSON.parse(localStorage.getItem("correio-da-trama/save")));
          ok(`[${label}] ${m.id}: melhoria entregue soma no Índice de Adaptabilidade`, s2.projects.improvements[m.id] !== undefined && (await page.locator(".improve-btn.done").count()) === 1);
        }
        if (m.export) {
          const [dl] = await Promise.all([page.waitForEvent("download"), page.click(".export-btn")]);
          const zip = await dl.path();
          const listing = execFileSync("python3", ["-I", "-c", "import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; r = z.read(sys.argv[2] + '/README.md').decode(); print(sorted(z.namelist())); print(any(k in r for k in ('{name}', '{date}', '{improvement}')), 'How to run' in r, 'Thiago' in r)", zip, m.export.repo]).toString();
          ok(`[${label}] ${m.id}: exporta ${m.export.repo}.zip com README preenchido, código e testes`, dl.suggestedFilename() === `${m.export.repo}.zip` && listing.includes(`${m.export.repo}/${m.export.main_file}`) && listing.includes(`${m.export.repo}/${m.export.tests_file}`) && listing.includes("False True True"), listing);
        }
        // W9-11/W9-12: a rota calculada pelo código do jogador aparece animada no Mapa da Trama
        if (m.route_call) {
          await page.click(".route-btn");
          await page.waitForSelector(".route-banner", { timeout: 30000 });
          const banner = await page.textContent(".route-banner");
          ok(`[${label}] ${m.id}: rota do código aparece no Mapa da Trama`, banner.includes("Estação da Trama") && banner.includes("Agência Central"), banner);
          await page.waitForTimeout(1500);
          await shot(`${m.id}-rota`);
          await page.click(".route-back");
          await page.waitForSelector(".deliver");
          await tab("lesson");
        }
        // missão final: a escolha em código abre o final e os créditos com as estatísticas do save
        if (m.type === "final") {
          await page.click(".ending-btn");
          await page.waitForSelector(".ending");
          for (let i = 0; i < 30 && !(await page.isVisible(".credits-roll")); i++) {
            await page.click(".ending-next");
            await page.waitForTimeout(80);
          }
          const endTxt = await page.textContent(".ending");
          const cls = await page.getAttribute(".ending", "class");
          ok(`[${label}] final ${expectEnding.id}${expectEnding.secret ? " + secreto" : ""} com créditos e próximos passos`,
            cls.includes(`ending-${expectEnding.id}`) && endTxt.includes(expectEnding.id === "federated" ? "Final Federado" : "Final Central") && endTxt.includes("Final secreto") === expectEnding.secret && (await page.locator(".next-steps li").count()) >= 3, endTxt.slice(0, 400));
          await page.waitForTimeout(2000);
          await shot(`final-${expectEnding.id}`);
          await page.click(".ending-map");
          await page.waitForSelector(".planet-label");
          await page.goto(URL_ + `?w=${WORLD}`);
          await page.waitForSelector(".mission-path .node");
          break;
        }
        await page.click('.flow-foot .btn:has-text("Mundo")');
        await page.waitForSelector(".mission-path .node");
        break;
      }
      throw new Error(`etapa desconhecida: ${s}`);
    }
  }
  const stars = await page.locator(".node.done").count();
  ok(`[${label}] mapa do mundo: as ${MISSIONS.length} missões com estrelas`, stars === MISSIONS.length, stars);
  const tips = await page.textContent(".tips-pill");
  ok(`[${label}] gorjetas acumuladas: ${tips.trim()}`, Number(tips.replace(/\D/g, "")) > 150, tips);
  await shot("mundo-fim");
  // o Mundo 1 aparece liberado no Mapa da Trama
  await page.click(".back-btn");
  await page.waitForSelector(".planet-label");
  if (WORLD < 10) ok(`[${label}] Mundo ${WORLD + 1} liberado no Mapa da Trama`, (await page.locator(`.planet-label[data-world="${WORLD + 1}"].locked`).count()) === 0);
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

// Exame de Licença (seção 7.5): 35 questões na proporção do PCEP, 50 min, 70%; passar dá o crachá e reconecta o próximo mundo
async function examJourney(page, label, shot) {
  const saved = () => page.evaluate(() => JSON.parse(localStorage.getItem("correio-da-trama/save")));
  const hook = (fn, arg) => page.evaluate(([f, a]) => window.__game[f](a), [fn, arg]);
  await page.click(`[data-mission="W6-EX"] .node-btn`);
  await page.waitForSelector(".exam-start");
  const rules = await page.textContent(".exam-rules");
  ok(`[${label}] exame: regras com 35 questões, 50 minutos e 70%`, rules.includes("35 questões") && rules.includes("50 minutos") && rules.includes("70%"), rules);
  await shot("exame-regras");
  // tentativa 1: o tempo acaba
  await page.click(".exam-start");
  await page.waitForSelector(".exam-q");
  const st = await hook("state");
  ok(`[${label}] exame: 35 questões sorteadas na proporção dos blocos (${JSON.stringify(st.blocks)})`,
    st.count === 35 && st.blocks.fund === 6 && st.blocks.flow === 10 && st.blocks.coll === 9 && st.blocks.func === 10);
  const clock = await page.textContent(".exam-clock");
  ok(`[${label}] exame: cronômetro começa em 50 minutos (${clock})`, /^(50:00|49:5\d)$/.test(clock.trim()), clock);
  await page.click(".exam-opt >> nth=0");
  ok(`[${label}] exame: clicar numa alternativa marca a resposta`, (await page.locator(".exam-opt.on").count()) === 1 && (await page.textContent(".exam-answered")).startsWith("1/35"));
  await page.click(".exam-flag");
  await page.click(".exam-next");
  ok(`[${label}] exame: 🚩 marca a questão e "Próxima" avança`, (await page.locator(".exam-dot.flag").count()) === 1 && (await page.textContent(".exam-num")) === "Questão 2 de 35");
  await shot("exame-questao");
  await page.click('.exam-dot >> text="35"');
  ok(`[${label}] exame: a grade pula para a última questão, que tem "Entregar prova"`, await page.isVisible(".exam-finish"));
  await hook("expire");
  await page.waitForSelector(".exam-result.fail");
  const r1 = await page.textContent(".exam-result");
  let s = await saved();
  ok(`[${label}] exame: tempo esgotado entrega a prova sozinha e reprova`, r1.includes("O tempo acabou") && r1.includes("Ainda não"), r1);
  ok(`[${label}] exame: reprovar não libera o Mundo 7 nem dá estrela`, !s.unlockedWorlds.includes(7) && !s.stars["W6-EX"] && !s.exam.licensed);
  ok(`[${label}] exame: revisão mostra os erros com explicação em PT e EN`, (await page.locator(".exam-wrong").count()) >= 34 && (await page.textContent(".exam-review")).includes("🇬🇧"));
  // tentativa 2: 32/35 = 91%
  await page.click(".exam-again");
  await page.waitForSelector(".exam-q");
  await hook("answer", 32);
  await page.click(".exam-finish-early");
  await page.waitForSelector(".exam-result.pass");
  const r2 = await page.textContent(".exam-result");
  s = await saved();
  ok(`[${label}] exame: 32/35 aprova com 91% e 3 estrelas`, r2.includes("91%") && r2.includes("Aprovado") && r2.includes("⭐⭐⭐"), r2);
  ok(`[${label}] exame: crachá Licenciado e o Mundo 7 se reconecta`, r2.includes("Licenciado") && r2.includes("Mundo 7") && s.exam.licensed && s.unlockedWorlds.includes(7) && s.stars["W6-EX"] === 3, r2);
  ok(`[${label}] exame: revisão lista só os 3 erros`, (await page.locator(".exam-wrong").count()) === 3);
  ok(`[${label}] exame: ainda não recomenda a prova real (só 1 simulado com 85%+)`, (await page.locator(".exam-result .recommend-line").count()) === 0);
  await shot("exame-resultado");
  // tentativa 3: 100% → 2 seguidos com 85%+
  await page.click(".exam-again");
  await page.waitForSelector(".exam-q");
  await hook("answer", 35);
  await page.click(".exam-finish-early");
  await page.waitForSelector(".exam-result.pass");
  ok(`[${label}] exame: 2 simulados seguidos com 85%+ recomendam a PCEP real`, await page.isVisible(".exam-result .recommend-line"));
  await page.click('.exam-actions .btn:has-text("Painel")');
  const panelTxt = await page.textContent(".exam-panel");
  ok(`[${label}] painel: Exame de Licença mostra Licenciado, histórico e a recomendação`, panelTxt.includes("Licenciado") && panelTxt.includes("100%") && panelTxt.includes("Recomendado"), panelTxt);
  await page.click(".modal-close");
  await page.click('.exam-actions .btn:has-text("Mundo")');
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] exame: W6-EX aparece concluído no mapa do mundo`, (await page.locator('[data-mission="W6-EX"].done').count()) === 1);
}

// seção 2.5: o boss só abre com domínio médio >= 60 nos conceitos do mundo
async function gateCheck() {
  if (WORLD === 0 || !MISSIONS.some((x) => x.type === "boss")) return; // a Terra (Mundo 8) não tem boss
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 800 } });
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  const s = seedSave(WORLD);
  for (const m of MISSIONS.filter((x) => x.type !== "boss")) {
    s.stars[m.id] = 1; s.rewarded[m.id] = 1;
    if (m.parts) s.progress[m.id] = { step: "deliver", visited: [], mapDone: false, mapSkipped: false, revealed: [], hints: 0, phaseStars: m.parts.map(() => 1) };
    for (const c of m.concepts ?? []) s.mastery[c] = { score: 50, box: 0, due: "2099-01-01", seen: 0, last: "2099-01-01" };
  }
  await ctx.addInitScript((x) => localStorage.setItem("correio-da-trama/save", x), JSON.stringify(s));
  const page = await ctx.newPage();
  await page.goto(URL_ + `?w=${WORLD}`);
  await page.waitForSelector(".mission-path .node");
  const boss = MISSIONS.find((x) => x.type === "boss");
  const txt = await page.textContent(`[data-mission="${boss.id}"]`);
  ok(`[gate] ${boss.id} trancado com domínio médio 50 (< 60)`, txt.includes("Domínio médio do mundo: 50/60"), txt);
  await browser.close();
}

await gateCheck();
if (WORLD === 10) {
  // desktop: 3 melhorias (Índice de Adaptabilidade na meta) e o Diário completo → federado + secreto
  // celular: sem melhorias e sem os pacotes misteriosos → a MATRIZ assume (central), sem secreto
  const full = seedSave(10, { stats: { seconds: 7200, runs: 300, defeated: { NameError: 12, TypeError: 7, IndexError: 3 } } });
  full.projects = { improvements: { "W9-P1": 0, "W9-P2": 1, "W9-P3": 2 }, exported: [], ending: null };
  const bare = seedSave(10);
  for (const id of Object.keys(bare.stars)) if (id.endsWith("-M")) { delete bare.stars[id]; delete bare.rewarded[id]; }
  bare.stats.defeated = { NameError: 1 };
  await journey("desktop", { viewport: { width: 1366, height: 800 }, deviceScaleFactor: 1 }, false, full, { id: "federated", secret: true });
  await journey("android", { ...devices["Pixel 7"] }, true, bare, { id: "central", secret: false });
} else {
  await journey("desktop", { viewport: { width: 1366, height: 800 }, deviceScaleFactor: 1 }, false);
  await journey("android", { ...devices["Pixel 7"] }, true);
}
console.log(fail ? `\n${fail} falha(s)` : `\nMundo ${WORLD} completo nos dois aparelhos!`);
process.exit(fail ? 1 : 0);

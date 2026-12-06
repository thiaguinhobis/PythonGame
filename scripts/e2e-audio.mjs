// 🔊 Áudio no navegador (AUDIO.md seção 7, critério de aceite), no desktop e no Android emulado.
// Confere: som só depois do 1º toque; texto letra por letra com a voz de cada personagem (Marga, Pip, Bento);
// tocar no balão completa a fala; efeitos de rodar, erro, teste e entrega; trilhas do título, mapa, Agência, boss e vitória;
// volumes e velocidade do texto salvos no save; console sem erros.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-audio.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const KEY = "correio-da-trama/save";
const W001 = JSON.parse(readFileSync("content/missions/W0/W0-01.json", "utf8"));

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
  const log = () => page.evaluate(() => window.__audio.log.map((e) => `${e.kind}:${e.name}`));
  const has = async (x) => (await log()).includes(x);
  const waitLog = (x, timeout = 8000) => page.waitForFunction((x) => window.__audio.log.some((e) => `${e.kind}:${e.name}` === x), x, { timeout }).then(() => true, () => false);
  const gesture = () => page.click(".topbar", { position: { x: 3, y: 3 } });
  const tab = async (t) => { if (mobile) await page.click(`.mobile-tabs [data-tab="${t}"]`); };
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-audio-${n}.png` }); };

  // 1) Mapa: nada toca antes do toque; o recado da Marga digita letra por letra
  await page.goto(URL_);
  await page.waitForSelector(".map-hint .tw");
  ok(`[${label}] antes do 1º toque o som está desligado (regra do navegador)`, (await page.evaluate(() => window.__audio.state())) !== "running");
  const hidden0 = await page.locator(".map-hint .tw-h").count();
  ok(`[${label}] recado da Marga aparece letra por letra (${hidden0} letras ainda escondidas)`, hidden0 > 20);
  ok(`[${label}] o texto inteiro já está no HTML (leitor de tela e testes não esperam)`, (await page.textContent(".map-hint")).includes("Agência Central"));
  await gesture();
  ok(`[${label}] 1º toque liga o som e toca o tema de título`, await waitLog("music:title"));
  await page.waitForFunction(() => !document.querySelector(".map-hint .tw-h"), null, { timeout: 15000 });
  ok(`[${label}] Marga fala com a voz dela (bip a cada letra)`, (await log()).filter((x) => x === "voice:marga").length >= 5, (await log()).join(" "));

  // 2) Configurações: volumes e velocidade do texto vão para o save
  await page.click(".settings-btn");
  await page.waitForSelector(".sound-box");
  await page.locator(".vol-music").fill("20");
  await page.selectOption(".text-speed", "fast");
  const a = await page.evaluate((k) => JSON.parse(localStorage.getItem(k)).settings.audio, KEY);
  ok(`[${label}] volume da música (20%) e texto rápido salvos no save`, a.music === 0.2 && a.textSpeed === "fast", JSON.stringify(a));
  await shot("config");
  await page.click(".modal-close");

  // 3) Missão W0-01: vozes do briefing, efeitos e vitória
  await page.goto(URL_ + "?m=W0-01");
  await page.waitForSelector(".say .tw");
  await gesture();
  ok(`[${label}] missão do Mundo 0 toca a trilha da Agência`, await waitLog("music:agency"));
  const npcs = W001.briefing.map((l) => l.npc);
  for (const n of [...new Set(npcs)]) ok(`[${label}] briefing: ${n} fala com a própria voz`, await waitLog(`voice:${n}`, 15000));
  await page.waitForSelector(".py-status.ok", { timeout: 90000 });
  await page.evaluate(() => window.__game.setSpeed(8));
  await page.evaluate(() => window.__game.go("create"));
  await tab("code");
  ok(`[${label}] escrevendo código: música calma (só pad e baixo)`, await has("music:calm"));
  await page.evaluate(() => window.__game.setCode("print(oi"));
  await page.click('.tools-main .btn:has-text("Rodar")');
  ok(`[${label}] ▶ Rodar faz o som de partida`, await waitLog("sfx:run"));
  ok(`[${label}] erro de Python faz o glitch`, await waitLog("sfx:error", 20000));
  ok(`[${label}] rodar traz a melodia de volta`, await has("music:full"));
  await page.evaluate((c) => window.__game.setCode(c), W001.create.reference_solution);
  await page.click('.tools-main .btn:has-text("Testar")');
  ok(`[${label}] teste passou: blip que sobe`, await waitLog("sfx:testPass", 30000));
  // Pip digitando: tocar no balão completa a fala na hora
  await tab("console");
  const pip = page.locator(".pip");
  if (await pip.isVisible()) {
    await pip.click();
    await page.waitForTimeout(80);
    ok(`[${label}] tocar no balão do Pip mostra a fala inteira na hora`, (await page.locator(".pip .tw-h").count()) === 0);
  }
  await page.click(".tests-continue");
  await page.waitForFunction(() => window.__game.step() === "deliver");
  ok(`[${label}] entrega: fanfarra de vitória`, await waitLog("music:victory"));
  ok(`[${label}] entrega: três notas das 3 estrelas`, await waitLog("sfx:star3"));
  await tab("lesson");
  await shot("entrega");

  // 4) Boss: trilha de ação; balão do boss com letras tremendo
  await page.goto(URL_ + "?m=W0-B");
  await page.waitForSelector(".say .tw");
  await gesture();
  ok(`[${label}] missão de chefe toca a trilha do boss`, await waitLog("music:boss"));
  ok(`[${label}] Seu Bento fala com a voz dele (grave, lenta, bip a cada 3 letras)`, await waitLog("voice:bento", 30000));
  ok(`[${label}] o chefe fala com letras tremendo`, (await page.locator(".boss-intro .tw-shake").count()) > 0);
  // 5) Texto instantâneo: nada fica escondido
  await page.evaluate((k) => { const s = JSON.parse(localStorage.getItem(k)); s.settings.audio.textSpeed = "instant"; localStorage.setItem(k, JSON.stringify(s)); }, KEY);
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-list, .world-missions, .mission-card, .board-btn");
  await gesture();
  ok(`[${label}] mapa do Mundo 0 toca a Agência`, await waitLog("music:agency"));
  await page.click('button:has-text("Lojinha")');
  await page.waitForSelector(".shop-list");
  ok(`[${label}] velocidade "instantânea": a fala da Tia Nanda aparece inteira`, (await page.locator(".modal .tw-h").count()) === 0);
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nÁudio funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

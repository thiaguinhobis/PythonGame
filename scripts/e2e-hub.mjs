// 🎮 Hub andável (Agência Central, modo jogo) no desktop e no Android emulado.
// Confere: a Agência abre como praça 3D; o ❗ fica em quem tem a próxima missão; tocar no chão anda; WASD anda;
// chegar perto mostra o botão de ação; a conversa lista as missões daquele morador e abre a missão;
// o scanner do Pip mostra atributos com tipos; Bestiário e lista clássica abrem; console sem erros.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-hub.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const KEY = "correio-da-trama/save";
const DONE = ["L0-1", "L0-2", "W0-01", "W0-02", "W0-03", "W0-04", "W0-05"];

let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function journey(label, opts, mobile) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(opts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "jogo"));
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-hub-${n}.png` }); };

  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".hub .hub-mark");
  await page.evaluate(([k, ids]) => {
    const s = JSON.parse(localStorage.getItem(k));
    for (const id of ids) { s.stars[id] = 3; s.rewarded[id] = 3; }
    s.appearance = { name: "Thiago", uniformColor: "orange", hasCap: true, height: 1.75 };
    s.ship = { color: "gold", name: "Bem-te-vi" };
    s.stats.met = { NameError: 3, SyntaxError: 1 };
    s.stats.defeated = { NameError: 2 };
    localStorage.setItem(k, JSON.stringify(s));
  }, [KEY, DONE]);
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".hub .hub-mark");
  await page.waitForTimeout(800);
  ok(`[${label}] a Agência abre como hub andável (sem a lista)`, (await page.locator(".mission-path").count()) === 0 && (await page.locator(".hub-scene canvas").count()) === 1);
  ok(`[${label}] o ❗ fica na Doca de carga (próxima: W0-05b, missão com movimento)`, (await page.getAttribute(".hub-mark.goal", "data-station")) === "doca");
  ok(`[${label}] o objetivo aparece no topo`, (await page.textContent(".hub-goal")).includes("W0-05b"));
  ok(`[${label}] a Oficina aparece trancada antes da W0-05b`, (await page.locator('.hub-mark.locked[data-station="pardal"]').count()) === 1);
  await shot("1-praca");

  // tocar no chão: anda sozinho
  const c0 = await page.evaluate(() => window.__game.cell());
  const canvas = await page.locator(".hub-scene canvas").boundingBox();
  await page.mouse.click(canvas.x + canvas.width * 0.5, canvas.y + canvas.height * 0.75);
  await page.waitForTimeout(1600);
  const c1 = await page.evaluate(() => window.__game.cell());
  ok(`[${label}] tocar no chão faz o entregador andar`, Math.hypot(c1[0] - c0[0], c1[1] - c0[1]) > 0.5, JSON.stringify([c0, c1]));

  // teclado (só no computador)
  if (!mobile) {
    const a = await page.evaluate(() => window.__game.cell());
    await page.keyboard.down("w");
    await page.waitForTimeout(500);
    await page.keyboard.up("w");
    const b = await page.evaluate(() => window.__game.cell());
    ok(`[${label}] WASD anda`, Math.hypot(b[0] - a[0], b[1] - a[1]) > 0.5, JSON.stringify([a, b]));
  } else {
    ok(`[${label}] o joystick aparece na tela de toque`, await page.isVisible(".hub-joy"));
  }

  // ir até a Chefe Marga: botão de ação + conversa com a lista das missões dela
  await page.evaluate(() => window.__game.walkTo("marga"));
  await page.waitForSelector(".hub-win:not([hidden])");
  ok(`[${label}] chegar perto mostra o botão de ação`, await page.isVisible(".hub-action"));
  const margaIds = await page.$$eval(".hub-missions li", (els) => els.map((e) => e.dataset.mission));
  ok(`[${label}] a Marga lista as entregas dela (W0-01) e não as da Doca nem as do Seu Bento`, margaIds.includes("W0-01") && !margaIds.includes("W0-05b") && !margaIds.includes("L0-1"), margaIds.join(","));
  await page.waitForTimeout(500);
  await shot("2-marga");

  // a Doca de carga tem a próxima missão: aceitar abre a missão no modo jogo
  await page.evaluate(() => window.__game.walkTo("doca"));
  await page.waitForSelector('.hub-missions li.current[data-mission="W0-05b"]');
  await page.waitForTimeout(400);
  await shot("3-doca");
  await page.click('.hub-missions li.current .hub-mission-btn');
  await page.waitForSelector(".mission.game-ui");
  ok(`[${label}] aceitar abre a missão (modo jogo)`, (await page.textContent(".mission-title")).includes("Seu nome no código"));
  await page.click(".back-btn");
  await page.waitForSelector(".hub .hub-mark");
  const back = await page.evaluate(() => window.__game.cell());
  ok(`[${label}] ao voltar, reaparece perto da Doca`, Math.hypot(back[0] - 8, back[1] - 7) < 1.6, JSON.stringify(back));

  // scanner do Pip no próprio entregador: atributos com tipo (antes da W0-05b: 🔒)
  await page.click(".hub-scan");
  const scan = await page.textContent(".scan-card");
  ok(`[${label}] scanner mostra o nome no código e cadeado no que falta`, scan.includes("thiago") && scan.includes("🔒"), scan);
  await page.click(".hub-scan");

  // depois da W0-05b: scanner mostra tipos e valores; a Oficina libera
  await page.evaluate((k) => { const s = JSON.parse(localStorage.getItem(k)); s.stars["W0-05b"] = 3; localStorage.setItem(k, JSON.stringify(s)); }, KEY);
  await page.reload();
  await page.waitForSelector(".hub .hub-mark");
  await page.click(".hub-scan");
  const scan2 = await page.textContent(".scan-card");
  ok(`[${label}] scanner: thiago.uniform_color: str = "orange"`, scan2.includes('uniform_color') && scan2.includes(": str") && scan2.includes('"orange"'), scan2);
  await page.click(".hub-scan");
  await page.evaluate(() => window.__game.walkTo("pardal"));
  await page.waitForSelector('.scan-card[data-scan="pardal"]');
  const ship = await page.textContent('.scan-card[data-scan="pardal"]');
  ok(`[${label}] perto da nave, o scanner lê pardal.color e pardal.name`, ship.includes("pardal.color") && ship.includes('"Bem-te-vi"'), ship);
  ok(`[${label}] a Oficina libera depois da W0-05b`, (await page.textContent(".hub-win")).includes("Entrar na Oficina"));
  await page.waitForTimeout(400);
  await shot("4-scanner-nave");

  // Quadro: ⚡ Ronda Turbo, Desafio do Dia e Contratos
  await page.evaluate(() => window.__game.walkTo("quadro"));
  await page.waitForSelector('.hub-win .hub-go:has-text("Ronda Turbo")');
  ok(`[${label}] o Quadro oferece a Ronda Turbo e o Desafio do Dia`, (await page.textContent(".hub-win")).includes("Desafio do Dia"));

  // Estante do Pip → Bestiário
  await page.evaluate(() => window.__game.walkTo("estante"));
  await page.click('.hub-win .hub-go:has-text("Bestiário")');
  await page.waitForSelector(".beast-list");
  const beasts = await page.textContent(".beast-list");
  ok(`[${label}] Bestiário mostra o Nome Fantasma (encontrado 3×, vencido 2×)`, beasts.includes("Nome Fantasma") && beasts.includes("Encontrado 3×") && beasts.includes("Vencido 2×"), beasts.slice(0, 200));
  ok(`[${label}] monstros não vistos ficam como ???`, beasts.includes("???"));
  await shot("5-bestiario");
  await page.click(".modal-close");

  // 📋 Lista clássica continua disponível, com botão de voltar a andar
  await page.click(".hub-list");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] 📋 Lista abre a lista clássica`, (await page.locator(".explore-btn").count()) === 1);
  await page.click(".explore-btn");
  await page.waitForSelector(".hub .hub-mark");
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } }, false);
await journey("android", { ...devices["Pixel 7"] }, true);
console.log(fail ? `\n${fail} falha(s)` : "\nHub andável funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

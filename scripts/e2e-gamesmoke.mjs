// 🎮 Fumaça do modo jogo (padrão): abre TODAS as missões no modo jogo, passa por todas as etapas e confere
// que sempre há uma janela aberta dentro da tela e que o console do navegador fica sem erros.
// Desktop: todas as missões; Android: uma a cada 3 (e todos os chefões).
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-gamesmoke.mjs [url]
import { createRequire } from "node:module";
import { readdirSync, readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
let fail = 0;
const ok = (name, cond, info = "") => { if (!cond) { console.log(`❌ ${name} ${info}`); fail++; } };

const ALL = readdirSync("content/missions").filter((d) => d !== "dev").flatMap((d) =>
  readdirSync(`content/missions/${d}`).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`content/missions/${d}/${f}`, "utf8"))))
  .filter((m) => !m.exam);

async function run(label, opts, pick) {
  const list = ALL.filter(pick);
  const browser = await chromium.launch();
  const ctx = await browser.newContext(opts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "jogo"));
  const page = await ctx.newPage();
  page.setDefaultTimeout(20000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(URL_ + "?m=" + list[0].id);
  await page.waitForSelector(".mission.game-ui");
  const vp = page.viewportSize();
  let steps = 0;
  for (const m of list) {
    const before = errors.length;
    await page.evaluate((id) => window.__game.open(id), m.id);
    await page.waitForFunction((id) => document.querySelector(".mission.game-ui") && window.__game?.steps, m.id);
    for (const s of await page.evaluate(() => window.__game.steps())) {
      await page.evaluate((st) => window.__game.go(st), s);
      await page.waitForTimeout(120);
      steps++;
      const wins = await page.$$eval(".pane.win.open", (els) => els.map((e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }));
      ok(`[${label}] ${m.id}/${s}: uma janela aberta`, wins.length > 0);
      ok(`[${label}] ${m.id}/${s}: janelas dentro da tela`, wins.every(([l, t, r, b]) => l >= -1 && t >= -1 && r <= vp.width + 1 && b <= vp.height + 1), JSON.stringify(wins));
    }
    ok(`[${label}] ${m.id}: sem erros no console`, errors.length === before, errors.slice(before).join("\n"));
  }
  console.log(`[${label}] ${list.length} missões, ${steps} etapas conferidas no modo jogo.`);
  await browser.close();
}

await run("desktop", { viewport: { width: 1366, height: 800 } }, () => true);
await run("android", { ...devices["Pixel 7"] }, (m, i) => i % 3 === 0 || m.type === "boss" || !!m.boss);
console.log(fail ? `\n${fail} falha(s)` : "\nTodas as missões funcionam no modo jogo!");
process.exit(fail ? 1 : 0);

// 🧪 Modo Avaliador (?dev=1): tudo liberado num save separado, sem tocar no progresso de verdade.
// Uso: node scripts/e2e-dev.mjs [url]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");
const URL_ = process.argv[2] ?? "http://localhost:4173/";
let fail = 0;
const ok = (n, c, info = "") => { console.log(`${c ? "✅" : "❌"} ${n}${c ? "" : " " + info}`); if (!c) fail++; };

async function journey(label, opts) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(opts);
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  // progresso de verdade de um jogador (não pode ser tocado)
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  await page.evaluate(() => { const s = JSON.parse(localStorage.getItem("correio-da-trama/save")); s.tips = 7; localStorage.setItem("correio-da-trama/save", JSON.stringify(s)); });
  await page.goto(URL_ + "?dev=1&w=5");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] selo do Modo Avaliador aparece`, await page.isVisible(".dev-badge"));
  ok(`[${label}] Mundo 5: nenhuma missão trancada`, (await page.locator(".mission-path .node.locked").count()) === 0);
  ok(`[${label}] Oficina liberada`, (await page.locator(".workshop-btn:not([disabled])").count()) === 1);
  await page.goto(URL_ + "?m=W2-05"); // sem ?dev: continua no modo (sessão)
  await page.waitForSelector(".say .tw");
  ok(`[${label}] o modo continua ao navegar`, await page.isVisible(".dev-badge"));
  ok(`[${label}] dá para pular para qualquer etapa`, (await page.locator(".flow-steps button[disabled]").count()) === 0);
  await page.evaluate(() => window.__game.go("create"));
  ok(`[${label}] botão "Colar a solução" na etapa Criar`, (await page.locator(".dev-solution").count()) === 1);
  const real = await page.evaluate(() => JSON.parse(localStorage.getItem("correio-da-trama/save")).tips);
  const dev = await page.evaluate(() => JSON.parse(localStorage.getItem("correio-da-trama/save-dev")).tips);
  ok(`[${label}] save de verdade intacto e save separado com moedas`, real === 7 && dev >= 9999, `${real} ${dev}`);
  await page.click(".dev-badge .btn");
  await page.waitForSelector(".planet-label, .mission-path, canvas");
  await page.waitForTimeout(500);
  ok(`[${label}] "Sair" desliga o modo`, !(await page.isVisible(".dev-badge")));
  ok(`[${label}] console sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}
await journey("desktop", { viewport: { width: 1366, height: 800 } });
await journey("android", { ...devices["Pixel 7"] });
console.log(fail ? `\n${fail} falha(s)` : "\nModo Avaliador ok nos dois aparelhos!");
process.exit(fail ? 1 : 0);

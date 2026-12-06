// F8: o jogo como app. Confere, no desktop e no Android emulado: o manifesto e os ícones (instalável),
// o service worker guardando o jogo e o Pyodide, o botão "📲 Instalar" e o jogo abrindo e rodando
// Python SEM internet depois do primeiro carregamento.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-pwa.mjs [url]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

async function journey(label, opts) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ ...opts, acceptDownloads: true });
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  const page = await ctx.newPage();
  page.setDefaultTimeout(60000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));

  await page.goto(URL_);
  await page.waitForSelector(".planet-label");
  // manifesto: o que o Chrome exige para oferecer "Instalar app"
  const man = await page.evaluate(async () => {
    const href = document.querySelector('link[rel="manifest"]')?.getAttribute("href");
    const m = await (await fetch(href)).json();
    const icons = await Promise.all(m.icons.map(async (i) => {
      const r = await fetch(i.src);
      const blob = await r.blob();
      const img = await createImageBitmap(blob);
      return { sizes: i.sizes, purpose: i.purpose, ok: r.ok && blob.type === "image/png" && `${img.width}x${img.height}` === i.sizes };
    }));
    return { m, icons };
  });
  ok(`[${label}] manifesto: nome, start_url, standalone e cores`, man.m.name === "Correio da Trama" && man.m.start_url === "./" && man.m.display === "standalone" && !!man.m.theme_color, JSON.stringify(man.m));
  ok(`[${label}] ícones 192 e 512 (e maskable) carregam no tamanho certo`, man.icons.every((i) => i.ok) && man.icons.some((i) => i.sizes === "192x192") && man.icons.some((i) => i.purpose === "maskable"), JSON.stringify(man.icons));

  // service worker: instala, guarda o jogo e o Python, e passa a controlar a página
  const sw = await page.evaluate(async () => {
    const reg = await navigator.serviceWorker.ready;
    const keys = await caches.keys();
    const cache = await caches.open(keys.find((k) => k.startsWith("correio-")));
    const has = async (p) => !!(await cache.match(new URL(p, location.href).href, { ignoreSearch: true }));
    return { active: !!reg.active, keys, wasm: await has("pyodide/pyodide.asm.wasm"), stdlib: await has("pyodide/python_stdlib.zip"), page: await has("./"), count: (await cache.keys()).length };
  });
  ok(`[${label}] service worker ativo e o cache tem a página, o Pyodide e a biblioteca do Python (${sw.count} arquivos)`, sw.active && sw.wasm && sw.stdlib && sw.page && sw.count > 10, JSON.stringify(sw));
  await page.reload();
  await page.waitForSelector(".planet-label");
  ok(`[${label}] depois de recarregar, a página é controlada pelo service worker`, await page.evaluate(() => !!navigator.serviceWorker.controller));

  // botão Instalar: aparece quando o navegador oferece (aqui simulamos o convite do Chrome)
  ok(`[${label}] sem convite do navegador, o botão Instalar fica escondido`, !(await page.isVisible(".install-btn")));
  await page.evaluate(() => {
    const ev = new Event("beforeinstallprompt", { cancelable: true });
    ev.prompt = () => { window.__prompted = true; return Promise.resolve(); };
    ev.userChoice = Promise.resolve({ outcome: "accepted" });
    window.dispatchEvent(ev);
  });
  await page.waitForSelector(".install-btn", { state: "visible" });
  if (label === "android" && process.env.PWA_SHOT) await page.screenshot({ path: process.env.PWA_SHOT });
  await page.click(".install-btn");
  await page.waitForFunction(() => window.__prompted === true);
  ok(`[${label}] com o convite, "📲 Instalar" aparece e abre a instalação do navegador`, !(await page.isVisible(".install-btn")));

  // ⚙️ Configurações: letra maior e levar o save para outro aparelho (exportar → importar)
  const KEY = "correio-da-trama/save";
  await page.evaluate((k) => {
    const s = JSON.parse(localStorage.getItem(k) ?? "{}");
    localStorage.setItem(k, JSON.stringify({ ...s, tips: 77, stars: { ...(s.stars ?? {}), "W0-01": 3 } }));
  }, KEY);
  await page.reload();
  await page.click(".settings-btn");
  const font0 = await page.evaluate((k) => JSON.parse(localStorage.getItem(k)).settings.fontSize, KEY);
  await page.click(".font-up");
  const font1 = await page.evaluate((k) => JSON.parse(localStorage.getItem(k)).settings.fontSize, KEY);
  ok(`[${label}] Configurações: A+ aumenta a letra do código (${font0} → ${font1})`, font1 === font0 + 1);
  const [dl] = await Promise.all([page.waitForEvent("download"), page.click(".export-save-btn")]);
  const file = (process.env.TMPDIR ?? "/tmp") + `/save-${label}.json`;
  await dl.saveAs(file);
  ok(`[${label}] Exportar save baixa um .json`, /correio-da-trama-save-.*\.json$/.test(dl.suggestedFilename()));
  await page.evaluate((k) => localStorage.removeItem(k), KEY);
  await page.reload();
  await page.waitForSelector(".planet-label");
  ok(`[${label}] save apagado (aparelho novo): 🪙 0`, (await page.textContent(".topbar .pill")).includes("🪙 0"));
  await page.click(".settings-btn");
  page.once("dialog", (d) => d.accept());
  await Promise.all([page.waitForEvent("load"), page.setInputFiles(".import-save-input", file)]);
  await page.waitForSelector(".planet-label");
  ok(`[${label}] Importar save devolve o progresso (🪙 77 e a letra ${font1}px)`, (await page.textContent(".topbar .pill")).includes("🪙 77")
    && (await page.evaluate((k) => JSON.parse(localStorage.getItem(k)).settings.fontSize, KEY)) === font1);

  // sem internet: o jogo abre uma missão e o Python roda
  await ctx.setOffline(true);
  await page.goto(URL_ + "?m=W0-01");
  await page.waitForSelector(".py-status.ok", { timeout: 90000 });
  await page.evaluate(() => window.__game.setCode('print("offline", 6 * 7)\n'));
  if (label === "android") await page.click('.mobile-tabs [data-tab="code"]');
  await page.click('.tools-main .btn:has-text("Rodar")');
  await page.waitForFunction(() => document.querySelector(".console")?.textContent.includes("offline 42"), null, { timeout: 30000 });
  ok(`[${label}] SEM INTERNET: a missão abre e o Python roda (offline 42)`, true);
  await page.goto(URL_ + "?w=0");
  await page.waitForSelector(".mission-path .node");
  ok(`[${label}] SEM INTERNET: o mapa do Mundo 0 abre`, true);
  await ctx.setOffline(false);
  ok(`[${label}] console do navegador sem erros`, errors.length === 0, errors.join("\n"));
  await browser.close();
}

await journey("desktop", { viewport: { width: 1366, height: 800 } });
await journey("android", { ...devices["Pixel 7"] });
console.log(fail ? `\n${fail} falha(s)` : "\nPWA ok: instalável e funciona offline nos dois aparelhos!");
process.exit(fail ? 1 : 0);

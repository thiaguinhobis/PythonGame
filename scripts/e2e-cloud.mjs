// ☁️ Save na nuvem (Gist do GitHub) no navegador, com um GitHub de mentira (nada sai para a internet).
// PC conecta e cria o Gist → celular conecta com o mesmo token e recebe o progresso → o celular avança,
// sincroniza, e o PC recebe ao abrir de novo. Também: token errado, nuvem travada (o jogo abre mesmo assim),
// token fora do save e desconectar.
// Uso: npm run build && npx vite preview --port 4173 &   e depois:  node scripts/e2e-cloud.mjs [url] [pasta-de-screenshots]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");

const URL_ = process.argv[2] ?? "http://localhost:4173/";
const SHOTS = process.argv[3] ?? null;
const KEY = "correio-da-trama/save", CLOUD = "correio-da-trama/cloud", FILE = "correio-da-trama-save.json";
const TOKEN = "ghp_tokenDeTesteDoThiago123";

let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "✅" : "❌"} ${name}${cond ? "" : " " + info}`); if (!cond) fail++; };

// GitHub de mentira: só o pedaço da API que o jogo usa
const gh = { gists: {}, next: 1, calls: [], mode: "ok" };
const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "authorization, accept, content-type, x-github-api-version",
  "access-control-allow-methods": "GET, POST, PATCH, OPTIONS", "access-control-expose-headers": "x-oauth-scopes" };
async function fakeGitHub(route) {
  const req = route.request();
  const url = new URL(req.url());
  if (req.method() === "OPTIONS") return route.fulfill({ status: 204, headers: cors });
  if (gh.mode === "down") return route.abort("internetdisconnected");
  if (gh.mode === "hang") return; // nunca responde
  gh.calls.push(`${req.method()} ${url.pathname}`);
  const json = (status, body, extra = {}) => route.fulfill({ status, headers: { ...cors, "content-type": "application/json", ...extra }, body: JSON.stringify(body) });
  if (req.headers()["authorization"] !== `Bearer ${TOKEN}`) return json(401, { message: "Bad credentials" });
  const view = (id) => ({ id, files: { [FILE]: { filename: FILE, truncated: false, content: gh.gists[id] } } });
  if (url.pathname === "/user") return json(200, { login: "thiago-teste" }, { "x-oauth-scopes": "gist" });
  if (url.pathname === "/gists" && req.method() === "GET") return json(200, Object.keys(gh.gists).map((id) => ({ id, files: { [FILE]: { filename: FILE } } })));
  if (url.pathname === "/gists" && req.method() === "POST") {
    const b = req.postDataJSON();
    const id = `gist${gh.next++}`;
    gh.gists[id] = b.files[FILE].content;
    gh.public = b.public;
    return json(201, view(id));
  }
  const m = url.pathname.match(/^\/gists\/(\w+)$/);
  if (m && gh.gists[m[1]] !== undefined) {
    if (req.method() === "PATCH") gh.gists[m[1]] = req.postDataJSON().files[FILE].content;
    return json(200, view(m[1]));
  }
  return json(404, { message: "Not Found" });
}
const cloudSave = () => JSON.parse(Object.values(gh.gists)[0] ?? "null");

const baseSave = (stars, tips) => ({ version: 3, codes: {}, stars, rewarded: { ...stars }, seals: ["badge"], tips, xp: 100, unlockedWorlds: [0, 1],
  manual: [], appearance: { name: "Thiago" }, mastery: {}, progress: {}, rank: "Novato",
  daily: { last: null, streak: 0, best: 0, offWeeks: [], history: {} }, stats: { seconds: 0, runs: 0, defeated: {} }, updatedAt: 1 });

async function device(label, opts, seed) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ ...opts, serviceWorkers: "block" });
  await ctx.addInitScript(() => localStorage.setItem("correio-da-trama/ui", "classico")); // 🗂️ este teste é do modo clássico
  await ctx.route("https://api.github.com/**", fakeGitHub);
  await ctx.addInitScript(([k, s]) => { if (!localStorage.getItem(k)) localStorage.setItem(k, s); }, [KEY, JSON.stringify(seed)]);
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error" && !/Failed to load resource|ERR_INTERNET_DISCONNECTED/.test(m.text())) errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const local = () => page.evaluate((k) => JSON.parse(localStorage.getItem(k)), KEY);
  const settings = async () => { await page.waitForSelector(".settings-btn"); await page.click(".settings-btn"); await page.waitForSelector(".cloud-box"); };
  const shot = async (name) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${label}-${name}.png` }); };
  await page.goto(URL_);
  await page.waitForSelector(".planet-label");
  return { browser, page, errors, local, settings, shot };
}

// 1) PC: token errado, depois o certo → cria o Gist secreto com o save do PC
const pc = await device("desktop", { viewport: { width: 1366, height: 800 } }, baseSave({ "W0-01": 3, "W0-02": 2 }, 40));
await pc.settings();
ok("[desktop] Configurações mostram o passo a passo com o link do token só com gist", (await pc.page.getAttribute(".cloud-steps a", "href")).includes("scopes=gist"));
await pc.page.fill(".cloud-token", "ghp_errado");
await pc.page.click(".cloud-connect");
await pc.page.waitForFunction(() => document.querySelector(".cloud-msg")?.textContent.includes("❌"));
ok("[desktop] token errado: explica o que conferir", (await pc.page.textContent(".cloud-msg")).includes("não aceitou esse token"));
await pc.shot("nuvem-conectar");
await pc.page.fill(".cloud-token", TOKEN);
await Promise.all([pc.page.waitForEvent("load", { timeout: 15000 }), pc.page.click(".cloud-connect")]);
await pc.page.waitForSelector(".planet-label");
ok("[desktop] conectar cria um Gist SECRETO com o save do PC", gh.public === false && cloudSave()?.stars["W0-01"] === 3, JSON.stringify(gh));
ok("[desktop] o token não vai para o save nem para o Gist", !JSON.stringify(await pc.local()).includes(TOKEN) && !Object.values(gh.gists)[0].includes(TOKEN));
await pc.settings();
ok("[desktop] status mostra conectado e a hora da sincronização", /Conectado como thiago-teste · última sincronização às \d\d:\d\d/.test(await pc.page.textContent(".cloud-status")));
await pc.shot("nuvem-conectado");

// 2) Celular com outro progresso: conecta com o mesmo token e recebe o do PC (sem perder o dele)
const cel = await device("android", { ...devices["Pixel 7"] }, baseSave({ "W1-01": 3 }, 10));
await cel.settings();
await cel.page.fill(".cloud-token", TOKEN);
await Promise.all([cel.page.waitForEvent("load", { timeout: 15000 }), cel.page.click(".cloud-connect")]);
await cel.page.waitForSelector(".planet-label");
let s = await cel.local();
ok("[android] celular recebe as estrelas do PC e mantém as dele", s.stars["W0-01"] === 3 && s.stars["W0-02"] === 2 && s.stars["W1-01"] === 3, JSON.stringify(s.stars));
ok("[android] a nuvem agora tem o progresso dos dois", cloudSave().stars["W1-01"] === 3 && cloudSave().stars["W0-01"] === 3);
ok("[android] usou o mesmo Gist (não criou outro)", Object.keys(gh.gists).length === 1);
await cel.settings();
await cel.shot("nuvem-conectado");

// 3) Celular avança (W0-03 ⭐⭐⭐) e toca em Sincronizar agora → o PC recebe ao abrir de novo
await cel.page.evaluate((k) => { const s = JSON.parse(localStorage.getItem(k)); s.stars["W0-03"] = 3; s.updatedAt = Date.now(); localStorage.setItem(k, JSON.stringify(s)); }, KEY);
await cel.page.reload();
await cel.settings();
await cel.page.click(".cloud-sync");
await cel.page.waitForFunction(() => /✅|❌/.test(document.querySelector(".cloud-msg")?.textContent ?? ""));
ok("[android] Sincronizar agora: tudo em dia e a nuvem com a missão nova", (await cel.page.textContent(".cloud-msg")).includes("Tudo em dia") && cloudSave().stars["W0-03"] === 3, await cel.page.textContent(".cloud-msg"));
const before = gh.calls.length;
await pc.page.reload();
await pc.page.waitForSelector(".planet-label");
s = await pc.local();
ok("[desktop] ao abrir, o PC puxa a missão feita no celular", s.stars["W0-03"] === 3 && s.stars["W1-01"] === 3, JSON.stringify(s.stars));
ok("[desktop] puxar ao abrir lê o Gist", gh.calls.slice(before).some((c) => c.startsWith("GET /gists/")));

// 4) Nuvem travada: o jogo abre mesmo assim (desiste em 4 s) e avisa nas Configurações
gh.mode = "hang";
const t0 = Date.now();
await pc.page.reload();
await pc.page.waitForSelector(".planet-label", { timeout: 15000 });
ok(`[desktop] nuvem travada: o mapa abre em ${((Date.now() - t0) / 1000).toFixed(1)} s, sem esperar para sempre`, Date.now() - t0 < 9000);
await pc.settings();
ok("[desktop] nuvem travada: Configurações avisam", (await pc.page.textContent(".cloud-status")).includes("demorou"));
gh.mode = "down";
await pc.page.click(".cloud-sync");
await pc.page.waitForFunction(() => document.querySelector(".cloud-msg")?.textContent.includes("❌"));
ok("[desktop] sem internet: Sincronizar explica que manda depois", (await pc.page.textContent(".cloud-msg")).includes("Sem internet"));
gh.mode = "ok";

// 5) Desconectar: volta o campo do token; o save local continua
pc.page.once("dialog", (d) => d.accept());
await pc.page.click(".cloud-disconnect");
await pc.page.waitForSelector(".cloud-token");
ok("[desktop] Desconectar apaga o token e mantém o progresso", (await pc.page.evaluate((k) => localStorage.getItem(k), CLOUD)) === null && (await pc.local()).stars["W0-03"] === 3);
ok("[desktop] console do navegador sem erros", pc.errors.length === 0, pc.errors.join("\n"));
ok("[android] console do navegador sem erros", cel.errors.length === 0, cel.errors.join("\n"));
await pc.browser.close();
await cel.browser.close();
console.log(fail ? `\n${fail} falha(s)` : "\nSave na nuvem funcionando nos dois aparelhos!");
process.exit(fail ? 1 : 0);

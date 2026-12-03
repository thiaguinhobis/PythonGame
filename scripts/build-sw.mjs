// Depois do vite build: gera dist/sw.js, o service worker que deixa o jogo funcionar offline (seção 14, F8).
// Ele guarda (precache) tudo o que o jogo precisa para abrir e rodar Python: a página, o JS/CSS,
// os ícones e o Pyodide. Os pacotes grandes do Mundo 7 (pandas e cia., arquivos .whl) entram no cache
// na primeira vez em que forem usados. A versão do cache muda sozinha a cada build (hash dos arquivos).
import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, relative, sep } from "node:path";

const DIST = process.argv[2] ?? "dist";
const files = [];
const walk = (dir) => {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) walk(p);
    else files.push(relative(DIST, p).split(sep).join("/"));
  }
};
walk(DIST);
const precache = files.filter((f) => f !== "sw.js" && !f.endsWith(".whl")).sort();
const hash = createHash("sha256");
for (const f of files.sort()) hash.update(f).update(readFileSync(join(DIST, f)));
const version = hash.digest("hex").slice(0, 12);

const sw = `// Gerado por scripts/build-sw.mjs: não edite à mão.
const VERSION = ${JSON.stringify(version)};
const CACHE = "correio-" + VERSION;
const PRECACHE = ${JSON.stringify(["./", ...precache], null, 1)};

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("correio-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;
  if (req.mode === "navigate") {
    // a página: rede primeiro (pega a versão nova); sem internet, a que está guardada
    event.respondWith(fetch(req).catch(() => caches.match("./", { cacheName: CACHE }).then((r) => r || caches.match(req, { ignoreSearch: true }))));
    return;
  }
  // o resto: cache primeiro; o que não estava guardado (pandas, por exemplo) entra no cache ao chegar
  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok && res.type === "basic") {
        const copy = res.clone();
        caches.open(CACHE).then((cache) => cache.put(req, copy));
      }
      return res;
    })),
  );
});
`;
writeFileSync(join(DIST, "sw.js"), sw);
const mb = precache.reduce((n, f) => n + statSync(join(DIST, f)).size, 0) / 1e6;
console.log(`sw.js: versão ${version}, ${precache.length} arquivos guardados para offline (${mb.toFixed(1)} MB)`);

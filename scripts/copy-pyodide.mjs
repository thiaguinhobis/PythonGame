// Copia os arquivos do Pyodide (o Python que roda no navegador) de node_modules
// para public/pyodide, para o jogo funcionar sem depender de CDN.
// Também baixa (uma vez) os pacotes do Mundo 7+ (pandas e dependências) para node_modules/pyodide,
// de onde servem ao validador no Node e são copiados para o jogo. Assim o jogo funciona offline.
import { cpSync, mkdirSync, existsSync, readFileSync, writeFileSync, statSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join } from "node:path";

const src = join("node_modules", "pyodide");
const dest = join("public", "pyodide");
if (!existsSync(src)) {
  console.log("pyodide ainda não instalado; pulando cópia.");
  process.exit(0);
}
mkdirSync(dest, { recursive: true });
for (const f of ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]) {
  cpSync(join(src, f), join(dest, f));
}

// pacotes extras: o pacote e tudo de que ele depende (lido do pyodide-lock.json)
export const EXTRA_PACKAGES = ["pandas"];
const lock = JSON.parse(readFileSync(join(src, "pyodide-lock.json"), "utf8"));
const version = JSON.parse(readFileSync(join(src, "package.json"), "utf8")).version;
const need = new Set();
const visit = (name) => {
  const p = lock.packages[name];
  if (!p || need.has(name)) return;
  need.add(name);
  for (const d of p.depends ?? []) visit(d);
};
EXTRA_PACKAGES.forEach(visit);

async function download(url, file) {
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    writeFileSync(file, Buffer.from(await r.arrayBuffer()));
  } catch {
    // atrás de proxy, o fetch do Node pode falhar: o curl respeita HTTPS_PROXY
    execFileSync("curl", ["-sSfL", "-o", file, url]);
  }
}

let fetched = 0;
for (const name of need) {
  const file = lock.packages[name].file_name;
  const local = join(src, file);
  if (!existsSync(local) || statSync(local).size === 0) {
    try {
      await download(`https://cdn.jsdelivr.net/pyodide/v${version}/full/${file}`, local);
      fetched++;
    } catch (e) {
      console.log(`⚠️ não consegui baixar ${file} (${e.message}). As missões com pandas (Mundo 7) vão falhar até rodar "npm run copy-pyodide" com internet.`);
      continue;
    }
  }
  cpSync(local, join(dest, file));
}
console.log(`Pyodide copiado para public/pyodide (+ ${need.size} pacotes extras, ${fetched} baixados agora)`);

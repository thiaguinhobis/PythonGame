// Copia os arquivos do Pyodide (o Python que roda no navegador) de node_modules
// para public/pyodide, para o jogo funcionar sem depender de CDN.
import { cpSync, mkdirSync, existsSync } from "node:fs";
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
console.log("Pyodide copiado para public/pyodide");

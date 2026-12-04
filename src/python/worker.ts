/// <reference lib="webworker" />
// Web Worker: aqui roda o Python (Pyodide). A interface nunca trava esperando o Python.

// Arquivos .py do runtime do jogo, embutidos como texto pelo Vite
const gameFiles = import.meta.glob("./game/*.py", { query: "?raw", import: "default", eager: true }) as Record<string, string>;
// Registro único da API (MUNDO_PROGRAMAVEL.md, seção 7): objetos, métodos, atributos ao vivo e bloqueios
import registry from "../../content/api/registry.json?raw";

type PyHandle = (req: string) => string;
let handle: PyHandle | null = null;
let pyodide: { loadPackagesFromImports(code: string): Promise<unknown> } | null = null;

async function init(baseUrl: string, rules: string) {
  const indexURL = new URL("pyodide/", baseUrl).href;
  const mod = await import(/* @vite-ignore */ indexURL + "pyodide.mjs");
  const py = await mod.loadPyodide({ indexURL });
  pyodide = py;
  py.FS.mkdirTree("/game");
  for (const [path, text] of Object.entries(gameFiles)) {
    py.FS.writeFile("/game/" + path.split("/").pop(), text);
  }
  py.runPython("import sys; sys.path.insert(0, '/game'); import runtime");
  const runtime = py.globals.get("runtime");
  runtime.configure(rules);
  runtime.configure_api(registry);
  handle = runtime.handle as PyHandle;
}

self.onmessage = async (ev: MessageEvent) => {
  const msg = ev.data;
  try {
    if (msg.type === "init") {
      await init(msg.baseUrl, msg.rules);
      self.postMessage({ type: "ready", id: msg.id });
    } else if (msg.type === "packages") {
      // pandas e dependências vêm de public/pyodide (baixados no npm install): funciona offline
      await pyodide!.loadPackagesFromImports(msg.code);
      self.postMessage({ type: "ready", id: msg.id });
    } else if (msg.type === "run") {
      if (!handle) throw new Error("Python ainda não carregou");
      const out = handle(JSON.stringify(msg.request));
      self.postMessage({ type: "result", id: msg.id, result: JSON.parse(out) });
    }
  } catch (err) {
    self.postMessage({ type: "fatal", id: msg.id, message: String(err) });
  }
};

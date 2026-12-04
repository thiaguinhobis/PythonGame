// Carrega o MESMO runtime Python do jogo, mas no Node (para testes e validador).
import { loadPyodide } from "pyodide";
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

const GAME_DIR = "src/python/game";

/** packages: pacotes extras para carregar antes (ex.: ["pandas"] no Mundo 7). Vêm dos .whl locais em node_modules/pyodide. */
export async function createRuntime({ packages = [] } = {}) {
  const py = await loadPyodide();
  if (packages.length) await py.loadPackage(packages, { messageCallback: () => {} });
  py.FS.mkdirTree("/game");
  for (const f of readdirSync(GAME_DIR).filter((f) => f.endsWith(".py"))) {
    py.FS.writeFile(`/game/${f}`, readFileSync(join(GAME_DIR, f), "utf8"));
  }
  py.runPython("import sys; sys.path.insert(0, '/game'); import runtime");
  const rules = readFileSync("content/errors/translations.json", "utf8");
  py.globals.get("runtime").configure(rules);
  py.globals.get("runtime").configure_api(readFileSync("content/api/registry.json", "utf8"));
  const handle = py.globals.get("runtime").handle;
  return {
    run(request) {
      return JSON.parse(handle(JSON.stringify(request)));
    },
  };
}

export function loadScene(id) {
  return JSON.parse(readFileSync(`content/scenes/${id}.json`, "utf8"));
}

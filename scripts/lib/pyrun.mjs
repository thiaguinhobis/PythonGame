// Carrega o MESMO runtime Python do jogo, mas no Node (para testes e validador).
import { loadPyodide } from "pyodide";
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

const GAME_DIR = "src/python/game";

export async function createRuntime() {
  const py = await loadPyodide();
  py.FS.mkdirTree("/game");
  for (const f of readdirSync(GAME_DIR).filter((f) => f.endsWith(".py"))) {
    py.FS.writeFile(`/game/${f}`, readFileSync(join(GAME_DIR, f), "utf8"));
  }
  py.runPython("import sys; sys.path.insert(0, '/game'); import runtime");
  const rules = readFileSync("content/errors/translations.json", "utf8");
  py.globals.get("runtime").configure(rules);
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

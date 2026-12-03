// Barra de símbolos para o celular: os caracteres que o teclado esconde.
import { indentLess, insertTab } from "@codemirror/commands";
import type { CodeEditor } from "./editor";

const PAIRS: Record<string, string> = { "(": ")", "[": "]", "{": "}", '"': '"', "'": "'" };
const SYMBOLS = ["(", ")", '"', "'", ":", "=", "_", ".", ",", "[", "]", "{", "}", "#", "+", "-", "*", "/", "<", ">", "TAB", "⇤"];

export function createSymbolBar(editor: CodeEditor): HTMLElement {
  const bar = document.createElement("div");
  bar.className = "symbol-bar";
  bar.setAttribute("role", "toolbar");
  bar.setAttribute("aria-label", "Símbolos");
  for (const s of SYMBOLS) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = s;
    b.setAttribute("aria-label", s === "⇤" ? "Diminuir recuo" : s === "TAB" ? "Recuar 4 espaços" : s);
    // pointerdown + preventDefault: não tira o foco do editor (o teclado não fecha)
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (s === "TAB") insertTab(editor.view);
      else if (s === "⇤") indentLess(editor.view);
      else if (PAIRS[s]) {
        // abre e fecha juntos, e deixa o cursor no meio: ( | )
        editor.insert(s + PAIRS[s]);
        moveLeft(editor);
      } else editor.insert(s);
      editor.focus();
    });
    bar.appendChild(b);
  }
  return bar;
}

function moveLeft(editor: CodeEditor) {
  const v = editor.view;
  const pos = v.state.selection.main.head - 1;
  v.dispatch({ selection: { anchor: pos } });
}

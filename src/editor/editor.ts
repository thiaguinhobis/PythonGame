// Editor de código (CodeMirror 6) com Python, destaque da linha atual e marca de erro.
import { EditorView, keymap, lineNumbers, highlightActiveLine, Decoration, type DecorationSet, drawSelection } from "@codemirror/view";
import { EditorState, StateEffect, StateField, Compartment, type Extension } from "@codemirror/state";
import { python } from "@codemirror/lang-python";
import { indentUnit, bracketMatching, syntaxHighlighting, defaultHighlightStyle, indentOnInput } from "@codemirror/language";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { autocompletion, closeBrackets, closeBracketsKeymap, type CompletionContext } from "@codemirror/autocomplete";
import { apiContext, isOpen, meName, REGISTRY, type ApiObject } from "../game/api";

// ---- destaque de linha (passo a passo) e de erro ----
const setRunLine = StateEffect.define<number | null>();
const setErrorLine = StateEffect.define<number | null>();

function lineField(effect: typeof setRunLine, cls: string) {
  return StateField.define<DecorationSet>({
    create: () => Decoration.none,
    update(deco, tr) {
      deco = deco.map(tr.changes);
      for (const e of tr.effects) {
        if (e.is(effect)) {
          const n = e.value;
          if (n == null || n < 1 || n > tr.state.doc.lines) deco = Decoration.none;
          else deco = Decoration.set([Decoration.line({ class: cls }).range(tr.state.doc.line(n).from)]);
        }
      }
      // ao editar, o erro antigo some
      if (tr.docChanged && effect === setErrorLine) deco = Decoration.none;
      return deco;
    },
    provide: (f) => EditorView.decorations.from(f),
  });
}
const runLineField = lineField(setRunLine, "cm-run-line");
const errorLineField = lineField(setErrorLine, "cm-error-line");

// ---- autocompletar da API do mundo: sai do registro único (content/api/registry.json) ----
// Só aparece o que já foi ensinado (os mesmos cadeados do Python); o personagem aparece com o nome do jogador.
function objectsInScope() {
  const save = apiContext.save;
  const me = save ? meName(save) : "courier";
  const found: { name: string; obj: ApiObject }[] = [];
  for (const obj of REGISTRY.objects) {
    if (obj.enforce && apiContext.unlocked !== null && !apiContext.unlocked.includes(obj.unlocked_by) && obj.id !== "player") continue;
    for (const n of obj.names) found.push({ name: n === "{me}" ? me : n, obj });
  }
  return found;
}

function apiCompletions(ctx: CompletionContext) {
  const scope = objectsInScope();
  const m = ctx.matchBefore(/(\w+)\.\w*$/);
  if (!m) {
    // nome do objeto (thi → thiago, par → pardal)
    const w = ctx.matchBefore(/\w{2,}$/);
    if (!w) return null;
    const options = scope.filter((o) => o.name.startsWith(w.text) && o.name !== w.text)
      .map((o) => ({ label: o.name, detail: o.obj.icon, info: o.obj.title_pt, type: "variable" }));
    return options.length ? { from: w.from, options } : null;
  }
  const name = m.text.split(".")[0];
  const hit = scope.find((o) => o.name === name);
  if (!hit) return null;
  const me = hit.name;
  return {
    from: m.from + name.length + 1,
    options: hit.obj.members.filter((mb) => isOpen(mb, hit.obj, apiContext.unlocked)).map((mb) => ({
      label: mb.name,
      detail: mb.kind === "method" ? mb.sig ?? "()" : mb.live ? "ao vivo" : "só leitura",
      info: `${mb.doc_pt} Ex.: ${mb.example.split("{me}").join(me)}`,
      apply: mb.kind === "method" ? mb.apply ?? `${mb.name}()` : mb.name,
      type: mb.kind === "method" ? "method" : "property",
    })),
  };
}

export interface EditorOptions {
  parent: HTMLElement;
  doc: string;
  onChange?: (code: string) => void;
  onRun?: () => void;
  onTest?: () => void;
  fontSize?: number;
}

export class CodeEditor {
  view: EditorView;
  private fontCompartment = new Compartment();
  private readOnly = new Compartment();

  constructor(opts: EditorOptions) {
    const runKeys = keymap.of([
      { key: "Mod-Enter", run: () => { opts.onRun?.(); return true; } },
      { key: "Mod-Shift-Enter", run: () => { opts.onTest?.(); return true; } },
    ]);
    const extensions: Extension[] = [
      runKeys,
      lineNumbers(),
      history(),
      drawSelection(),
      highlightActiveLine(),
      bracketMatching(),
      closeBrackets(),
      indentOnInput(),
      indentUnit.of("    "),
      EditorState.tabSize.of(4),
      python(),
      syntaxHighlighting(defaultHighlightStyle, { fallback: true }),
      autocompletion({ override: [apiCompletions], activateOnTyping: true }),
      keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, indentWithTab]),
      runLineField,
      errorLineField,
      this.fontCompartment.of(fontTheme(opts.fontSize ?? 15)),
      this.readOnly.of(EditorState.readOnly.of(false)),
      EditorView.updateListener.of((u) => { if (u.docChanged) opts.onChange?.(u.state.doc.toString()); }),
      EditorView.contentAttributes.of({ autocapitalize: "off", autocorrect: "off", spellcheck: "false", "aria-label": "Editor de código Python" }),
    ];
    this.view = new EditorView({ state: EditorState.create({ doc: opts.doc, extensions }), parent: opts.parent });
  }

  get code() {
    return this.view.state.doc.toString();
  }

  setCode(code: string) {
    this.view.dispatch({ changes: { from: 0, to: this.view.state.doc.length, insert: code } });
  }

  /** Acende a linha que está rodando (null apaga). */
  highlightLine(line: number | null) {
    this.view.dispatch({ effects: setRunLine.of(line) });
    if (line && line <= this.view.state.doc.lines) {
      const pos = this.view.state.doc.line(line).from;
      this.view.dispatch({ effects: EditorView.scrollIntoView(pos, { y: "nearest" }) });
    }
  }

  markError(line: number | null) {
    this.view.dispatch({ effects: setErrorLine.of(line) });
  }

  setFontSize(px: number) {
    this.view.dispatch({ effects: this.fontCompartment.reconfigure(fontTheme(px)) });
  }

  setReadOnly(ro: boolean) {
    this.view.dispatch({ effects: this.readOnly.reconfigure(EditorState.readOnly.of(ro)) });
  }

  /** Insere texto no cursor (usado pela barra de símbolos do celular). */
  insert(text: string) {
    const v = this.view;
    const { from, to } = v.state.selection.main;
    v.dispatch({ changes: { from, to, insert: text }, selection: { anchor: from + text.length } });
    v.focus();
  }

  focus() {
    this.view.focus();
  }
}

function fontTheme(px: number) {
  return EditorView.theme({ "&": { fontSize: px + "px" }, ".cm-content": { fontFamily: "var(--mono)" } });
}

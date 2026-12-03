// Editor de código (CodeMirror 6) com Python, destaque da linha atual e marca de erro.
import { EditorView, keymap, lineNumbers, highlightActiveLine, Decoration, type DecorationSet, drawSelection } from "@codemirror/view";
import { EditorState, StateEffect, StateField, Compartment, type Extension } from "@codemirror/state";
import { python } from "@codemirror/lang-python";
import { indentUnit, bracketMatching, syntaxHighlighting, defaultHighlightStyle, indentOnInput } from "@codemirror/language";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { autocompletion, closeBrackets, closeBracketsKeymap, type CompletionContext } from "@codemirror/autocomplete";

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

// ---- autocompletar da API do mundo ----
const API: Record<string, { label: string; detail: string; info: string; apply?: string }[]> = {
  courier: [
    { label: "walk", apply: "walk()", detail: "(steps)", info: "Anda N passos para a frente. Ex.: courier.walk(3)" },
    { label: "turn", apply: 'turn("left")', detail: '("left" | "right")', info: "Vira para a esquerda ou direita." },
    { label: "pick_up", apply: "pick_up()", detail: "()", info: "Pega o pacote que está na frente." },
    { label: "deliver", apply: "deliver()", detail: "()", info: "Entrega o pacote para quem está na frente." },
    { label: "jump", apply: "jump()", detail: "()", info: "Pula por cima da casa da frente." },
    { label: "say", apply: 'say("")', detail: "(text)", info: "Mostra um balão de fala." },
    { label: "look", apply: "look()", detail: "()", info: 'O que há na frente: "floor", "wall", "package"...' },
    { label: "position", detail: "(x, y, z)", info: "Posição atual." },
    { label: "facing", detail: '"north"...', info: "Para onde o entregador olha." },
  ],
};

function apiCompletions(ctx: CompletionContext) {
  const m = ctx.matchBefore(/(\w+)\.\w*$/);
  if (!m) return null;
  const obj = m.text.split(".")[0];
  const items = API[obj];
  if (!items) return null;
  return {
    from: m.from + obj.length + 1,
    options: items.map((i) => ({ label: i.label, detail: i.detail, info: i.info, apply: i.apply ?? i.label, type: "method" })),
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

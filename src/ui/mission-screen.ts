// Tela de Missão: liga editor + Python + cena 3D + console + variáveis + testes.
import { CodeEditor } from "../editor/editor";
import { createSymbolBar } from "../editor/symbolbar";
import { GameScene } from "../engine/scene3d";
import { PythonBridge, TimeoutError } from "../python/bridge";
import type { Action, HistoryEntry, Mode, PyError, RunResult, Scene, Vars } from "../python/types";
import { storeSave, type SaveData } from "../state/save";
import { clear, h } from "./dom";

const NPC: Record<string, { name: string; icon: string }> = {
  pip: { name: "Pip", icon: "🤖" },
  marga: { name: "Chefe Marga", icon: "👩‍💼" },
  bento: { name: "Seu Bento", icon: "👴" },
  nanda: { name: "Tia Nanda", icon: "🛍️" },
};

const TIMEOUT_ERROR: PyError = {
  type: "Timeout", line: null, col: null, monster: "🎠 Carrossel Infinito",
  pt: "Carrossel Infinito! O programa demorou demais e o Pip puxou o freio de mão. Algum loop nunca termina?",
  original: "Timeout: the program took longer than 8 seconds",
};

export interface Mission {
  id: string;
  title: string;
  scene?: string;
  seals_required?: string[];
  briefing?: { npc: string; pt: string }[];
  hints?: string[];
  create: { starter_code: string; task_pt: string; tests: unknown[]; two_star?: Record<string, unknown> };
}

type Tab = "scene" | "code" | "console" | "lesson";

export class MissionScreen {
  private editor!: CodeEditor;
  private scene3d!: GameScene;
  private els: Record<string, HTMLElement> = {};
  private busy = false;
  private stepper: { res: RunResult; i: number } | null = null;
  private playSignal = { cancelled: false };
  private sameErrorCount = 0;
  private lastErrorRule: string | null = null;
  private mobile = matchMedia("(max-width: 820px)");

  constructor(
    private root: HTMLElement,
    private bridge: PythonBridge,
    private mission: Mission,
    private sceneData: Scene | null,
    private save: SaveData,
    private onBack?: () => void,
  ) {
    this.build();
  }

  // ---------- montagem da tela ----------
  private build() {
    const s = this.save;
    const tabs: [Tab, string][] = [["scene", "🎬 Cena"], ["code", "⌨️ Código"], ["console", "🖥️ Console"], ["lesson", "📘 Aula"]];
    const tabBar = h("nav", { class: "mobile-tabs", role: "tablist" },
      ...tabs.map(([id, label]) => h("button", { role: "tab", "data-tab": id, onclick: () => this.showTab(id) }, label)));

    this.els.pyStatus = h("span", { class: "pill py-status" }, "🐍 Carregando o Python…");
    this.els.fuel = h("span", { class: "pill", title: "Combustível gasto" }, "⛽ 0");
    this.els.stars = h("span", { class: "pill", title: "Estrelas" }, "☆☆☆");
    const top = h("header", { class: "topbar" },
      this.onBack
        ? h("button", { class: "btn small back-btn", title: "Voltar ao mapa estelar", onclick: () => this.onBack?.() }, "🗺️ Mapa")
        : h("div", { class: "brand" }, h("span", { class: "logo" }, "📦"), h("span", {}, "Correio da Trama")),
      h("div", { class: "mission-title" }, this.mission.title),
      h("div", { class: "pills" }, this.els.fuel, this.els.stars, h("span", { class: "pill" }, `🪙 ${s.tips}`), this.els.pyStatus),
    );

    // painéis
    const sceneHost = h("div", { class: "scene-host" });
    const scenePane = h("section", { class: "pane pane-scene", "data-pane": "scene", "aria-label": "Cena" }, sceneHost);

    this.els.lesson = h("div", { class: "lesson" });
    const lessonPane = h("section", { class: "pane pane-lesson", "data-pane": "lesson", "aria-label": "Aula e diálogo" }, this.els.lesson);

    const editorHost = h("div", { class: "editor-host" });
    const codePane = h("section", { class: "pane pane-code", "data-pane": "code", "aria-label": "Código" }, editorHost);

    this.els.console = h("div", { class: "console", role: "log", "aria-live": "polite" });
    this.els.vars = h("div", { class: "vars" });
    this.els.tests = h("div", { class: "tests" });
    const outTabs: [string, string][] = [["console", "Console"], ["vars", "Variáveis"], ["tests", "Testes"]];
    this.els.outTabs = h("div", { class: "out-tabs", role: "tablist" },
      ...outTabs.map(([id, label]) => h("button", { role: "tab", "data-out": id, onclick: () => this.showOut(id) }, label)));
    const consolePane = h("section", { class: "pane pane-console", "data-pane": "console", "aria-label": "Console" },
      this.els.outTabs, h("div", { class: "out-body" }, this.els.console, this.els.vars, this.els.tests));

    // barra de botões
    const btn = (id: string, label: string, title: string, fn: () => void, cls = "") =>
      (this.els[id] = h("button", { class: `btn ${cls}`, title, onclick: fn }, label));
    this.els.mainTools = h("div", { class: "tools-main" },
      btn("run", "▶ Rodar", "Rodar (Ctrl+Enter)", () => this.execute("run"), "primary"),
      btn("step", "⏭ Passo", "Rodar linha por linha", () => this.execute("step")),
      btn("test", "🧪 Testar", "Testar (Ctrl+Shift+Enter)", () => this.execute("test")),
      btn("hint", "💡 Dica", "Pedir uma dica ao Pip", () => this.showHint()),
      btn("speed", `${s.settings.speed}×`, "Velocidade da animação", () => this.toggleSpeed(), "small"),
      btn("reset", "↺", "Voltar ao código inicial", () => this.resetCode(), "small"),
    );
    this.els.stepLabel = h("span", { class: "step-label" }, "");
    this.els.stepTools = h("div", { class: "tools-step", hidden: true },
      btn("stepPrev", "◀", "Passo anterior", () => this.stepTo(-1)),
      btn("stepNext", "Próximo ▶", "Próximo passo", () => this.stepTo(+1), "primary"),
      btn("stepEnd", "⏭ Fim", "Ir até o fim", () => this.stepTo(Infinity)),
      this.els.stepLabel,
      btn("stepExit", "✖ Sair", "Sair do passo a passo", () => this.exitStep(), "small"),
    );
    const tools = h("div", { class: "tools" }, this.els.mainTools, this.els.stepTools);

    this.els.main = h("main", { class: "mission", "data-tab": "code" }, scenePane, lessonPane, codePane, tools, consolePane);
    this.root.append(top, tabBar, this.els.main);

    // editor
    const saved = s.codes[this.mission.id];
    this.editor = new CodeEditor({
      parent: editorHost,
      doc: saved ?? this.mission.create.starter_code,
      fontSize: s.settings.fontSize,
      onChange: (code) => { s.codes[this.mission.id] = code; storeSave(s); },
      onRun: () => this.execute("run"),
      onTest: () => this.execute("test"),
    });
    codePane.append(createSymbolBar(this.editor));

    // cena 3D
    const lowPower = this.mobile.matches || (navigator.hardwareConcurrency ?? 8) <= 4;
    this.scene3d = new GameScene(sceneHost, { lowPower, reducedMotion: s.settings.reducedMotion });
    this.scene3d.speed = s.settings.speed;
    if (this.sceneData) this.scene3d.load(this.sceneData);

    this.renderLesson();
    this.showOut("console");
    this.showTab("code");
    this.bridge.onStatus = (st) => {
      this.els.pyStatus.textContent = st === "ready" ? "🐍 Python pronto" : st === "loading" ? "🐍 Carregando o Python…" : "🐍 Reiniciando…";
      this.els.pyStatus.classList.toggle("ok", st === "ready");
    };
    this.bridge.ready().then(() => this.bridge.onStatus("ready")).catch((e) => {
      this.els.pyStatus.textContent = "🐍 Falhou ao carregar";
      console.error(e);
    });
  }

  /** Chegada pela nave (depois da cinemática do mapa). */
  arrive() {
    this.showTab("scene"); // no celular, mostra a cena para ver a nave pousar
    return this.scene3d.playArrival();
  }

  dispose() {
    this.playSignal.cancelled = true;
    this.bridge.onStatus = () => {};
    this.scene3d.dispose();
    this.editor.view.destroy();
    clear(this.root);
  }

  private renderLesson() {
    const L = this.els.lesson;
    clear(L);
    for (const line of this.mission.briefing ?? []) {
      const npc = NPC[line.npc] ?? { name: line.npc, icon: "💬" };
      L.append(h("div", { class: "say" }, h("span", { class: "who", "aria-hidden": "true" }, npc.icon),
        h("div", {}, h("b", {}, npc.name), h("p", {}, line.pt))));
    }
    L.append(h("div", { class: "task" }, h("b", {}, "📦 Pedido: "), this.mission.create.task_pt));
    this.els.pip = h("div", { class: "say pip-live", hidden: true });
    L.append(this.els.pip);
  }

  private pipSays(text: string) {
    const p = this.els.pip;
    clear(p);
    p.append(h("span", { class: "who", "aria-hidden": "true" }, "🤖"), h("div", {}, h("b", {}, "Pip"), h("p", {}, text)));
    p.hidden = false;
  }

  private showTab(tab: Tab) {
    this.els.main.dataset.tab = tab;
    this.root.querySelectorAll<HTMLButtonElement>(".mobile-tabs button").forEach((b) =>
      b.setAttribute("aria-selected", String(b.dataset.tab === tab)));
    if (tab === "scene") window.dispatchEvent(new Event("resize"));
  }

  private showOut(id: string) {
    for (const k of ["console", "vars", "tests"]) this.els[k].hidden = k !== id;
    this.els.outTabs.querySelectorAll<HTMLButtonElement>("button").forEach((b) =>
      b.setAttribute("aria-selected", String(b.dataset.out === id)));
  }

  private setBusy(b: boolean) {
    this.busy = b;
    for (const id of ["run", "step", "test", "reset"]) (this.els[id] as HTMLButtonElement).disabled = b;
    this.editor.setReadOnly(b);
  }

  // ---------- rodar ----------
  private async execute(mode: Mode) {
    if (this.busy) return;
    if (this.stepper) this.exitStep();
    this.setBusy(true);
    this.playSignal.cancelled = true;
    this.playSignal = { cancelled: false };
    this.editor.markError(null);
    this.editor.highlightLine(null);
    this.scene3d.reset();
    clear(this.els.console);
    this.els.pip.hidden = true;
    try {
      const res = await this.runWithInputs(mode);
      if (!res) return;
      if (mode === "step") return this.startStep(res);
      await this.present(res);
    } finally {
      this.setBusy(false);
    }
  }

  /** Roda o programa; se ele pedir input(), pergunta ao jogador e roda de novo com as respostas. */
  private async runWithInputs(mode: Mode): Promise<RunResult | null> {
    const inputs: string[] = [];
    for (;;) {
      let res: RunResult;
      try {
        res = await this.bridge.run({
          code: this.editor.code, mode, inputs,
          seals: this.mission.seals_required ?? ["badge"],
          scene: this.sceneData,
          tests: this.mission.create.tests,
          two_star: this.mission.create.two_star,
        });
      } catch (err) {
        if (err instanceof TimeoutError) {
          this.showError(TIMEOUT_ERROR);
          this.showTab("console");
          return null;
        }
        throw err;
      }
      if (res.status !== "need_input") return res;
      // pergunta ao jogador no console
      this.renderStdout(res.stdout);
      if (this.mobile.matches) this.showTab("console");
      this.showOut("console");
      inputs.push(await this.askInput());
    }
  }

  private askInput(): Promise<string> {
    return new Promise((resolve) => {
      const field = h("input", { class: "console-input", type: "text", "aria-label": "Resposta para o input()", autocomplete: "off", autocapitalize: "off" });
      const row = h("form", { class: "input-row" }, h("span", { class: "caret" }, "›"), field, h("button", { class: "btn small", type: "submit" }, "Enter"));
      row.addEventListener("submit", (e) => {
        e.preventDefault();
        row.remove();
        resolve(field.value);
      });
      this.els.console.append(row);
      setTimeout(() => field.focus(), 30);
    });
  }

  private renderStdout(text: string) {
    clear(this.els.console);
    if (text) this.els.console.append(h("pre", { class: "stdout" }, text));
  }

  /** Mostra o resultado de "Rodar" ou "Testar": saída, animação, erro, testes. */
  private async present(res: RunResult) {
    const isTest = res.mode === "test";
    if (!isTest) this.renderStdout(res.stdout);
    for (const w of res.warnings ?? []) this.els.console.append(h("div", { class: "warn" }, "⚠️ ", w.pt));
    if (res.final_vars?.global) this.renderVars(res.final_vars);
    if (isTest) this.renderTests(res);

    const hasActions = res.actions.length > 0;
    if (hasActions) {
      if (this.mobile.matches) this.showTab("scene");
      await this.scene3d.play(res.actions, (_i, a) => this.onAction(a), this.playSignal);
      this.editor.highlightLine(null);
    }
    if (res.error) {
      this.showError(res.error);
      if (this.mobile.matches) this.showTab("console");
    } else if (isTest) {
      this.showOut("tests");
      if (this.mobile.matches) this.showTab("console");
      this.sameErrorCount = 0;
    } else {
      if (res.world?.all_delivered) this.pipSays("Entrega feita! 🎉 Agora clique em 🧪 Testar para ganhar as estrelas.");
      else if (!res.stdout && !hasActions) this.pipSays("Seu programa rodou, mas não mostrou nada nem mexeu no mundo.");
      if (this.mobile.matches && !hasActions && res.stdout) this.showTab("console");
      this.sameErrorCount = 0;
    }
  }

  private onAction(a: Action) {
    if (a.line) this.editor.highlightLine(a.line);
    this.els.fuel.textContent = `⛽ ${a.fuel}`;
  }

  private showError(err: PyError) {
    if (err.line) this.editor.markError(err.line);
    const card = h("div", { class: "pip-error", role: "alert" },
      h("div", { class: "monster" }, err.monster || "🐛"),
      h("p", {}, h("b", {}, "Pip: "), err.pt),
      err.line ? h("p", { class: "where" }, `➜ Linha ${err.line}`) : null,
      h("details", {}, h("summary", {}, "Ver mensagem original (em inglês)"), h("pre", {}, err.original)),
    );
    this.els.console.append(card);
    this.showOut("console");
    this.pipSays(err.line ? `Opa! ${err.monster} apareceu na linha ${err.line}. Veja o console.` : `Opa! ${err.monster} apareceu. Veja o console.`);
    // 3 vezes o mesmo erro: o Pip oferece a dica 1
    const rule = err.rule ?? err.type;
    this.sameErrorCount = rule === this.lastErrorRule ? this.sameErrorCount + 1 : 1;
    this.lastErrorRule = rule;
    if (this.sameErrorCount >= 3 && this.mission.hints?.length) {
      this.els.console.append(h("div", { class: "hint-offer" }, "💡 Esse erro apareceu 3 vezes seguidas. Quer uma dica? ",
        h("button", { class: "btn small", onclick: () => this.showHint() }, "Ver dica")));
    }
  }

  private hintLevel = 0;
  private showHint() {
    const hints = this.mission.hints ?? [];
    if (!hints.length) return this.pipSays("Nesta missão eu não tenho dicas. Leia o pedido de novo, com calma!");
    const text = hints[Math.min(this.hintLevel, hints.length - 1)];
    this.pipSays(`💡 Dica ${Math.min(this.hintLevel + 1, hints.length)}/${hints.length}: ${text}`);
    this.hintLevel = Math.min(this.hintLevel + 1, hints.length - 1);
    if (this.mobile.matches) this.showTab("lesson");
  }

  private renderVars(vars: Vars) {
    const V = this.els.vars;
    clear(V);
    const table = (title: string, rows: Vars["global"]) => h("div", {},
      h("h4", {}, title),
      rows.length
        ? h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "nome"), h("th", {}, "tipo"), h("th", {}, "valor"))),
          h("tbody", {}, ...rows.map(([n, t, v]) => h("tr", {}, h("td", { class: "vname" }, n), h("td", { class: `vtype t-${t}` }, t), h("td", { class: "vval" }, v)))))
        : h("p", { class: "muted" }, "Nenhuma variável ainda."));
    if (vars.local) V.append(table(`Dentro de ${vars.function}()`, vars.local));
    V.append(table("Variáveis", vars.global));
  }

  private renderTests(res: RunResult) {
    const T = this.els.tests;
    clear(T);
    const stars = res.stars ?? [false, false, false];
    const starLine = stars.map((s) => (s ? "⭐" : "☆")).join("");
    T.append(h("div", { class: "stars-row" }, h("span", { class: "big-stars" }, starLine),
      h("span", {}, ` ⭐ entregue · ⭐⭐ no prazo${res.two_star_note ? ` (${res.two_star_note})` : ""} · ⭐⭐⭐ sem avarias`)));
    for (const t of res.tests ?? []) {
      const icon = t.passed ? "✅" : t.revealed ? "❌" : "🔒";
      const label = t.revealed ? t.label : "Teste escondido";
      T.append(h("div", { class: `test ${t.passed ? "ok" : "bad"}` },
        h("div", {}, `${icon} ${label}`, t.inputs?.length ? h("span", { class: "muted" }, ` (digita: ${t.inputs.join(", ")})`) : null),
        !t.passed && t.message ? h("pre", {}, t.message) : null));
    }
    const count = res.star_count ?? 0;
    this.els.stars.textContent = starLine;
    if (count > (this.save.stars[this.mission.id] ?? 0)) {
      this.save.stars[this.mission.id] = count;
      storeSave(this.save, true);
    }
    if (count > 0) this.pipSays(count === 3 ? "Três estrelas! Entrega perfeita. 🌟" : `Entregue com ${count} estrela(s). Dá para melhorar?`);
  }

  // ---------- passo a passo ----------
  private startStep(res: RunResult) {
    if (!res.history?.length) {
      if (res.error) this.showError(res.error);
      return;
    }
    this.stepper = { res, i: -1 };
    this.els.mainTools.hidden = true;
    this.els.stepTools.hidden = false;
    this.showOut("vars");
    this.editor.setReadOnly(true);
    this.stepTo(+1);
  }

  private async stepTo(delta: number) {
    const st = this.stepper;
    if (!st) return;
    const hist = st.res.history!;
    const prev = st.i;
    const next = delta === Infinity ? hist.length - 1 : Math.max(0, Math.min(hist.length - 1, st.i + delta));
    if (next === prev) return;
    st.i = next;
    const e: HistoryEntry = hist[next];
    const prevAct = prev >= 0 ? hist[prev].act : 0;
    // console até aqui
    const out = Array.from(st.res.stdout).slice(0, e.out).join("");
    this.renderStdout(out);
    this.renderVars(e.vars);
    this.editor.highlightLine(e.line);
    this.els.stepLabel.textContent = e.end ? `Fim (${hist.length - 1} passos)` : `Passo ${next + 1} de ${hist.length - 1}${st.res.history_truncated ? "+" : ""} · linha ${e.line}`;
    (this.els.stepNext as HTMLButtonElement).disabled = next === hist.length - 1;
    (this.els.stepEnd as HTMLButtonElement).disabled = next === hist.length - 1;
    (this.els.stepPrev as HTMLButtonElement).disabled = next === 0;
    // mundo: anima as ações novas, ou reaplica tudo ao voltar
    if (e.act > prevAct && next > prev) {
      const acts = st.res.actions.slice(prevAct, e.act);
      if (next - prev === 1) await this.scene3d.play(acts, (_i, a) => (this.els.fuel.textContent = `⛽ ${a.fuel}`));
      else await this.scene3d.applyInstant(st.res.actions, e.act);
    } else if (e.act !== prevAct) {
      await this.scene3d.applyInstant(st.res.actions, e.act);
    }
    if (e.end && st.res.error) {
      this.showError(st.res.error);
      this.showOut("vars");
    }
  }

  private exitStep() {
    this.stepper = null;
    this.els.mainTools.hidden = false;
    this.els.stepTools.hidden = true;
    this.editor.highlightLine(null);
    this.editor.setReadOnly(false);
  }

  // ---------- ganchos para testes automáticos (scripts/e2e.mjs) ----------
  testHooks() {
    return {
      setCode: (c: string) => this.editor.setCode(c),
      getCode: () => this.editor.code,
      setSpeed: (n: number) => { this.scene3d.speed = n; },
    };
  }

  // ---------- ajustes ----------
  private toggleSpeed() {
    const speeds = [1, 2, 4];
    const s = this.save.settings;
    s.speed = speeds[(speeds.indexOf(s.speed) + 1) % speeds.length];
    this.scene3d.speed = s.speed;
    this.els.speed.textContent = `${s.speed}×`;
    storeSave(this.save);
  }

  private resetCode() {
    if (!confirm("Voltar ao código inicial da missão? O seu código atual será apagado.")) return;
    this.editor.setCode(this.mission.create.starter_code);
    this.scene3d.reset();
  }
}

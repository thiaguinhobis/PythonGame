// Tela de Missão: liga editor + Python + cena 3D + console + variáveis + testes,
// e conduz as etapas do PRIMM: Briefing → Aula → Prever → Investigar → Modificar → (Mapa 5Qs) → Criar → Entregar.
import { CodeEditor } from "../editor/editor";
import { createSymbolBar } from "../editor/symbolbar";
import { GameScene } from "../engine/scene3d";
import { commentRitualFor, NPC, phasesOf, ritualOf, stageOf, stepLabel, stepsOf, type CodeStage, type Line, type Mission, type StepId } from "../game/mission";
import { chosenMode, parseRoute, projectCode, projectFiles, type EndingId } from "../game/project";
import { makeZip } from "../game/zip";

const IMPROVEMENT_TIPS = 40;
import { appearanceFromVars, type BadgeLook } from "../game/badge";
import { keepEntities } from "../game/api";
import { awardMission, type Award } from "../game/progress";
import { sayBox, typeInto } from "./dialogue";
import { sfx, type Sfx } from "../audio/sfx";
import { playStinger, setBossIntensity, setCalm } from "../audio/music";
import { duckMusic } from "../audio/mixer";
import { PythonBridge, TimeoutError } from "../python/bridge";
import type { Action, HistoryEntry, Mode, PyError, RunResult, Scene, Vars } from "../python/types";
import { DEV } from "../state/devmode";
import { GAME_UI, setGameUi } from "../state/uimode";
import { newProgress, storeSave, type MissionProgress, type SaveData } from "../state/save";
import { clear, h } from "./dom";
import { renderMapForm } from "./map-form";
import { renderPuzzle } from "./logic";
import { meetError } from "./bestiary";

export type { Mission } from "../game/mission";

const TIMEOUT_ERROR: PyError = {
  type: "Timeout", line: null, col: null, monster: "🎠 Carrossel Infinito",
  pt: "Carrossel Infinito! O programa demorou demais e o Pip puxou o freio de mão. Algum loop nunca termina?",
  original: "Timeout: the program took longer than 8 seconds",
};
const ALL_SEALS = ["badge", "voice", "label", "choice", "persistence", "repetition", "box", "silence", "dictionary", "organization", "shield", "file", "mold", "autoroute"];
const SCRATCH = "# Rascunho livre: experimente o que quiser aqui.\n# O editor da missão abre na etapa Modificar ou Criar.\n";

type Tab = "scene" | "code" | "console" | "lesson";
type Win = "lesson" | "code" | "console";
const WINS: Win[] = ["lesson", "code", "console"];

export interface MissionNav {
  back: () => void;               // volta ao mapa do mundo
  backLabel?: string;
  next?: () => void;              // próxima missão (quando existe e está liberada)
  openManual?: () => void;
  route?: (names: string[]) => void;          // Mundo 9: animar a rota encontrada no Mapa da Trama
  ending?: (asked: EndingId) => void;          // missão final: abrir o final e os créditos
}

export class MissionScreen {
  private editor!: CodeEditor;
  private scene3d!: GameScene;
  private els: Record<string, HTMLElement> = {};
  private busy = false;
  private stepper: { res: RunResult; i: number } | null = null;
  private playSignal = { cancelled: false };
  private sameErrorCount = 0;
  private pendingError: string | null = null;  // tipo do último erro, para contar "erros derrotados"
  private lastErrorRule: string | null = null;
  private mobile = matchMedia("(max-width: 820px)");
  private game = GAME_UI; // 🎮 modo jogo: cena em tela cheia + janelinhas
  private winZ = 10;
  private steps: StepId[];
  private step: StepId;
  private prog: MissionProgress;
  private cardIndex = 0;
  private predictIndex = 0;
  private logicIndex = 0;
  private lastAward: Award | null = null;
  private lastAwardSounded = false;

  constructor(
    private root: HTMLElement,
    private bridge: PythonBridge,
    private mission: Mission,
    private sceneData: Scene | null,
    private save: SaveData,
    private nav?: MissionNav,
  ) {
    this.steps = stepsOf(mission);
    this.prog = save.progress[mission.id] ??= newProgress();
    const resume = this.steps.includes(this.prog.step as StepId) || (this.prog.step.startsWith("improve") && !!stageOf(mission, this.prog.step as StepId));
    this.step = (resume ? this.prog.step : "briefing") as StepId;
    this.build();
    this.goStep(this.step, false);
  }

  // ---------- montagem da tela ----------
  private build() {
    const s = this.save;
    const tabs: [Tab, string][] = [["lesson", "📘 Missão"], ["scene", "🎬 Cena"], ["code", "⌨️ Código"], ["console", "🖥️ Console"]];
    const tabBar = h("nav", { class: "mobile-tabs", role: "tablist" },
      ...tabs.map(([id, label]) => h("button", { role: "tab", "data-tab": id, onclick: () => this.showTab(id) }, label)));

    this.els.pyStatus = h("span", { class: "pill py-status" }, "🐍 Carregando o Python…");
    this.els.fuel = h("span", { class: "pill", title: "Combustível gasto", hidden: !this.mission.scene }, "⛽ 0");
    this.els.stars = h("span", { class: "pill", title: "Estrelas" }, starText(s.stars[this.mission.id] ?? 0));
    this.els.tips = h("span", { class: "pill", title: "Gorjetas" }, `🪙 ${s.tips}`);
    const top = h("header", { class: "topbar" },
      this.nav
        ? h("button", { class: "btn small back-btn", title: "Voltar", onclick: () => this.nav?.back() }, this.nav.backLabel ?? "🗺️ Mapa")
        : h("div", { class: "brand" }, h("span", { class: "logo" }, "📦"), h("span", {}, "Correio da Trama")),
      h("div", { class: "mission-title" }, this.mission.title),
      h("div", { class: "pills" }, this.els.fuel, this.els.stars, this.els.tips, this.els.pyStatus,
        h("button", { class: "btn small ui-toggle", title: this.game ? "Voltar ao modo clássico (4 painéis)" : "Experimentar o modo jogo (tela cheia + janelinhas)",
          onclick: () => this.switchUi() }, this.game ? "🗂️" : "🎮")),
    );

    // painéis
    const sceneHost = h("div", { class: "scene-host" });
    const scenePane = h("section", { class: "pane pane-scene", "data-pane": "scene", "aria-label": "Cena" }, sceneHost);

    this.els.flowSteps = h("ol", { class: "flow-steps", "aria-label": "Etapas da missão" });
    this.els.flowBody = h("div", { class: "flow-body" });
    this.els.pip = h("div", { class: "say pip-live", hidden: true });
    this.els.flowFoot = h("div", { class: "flow-foot" });
    this.els.lesson = h("div", { class: "lesson" }, this.els.flowSteps, this.els.flowBody, this.els.pip, this.els.flowFoot);
    const lessonPane = h("section", { class: "pane pane-lesson", "data-pane": "lesson", "aria-label": "Missão" }, this.els.lesson);

    const editorHost = h("div", { class: "editor-host" });
    this.els.taskStrip = h("div", { class: "task-strip" });
    const codePane = h("section", { class: "pane pane-code", "data-pane": "code", "aria-label": "Código" }, this.els.taskStrip, editorHost);

    this.els.console = h("div", { class: "console", role: "log", "aria-live": "polite" });
    this.els.vars = h("div", { class: "vars" });
    this.els.tests = h("div", { class: "tests" });
    this.els.files = h("div", { class: "files-panel" });
    const outTabs: [string, string][] = [["console", "Console"], ["vars", "Variáveis"], ["tests", "Testes"]];
    if (this.hasFiles) outTabs.push(["files", "📁 Arquivos"]);
    this.els.outTabs = h("div", { class: "out-tabs", role: "tablist" },
      ...outTabs.map(([id, label]) => h("button", { role: "tab", "data-out": id, onclick: () => this.showOut(id) }, label)));
    const consolePane = h("section", { class: "pane pane-console", "data-pane": "console", "aria-label": "Console" },
      this.els.outTabs, h("div", { class: "out-body" }, this.els.console, this.els.vars, this.els.tests, this.els.files));

    // barra de botões
    const btn = (id: string, label: string, title: string, fn: () => void, cls = "") =>
      (this.els[id] = h("button", { class: `btn ${cls}`, title, onclick: fn }, label));
    this.els.mainTools = h("div", { class: "tools-main" },
      btn("run", "▶ Rodar", "Rodar (Ctrl+Enter)", () => this.execute("run"), "primary"),
      btn("step", "⏭ Passo", "Rodar linha por linha", () => this.execute("step")),
      btn("test", "🧪 Testar", "Testar (Ctrl+Shift+Enter)", () => this.execute("test")),
      btn("hint", "💡 Dica", "Pedir uma dica ao Pip", () => this.showHint()),
      ...(this.nav?.openManual ? [btn("manual", "📖", "Manual do Entregador", () => this.nav?.openManual?.(), "small")] : []),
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

    this.els.main = h("main", { class: "mission", "data-tab": "lesson" }, scenePane, lessonPane, codePane, tools, consolePane);
    if (this.game) this.buildGameUi(top, { lesson: lessonPane, code: codePane, console: consolePane }, tools);
    else this.root.append(top, tabBar, this.els.main);

    // editor
    this.editor = new CodeEditor({
      parent: editorHost,
      doc: "",
      fontSize: s.settings.fontSize,
      onChange: (code) => {
        duckMusic();
        setCalm(true);
        const key = this.codeKey();
        if (key) { s.codes[key] = code; storeSave(s); }
      },
      onRun: () => this.execute("run"),
      onTest: () => this.execute("test"),
    });
    codePane.append(createSymbolBar(this.editor));
    if (this.game) codePane.append(tools); // no modo jogo, Rodar/Testar moram dentro da janela do código

    // cena 3D
    const lowPower = this.mobile.matches || (navigator.hardwareConcurrency ?? 8) <= 4;
    this.scene3d = new GameScene(sceneHost, { lowPower, reducedMotion: s.settings.reducedMotion });
    this.scene3d.speed = s.settings.speed;
    if (this.sceneData) this.scene3d.load(this.sceneData);
    this.applyBadge(s.appearance as BadgeLook, false);
    this.scene3d.setShipColor((s.ship?.color as string | undefined) ?? null);

    this.showOut("console");
    this.bridge.onStatus = (st) => {
      this.els.pyStatus.textContent = st === "ready" ? "🐍 Python pronto" : st === "loading" ? "🐍 Carregando o Python…"
        : st === "packages" ? "🐦 Pardal reabastecendo… (carregando o pandas)" : "🐍 Reiniciando…";
      this.els.pyStatus.classList.toggle("ok", st === "ready");
    };
    this.bridge.ready().then(() => this.bridge.onStatus("ready")).catch((e) => {
      this.els.pyStatus.textContent = "🐍 Falhou ao carregar";
      console.error(e);
    });
  }

  /** Chegada pela nave (depois da cinemática do mapa). */
  arrive() {
    if (this.game) {
      for (const k of WINS) this.setWin(k, false);
      return this.scene3d.playArrival().then(() => this.layoutStep());
    }
    this.showTab("scene");
    return this.scene3d.playArrival();
  }

  // ---------- 🎮 modo jogo: cena em tela cheia + janelinhas ----------
  private buildGameUi(top: HTMLElement, panes: Record<Win, HTMLElement>, _tools: HTMLElement) {
    const main = this.els.main;
    main.classList.add("game-ui");
    main.removeAttribute("data-tab");
    this.root.classList.add("game-ui");
    const titles: Record<Win, string> = { lesson: "📘 Missão", code: "⌨️ Código", console: "🖥️ Console" };
    for (const k of WINS) {
      const pane = panes[k];
      this.els[`win-${k}`] = pane;
      pane.classList.add("win");
      pane.dataset.win = k;
      const head = h("div", { class: "win-head" },
        h("span", { class: "win-title" }, titles[k]),
        h("button", { class: "win-min", title: "Minimizar", "aria-label": `Minimizar ${titles[k]}`, onclick: () => this.setWin(k, false) }, "—"));
      pane.prepend(head);
      pane.addEventListener("pointerdown", () => this.raise(pane));
      this.draggable(pane, head);
    }
    // o Pip fala por cima da cena (não some quando a janela da missão está fechada)
    this.els.pip.classList.add("pip-float");
    main.append(this.els.pip);
    const dock = h("nav", { class: "game-dock", "aria-label": "Janelas" },
      ...WINS.map((k) => (this.els[`dock-${k}`] = h("button", { class: "btn", "data-win": k, "aria-pressed": "false", onclick: () => this.toggleWin(k) }, titles[k]))));
    main.append(dock);
    this.root.append(top, main);
  }

  private setWin(k: Win, open: boolean) {
    const pane = this.els[`win-${k}`];
    if (!pane) return;
    pane.classList.toggle("open", open);
    this.els[`dock-${k}`]?.setAttribute("aria-pressed", String(open));
    this.els.main.classList.toggle(`${k}-open`, open);
    if (open) {
      this.raise(pane);
      if (k === "code") requestAnimationFrame(() => this.editor.view.requestMeasure());
    }
    requestAnimationFrame(() => this.fitSceneToWindows());
  }

  /** No celular, a gaveta aberta cobre a parte de baixo: a cena mira no pedaço livre de cima. */
  private fitSceneToWindows() {
    if (!this.scene3d) return;
    if (!this.mobile.matches) { this.scene3d.setViewInset(0); return; }
    const area = this.els.main.getBoundingClientRect();
    const covers = [...this.els.main.querySelectorAll<HTMLElement>(".pane.win.open, .game-dock")]
      .map((el) => el.getBoundingClientRect().top).filter((t) => t > area.top);
    const top = covers.length ? Math.min(...covers) : area.bottom;
    this.scene3d.setViewInset(area.height ? (area.bottom - top) / area.height : 0);
  }

  private toggleWin(k: Win) {
    const open = !this.els[`win-${k}`].classList.contains("open");
    sfx("pop");
    if (open) this.showTab(k);
    else this.setWin(k, false);
  }

  /** Janelas certas para a etapa: a missão sempre; o código só quando a etapa tem código para escrever ou ler. */
  private layoutStep() {
    const codeful = !!this.stage || this.step === "investigate";
    // 🎬 programando = câmera por cima do ombro do entregador; lendo a lição = a ilha inteira
    this.scene3d.setShot(codeful ? "shoulder" : "wide");
    if (this.mobile.matches) { this.showTab(codeful ? "code" : "lesson"); return; }
    this.setWin("lesson", true);
    this.setWin("code", codeful);
    this.setWin("console", false);
  }

  private raise(pane: HTMLElement) {
    if (this.mobile.matches) return;
    pane.style.zIndex = String(++this.winZ);
  }

  /** Arrastar a janela pela barra do título (só no computador; no celular elas são gavetas fixas). */
  private draggable(pane: HTMLElement, handle: HTMLElement) {
    handle.addEventListener("pointerdown", (e) => {
      if (this.mobile.matches || (e.target as HTMLElement).closest("button")) return;
      const box = pane.getBoundingClientRect();
      const area = this.els.main.getBoundingClientRect();
      const dx = e.clientX - box.left, dy = e.clientY - box.top;
      Object.assign(pane.style, { width: `${box.width}px`, height: `${box.height}px`, right: "auto", bottom: "auto" });
      handle.setPointerCapture(e.pointerId);
      const move = (ev: PointerEvent) => {
        const x = Math.min(Math.max(ev.clientX - dx - area.left, 0), area.width - 80);
        const y = Math.min(Math.max(ev.clientY - dy - area.top, 0), area.height - 40);
        pane.style.left = `${x}px`;
        pane.style.top = `${y}px`;
      };
      const up = () => { handle.removeEventListener("pointermove", move); handle.removeEventListener("pointerup", up); };
      handle.addEventListener("pointermove", move);
      handle.addEventListener("pointerup", up);
    });
    // dois cliques no título: a janela volta para o lugar dela
    handle.addEventListener("dblclick", () => { for (const p of ["left", "top", "right", "bottom", "width", "height"]) pane.style.removeProperty(p); });
  }

  private switchUi() {
    setGameUi(!this.game);
    storeSave(this.save, true);
    const url = new URL(location.href);
    url.search = `?m=${encodeURIComponent(this.mission.id)}`;
    location.href = url.toString();
  }

  dispose() {
    this.playSignal.cancelled = true;
    this.bridge.onStatus = () => {};
    this.scene3d.dispose();
    this.editor.view.destroy();
    clear(this.root);
  }

  // ---------- etapas (PRIMM) ----------
  private get stage(): CodeStage | null {
    return stageOf(this.mission, this.step);
  }

  /** Chave do código salvo desta etapa (o rascunho é compartilhado pelas etapas sem editor próprio). */
  private codeKey(): string | null {
    if (this.step === "investigate") return null;
    return `${this.mission.id}:${this.stage ? this.step : "scratch"}`;
  }

  goStep(step: StepId, save = true) {
    if (this.stepper) this.exitStep();
    this.step = step;
    this.prog.step = step;
    if (!this.prog.visited.includes(step)) this.prog.visited.push(step);
    if (save) storeSave(this.save);
    this.cardIndex = 0;
    this.predictIndex = 0;
    this.logicIndex = 0;
    if (step !== "deliver") { this.lastAward = null; this.lastAwardSounded = false; }
    // 🔊 escrevendo código: só pad e baixo; nas outras etapas, a música inteira
    setCalm(step === "create" || step === "modify" || step.startsWith("phase") || step.startsWith("improve"));
    clear(this.els.tests); // resultados da etapa anterior não valem para esta
    this.showOut("console");
    this.els.pip.hidden = true;
    this.sameErrorCount = 0;
    this.hintLevel = 0;

    // editor e botões
    const stage = this.stage;
    const m = this.mission;
    if (step === "investigate" && m.investigate) {
      this.editor.setCode(m.investigate.code);
    } else {
      const key = this.codeKey()!;
      this.editor.setCode(this.save.codes[key] ?? this.carriedCode() ?? stage?.starter_code ?? SCRATCH);
    }
    this.editor.setReadOnly(step === "investigate");
    (this.els.test as HTMLButtonElement).disabled = !stage;
    this.els.test.title = stage ? "Testar (Ctrl+Shift+Enter)" : "Os testes ficam nas etapas Modificar e Criar";
    this.renderTaskStrip();
    this.renderSteps();
    this.renderStep();
    if (this.game) this.layoutStep();
    else if (this.mobile.matches) this.showTab(stage ? "code" : "lesson");
    else this.showTab("lesson");
    this.els.lesson.scrollTop = 0;
  }

  private nextStep() {
    if (this.step.startsWith("improve")) { this.goStep("deliver"); return; }
    const i = this.steps.indexOf(this.step);
    if (i < this.steps.length - 1) this.goStep(this.steps[i + 1]);
  }

  private renderSteps() {
    const L = this.els.flowSteps;
    clear(L);
    this.steps.forEach((id, i) => {
      const can = DEV || this.prog.visited.includes(id); // 🧪 Modo Avaliador: pula para qualquer etapa
      L.append(h("li", { class: `${id === this.step ? "current" : ""} ${can ? "visited" : ""}` },
        h("button", { disabled: !can, "data-step": id, title: stepLabel(id, this.mission), onclick: () => can && this.goStep(id) },
          h("span", { class: "n" }, String(i + 1)), h("span", { class: "t" }, stepLabel(id, this.mission)))));
    });
  }

  private renderTaskStrip() {
    const S = this.els.taskStrip;
    clear(S);
    const stage = this.stage;
    if (this.step === "investigate") {
      S.append(h("b", {}, "🔍 Investigar: "), "rode com ⏭ Passo e veja cada linha acender e as variáveis mudarem.");
    } else if (stage) {
      const icon = this.step === "modify" ? "✏️" : this.step.startsWith("phase") ? "👑" : "📦";
      S.append(h("b", {}, `${icon} ${stepLabel(this.step, this.mission)}: `), (this.mission.world >= 7 && stage.task_en) ? stage.task_en : stage.task_pt);
      if (DEV && stage.reference_solution) S.append(" ", h("button", { class: "btn small dev-solution", onclick: () => this.editor.setCode(stage.reference_solution!) }, "🧪 Colar a solução"));
    } else {
      S.append(h("span", { class: "muted" }, "📝 Rascunho livre. Siga a etapa "), h("b", {}, stepLabel(this.step, this.mission)), h("span", { class: "muted" }, " no painel da missão."));
    }
  }

  private foot(...buttons: (HTMLElement | null)[]) {
    clear(this.els.flowFoot);
    this.els.flowFoot.append(...buttons.filter(Boolean) as HTMLElement[]);
  }

  private continueBtn(label = "Continuar ▶", enabled = true) {
    const b = h("button", { class: "btn primary continue-btn", onclick: () => this.nextStep() }, label);
    (b as HTMLButtonElement).disabled = !enabled;
    return b;
  }

  private dialog(lines: Line[]) {
    // 🔊 letra por letra, com a voz de cada personagem (src/ui/dialogue.ts)
    return lines.map((line) => sayBox(line.npc, line.pt));
  }

  private renderStep() {
    const B = this.els.flowBody;
    clear(B);
    const m = this.mission;
    const step = this.step;
    if (step === "briefing") {
      B.append(...this.dialog(m.briefing ?? []));
      if (m.boss) B.append(h("div", { class: "boss-intro" }, ...this.dialog(m.boss.intro)));
      if (m.boss?.echo_stats) {
        // Mundo 10: "O Eco repete erros". Os 3 tipos de erro que o jogador mais derrotou no jogo inteiro
        const top = Object.entries(this.save.stats.defeated).sort((a, b) => b[1] - a[1]).slice(0, 3);
        B.append(h("div", { class: "echo-box" },
          h("strong", {}, "🔁 O Eco aprendeu com você:"),
          top.length ? h("ul", {}, ...top.map(([type, n]) => h("li", {}, `${type} (${n}×)`)))
            : h("p", { class: "muted" }, "Você quase não errou... o Eco vai usar os erros mais comuns da Trama.")));
      }
      if (m.contract) {
        // F9: o problema do jogo é uma tarefa de vaga de verdade
        B.append(h("div", { class: "job-box" }, h("strong", {}, `💼 Na vaga real (contrato ${m.contract.id}, fase ${m.contract.phase} de 3)`), h("p", {}, m.contract.job_pt)));
      }
      if (m.vocab?.length) B.append(vocabBox(m.vocab));
      this.foot(this.continueBtn(this.prog.visited.length > 1 ? "Continuar ▶" : "Começar ▶"));
    } else if (step === "lesson") this.renderCard();
    else if (step === "predict") this.renderPredict();
    else if (step === "logic") this.renderLogic();
    else if (step === "investigate") {
      B.append(sayBox("pip", m.investigate!.note_pt),
        ...(m.investigate!.boxes ? [indexBoxes(m.investigate!.boxes)] : []),
        h("pre", { class: "code-sample" }, m.investigate!.code));
      const go = h("button", { class: "btn", onclick: () => this.execute("step") }, "⏭ Rodar passo a passo");
      this.foot(go, this.continueBtn());
    } else if (step === "map") {
      const ritual = ritualOf(m)!;
      renderMapForm(B, ritual.form!, this.prog, {
        done: (revealed) => {
          this.prog.mapDone = true;
          this.prog.mapSkipped = false;
          this.prog.revealed = revealed;
          storeSave(this.save, true);
          this.renderStep();
        },
        skip: () => {
          this.prog.mapSkipped = true;
          this.prog.mapDone = false;
          this.prog.revealed = [];
          storeSave(this.save, true);
          this.nextStep();
        },
        restart: () => { this.prog.mapDone = false; this.renderStep(); },
      }, m.create?.task_pt);
      this.foot(this.continueBtn("Continuar ▶", this.prog.mapDone || this.prog.mapSkipped));
    } else if (step === "modify" || step === "create" || step.startsWith("phase") || step.startsWith("improve")) {
      this.renderCodeStep();
    } else if (step === "terra") this.renderTerra();
    else if (step === "deliver") this.renderDeliver();
  }

  // ---------- missão da Terra: no computador do jogador ----------
  private copyBtn(text: string) {
    return h("button", { class: "btn small copy-btn", title: "Copiar", onclick: (e: Event) => {
      navigator.clipboard?.writeText(text).catch(() => {});
      (e.currentTarget as HTMLElement).textContent = "✔";
    } }, "📋");
  }

  /** Roda o script da Terra aqui no jogo com o nome dado: a última linha que ele mostra é o código esperado. */
  private async terraExpected(name: string): Promise<string> {
    const t = this.mission.terra!;
    const res = await this.bridge.run({ code: t.seal_script ?? t.script, mode: "run", inputs: [name], seals: ALL_SEALS, scene: null });
    const lines = res.stdout.split("\n").map((l) => l.trim()).filter(Boolean);
    return lines[lines.length - 1] ?? "";
  }

  private renderTerra() {
    const B = this.els.flowBody;
    const t = this.mission.terra!;
    B.append(h("ol", { class: "terra-steps" }, ...t.steps.map((st) => h("li", {}, h("b", {}, st.title), h("p", {}, st.body_pt),
      st.code ? h("div", { class: "copy-row" }, h("pre", { class: "code-sample" }, st.code), this.copyBtn(st.code)) : null))));
    if (t.download) {
      const url = URL.createObjectURL(new Blob([t.download.content], { type: "text/plain;charset=utf-8" }));
      B.append(h("p", {}, h("a", { class: "btn terra-download", href: url, download: t.download.name }, `⬇️ Baixar ${t.download.name}`)));
    }
    B.append(h("p", {}, h("b", {}, `🔏 O script do selo${t.file ? ` (${t.file})` : ""}:`)),
      h("div", { class: "copy-row" }, h("pre", { class: "code-sample terra-script" }, t.script), this.copyBtn(t.script)));
    const name = h("input", { class: "terra-name", value: String(this.save.appearance?.name ?? ""), autocomplete: "off" }) as HTMLInputElement;
    const code = h("input", { class: "terra-code", placeholder: "o código que apareceu no terminal", autocomplete: "off" }) as HTMLInputElement;
    const result = h("p", { class: "terra-result" });
    const done = (this.save.stars[this.mission.id] ?? 0) > 0;
    const cont = this.continueBtn("📦 Entregar ▶", done);
    const check = h("button", { class: "btn primary terra-check", onclick: async () => {
      const want = await this.terraExpected(name.value.trim());
      const ok = want !== "" && code.value.trim().toLowerCase() === want.toLowerCase();
      result.className = `terra-result ${ok ? "ok" : "bad"}`;
      result.textContent = ok ? "✅ Selo da Terra conferido! O Pardal ganhou o adesivo." :
        "❌ Não bateu. Confira se digitou o MESMO nome no terminal e copiou a última linha inteira.";
      if (ok) {
        this.save.stars[this.mission.id] = 3;
        storeSave(this.save, true);
        (cont as HTMLButtonElement).disabled = false;
      }
    } }, "🔍 Conferir selo");
    B.append(h("div", { class: "terra-form" },
      h("label", {}, "Nome que você digitou no terminal", name),
      h("label", {}, "Código que apareceu", code), check, result));
    this.foot(cont);
  }

  private renderCodeStep() {
    const B = this.els.flowBody;
    const stage = this.stage!;
    const m = this.mission;
    if (m.boss) B.append(this.bossBar());
    // a pasta da missão aparece já antes de rodar, para o jogador ler os arquivos
    if (this.hasFiles) {
      const start = this.filesFor(this.step) ?? {};
      this.renderFiles(Object.fromEntries(Object.entries(start).map(([k, v]) => [k, typeof v === "string" ? v : JSON.stringify(v, null, 2)])));
    }
    if (!m.boss && m.parts && this.step.startsWith("phase")) B.append(h("div", { class: "card-count" }, `${stepLabel(this.step, m)} de ${m.parts.length}`));
    if (this.step.startsWith("improve")) {
      const imp = m.improvements![Number(this.step.slice(7))];
      B.append(h("div", { class: "card-count" }, `🔧 Desafio de melhoria: ${imp.title}`), h("p", { class: "muted" }, imp.why_pt));
    } else if (m.acceptance?.length) {
      B.append(h("details", { class: "acceptance", open: this.step === "phase0" || this.step === "create" },
        h("summary", {}, `✅ Critérios de aceite (${m.acceptance.length})`),
        h("ul", {}, ...m.acceptance.map((a) => h("li", {}, a)))));
    }
    if (stage.task_en) B.append(h("div", { class: "task task-en", lang: "en" }, h("b", {}, "🇬🇧 Request: "), stage.task_en));
    const pedido = h("div", { class: "task" }, h("b", {}, `${this.step === "modify" ? "✏️" : "📦"} Pedido: `), stage.task_pt);
    // Mundo 7+: o pedido vem em inglês; o português fica a um toque (seção 8 do GAME_DESIGN.md)
    if (stage.task_en && m.world >= 7) {
      B.append(h("details", { class: "task-pt-toggle" }, h("summary", {}, "🇧🇷 Ver em português"), pedido));
    } else B.append(pedido);
    if (commentRitualFor(m, this.step)) {
      B.append(h("div", { class: "say bento" }, h("span", { class: "who" }, "👴"), h("div", {}, h("b", {}, "Seu Bento"),
        h("p", {}, "Antes de escrever, faça o mapa! No topo do código, 5 comentários: ENTRADA, FAZER, RESTRIÇÕES, RESULTADO e PASSOS. Cada restrição certa revela um teste escondido do Pip."))));
    }
    const revealed = this.revealedLabels(stage);
    if (revealed.length) B.append(h("div", { class: "revealed" }, h("b", {}, "🔎 Pip vai testar também: "), revealed.join(" · ")));
    const passed = this.stagePassed();
    const isLast = this.step.startsWith("improve") || this.steps[this.steps.indexOf(this.step) + 1] === "deliver";
    const label = isLast ? "📦 Entregar ▶" : "Continuar ▶";
    const mustPass = this.step !== "modify";
    this.foot(this.continueBtn(label, !mustPass || passed));
  }

  /** Mundo 9: a parte com carry começa do código da parte anterior; a melhoria começa do projeto entregue. */
  private carriedCode(): string | undefined {
    const m = this.mission;
    if (this.step.startsWith("improve")) return projectCode(m, this.save, false) || undefined;
    if (!this.step.startsWith("phase") || !this.stage?.carry) return undefined;
    const i = Number(this.step.slice(5));
    return i > 0 ? this.save.codes[`${m.id}:phase${i - 1}`] : undefined;
  }

  private stagePassed() {
    if (this.step === "create") return (this.save.stars[this.mission.id] ?? 0) > 0;
    if (this.step.startsWith("improve")) return this.save.projects.improvements[this.mission.id] === Number(this.step.slice(7));
    if (this.step.startsWith("phase")) return (this.prog.phaseStars[Number(this.step.slice(5))] ?? 0) > 0;
    return this.prog.visited.includes(`${this.step}:ok`);
  }

  private revealedLabels(stage: CodeStage) {
    return (stage.tests as { visible?: boolean; revealed_by?: number; label_pt?: string }[])
      .filter((t) => t.visible === false && t.revealed_by !== undefined && this.prog.revealed.includes(t.revealed_by))
      .map((t) => t.label_pt ?? "caso escondido");
  }

  private bossBar() {
    const phases = phasesOf(this.mission)!;
    const done = phases.filter((_, i) => (this.prog.phaseStars[i] ?? 0) > 0).length;
    const hearts = phases.map((_, i) => ((this.prog.phaseStars[i] ?? 0) > 0 ? "🖤" : "❤️")).join("");
    return h("div", { class: "boss-bar" }, h("span", { class: "boss-name" }, `👑 ${this.mission.boss!.name}`),
      h("span", { class: "boss-life", "aria-label": `Vida ${phases.length - done} de ${phases.length}` }, hearts));
  }

  // ---------- aula: um cartão por vez ----------
  private renderCard() {
    const B = this.els.flowBody;
    const cards = this.mission.lesson_cards!;
    const c = cards[this.cardIndex];
    const out = h("div", { class: "card-out", hidden: true });
    const card = h("article", { class: "lesson-card" },
      h("div", { class: "card-count" }, `Cartão ${this.cardIndex + 1} de ${cards.length}`),
      h("h3", {}, c.title), h("p", {}, c.body_pt),
      c.boxes ? indexBoxes(c.boxes, c.boxes_highlight) : null,
      c.example ? h("pre", { class: "code-sample" }, c.example) : null,
      c.example && c.runnable !== false ? h("button", { class: "btn small run-example", onclick: () => this.runSnippet(c.example!, c.example_inputs ?? [], out) }, "▶ Rodar exemplo") : null,
      out);
    B.append(h("div", { class: "say" }, h("span", { class: "who" }, "🤖"), h("div", {}, h("b", {}, "Aula do Pip"))), card);
    const prev = this.cardIndex > 0 ? h("button", { class: "btn", onclick: () => { this.cardIndex--; this.renderStep(); } }, "◀") : null;
    const last = this.cardIndex === cards.length - 1;
    const next = last ? this.continueBtn() : h("button", { class: "btn primary continue-btn", onclick: () => { this.cardIndex++; this.renderStep(); } }, "Próximo cartão ▶");
    this.foot(prev, next);
  }

  /** Roda um exemplo da aula e mostra a saída (ou o erro traduzido) dentro do cartão. */
  private async runSnippet(code: string, inputs: string[], out: HTMLElement) {
    out.hidden = false;
    clear(out);
    out.append(h("span", { class: "muted" }, "rodando…"));
    try {
      const res = await this.bridge.run({ code, mode: "run", inputs, seals: ALL_SEALS, scene: this.sceneData, files: this.filesFor("lesson") });
      clear(out);
      if (inputs.length) out.append(h("div", { class: "muted" }, `(o exemplo digitou: ${inputs.join(", ")})`));
      if (res.stdout) out.append(h("pre", { class: "stdout" }, res.stdout));
      if (res.status === "need_input") out.append(h("div", { class: "muted" }, "Este exemplo pede input(): rode no editor para responder."));
      if (res.error) out.append(h("div", { class: "pip-error small" }, h("span", { class: "monster" }, res.error.monster || "🐛"), " ", res.error.pt));
      if (!res.stdout && !res.error && res.status !== "need_input") out.append(h("span", { class: "muted" }, "(não mostrou nada)"));
    } catch (e) {
      clear(out);
      out.append(h("div", { class: "pip-error small" }, e instanceof TimeoutError ? TIMEOUT_ERROR.pt : String(e)));
    }
  }

  // ---------- prever ----------
  // ---------- F10: Oficina de Lógica / Clínica de Erros (quebra-cabeças de tocar) ----------
  private renderLogic() {
    const B = this.els.flowBody;
    const m = this.mission;
    const ps = m.logic!;
    const prog = this.prog;
    const i = Math.min(this.logicIndex, ps.length - 1);
    const last = i === ps.length - 1;
    const solved = () => (prog.logicSolved ?? 0) > i;
    // jogando de novo do começo: as tentativas erradas recomeçam do zero
    if (i === 0 && (prog.logicSolved ?? 0) >= ps.length) prog.logicMistakes = 0;
    const next = last ? this.continueBtn("Continuar ▶", solved())
      : h("button", { class: "btn primary continue-btn pz-next", onclick: () => { this.logicIndex++; this.renderStep(); this.els.flowBody.scrollTop = 0; } }, "Próximo ▶");
    (next as HTMLButtonElement).disabled = !solved();
    const el = renderPuzzle(ps[i], `${m.id}:${i}`, (ok) => {
      if (!ok) { prog.logicMistakes = (prog.logicMistakes ?? 0) + 1; storeSave(this.save, true); return; }
      prog.logicSolved = Math.max(prog.logicSolved ?? 0, i + 1);
      if (last && !m.create && !phasesOf(m)) {
        // sem código: as estrelas vêm das tentativas (⭐⭐⭐ sem erro, ⭐⭐ até 3 erros, ⭐ resolvido)
        const miss = prog.logicMistakes ?? 0;
        const stars = miss === 0 ? 3 : miss <= 3 ? 2 : 1;
        if (stars > (this.save.stars[m.id] ?? 0)) this.save.stars[m.id] = stars;
        this.els.stars.textContent = starText(this.save.stars[m.id] ?? 0);
      }
      storeSave(this.save, true);
      (next as HTMLButtonElement).disabled = false;
      this.pipSays(last ? "Resolvido! Clique em Continuar ▶." : "Boa! Clique em Próximo ▶.");
    });
    B.append(h("div", { class: "card-count" }, `${stepLabel("logic", m)} ${i + 1} de ${ps.length}`), el);
    this.foot(next);
  }

  private renderPredict() {
    const B = this.els.flowBody;
    const qs = this.mission.predict!;
    const q = qs[this.predictIndex];
    const out = h("div", { class: "card-out", hidden: true });
    const feedback = h("div", { class: "predict-feedback", hidden: true });
    const choices = h("div", { class: "choices" });
    const last = this.predictIndex === qs.length - 1;
    const nextBtn = last ? this.continueBtn("Continuar ▶", false)
      : h("button", { class: "btn primary continue-btn", disabled: true, onclick: () => { this.predictIndex++; this.renderStep(); } }, "Próxima pergunta ▶");
    q.choices.forEach((choice) => {
      choices.append(h("button", {
        class: "btn choice", onclick: (e) => {
          const right = choice === q.answer;
          choices.querySelectorAll("button").forEach((b) => ((b as HTMLButtonElement).disabled = true));
          (e.currentTarget as HTMLElement).classList.add(right ? "right" : "wrong");
          choices.querySelectorAll("button").forEach((b) => { if (b.textContent === q.answer) b.classList.add("right"); });
          clear(feedback);
          feedback.hidden = false;
          feedback.append(h("p", {}, h("b", {}, right ? "✅ Isso mesmo! " : "🤔 Quase! "), q.explain_pt));
          this.runSnippet(q.code, q.inputs ?? [], out);
          (nextBtn as HTMLButtonElement).disabled = false;
        },
      }, choice));
    });
    B.append(h("article", { class: "lesson-card predict" },
      h("div", { class: "card-count" }, `Prever ${this.predictIndex + 1} de ${qs.length}`),
      h("h3", {}, q.question_pt), h("pre", { class: "code-sample" }, q.code), choices, feedback, out));
    this.foot(nextBtn);
  }

  // ---------- entregar ----------
  private renderDeliver() {
    const B = this.els.flowBody;
    const m = this.mission;
    const award = this.lastAward ?? awardMission(this.save, m, this.prog);
    this.lastAward = award;
    storeSave(this.save, true);
    this.els.tips.textContent = `🪙 ${this.save.tips}`;
    this.els.stars.textContent = starText(award.stars);
    if (award.stars > 0) {
      this.scene3d.celebrate();
      // 🔊 só na primeira vez que a tela de entrega aparece
      if (!this.lastAwardSounded) {
        this.lastAwardSounded = true;
        playStinger("victory");
        if (m.boss) sfx("bossDown");
        setTimeout(() => sfx(`star${award.stars}` as Sfx), 350);
        if (award.lines.some((l) => l.includes("🪙"))) setTimeout(() => sfx("coins"), 1100);
      }
    }
    B.append(h("div", { class: "deliver" },
      h("div", { class: "big-stars" }, starText(award.stars)),
      h("p", { class: "muted" }, "⭐ entregue · ⭐⭐ no prazo · ⭐⭐⭐ sem avarias"),
      award.lines.length ? h("ul", { class: "rewards" }, ...award.lines.map((l) => h("li", {}, l))) : h("p", { class: "muted" }, "As recompensas desta missão já foram recebidas."),
    ), ...this.dialog(m.boss?.victory ?? m.outro ?? [{ npc: "marga", pt: "Entregue! Próximo pacote, novato." }]));
    if (award.stars > 0 && m.fragment) {
      // seção 5.9: o pacote misterioso aberto vai para o Diário de Pacotes (Painel da Licença)
      B.append(h("div", { class: "project-box fragment-box" },
        h("h3", {}, `🎁 ${m.fragment.title}`),
        h("p", {}, m.fragment.text_pt),
        h("p", { class: "muted" }, "Guardado no Diário de Pacotes: veja no Painel da Licença. Com todos os pacotes abertos, algo muda no final...")));
    }
    if (award.stars > 0 && m.contract?.model_pt) {
      // F9: explicação-modelo. O jogo confere palavras-chave, mas só você compara o sentido
      B.append(h("div", { class: "project-box model-box" },
        h("h3", {}, "📝 Resposta-modelo"),
        h("p", {}, m.contract.model_pt),
        h("p", { class: "muted" }, "Compare com a sua: o avaliador de uma vaga lê se você disse O QUE estava errado, POR QUE e COMO corrigiu.")));
    }
    if (award.stars > 0 && (m.improvements?.length || m.export)) B.append(this.projectBox());
    if (award.stars > 0 && m.route_call && this.nav?.route) {
      B.append(h("button", { class: "btn route-btn", onclick: () => this.showRoute() }, "🗺️ Ver a rota no Mapa da Trama"));
    }
    if (award.stars > 0 && m.type === "final") {
      const mode = chosenMode(this.save.codes[`${m.id}:create`] ?? projectCode(m, this.save));
      B.append(h("div", { class: "project-box final-box" },
        h("h3", {}, "🌌 A escolha está feita"),
        h("p", {}, mode === "federated" ? "MODE = \"federated\": cada mundo adapta as próprias soluções." : mode === "central" ? "MODE = \"central\": a MATRIZ consertada decide por todos." : "Escreva MODE = \"federated\" ou MODE = \"central\" no fim do código e entregue de novo."),
        mode ? h("button", { class: "btn primary ending-btn", onclick: () => this.nav?.ending?.(mode) }, "🌌 Reconectar a Trama") : null));
    }
    const improve = award.stars < 3 ? h("button", { class: "btn", onclick: () => this.goStep(this.steps[this.steps.length - 2]) }, "↺ Buscar mais estrelas") : null;
    const next = this.nav?.next ? h("button", { class: "btn primary continue-btn next-mission", onclick: () => this.nav?.next?.() }, "➡️ Próxima missão") : null;
    const back = this.nav ? h("button", { class: `btn ${next ? "" : "primary"}`, onclick: () => this.nav?.back() }, this.nav.backLabel ?? "🗺️ Mapa") : null;
    this.foot(improve, back, next);
  }

  /** Mundo 9: desafio de melhoria (1 de 3) e exportar o projeto para o GitHub. */
  private projectBox() {
    const m = this.mission;
    const done = this.save.projects.improvements[m.id];
    const box = h("div", { class: "project-box" });
    if (m.improvements?.length) {
      box.append(h("h3", {}, "🔧 Desafio de melhoria"),
        h("p", { class: "muted" }, done === undefined
          ? "O Pip sugere 3 melhorias. Escolha UMA: vale gorjeta, +1 no Índice de Adaptabilidade e vai junto na exportação."
          : `Feita: ${m.improvements[done].title}. Quer trocar? Escolha outra.`),
        h("div", { class: "improve-list" }, ...m.improvements.map((imp, i) =>
          h("button", { class: `btn improve-btn ${done === i ? "done" : ""}`, "data-improve": String(i), onclick: () => this.goStep(`improve${i}`) },
            `${done === i ? "✅" : "🔧"} ${imp.title}`))));
    }
    if (m.export) {
      const exported = this.save.projects.exported.includes(m.id);
      box.append(h("h3", {}, "🐙 Levar para o GitHub"),
        h("p", { class: "muted" }, `Baixe a pasta ${m.export.repo} (seu código, README em inglês, testes pytest e os dados). No PC: descompacte, rode pytest e suba com git push, como na W8-06.`),
        h("button", { class: "btn primary export-btn", onclick: () => this.exportProject() }, exported ? "⬇️ Baixar de novo (.zip)" : "⬇️ Exportar projeto (.zip)"));
    }
    return box;
  }

  private async showRoute() {
    const m = this.mission;
    const code = projectCode(m, this.save);
    const res = await this.bridge.run({ code, mode: "run", seals: this.save.seals, probes: [m.route_call!], files: this.filesFor("create") });
    const names = parseRoute(res.probes?.[0]?.value);
    if (names.length < 2) { this.pipSays("Não consegui ler a rota que a sua função devolveu. Ela devolve uma lista de nomes?"); return; }
    this.nav?.route?.(names);
  }

  private exportProject() {
    const m = this.mission;
    const zip = makeZip(projectFiles(m, this.save));
    const url = URL.createObjectURL(new Blob([zip], { type: "application/zip" }));
    const a = h("a", { href: url, download: `${m.export!.repo}.zip` }) as HTMLAnchorElement;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    if (!this.save.projects.exported.includes(m.id)) this.save.projects.exported.push(m.id);
    storeSave(this.save, true);
    this.pipSays(`Pasta ${m.export!.repo}.zip baixada! Descompacte, rode pytest e faça o push. 🐙`);
  }

  // ---------- painéis ----------
  private pipSays(text: string, who = "pip") {
    const p = this.els.pip;
    const npc = NPC[who];
    clear(p);
    const line = h("p", {});
    p.append(h("span", { class: "who", "aria-hidden": "true" }, npc.icon), h("div", {}, h("b", {}, npc.name), line));
    if (this.game) p.append(h("button", { class: "pip-close", title: "Fechar", "aria-label": "Fechar a fala do Pip", onclick: (e: Event) => { e.stopPropagation(); p.hidden = true; } }, "✕"));
    p.hidden = false;
    typeInto(line, text, who, p);
  }

  /** O código rodou sem erro depois de um erro: o monstro some com poeirinha de vitória. */
  private beatMonster() {
    if (!this.game || !this.scene3d.monsterKind) return;
    this.scene3d.hideMonster(true);
    sfx("stamp");
  }

  /** Pedido de "olhe para cá": no celular troca a aba; no modo jogo abre a janelinha (no computador também). */
  private focusTab(tab: Tab) {
    if (this.game || this.mobile.matches) this.showTab(tab);
  }

  showTab(tab: Tab) {
    if (this.game) {
      // no celular, uma gaveta por vez; "scene" fecha todas para a cena aparecer inteira
      if (tab === "scene") { if (this.mobile.matches) for (const k of WINS) this.setWin(k, false); return; }
      this.setWin(tab, true);
      if (this.mobile.matches) for (const k of WINS) if (k !== tab) this.setWin(k, false);
      return;
    }
    this.els.main.dataset.tab = tab;
    this.root.querySelectorAll<HTMLButtonElement>(".mobile-tabs button").forEach((b) =>
      b.setAttribute("aria-selected", String(b.dataset.tab === tab)));
    if (tab === "scene") window.dispatchEvent(new Event("resize"));
  }

  private showOut(id: string) {
    for (const k of ["console", "vars", "tests", "files"]) this.els[k].hidden = k !== id;
    this.els.outTabs.querySelectorAll<HTMLButtonElement>("button").forEach((b) =>
      b.setAttribute("aria-selected", String(b.dataset.out === id)));
  }

  private setBusy(b: boolean) {
    this.busy = b;
    for (const id of ["run", "step", "reset"]) (this.els[id] as HTMLButtonElement).disabled = b;
    (this.els.test as HTMLButtonElement).disabled = b || !this.stage;
    this.editor.setReadOnly(b || this.step === "investigate");
  }

  // ---------- rodar ----------
  private async execute(mode: Mode) {
    if (this.busy) return;
    if (mode === "test" && !this.stage) return;
    if (this.stepper) this.exitStep();
    this.setBusy(true);
    this.playSignal.cancelled = true;
    this.playSignal = { cancelled: false };
    this.editor.markError(null);
    this.editor.highlightLine(null);
    this.scene3d.reset();
    if (this.game) this.scene3d.alert(false);
    clear(this.els.console);
    this.els.pip.hidden = true;
    sfx("run");
    setCalm(false);
    try {
      const res = await this.runWithInputs(mode);
      if (!res) return;
      this.trackStats(res);
      if (mode === "step") return this.startStep(res);
      await this.present(res);
    } finally {
      this.setBusy(false);
    }
  }

  /** Painel da Licença: conta execuções e erros derrotados (deu erro e depois rodou sem erro). */
  private trackStats(res: RunResult) {
    const st = this.save.stats;
    st.runs++;
    if (res.error) { this.pendingError = res.error.type || "Erro"; meetError(this.save, this.pendingError); }
    else if (this.pendingError && res.status !== "need_input") {
      st.defeated[this.pendingError] = (st.defeated[this.pendingError] ?? 0) + 1;
      this.pendingError = null;
    }
    storeSave(this.save);
  }

  /** Roda o programa; se ele pedir input(), pergunta ao jogador e roda de novo com as respostas. */
  private async runWithInputs(mode: Mode): Promise<RunResult | null> {
    const inputs: string[] = [...(mode !== "test" && this.step === "investigate" ? this.mission.investigate?.inputs ?? [] : [])];
    const stage = this.stage;
    const ritual = mode === "test" ? commentRitualFor(this.mission, this.step) : null;
    for (;;) {
      let res: RunResult;
      try {
        res = await this.bridge.run({
          code: this.editor.code, mode, inputs,
          seals: this.mission.seals_required ?? ["badge"],
          scene: this.sceneData,
          silent: this.mission.silent ?? false,
          files: this.filesFor(this.step),
          probes: mode === "test" ? undefined : (this.step === "investigate" ? this.mission.investigate?.probes : stage?.probes),
          tests: stage?.tests ?? [],
          two_star: this.step === "modify" ? {} : stage?.two_star,
          revealed: this.prog.revealed,
          ritual_keywords: ritual ? ritual.restriction_keywords ?? [] : undefined,
        });
      } catch (err) {
        if (err instanceof TimeoutError) {
          this.showError(TIMEOUT_ERROR);
          this.pendingError = "Timeout";
          meetError(this.save, "Timeout");
          this.focusTab("console");
          return null;
        }
        throw err;
      }
      if (res.status !== "need_input") return res;
      // pergunta ao jogador no console
      this.renderStdout(res.stdout);
      this.focusTab("console");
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

  /** Mundo 7+: há pasta virtual nesta missão? */
  private get hasFiles() {
    const m = this.mission;
    return !!(m.files || m.investigate?.files || m.modify?.files || m.create?.files || m.parts?.some((p) => p.files) || m.boss?.phases?.some((p) => p.files));
  }

  /** Arquivos da etapa (ou os da missão). undefined = missão sem pasta (Mundos 0-6). */
  private filesFor(step: string): Record<string, unknown> | undefined {
    if (!this.hasFiles) return undefined;
    const own = step === "investigate" ? this.mission.investigate?.files : step === "lesson" ? undefined : this.stage?.files;
    return own ?? this.mission.files ?? {};
  }

  /** Painel 📁 Arquivos: a pasta da missão depois de rodar (arquivos novos e alterados marcados). */
  private renderFiles(files: Record<string, string>) {
    clear(this.els.files);
    const before = this.filesFor(this.step) ?? {};
    const names = Object.keys(files);
    if (!names.length) { this.els.files.append(h("p", { class: "muted" }, "A pasta da missão está vazia.")); return; }
    for (const name of names) {
      const orig = before[name];
      const origText = typeof orig === "string" ? orig : orig === undefined ? undefined : JSON.stringify(orig, null, 2);
      const tag = origText === undefined ? "novo" : origText.trim() !== files[name].trim() && typeof orig === "string" ? "mudou" : "";
      const lines = files[name].split("\n").length;
      this.els.files.append(h("details", { class: "file-item", "data-file": name, open: !!tag },
        h("summary", {}, "📄 ", h("code", {}, name), " ", h("span", { class: "muted" }, `${lines} linha(s)`), tag ? h("span", { class: `file-tag ${tag}` }, tag) : null),
        h("pre", { class: "file-body" }, files[name] || "(vazio)")));
    }
  }

  /** Console de Nym: o que cada chamada de teste devolveu (ninguém fala, só devolve). */
  private renderProbes(probes: NonNullable<RunResult["probes"]>) {
    const box = h("div", { class: "probes" }, h("div", { class: "probes-title" }, "↩️ Valores devolvidos"));
    for (const p of probes) {
      box.append(h("div", { class: "probe" + (p.error ? " bad" : "") },
        h("code", {}, p.call), h("span", { class: "arrow" }, " → "),
        p.error ? h("span", {}, "💥 " + p.error) : h("code", { class: "val" }, p.value ?? "")));
    }
    this.els.console.append(box);
  }

  /** Mostra o resultado de "Rodar" ou "Testar": saída, animação, erro, testes. */
  private async present(res: RunResult) {
    const isTest = res.mode === "test";
    if (!isTest) this.renderStdout(res.stdout);
    if (!isTest && res.probes?.length) this.renderProbes(res.probes);
    if (!isTest && res.files) {
      this.renderFiles(res.files);
      const changed = this.els.files.querySelector(".file-tag");
      if (changed && !res.error) this.els.console.append(h("div", { class: "muted files-note" }, "📁 Seu programa criou ou mudou arquivos: veja a aba Arquivos."));
    }
    for (const w of res.warnings ?? []) this.els.console.append(h("div", { class: "warn" }, "⚠️ ", w.pt));
    if (res.final_vars?.global) {
      this.renderVars(res.final_vars);
      if (this.mission.badge) this.applyBadge(appearanceFromVars(res.final_vars), true);
    }

    const hasActions = res.actions.length > 0;
    if (hasActions) {
      this.focusTab("scene");
      if (this.game) this.scene3d.setShot("action");
      await this.scene3d.play(res.actions, (_i, a) => this.onAction(a), this.playSignal);
      if (this.game) this.scene3d.setShot("shoulder");
      this.editor.highlightLine(null);
      if (this.game && this.mobile.matches && !res.error && !isTest) this.showTab("code");
    }
    // Mundo Programável: thiago.uniform_color = ..., pardal.color = ... ficam salvos (valem no mapa e nas próximas missões)
    if (keepEntities(this.save, res)) storeSave(this.save);
    if (res.error) {
      this.showError(res.error);
      this.focusTab("console");
    } else if (isTest) {
      this.beatMonster();
      this.renderTests(res);
      this.showOut("tests");
      this.focusTab("console");
      this.sameErrorCount = 0;
    } else {
      this.beatMonster();
      if (res.world?.all_delivered) this.pipSays("Entrega feita! 🎉 Agora clique em 🧪 Testar para ganhar as estrelas.");
      else if (res.probes?.length) this.pipSays(this.mission.silent
        ? "🤫 Rodou em silêncio! No console estão os valores que suas funções DEVOLVERAM (return). Quando estiver certo, 🧪 Testar."
        : "Rodou! No console aparecem também os valores que suas funções devolvem. Quando estiver certo, 🧪 Testar.");
      else if (this.stage) this.pipSays(res.stdout || hasActions ? "Rodou! Quando achar que está certo, clique em 🧪 Testar." : "Seu programa rodou, mas não mostrou nada nem mexeu no mundo.");
      else if (!res.stdout && !hasActions) this.pipSays("Seu programa rodou, mas não mostrou nada nem mexeu no mundo.");
      // no modo jogo (computador) o console abre sempre que houver saída; no resto, só quando a cena não mexeu
      const wide = this.game && !this.mobile.matches;
      if ((wide || !hasActions) && (res.stdout || res.probes?.length)) this.focusTab("console");
      this.sameErrorCount = 0;
    }
  }

  /** Crachá ao vivo: as variáveis viram altura, cor, antena, mochila e o nome flutuando. */
  private applyBadge(a: BadgeLook, fresh: boolean) {
    if (!a || !Object.keys(a).length) return;
    const { name, warnings, ...look } = a;
    this.scene3d.setAppearance(look as Record<string, unknown>);
    this.scene3d.setNameTag(name ?? null);
    if (!fresh) return;
    this.save.appearance = { ...a, warnings: undefined };
    storeSave(this.save);
    if (name) this.scene3d.wave();
    if (warnings?.length) this.pipSays(warnings.join(" "));
  }

  private onAction(a: Action) {
    if (a.line) this.editor.highlightLine(a.line);
    const sound: Partial<Record<string, Sfx>> = { pick_up: "pop", deliver: "deliver", bump: "testFail", fall: "error" };
    if (sound[a.type]) sfx(sound[a.type]!);
    this.els.fuel.textContent = `⛽ ${a.fuel}`;
  }

  private showError(err: PyError) {
    sfx("error");
    if (this.game) {
      // 🚨 modo jogo: a cena fica vermelha e o monstro do erro aparece ao lado do entregador
      this.scene3d.alert(true);
      this.scene3d.showMonster(err.type || "Erro");
    }
    if (err.line) this.editor.markError(err.line);
    // Mundo 7+: a mensagem original em inglês vem primeiro (como no trabalho de verdade); o Pip traduz a um toque
    const englishFirst = this.mission.world >= 7;
    const card = englishFirst
      ? h("div", { class: "pip-error", role: "alert" },
        h("div", { class: "monster" }, err.monster || "🐛"),
        h("pre", { class: "original-first", lang: "en" }, err.original),
        err.line ? h("p", { class: "where" }, `➜ Linha ${err.line}`) : null,
        h("details", {}, h("summary", {}, "🇧🇷 Tradução do Pip"), h("p", {}, err.pt)))
      : h("div", { class: "pip-error", role: "alert" },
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
    const level = Math.min(this.hintLevel, hints.length - 1);
    this.pipSays(`💡 Dica ${level + 1}/${hints.length}: ${hints[level]}`);
    // usar dica reduz a gorjeta (−20% por nível), nunca as estrelas
    if (level + 1 > this.prog.hints) { this.prog.hints = level + 1; storeSave(this.save); }
    this.hintLevel = Math.min(this.hintLevel + 1, hints.length - 1);
    this.focusTab("lesson");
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
    const isModify = this.step === "modify";
    // Mapa 5Qs em comentários: obrigatório na etapa Criar (ou na fase 1 do boss)
    const ritual = res.ritual;
    if (ritual) {
      if (ritual.complete) {
        const newly = ritual.revealed.filter((r) => !this.prog.revealed.includes(r));
        this.prog.revealed = [...new Set([...this.prog.revealed, ...ritual.revealed])];
        this.prog.mapDone = true;
        if (newly.length) this.pipSays(`O seu Mapa 5Qs revelou ${newly.length} teste(s) escondido(s). 🔎`, "bento");
      } else if (!this.prog.mapSkipped) {
        T.append(h("div", { class: "say bento" }, h("span", { class: "who" }, "👴"), h("div", {}, h("b", {}, "Seu Bento"),
          h("p", {}, `Calma, novato! Antes de entregar, faça o Mapa 5Qs em comentários no topo do código. Faltou: ${ritual.missing.join(", ")}.`),
          h("button", { class: "btn small skip-map", onclick: () => this.skipMap() }, "Pular o mapa (sem bônus nem testes revelados)"))));
        this.pipSays("O Seu Bento quer ver o Mapa 5Qs antes da entrega. Veja a aba Testes.", "bento");
        return;
      }
    }
    const stars = res.stars ?? [false, false, false];
    const count = res.star_count ?? 0;
    sfx(stars[0] ? "testPass" : "testFail");
    if (!isModify) {
      const starLine = stars.map((s) => (s ? "⭐" : "☆")).join("");
      T.append(h("div", { class: "stars-row" }, h("span", { class: "big-stars" }, starLine),
        h("span", {}, ` ⭐ entregue · ⭐⭐ no prazo${res.two_star_note ? ` (${res.two_star_note})` : ""} · ⭐⭐⭐ sem avarias`)));
    }
    for (const t of res.tests ?? []) {
      const icon = t.passed ? "✅" : t.revealed ? "❌" : "🔒";
      const label = t.revealed ? t.label : "Teste escondido";
      T.append(h("div", { class: `test ${t.passed ? "ok" : "bad"}` },
        h("div", {}, `${icon} ${label}`, t.inputs?.length ? h("span", { class: "muted" }, ` (digita: ${t.inputs.join(", ")})`) : null),
        !t.passed && t.message ? h("pre", {}, t.message) : null));
    }
    if (isModify) {
      if (stars[0]) {
        if (!this.prog.visited.includes("modify:ok")) this.prog.visited.push("modify:ok");
        this.pipSays("Modificação certinha! ✅ Clique em Continuar ▶ para a próxima etapa.");
      }
    } else if (this.step.startsWith("improve")) {
      const i = Number(this.step.slice(7));
      const first = this.save.projects.improvements[this.mission.id] === undefined;
      if (stars[0]) {
        this.save.projects.improvements[this.mission.id] = i;
        if (first) { this.save.tips += IMPROVEMENT_TIPS; this.els.tips.textContent = `🪙 ${this.save.tips}`; }
        this.pipSays(first ? `Melhoria entregue! +${IMPROVEMENT_TIPS} 🪙 e +1 no Índice de Adaptabilidade. 🔧` : "Melhoria atualizada. Ela vai junto na exportação.");
      } else this.pipSays("A melhoria ainda não passou nos testes.");
    } else if (this.step.startsWith("phase")) {
      const i = Number(this.step.slice(5));
      const before = this.prog.phaseStars[i] ?? 0;
      this.prog.phaseStars[i] = Math.max(before, count);
      const boss = this.mission.boss;
      if (!boss) this.pipSays(count > 0 ? `${stepLabel(this.step, this.mission)} entregue com ${count} estrela(s). Continue ▶` : "Ainda não. Confira os testes.");
      else if (count > 0 && before === 0) {
        sfx("bossHit");
        const phases = boss.phases.length;
        setBossIntensity(this.prog.phaseStars.filter((x) => x > 0).length / phases);
        this.pipSays(`💥 Acertou o ${boss.name}! Ele perdeu um coração.`);
      }
      else if (count > 0) this.pipSays(`Fase vencida com ${count} estrela(s).`);
      else this.pipSays(`O ${boss.name} riu e se regenerou! Confira os testes.`);
    } else {
      if (count > (this.save.stars[this.mission.id] ?? 0)) this.save.stars[this.mission.id] = count;
      this.els.stars.textContent = starText(this.save.stars[this.mission.id] ?? 0);
      if (count > 0) this.pipSays(count === 3 ? "Três estrelas! Entrega perfeita. 🌟 Clique em 📦 Entregar." : `Entregue com ${count} estrela(s). Dá para melhorar, ou clique em 📦 Entregar.`);
    }
    storeSave(this.save, true);
    this.renderStep();
    // atalho: o botão de seguir também aparece embaixo dos testes (no celular a aba Missão fica escondida)
    if (this.stagePassed()) {
      const isLast = this.step.startsWith("improve") || this.steps[this.steps.indexOf(this.step) + 1] === "deliver";
      T.append(h("button", { class: "btn primary continue-btn tests-continue", onclick: () => this.nextStep() }, isLast ? "📦 Entregar ▶" : "Continuar ▶"));
    }
  }

  private skipMap() {
    if (!confirm("Pular o Mapa 5Qs? Você perde o bônus de +10% e nenhum teste escondido é revelado.")) return;
    this.prog.mapSkipped = true;
    storeSave(this.save, true);
    this.execute("test");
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
    this.focusTab("code");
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
    sfx("tick");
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
    if (e.end && this.mission.badge) this.applyBadge(appearanceFromVars(e.vars), true);
  }

  private exitStep() {
    this.stepper = null;
    this.els.mainTools.hidden = false;
    this.els.stepTools.hidden = true;
    this.editor.highlightLine(null);
    this.editor.setReadOnly(this.step === "investigate");
  }

  // ---------- ganchos para testes automáticos (scripts/e2e.mjs) ----------
  testHooks() {
    return {
      setCode: (c: string) => this.editor.setCode(c),
      getCode: () => this.editor.code,
      monster: () => this.scene3d.monsterKind,
      setSpeed: (n: number) => { this.scene3d.speed = n; },
      step: () => this.step,
      steps: () => [...this.steps],
      go: (s: StepId) => this.goStep(s),
      terraExpected: (name: string) => this.terraExpected(name),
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
    if (this.step === "investigate") return;
    if (!confirm("Voltar ao código inicial desta etapa? O seu código atual será apagado.")) return;
    this.editor.setCode(this.stage?.starter_code ?? SCRATCH);
    this.scene3d.reset();
  }
}

function starText(n: number) {
  return "⭐".repeat(n) + "☆".repeat(3 - n);
}

function vocabBox(vocab: { en: string; pt: string }[]) {
  return h("div", { class: "vocab" }, h("b", {}, "🇬🇧 Vocabulário: "),
    ...vocab.map((v, i) => h("span", {}, `${i ? " · " : ""}`, h("i", {}, v.en), ` = ${v.pt}`)));
}

/** Caixinhas numeradas sobre cada caractere (índice positivo em cima, negativo embaixo). hl = fatia [a, b) destacada. */
export function indexBoxes(text: string, hl?: [number, number]) {
  const chars = Array.from(text);
  return h("div", { class: "index-boxes", role: "img", "aria-label": `Caixinhas de ${text}: posições de 0 a ${chars.length - 1}` },
    ...chars.map((ch, i) => h("span", { class: `ibox ${hl && i >= hl[0] && i < hl[1] ? "hl" : ""}` },
      h("small", { class: "ipos" }, String(i)), h("b", {}, ch === " " ? "␣" : ch), h("small", { class: "ineg" }, String(i - chars.length)))));
}

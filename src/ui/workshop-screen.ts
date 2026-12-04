// 🛠️ Oficina do Pardal (MUNDO_PROGRAMAVEL.md, seção 6): modo livre liberado depois da W0-05b.
// Um editor e uma cena: qualquer comando já ensinado age no mundo, sem pedido, sem teste e sem pressão.
// Os desafios da parede são opcionais, usam os mesmos testes das missões e só aparecem depois da missão que ensina o necessário.
import { CodeEditor } from "../editor/editor";
import { createSymbolBar } from "../editor/symbolbar";
import { GameScene } from "../engine/scene3d";
import { apiContext, keepEntities, meName, unlockedFor } from "../game/api";
import { sfx } from "../audio/sfx";
import { PythonBridge, TimeoutError } from "../python/bridge";
import type { RunResult, Scene, TestResult } from "../python/types";
import { DEV } from "../state/devmode";
import { storeSave, type SaveData } from "../state/save";
import { clear, h } from "./dom";
import workshopData from "../../content/workshop.json";

export interface Challenge { id: string; title_pt: string; needs: string; tests: Record<string, unknown>[] }
export const WORKSHOP = workshopData as unknown as { unlocked_by: string; scene: string; starter: string; challenges: Challenge[] };
const CODE_KEY = "OFICINA";
const CHALLENGE_TIPS = 5;

/** A Oficina abre depois da missão que ensina os objetos (W0-05b). */
export const workshopOpen = (save: SaveData) => DEV || (save.stars?.[WORKSHOP.unlocked_by] ?? 0) > 0;

export class WorkshopScreen {
  private editor: CodeEditor;
  private scene3d: GameScene;
  private out: HTMLElement;
  private wall: HTMLElement;
  private status: HTMLElement;
  private running = false;
  private signal = { cancelled: false };

  constructor(private root: HTMLElement, private bridge: PythonBridge, private scene: Scene | null, private save: SaveData,
    nav: { back: () => void; backLabel: string }) {
    apiContext.unlocked = DEV ? null : unlockedFor(save); // só o que as missões terminadas já ensinaram (no Modo Avaliador, tudo)
    const me = meName(save);
    this.status = h("span", { class: "py-status" }, "🐍 Carregando o Python…");
    const top = h("header", { class: "topbar" },
      h("button", { class: "btn small back-btn", onclick: () => nav.back() }, nav.backLabel),
      h("div", { class: "mission-title" }, "🛠️ Oficina do Pardal"),
      this.status);
    const sceneHost = h("div", { class: "scene-host" });
    const editorHost = h("div", { class: "ws-editor" });
    this.out = h("div", { class: "ws-console", "aria-live": "polite" },
      h("p", { class: "muted" }, `Aqui não tem pedido nem teste: escreva qualquer comando que você já aprendeu e clique em ▶ Rodar. Não sabe por onde começar? help(${me})`));
    this.wall = h("ul", { class: "ws-challenges" });
    const runBtn = h("button", { class: "btn primary ws-run", onclick: () => this.run() }, "▶ Rodar");
    const resetBtn = h("button", { class: "btn ws-reset", onclick: () => { this.scene3d.reset(); this.renderOut("Cena de volta ao começo.", null); } }, "↺ Recomeçar a cena");
    const photoBtn = h("button", { class: "btn ws-photo", onclick: () => this.photo() }, "📸 Foto");
    const side = h("section", { class: "ws-side" },
      h("details", { class: "ws-wall", open: true }, h("summary", {}, "🧱 Desafios da parede (opcionais)"), this.wall),
      editorHost, h("div", { class: "ws-actions" }, runBtn, resetBtn, photoBtn), this.out);
    root.append(top, h("main", { class: "workshop" }, h("section", { class: "ws-scene" }, sceneHost), side));

    this.editor = new CodeEditor({
      parent: editorHost,
      doc: save.codes[CODE_KEY] ?? WORKSHOP.starter.split("{me}").join(me),
      fontSize: save.settings.fontSize,
      onChange: (code) => { save.codes[CODE_KEY] = code; storeSave(save); },
      onRun: () => this.run(),
      onTest: () => this.run(),
    });
    editorHost.after(createSymbolBar(this.editor));

    const lowPower = matchMedia("(max-width: 820px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4;
    this.scene3d = new GameScene(sceneHost, { lowPower, reducedMotion: save.settings.reducedMotion });
    this.scene3d.speed = save.settings.speed;
    if (scene) this.scene3d.load(scene);
    this.applyLook();
    this.renderWall();
    bridge.onStatus = (st) => { this.status.textContent = st === "ready" ? "🐍 Python pronto" : "🐍 Carregando o Python…"; this.status.classList.toggle("ok", st === "ready"); };
    bridge.ready().then(() => bridge.onStatus("ready")).catch(() => {});
  }

  private applyLook() {
    const a = this.save.appearance as Record<string, unknown>;
    const { name, warnings: _w, ...look } = a;
    this.scene3d.setAppearance(look);
    this.scene3d.setNameTag(typeof name === "string" ? name : null);
    this.scene3d.setShipColor((this.save.ship?.color as string | undefined) ?? null);
  }

  private get done() { return (this.save.workshop ??= { done: [] }).done; }
  private get openChallenges() { return WORKSHOP.challenges.filter((c) => DEV || (this.save.stars?.[c.needs] ?? 0) > 0); }

  private renderWall() {
    clear(this.wall);
    const open = this.openChallenges;
    for (const c of open) {
      const ok = this.done.includes(c.id);
      this.wall.append(h("li", { class: ok ? "done" : "", "data-challenge": c.id }, ok ? "✅ " : "⬜ ", c.title_pt));
    }
    const later = WORKSHOP.challenges.length - open.length;
    if (later) this.wall.append(h("li", { class: "muted" }, `🔒 Mais ${later} desafio(s) aparecem conforme você avança nas missões.`));
  }

  private renderOut(stdout: string, res: RunResult | null) {
    clear(this.out);
    if (stdout) this.out.append(h("pre", { class: "stdout" }, stdout));
    const err = res?.error;
    if (err) {
      if (err.line) this.editor.markError(err.line);
      this.out.append(h("div", { class: "pip-error", role: "alert" }, h("div", { class: "monster" }, err.monster || "🐛"),
        h("p", {}, h("b", {}, "Pip: "), err.pt), err.line ? h("p", { class: "where" }, `➜ Linha ${err.line}`) : null));
    } else if (res && !stdout && !res.actions.length) this.out.append(h("p", { class: "muted" }, "Rodou, mas não mostrou nada nem mexeu no mundo."));
  }

  private async exec(mode: "run" | "test", inputs: string[], tests?: unknown[]) {
    return this.bridge.run({ code: this.editor.code, mode, inputs, seals: this.save.seals, scene: this.scene, api: ["courier", "world"], tests });
  }

  async run() {
    if (this.running) return;
    this.running = true;
    this.signal.cancelled = true;
    this.signal = { cancelled: false };
    try {
      const inputs: string[] = [];
      let res: RunResult;
      for (;;) {
        res = await this.exec("run", inputs);
        if (res.status !== "need_input" || inputs.length > 20) break;
        const answer = prompt(res.prompt || "input():");
        if (answer === null) break;
        inputs.push(answer);
      }
      this.renderOut(res.stdout, res);
      this.scene3d.reset();
      this.applyLook();
      if (res.error) sfx("error");
      if (res.actions.length) await this.scene3d.play(res.actions, (_i, a) => { if (a.line) this.editor.highlightLine(a.line); }, this.signal);
      this.editor.highlightLine(null);
      if (keepEntities(this.save, res)) storeSave(this.save);
      if (!res.error) await this.checkChallenges(inputs);
    } catch (e) {
      if (e instanceof TimeoutError) this.renderOut("", { error: { type: "Timeout", line: null, col: null, monster: "🎠 Carrossel Infinito", pt: "O programa demorou demais e o Pip puxou o freio de mão. Algum loop nunca termina?", original: "" } } as RunResult);
      else throw e;
    } finally {
      this.running = false;
    }
  }

  /** Confere os desafios abertos que ainda não foram cumpridos (mesmos testes das missões). */
  private async checkChallenges(inputs: string[]) {
    const todo = this.openChallenges.filter((c) => !this.done.includes(c.id));
    if (!todo.length) return;
    const tests = todo.flatMap((c) => c.tests.map((t) => ({ ...t, visible: true, inputs })));
    const res = await this.exec("test", inputs, tests);
    const results = (res.tests ?? []) as TestResult[];
    let k = 0;
    const won: Challenge[] = [];
    for (const c of todo) {
      const mine = results.slice(k, k + c.tests.length);
      k += c.tests.length;
      if (mine.length === c.tests.length && mine.every((t) => t.passed)) won.push(c);
    }
    if (!won.length) return;
    for (const c of won) this.done.push(c.id);
    this.save.tips += CHALLENGE_TIPS * won.length;
    storeSave(this.save);
    sfx("testPass");
    this.out.append(...won.map((c) => h("div", { class: "ws-win" }, `🏅 Desafio cumprido: ${c.title_pt} (+${CHALLENGE_TIPS} 🪙)`)));
    this.renderWall();
  }

  private photo() {
    const a = h("a", { href: this.scene3d.snapshot(), download: "oficina-do-pardal.png" }) as HTMLAnchorElement;
    document.body.append(a);
    a.click();
    a.remove();
    sfx("pop");
  }

  testHooks() {
    return { setCode: (c: string) => this.editor.setCode(c), run: () => this.run(), busy: () => this.running };
  }

  dispose() {
    this.signal.cancelled = true;
    this.scene3d.dispose();
    clear(this.root);
  }
}

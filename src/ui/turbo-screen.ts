// ⚡ Ronda Turbo: o Desafio do Dia em 1 a 3 minutos, só com toques (feita para o celular).
// 🐞 Caça ao Bug: toque na linha com defeito e escolha o conserto (puxa os erros que mais aparecem para você).
// 🛸 Duelo de Previsão contra o Zeno: leia o código em 30 s e toque no portal onde o drone vai chegar.
// 🧱 Monta-blocos: toque nos blocos na ordem certa para montar a linha de código.
import { BESTIARY, weakErrors } from "./bestiary";
import { sayBox } from "./dialogue";
import { blocksProgram, bugProgram, buildTurbo, joinTokens, shuffleSeeded, ZENO_SECONDS, ZENO_TAUNTS, type TurboItem } from "../game/turbo";
import { TimeoutError, type PythonBridge } from "../python/bridge";
import type { RunResult } from "../python/types";
import { currentStreak, finishDaily, review, shieldReady, today } from "../state/review.ts";
import { storeSave, type SaveData } from "../state/save";
import { sfx } from "../audio/sfx";
import { clear, h } from "./dom";

export interface TurboNav { back: () => void; backLabel: string; panel: () => void }

const KIND_PT: Record<TurboItem["kind"], string> = { bug: "🐞 Caça ao Bug", zeno: "🛸 Duelo contra o Zeno", blocks: "🧱 Monta-blocos" };
const shown = (r: RunResult) => (r.error ? `💥 ${r.error.type}` : r.stdout.trimEnd() || "(nada)");

export class TurboScreen {
  private items: TurboItem[] = [];
  private i = 0;
  private results: boolean[] = [];
  private body: HTMLElement;
  private dots: HTMLElement;
  private clock: HTMLElement;
  private date = today();
  private started = 0;
  private elapsed = 0;
  private timer = 0;           // relógio da ronda
  private duel = 0;            // contagem regressiva do Zeno
  private answer: string | null = null; // resposta certa do item atual (para os testes e2e)

  constructor(private root: HTMLElement, private bridge: PythonBridge, all: TurboItem[], private save: SaveData, private nav: TurboNav) {
    this.clock = h("span", { class: "pill turbo-clock", title: "Tempo da ronda" }, "⏱ 0:00");
    const top = h("header", { class: "topbar" },
      h("button", { class: "btn small back-btn", onclick: () => nav.back() }, nav.backLabel),
      h("div", { class: "mission-title" }, "⚡ Ronda Turbo"),
      h("div", { class: "pills" }, h("span", { class: "pill streak-pill" }, `🔥 ${currentStreak(save.daily, this.date)}`), h("span", { class: `pill shield-pill ${shieldReady(save.daily, this.date) ? "" : "used"}`, title: shieldReady(save.daily, this.date) ? "🛡️ Seguro da sequência: se faltar 1 dia nesta semana, o 🔥 não zera" : "🛡️ O seguro desta semana já foi usado (volta na segunda)" }, "🛡️"), this.clock));
    this.dots = h("div", { class: "daily-dots", "aria-label": "Progresso" });
    this.body = h("div", { class: "daily-body" });
    root.append(top, h("main", { class: "daily turbo" }, h("div", { class: "daily-col" }, this.dots, this.body)));
    this.items = buildTurbo(all, (c) => save.mastery[c] !== undefined, weakErrors(save), this.date);
    this.intro();
  }

  private intro() {
    clear(this.body);
    if (this.items.length < 3) {
      this.body.append(sayBox("pip", "A Ronda Turbo libera quando você tiver praticado mais conceitos. Termine as primeiras missões do Mundo 0 (print, variáveis) e volte aqui!"),
        h("button", { class: "btn primary", onclick: () => this.nav.back() }, "Voltar"));
      return;
    }
    const done = this.save.daily.history[this.date];
    const kinds = [...new Set(this.items.map((it) => KIND_PT[it.kind]))];
    this.body.append(
      sayBox("pip", `${this.items.length} desafios rapidinhos, só com toques: ${kinds.join(", ")}. ${done ? "O Desafio de hoje já está feito: esta ronda é treino (sobe o domínio, sem gorjeta)." : "Terminar a ronda já vale o Desafio do Dia e a sequência 🔥."}`),
      h("button", { class: "btn primary turbo-start", onclick: () => this.begin() }, "⚡ Começar"));
  }

  private begin() {
    this.started = performance.now();
    this.timer = window.setInterval(() => this.tick(), 500);
    this.show();
  }

  private tick() {
    this.elapsed = Math.round((performance.now() - this.started) / 1000);
    this.clock.textContent = `⏱ ${fmt(this.elapsed)}`;
  }

  private renderDots() {
    clear(this.dots);
    this.items.forEach((_, k) => this.dots.append(h("span", {
      class: `dot ${k === this.i ? "now" : ""} ${this.results[k] === true ? "ok" : this.results[k] === false ? "bad" : ""}`,
    }, this.results[k] === true ? "✓" : this.results[k] === false ? "✗" : String(k + 1))));
  }

  private show() {
    clear(this.body);
    this.answer = null;
    this.renderDots();
    const it = this.items[this.i];
    this.body.append(h("div", { class: `daily-tag turbo-${it.kind}` }, KIND_PT[it.kind]));
    if (it.kind === "bug") this.showBug(it);
    else if (it.kind === "zeno") void this.showZeno(it);
    else this.showBlocks(it);
  }

  // ---------- 🐞 Caça ao Bug ----------
  private showBug(it: TurboItem) {
    const beast = BESTIARY.find((b) => b.types.includes(it.error ?? ""));
    const lines = it.lines!;
    let lineOk = false;
    const card = h("div", { class: "daily-card turbo-card" },
      h("p", {}, beast ? `${beast.name} se escondeu neste código. ` : "", h("b", {}, "Toque na linha com defeito.")));
    const list = h("ol", { class: "bug-lines" });
    const fixes = h("div", { class: "choices bug-fixes", hidden: true });
    const feedback = h("div", { class: "predict-feedback", hidden: true });
    lines.forEach((ln, k) => list.append(h("li", {}, h("button", { class: "bug-line", "data-line": String(k), onclick: () => {
      for (const b of Array.from(list.querySelectorAll<HTMLButtonElement>("button"))) b.disabled = true;
      lineOk = k === it.bad;
      list.querySelector(`[data-line="${it.bad}"]`)!.classList.add("right");
      if (!lineOk) list.querySelector(`[data-line="${k}"]`)!.classList.add("wrong");
      sfx(lineOk ? "testPass" : "testFail");
      fixes.hidden = false;
    } }, h("span", { class: "ln" }, String(k + 1)), h("code", {}, ln || " ")))));
    this.answer = String(it.bad);
    const order = shuffleSeeded(it.fixes!.map((_, k) => k), `${this.date}|${it.id}`);
    fixes.append(h("p", { class: "muted" }, "Agora escolha o conserto para essa linha:"));
    for (const k of order) {
      fixes.append(h("button", { class: "btn choice", "data-fix": String(k), onclick: (e: Event) => {
        for (const b of Array.from(fixes.querySelectorAll<HTMLButtonElement>("button"))) b.disabled = true;
        const fixOk = k === it.right;
        fixes.querySelector(`[data-fix="${it.right}"]`)!.classList.add("right");
        if (!fixOk) (e.currentTarget as HTMLElement).classList.add("wrong");
        const ok = lineOk && fixOk;
        feedback.hidden = false;
        feedback.append(h("b", {}, ok ? "✅ Bug caçado! " : "❌ Quase. "), it.explain_pt,
          h("pre", { class: "code-sample" }, bugProgram(it, it.right!).trimEnd()));
        this.finish(ok, feedback);
      } }, h("pre", {}, it.fixes![k].trim())));
    }
    card.append(list, fixes, feedback);
    this.body.append(card);
  }

  // ---------- 🛸 Duelo de Previsão contra o Zeno ----------
  private async showZeno(it: TurboItem) {
    const taunt = ZENO_TAUNTS[(this.i + this.date.length) % ZENO_TAUNTS.length];
    const bar = h("div", { class: "zeno-bar" }, h("span", {}));
    const drone = h("div", { class: "zeno-drone", "aria-hidden": "true" }, "🛸");
    const portals = h("div", { class: "zeno-portals" }, h("span", { class: "muted" }, "Zeno está preparando o drone…"));
    const feedback = h("div", { class: "predict-feedback", hidden: true });
    const card = h("div", { class: "daily-card turbo-card" },
      h("div", { class: "zeno-head" }, h("span", { class: "zeno-face", "aria-hidden": "true" }, "😼"), h("p", {}, taunt)),
      h("p", {}, h("b", {}, "Para qual portal o drone vai? "), h("span", { class: "muted" }, `(${ZENO_SECONDS} s)`)),
      h("pre", { class: "code-sample" }, it.code!), bar, h("div", { class: "zeno-field" }, drone, portals), feedback);
    this.body.append(card);
    let right: string;
    try {
      right = shown(await this.bridge.run({ code: it.code! + "\n", mode: "run", seals: this.save.seals, inputs: [] }));
    } catch (e) {
      clear(portals);
      portals.append(h("div", { class: "pip-error small" }, e instanceof TimeoutError ? "O Python demorou demais. Tente de novo." : String(e)));
      return;
    }
    if (this.items[this.i] !== it) return; // o jogador saiu antes
    this.answer = right;
    clear(portals);
    let over = false;
    const end = (choice: string | null, btn?: HTMLElement) => {
      if (over) return;
      over = true;
      clearInterval(this.duel);
      const ok = choice === right;
      for (const b of Array.from(portals.querySelectorAll<HTMLButtonElement>("button"))) {
        b.disabled = true;
        if (b.dataset.portal === right) b.classList.add("right");
      }
      if (btn && !ok) btn.classList.add("wrong");
      const target = portals.querySelector<HTMLElement>(`[data-portal="${right}"]`);
      if (target) drone.style.left = `${target.offsetLeft + target.offsetWidth / 2}px`;
      drone.classList.add("fly");
      sfx(ok ? "testPass" : "testFail");
      feedback.hidden = false;
      feedback.append(h("b", {}, ok ? "✅ Você venceu o Zeno! " : choice === null ? "⏰ O tempo acabou: o Zeno ganhou essa. " : "❌ O Zeno ganhou essa. "),
        `O drone foi para o portal ${right}. `, it.explain_pt);
      this.finish(ok, feedback);
    };
    for (const p of it.portals!) {
      const btn: HTMLButtonElement = h("button", { class: "zeno-portal", "data-portal": p, onclick: () => end(p, btn) }, h("span", { class: "ring" }), h("b", {}, p));
      portals.append(btn);
    }
    const t0 = performance.now();
    const fill = bar.firstElementChild as HTMLElement;
    this.duel = window.setInterval(() => {
      const left = ZENO_SECONDS - (performance.now() - t0) / 1000;
      fill.style.width = `${Math.max(0, (left / ZENO_SECONDS) * 100)}%`;
      bar.classList.toggle("low", left < 8);
      if (left <= 0) end(null);
    }, 200);
  }

  // ---------- 🧱 Monta-blocos ----------
  private showBlocks(it: TurboItem) {
    const pool = shuffleSeeded([...it.tokens!, ...(it.decoys ?? [])].map((t, k) => ({ t, k })), `${this.date}|${it.id}`);
    const built: number[] = [];
    const line = h("div", { class: "blocks-line", "aria-label": "Linha montada" });
    const chips = h("div", { class: "blocks-pool" });
    const out = h("div", { class: "predict-feedback", hidden: true });
    let over = false;
    const check: HTMLButtonElement = h("button", { class: "btn primary blocks-check", disabled: true, onclick: () => void submit() }, "✔ Conferir");
    const redraw = () => {
      clear(line);
      if (!built.length) line.append(h("span", { class: "muted" }, "toque nos blocos abaixo…"));
      for (const k of built) {
        const tok = pool.find((p) => p.k === k)!;
        line.append(h("button", { class: "chip in", "data-tok": tok.t, disabled: over, onclick: () => { built.splice(built.indexOf(k), 1); redraw(); } }, tok.t));
      }
      clear(chips);
      for (const p of pool) {
        if (built.includes(p.k)) continue;
        chips.append(h("button", { class: "chip", "data-tok": p.t, disabled: over, onclick: () => { built.push(p.k); sfx("tick"); redraw(); } }, p.t));
      }
      check.disabled = over || !built.length;
    };
    const tokensOf = () => built.map((k) => pool.find((p) => p.k === k)!.t);
    const submit = async () => {
      if (over) return;
      over = true;
      redraw();
      const mine = tokensOf();
      let ok = mine.join("\u0001") === it.tokens!.join("\u0001");
      let mineOut = "";
      try {
        const [a, b] = [await this.run(blocksProgram(it, mine)), await this.run(blocksProgram(it, it.tokens!))];
        mineOut = shown(a);
        if (!ok && !a.error && a.stdout === b.stdout) ok = true; // outra ordem que dá o mesmo resultado também vale
      } catch { mineOut = "(o Python demorou demais)"; }
      sfx(ok ? "testPass" : "testFail");
      out.hidden = false;
      out.append(h("p", {}, "Seu código mostrou: ", h("code", {}, mineOut)),
        h("b", {}, ok ? "✅ Montou certinho! " : "❌ Quase. "), it.explain_pt);
      if (!ok) out.append(h("pre", { class: "code-sample" }, joinTokens(it.tokens!)));
      this.finish(ok, out);
    };
    this.answer = joinTokens(it.tokens!);
    const pre = it.pre ? h("pre", { class: "code-sample fixed" }, it.pre) : null;
    const post = it.post ? h("pre", { class: "code-sample fixed" }, it.post) : null;
    this.body.append(h("div", { class: "daily-card turbo-card" }, h("p", {}, h("b", {}, it.task_pt)), pre, line, post, chips,
      h("div", { class: "row" }, h("button", { class: "btn small", onclick: () => { if (!over) { built.length = 0; redraw(); } } }, "↺ Limpar"), check), out));
    redraw();
  }

  private run(code: string) {
    return this.bridge.run({ code, mode: "run", seals: this.save.seals, inputs: [] });
  }

  /** Item respondido: domínio de cada conceito do item + botão de seguir. */
  private finish(correct: boolean, where: HTMLElement) {
    const it = this.items[this.i];
    this.results[this.i] = correct;
    for (const c of it.concepts) review(this.save.mastery, c, correct, this.date);
    storeSave(this.save);
    this.renderDots();
    const last = this.i === this.items.length - 1;
    where.append(h("div", { class: "row" }, h("button", { class: "btn primary daily-next", onclick: () => {
      if (last) this.summary();
      else { this.i++; this.show(); }
    } }, last ? "Ver resultado ▶" : "Próximo ▶")));
  }

  private summary() {
    clearInterval(this.timer);
    this.tick();
    const right = this.results.filter(Boolean).length;
    const total = this.items.length;
    const lines: string[] = [`⏱ Tempo: ${fmt(this.elapsed)}`];
    const r = finishDaily(this.save.daily, this.date, right, total);
    if (r.first) {
      this.save.tips += r.tips;
      lines.push(`🪙 +${r.tips} de gorjeta do dia`, r.usedOff ? `🔥 Sequência: ${r.streak} dias (usou a folga da semana 🛡️)` : `🔥 Sequência: ${r.streak} dia(s)`);
    } else lines.push("Ronda de treino: a gorjeta do dia já tinha sido paga.");
    if (right === total) {
      const best = this.save.stats.turboBest;
      if (!best || this.elapsed < best) { this.save.stats.turboBest = this.elapsed; lines.push("🏆 Novo recorde da Ronda Turbo!"); }
      else lines.push(`🏆 Recorde: ${fmt(best)}`);
    }
    storeSave(this.save, true);
    clear(this.body);
    this.renderDots();
    sfx(right === total ? "star3" : right >= total / 2 ? "star2" : "star1");
    this.body.append(h("div", { class: "daily-card deliver daily-summary turbo-summary" },
      h("div", { class: "big-stars" }, `${right}/${total}`),
      h("p", {}, right === total ? "Ronda perfeita! O Zeno saiu resmungando. 😼" : "Os conceitos que você errou voltam nas próximas revisões."),
      h("ul", { class: "reward-list" }, ...lines.map((l) => h("li", {}, l))),
      h("div", { class: "row" },
        h("button", { class: "btn primary", onclick: () => this.nav.back() }, this.nav.backLabel),
        h("button", { class: "btn", onclick: () => this.nav.panel() }, "🪪 Painel da Licença"))));
  }

  testHooks() {
    return {
      item: () => {
        const it = this.items[this.i];
        return it ? { kind: it.kind, id: it.id, answer: this.answer, bad: it.bad, right: it.right, tokens: it.tokens } : null;
      },
      count: () => this.items.length,
    };
  }

  dispose() {
    clearInterval(this.timer);
    clearInterval(this.duel);
    clear(this.root);
  }
}

function fmt(s: number) {
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

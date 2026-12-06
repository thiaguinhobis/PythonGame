// Desafio do Dia e Treino livre (seção 7.2): 3 a 5 itens curtos, feitos para o celular, sem cena 3D.
// Cada item é um "pacote devolvido" (revisão espaçada), um intercalado ou um eco de boss.
import { CodeEditor } from "../editor/editor";
import { sayBox } from "./dialogue";
import { createSymbolBar } from "../editor/symbolbar";
import { buildDaily, dailyTests, fill, LABEL_PT, shuffleFor, type DailyItem, type DailyTemplate } from "../game/daily.ts";
import { TimeoutError, type PythonBridge } from "../python/bridge";
import type { RunResult } from "../python/types";
import { currentStreak, finishDaily, review, shieldReady, today } from "../state/review.ts";
import { storeSave, type SaveData } from "../state/save";
import { clear, h } from "./dom";

export interface DailyNav { back: () => void; backLabel: string; panel: () => void; turbo?: () => void }
export interface ConceptInfo { id: string; name_pt: string; world: number }

const ERROR_CHOICE = "💥 Dá erro";
const outputOf = (r: RunResult) => (r.error ? ERROR_CHOICE : r.stdout.trimEnd() || "(nada)");

export class DailyScreen {
  private items: DailyItem[] = [];
  private i = 0;
  private results: boolean[] = [];
  private body: HTMLElement;
  private dots: HTMLElement;
  private pills: HTMLElement;
  private editor: CodeEditor | null = null;
  private date = today();
  private answer: string | null = null;      // resposta certa do "prever" atual (para os testes e2e)

  constructor(private root: HTMLElement, private bridge: PythonBridge, private templates: DailyTemplate[],
    private concepts: Record<string, ConceptInfo>, private save: SaveData, private bossesBeaten: string[],
    private mode: "daily" | "train", private nav: DailyNav) {
    this.pills = h("div", { class: "pills" });
    const top = h("header", { class: "topbar" },
      h("button", { class: "btn small back-btn", onclick: () => nav.back() }, nav.backLabel),
      h("div", { class: "mission-title" }, mode === "daily" ? "📅 Desafio do Dia" : "🏋️ Treino livre"),
      this.pills);
    // ⚡ atalho para a Ronda Turbo (1 a 3 min, só toques): também vale o Desafio do Dia
    const turbo = nav.turbo ? h("button", { class: "btn turbo-btn", onclick: () => nav.turbo?.() },
      "⚡ Sem tempo? ", h("b", {}, "Ronda Turbo"), h("span", { class: "muted" }, " · 1 a 3 min, só toques")) : null;
    this.dots = h("div", { class: "daily-dots", "aria-label": "Progresso" });
    this.body = h("div", { class: "daily-body" });
    root.append(top, h("main", { class: "daily" }, h("div", { class: "daily-col" }, turbo, this.dots, this.body)));
    this.refreshPills();
    this.start();
  }

  private refreshPills() {
    clear(this.pills);
    this.pills.append(h("span", { class: "pill streak-pill", title: "Sequência de dias" }, `🔥 ${currentStreak(this.save.daily, this.date)}`), h("span", { class: `pill shield-pill ${shieldReady(this.save.daily, this.date) ? "" : "used"}`, title: shieldReady(this.save.daily, this.date) ? "🛡️ Seguro da sequência: se faltar 1 dia nesta semana, o 🔥 não zera" : "🛡️ O seguro desta semana já foi usado (volta na segunda)" }, "🛡️"),
      h("span", { class: "pill tips-pill" }, `🪙 ${this.save.tips}`));
  }

  private start() {
    const done = this.save.daily.history[this.date];
    this.items = buildDaily(this.templates, { mastery: this.save.mastery, bossesBeaten: this.bossesBeaten,
      conceptWorld: Object.fromEntries(Object.values(this.concepts).map((c) => [c.id, c.world])) }, this.date, this.mode);
    if (!this.items.length) {
      this.say("📦", "Pip", "Ainda não tem nenhum pacote para revisar. Termine as primeiras missões do Mundo 0 e amanhã os conceitos dela voltam aqui como pacotes devolvidos.");
      this.body.append(h("button", { class: "btn primary", onclick: () => this.nav.back() }, "Voltar"));
      return;
    }
    if (this.mode === "daily" && done) {
      this.say("✅", "Pip", `Você já fez o Desafio de hoje (${done.right}/${done.total}). A sequência está garantida: 🔥 ${this.save.daily.streak}. Quer treinar mais? O treino sobe o domínio dos conceitos mais fracos.`);
      this.body.append(h("div", { class: "row" },
        h("button", { class: "btn primary train-btn", onclick: () => this.restart("train") }, "🏋️ Treino livre"),
        h("button", { class: "btn", onclick: () => this.restart("daily", true) }, "Refazer o de hoje (sem gorjeta)")));
      return;
    }
    this.show();
  }

  private restart(mode: "daily" | "train", force = false) {
    this.mode = mode;
    (this.root.querySelector(".mission-title") as HTMLElement).textContent = mode === "daily" ? "📅 Desafio do Dia" : "🏋️ Treino livre";
    this.items = []; this.i = 0; this.results = [];
    if (force) {
      this.items = buildDaily(this.templates, { mastery: this.save.mastery, bossesBeaten: this.bossesBeaten,
        conceptWorld: Object.fromEntries(Object.values(this.concepts).map((c) => [c.id, c.world])) }, this.date, mode);
      this.show();
    } else {
      clear(this.body);
      this.start();
    }
  }

  private say(icon: string, who: string, text: string) {
    clear(this.body);
    const box = sayBox("pip", text);
    box.querySelector(".who")!.textContent = icon;
    box.querySelector("b")!.textContent = who;
    this.body.append(box);
  }

  private renderDots() {
    clear(this.dots);
    this.items.forEach((_, k) => this.dots.append(h("span", {
      class: `dot ${k === this.i ? "now" : ""} ${this.results[k] === true ? "ok" : this.results[k] === false ? "bad" : ""}`,
    }, this.results[k] === true ? "✓" : this.results[k] === false ? "✗" : String(k + 1))));
  }

  private show() {
    this.editor = null;
    this.answer = null;
    clear(this.body);
    this.renderDots();
    const item = this.items[this.i];
    const t = item.template;
    const v = item.values;
    const concept = this.concepts[item.concept]?.name_pt ?? item.concept;
    this.body.append(h("div", { class: `daily-tag ${item.label}` }, LABEL_PT[item.label], h("span", { class: "muted" }, ` · ${concept}`)));
    if (t.kind === "predict") this.showPredict(item, t, v);
    else this.showCode(item, t, v);
  }

  private async showPredict(item: DailyItem, t: DailyTemplate, v: Record<string, string>) {
    const box = h("div", { class: "daily-card" }, h("p", {}, t.question_pt ?? "O que aparece no console?"),
      h("pre", { class: "code-sample" }, fill(t.code, v)));
    const choices = h("div", { class: "choices" }, h("span", { class: "muted" }, "Preparando as alternativas…"));
    const feedback = h("div", { class: "predict-feedback", hidden: true });
    box.append(choices, feedback);
    this.body.append(box);
    const seals = this.save.seals;
    try {
      const right = outputOf(await this.bridge.run({ code: fill(t.code, v), mode: "run", seals, inputs: [] }));
      const wrong: string[] = [];
      for (const w of t.wrong ?? []) wrong.push(outputOf(await this.bridge.run({ code: fill(w, v), mode: "run", seals, inputs: [] })));
      const opts = shuffleFor(item.key, [...new Set([right, ...wrong])]);
      this.answer = right;
      clear(choices);
      for (const o of opts) {
        choices.append(h("button", { class: "btn choice", onclick: (e) => {
          const ok = o === right;
          for (const b of Array.from(choices.querySelectorAll("button"))) {
            (b as HTMLButtonElement).disabled = true;
            if (b.textContent === right) b.classList.add("right");
          }
          if (!ok) (e.currentTarget as HTMLElement).classList.add("wrong");
          feedback.hidden = false;
          feedback.append(h("b", {}, ok ? "✅ Isso mesmo! " : "❌ Quase. "), t.explain_pt);
          this.finishItem(ok, feedback);
        } }, h("pre", {}, o)));
      }
    } catch (e) {
      clear(choices);
      choices.append(h("div", { class: "pip-error small" }, e instanceof TimeoutError ? "O Python demorou demais. Tente de novo." : String(e)));
    }
  }

  private showCode(_item: DailyItem, t: DailyTemplate, v: Record<string, string>) {
    const kindPt = { fix: "🔧 Conserte o código", complete: "🧩 Complete o código", write: "✍️ Escreva o código", predict: "" }[t.kind];
    const tests = dailyTests(t, v);
    const host = h("div", { class: "daily-editor" });
    const out = h("div", { class: "daily-out" });
    let fails = 0;
    let finished = false;
    const runBtn = h("button", { class: "btn", onclick: () => go("run") }, "▶ Rodar");
    const testBtn = h("button", { class: "btn primary", onclick: () => go("test") }, "🧪 Testar");
    const giveUp = h("button", { class: "btn small give-up", hidden: true, onclick: () => {
      if (finished) return;
      finished = true;
      clear(out);
      out.append(h("p", {}, h("b", {}, "Uma solução: ")), h("pre", { class: "code-sample" }, fill(t.solution ?? "", v)), h("p", {}, t.explain_pt));
      this.finishItem(false, out);
    } }, "Ver a solução");
    const go = async (mode: "run" | "test") => {
      if (finished) return;
      const code = this.editor!.view.state.doc.toString();
      runBtn.disabled = testBtn.disabled = true;
      clear(out);
      out.append(h("span", { class: "muted" }, "rodando…"));
      this.save.stats.runs++;
      try {
        const r = await this.bridge.run(mode === "run"
          ? { code, mode: "run", seals: this.save.seals, inputs: tests[0].inputs }
          : { code, mode: "test", seals: this.save.seals, tests });
        clear(out);
        if (mode === "run") {
          if (tests[0].inputs.length) out.append(h("p", { class: "muted" }, `(digitando ${tests[0].inputs.join(", ")})`));
          out.append(h("pre", { class: "stdout" }, r.stdout || "(não mostrou nada)"));
          if (r.error) out.append(h("div", { class: "pip-error small" }, h("span", { class: "monster" }, r.error.monster || "🐛"), " ", r.error.pt));
        } else if (r.status === "error" && r.error) {
          fails++;
          out.append(h("div", { class: "pip-error small" }, h("span", { class: "monster" }, r.error.monster || "🐛"), " ", r.error.pt));
        } else {
          const ok = (r.star_count ?? 0) > 0;
          for (const x of r.tests ?? []) out.append(h("div", { class: `test ${x.passed ? "ok" : "bad"}` }, `${x.passed ? "✅" : "❌"} ${x.label}`,
            !x.passed && x.message ? h("pre", {}, x.message) : null));
          if (ok) {
            finished = true;
            out.append(h("p", {}, h("b", {}, fails < 3 ? "✅ Entregue! " : "✅ Entregue, mas levou várias tentativas. "), t.explain_pt));
            this.finishItem(fails < 3, out);
          } else fails++;
        }
        if (fails >= 2 && !finished) giveUp.hidden = false;
      } catch (e) {
        clear(out);
        out.append(h("div", { class: "pip-error small" }, e instanceof TimeoutError ? "O Python demorou demais (laço sem fim?)." : String(e)));
      } finally {
        runBtn.disabled = testBtn.disabled = false;
      }
    };
    this.body.append(h("div", { class: "daily-card" }, h("p", {}, h("b", {}, kindPt), " · ", fill(t.task_pt ?? "", v)),
      host, h("div", { class: "row daily-tools" }, runBtn, testBtn, giveUp), out));
    this.editor = new CodeEditor({ parent: host, doc: fill(t.code, v), fontSize: this.save.settings.fontSize,
      onRun: () => go("run"), onTest: () => go("test") });
    host.append(createSymbolBar(this.editor));
  }

  /** Item respondido: atualiza o domínio do conceito e mostra o botão de seguir. */
  private finishItem(correct: boolean, where: HTMLElement) {
    const item = this.items[this.i];
    this.results[this.i] = correct;
    review(this.save.mastery, item.concept, correct, this.date);
    storeSave(this.save);
    this.renderDots();
    const last = this.i === this.items.length - 1;
    where.append(h("div", { class: "row" }, h("button", { class: "btn primary daily-next", onclick: () => {
      if (last) this.summary();
      else { this.i++; this.show(); }
    } }, last ? "Ver resultado ▶" : "Próximo ▶")));
  }

  private summary() {
    const right = this.results.filter(Boolean).length;
    const total = this.items.length;
    clear(this.body);
    this.renderDots();
    const lines: string[] = [];
    if (this.mode === "daily") {
      const r = finishDaily(this.save.daily, this.date, right, total);
      if (r.first) {
        this.save.tips += r.tips;
        lines.push(`🪙 +${r.tips} de gorjeta do dia (15 + bônus da sequência)`);
        lines.push(r.usedOff ? `🔥 Sequência: ${r.streak} dias (usou a folga da semana)` : `🔥 Sequência: ${r.streak} dia(s)`);
      } else lines.push("Desafio refeito: a gorjeta do dia já tinha sido paga.");
    }
    // um conceito por linha (dois itens do mesmo conceito: errou algum, aparece 📉)
    const seen = new Map<string, boolean>();
    for (const [k, item] of this.items.entries()) seen.set(item.concept, (seen.get(item.concept) ?? true) && !!this.results[k]);
    for (const [concept, allRight] of seen) {
      const item = { concept };
      const m = this.save.mastery[item.concept];
      const name = this.concepts[item.concept]?.name_pt ?? item.concept;
      lines.push(`${allRight ? "📈" : "📉"} ${name}: domínio ${m?.score ?? 0}${m ? ` · revisão em ${m.due.split("-").reverse().slice(0, 2).join("/")}` : ""}`);
    }
    storeSave(this.save, true);
    this.refreshPills();
    this.body.append(h("div", { class: "daily-card deliver daily-summary" },
      h("div", { class: "big-stars" }, `${right}/${total}`),
      h("p", {}, right === total ? "Todas certas! O Pip está orgulhoso. 🤖" : "Os que você errou voltam amanhã. É assim que a memória fica forte."),
      h("ul", { class: "reward-list" }, ...lines.map((l) => h("li", {}, l))),
      h("div", { class: "row" },
        h("button", { class: "btn primary", onclick: () => this.nav.back() }, this.nav.backLabel),
        h("button", { class: "btn", onclick: () => this.nav.panel() }, "🪪 Painel da Licença"),
        h("button", { class: "btn train-btn", onclick: () => this.restart("train") }, "🏋️ Treinar mais"))));
  }

  testHooks() {
    return {
      item: () => {
        const it = this.items[this.i];
        return it ? { kind: it.template.kind, solution: fill(it.template.solution ?? "", it.values), label: it.label, concept: it.concept, answer: this.answer } : null;
      },
      setCode: (c: string) => this.editor?.setCode(c),
      count: () => this.items.length,
    };
  }

  dispose() {
    clear(this.root);
  }
}

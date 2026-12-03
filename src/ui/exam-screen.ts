// Tela do Exame de Licença (W6-EX): regras e histórico → prova cronometrada → resultado com a revisão dos erros.
// Não usa o Python: as respostas de "prever" e "completar" já foram conferidas pelo validador rodando o código.
import { NPC, type Mission } from "../game/mission";
import { BLOCK_PT, drawExam, EXAM, examStars, formatClock, isCorrect, passed, recommendReal, scoreExam, answersOf, type DrawnQuestion, type ExamQuestion } from "../game/exam";
import { awardMission } from "../game/progress";
import { today } from "../state/review.ts";
import { newProgress, storeSave, type ExamAttempt, type SaveData } from "../state/save";
import { clear, h } from "./dom";

export interface ExamNav { back: () => void; backLabel: string; panel: () => void }

const TIPO_PT: Record<string, string> = { single: "Uma resposta", multi: "Várias respostas", predict: "Prever a saída", complete: "Completar o código" };

export class ExamScreen {
  private body: HTMLElement;
  private pills: HTMLElement;
  private drawn: DrawnQuestion[] = [];
  private answers: number[][] = [];
  private flags = new Set<number>();
  private i = 0;
  private deadline = 0;
  private started = 0;
  private timer: number | undefined;
  private clock: HTMLElement | null = null;
  private running = false;

  constructor(private root: HTMLElement, private bank: ExamQuestion[], private mission: Mission, private save: SaveData, private nav: ExamNav) {
    this.pills = h("div", { class: "pills" });
    const top = h("header", { class: "topbar" },
      h("button", { class: "btn small back-btn", onclick: () => this.leave() }, nav.backLabel),
      h("div", { class: "mission-title" }, "🎓 Exame de Licença"),
      this.pills);
    this.body = h("div", { class: "exam-col" });
    root.append(top, h("main", { class: "exam" }, this.body));
    this.intro();
  }

  dispose() {
    this.running = false;
    clearInterval(this.timer);
    clear(this.root);
  }

  private leave() {
    if (this.running && !confirm("Sair agora cancela esta tentativa. Sair mesmo?")) return;
    this.running = false;
    clearInterval(this.timer);
    this.nav.back();
  }

  private say(icon: string, who: string, text: string) {
    this.body.append(h("div", { class: "say exam-say" }, h("span", { class: "who", "aria-hidden": "true" }, icon),
      h("div", {}, h("b", {}, who), h("p", {}, text))));
  }

  // ---------------- 1. regras e histórico ----------------
  private intro() {
    clear(this.body);
    clear(this.pills);
    const ex = this.save.exam;
    if (ex.licensed) this.pills.append(h("span", { class: "pill licensed-pill" }, "🎓 Licenciado"));
    for (const line of this.mission.briefing ?? []) this.say(NPC[line.npc]?.icon ?? "💬", NPC[line.npc]?.name ?? line.npc, line.pt);
    this.body.append(h("section", { class: "exam-box exam-rules" },
      h("h3", {}, "📋 Regras (iguais às da PCEP-30-03)"),
      h("ul", {},
        h("li", {}, `${EXAM.questions} questões sorteadas de um banco de ${this.bank.length}`),
        h("li", {}, `⏱️ ${EXAM.minutes} minutos (quando o tempo acaba, a prova é entregue sozinha)`),
        h("li", {}, `✅ Aprovação com ${EXAM.pass}% (${Math.ceil((EXAM.pass * EXAM.questions) / 100)} acertos)`),
        h("li", {}, `Blocos: ${Object.entries(EXAM.perBlock).map(([b, n]) => `${BLOCK_PT[b]} ${n}`).join(" · ")}`),
        h("li", {}, "Formatos: uma resposta, várias respostas, prever a saída e completar o código"),
        h("li", {}, "Pode pular e voltar; 🚩 marca uma questão para revisar antes de entregar")),
      h("p", { class: "muted" }, "Arquivos e módulos (bloco 5 do plano do jogo) ficam para o Mundo 7: a PCEP-30-03 cobra só os blocos 1 a 4.")));
    if (recommendReal(ex.history)) this.body.append(h("div", { class: "exam-box recommend" },
      h("b", {}, "🏅 Pronto para a prova real!"), h("p", {}, `Você tirou ${EXAM.recommend}% ou mais em 2 simulados seguidos. Já dá para marcar a PCEP-30-03 no site do Python Institute (pythoninstitute.org).`)));
    if (ex.history.length) {
      const best = Math.max(...ex.history.map((a) => a.pct));
      this.body.append(h("section", { class: "exam-box exam-history" },
        h("h3", {}, `📈 Suas tentativas (melhor: ${best}%)`),
        h("ol", {}, ...ex.history.slice(-6).map((a) => h("li", { class: passed(a) ? "pass" : "fail" },
          `${a.date} · ${a.pct}% (${a.right}/${a.total}) · ${formatClock(a.seconds)} ${passed(a) ? "✅" : "❌"}`)))));
    }
    this.body.append(h("div", { class: "row exam-actions" },
      h("button", { class: "btn primary exam-start", onclick: () => this.start() }, ex.history.length ? "🎓 Fazer outro simulado" : "🎓 Começar o simulado"),
      h("button", { class: "btn", onclick: () => this.nav.panel() }, "🪪 Painel da Licença")));
  }

  // ---------------- 2. a prova ----------------
  private start(seed = Date.now()) {
    const last = this.save.exam.history.length ? new Set(this.lastIds) : new Set<string>();
    this.drawn = drawExam(this.bank, seed, last);
    this.lastIds = this.drawn.map((d) => d.q.id);
    this.answers = this.drawn.map(() => []);
    this.flags.clear();
    this.i = 0;
    this.started = Date.now();
    this.deadline = this.started + EXAM.minutes * 60_000;
    this.running = true;
    clear(this.pills);
    this.clock = h("span", { class: "pill exam-clock", role: "timer", "aria-label": "Tempo restante" }, formatClock(EXAM.minutes * 60));
    this.pills.append(this.clock);
    clearInterval(this.timer);
    this.timer = window.setInterval(() => this.tick(), 1000);
    this.show();
  }
  private lastIds: string[] = [];

  private tick() {
    if (!this.running || !this.clock) return;
    const left = (this.deadline - Date.now()) / 1000;
    this.clock.textContent = formatClock(left);
    this.clock.classList.toggle("low", left <= 300);
    if (left <= 0) this.finish(true);
  }

  private show() {
    clear(this.body);
    const d = this.drawn[this.i];
    const q = d.q;
    const chosen = this.answers[this.i];
    const multi = q.tipo === "multi";
    const need = answersOf(q).length;
    const answered = this.answers.filter((a) => a.length).length;
    this.body.append(h("div", { class: "exam-head" },
      h("span", { class: "exam-num" }, `Questão ${this.i + 1} de ${this.drawn.length}`),
      h("span", { class: "muted" }, `${BLOCK_PT[q.bloco]} · ${TIPO_PT[q.tipo]}`),
      h("span", { class: "muted exam-answered" }, `${answered}/${this.drawn.length} respondidas`)));
    const card = h("section", { class: "exam-box exam-q", "data-qid": q.id },
      h("p", { class: "exam-statement" }, q.enunciado));
    if (q.codigo) card.append(h("pre", { class: "exam-code" }, q.codigo));
    if (multi) card.append(h("p", { class: "muted" }, `Marque ${need} alternativas.`));
    const codeAnswers = q.tipo === "predict" || q.tipo === "complete";
    const opts = h("div", { class: `exam-options ${codeAnswers ? "code-answers" : ""}`, role: multi ? "group" : "radiogroup" });
    d.order.forEach((orig, k) => {
      const on = chosen.includes(orig);
      opts.append(h("button", {
        class: `btn exam-opt ${on ? "on" : ""}`, role: multi ? "checkbox" : "radio", "aria-checked": on ? "true" : "false", "data-opt": String(orig),
        onclick: () => {
          if (multi) this.answers[this.i] = on ? chosen.filter((x) => x !== orig) : [...chosen, orig].slice(-need);
          else this.answers[this.i] = [orig];
          this.show();
        },
      }, h("span", { class: "opt-letter" }, "ABCDEF"[k]), h("span", { class: "opt-text" }, q.opcoes[orig])));
    });
    card.append(opts);
    this.body.append(card);
    const flagged = this.flags.has(this.i);
    this.body.append(h("div", { class: "row exam-nav" },
      h("button", { class: "btn exam-prev", disabled: this.i === 0, onclick: () => this.go(this.i - 1) }, "◀ Anterior"),
      h("button", { class: `btn exam-flag ${flagged ? "on" : ""}`, "aria-pressed": flagged ? "true" : "false", onclick: () => {
        if (flagged) this.flags.delete(this.i); else this.flags.add(this.i);
        this.show();
      } }, flagged ? "🚩 Marcada" : "🏳️ Marcar"),
      this.i < this.drawn.length - 1
        ? h("button", { class: "btn primary exam-next", onclick: () => this.go(this.i + 1) }, "Próxima ▶")
        : h("button", { class: "btn primary exam-finish", onclick: () => this.askFinish() }, "📨 Entregar prova")));
    this.body.append(h("nav", { class: "exam-grid", "aria-label": "Ir para a questão" }, ...this.drawn.map((_, k) =>
      h("button", { class: `exam-dot ${k === this.i ? "now" : ""} ${this.answers[k].length ? "done" : ""} ${this.flags.has(k) ? "flag" : ""}`,
        "aria-label": `Questão ${k + 1}`, onclick: () => this.go(k) }, String(k + 1)))));
    this.body.append(h("button", { class: "btn link exam-finish-early", onclick: () => this.askFinish() }, "Entregar a prova agora"));
  }

  private go(k: number) {
    this.i = Math.max(0, Math.min(this.drawn.length - 1, k));
    this.show();
    this.body.scrollIntoView?.({ block: "start" });
  }

  private askFinish() {
    const blank = this.answers.filter((a) => !a.length).length;
    const flagged = this.flags.size;
    const warn = [blank ? `${blank} questão(ões) sem resposta` : "", flagged ? `${flagged} marcada(s) com 🚩` : ""].filter(Boolean).join(" e ");
    if (warn && !confirm(`Ainda há ${warn}. Entregar mesmo assim?`)) return;
    this.finish(false);
  }

  // ---------------- 3. resultado ----------------
  private finish(timeUp: boolean) {
    if (!this.running) return;
    this.running = false;
    clearInterval(this.timer);
    const seconds = Math.min(EXAM.minutes * 60, Math.round((Date.now() - this.started) / 1000));
    const attempt = scoreExam(this.drawn, this.answers, today(), seconds);
    this.record(attempt);
    this.result(attempt, timeUp);
  }

  private record(a: ExamAttempt) {
    const s = this.save;
    s.exam.history.push(a);
    s.stats.runs++;
    let lines: string[] = [];
    if (passed(a)) {
      const wasLicensed = s.exam.licensed;
      s.exam.licensed = true;
      s.stars[this.mission.id] = Math.max(s.stars[this.mission.id] ?? 0, examStars(a.pct));
      const prog = (s.progress[this.mission.id] ??= newProgress());
      prog.step = "deliver";
      lines = awardMission(s, this.mission, prog).lines;
      if (!wasLicensed) lines.unshift("🎓 Crachá \"Licenciado\" conquistado!");
    }
    storeSave(s, true);
    this.lastLines = lines;
  }
  private lastLines: string[] = [];

  private result(a: ExamAttempt, timeUp: boolean) {
    clear(this.body);
    clear(this.pills);
    if (this.save.exam.licensed) this.pills.append(h("span", { class: "pill licensed-pill" }, "🎓 Licenciado"));
    const ok = passed(a);
    this.body.append(h("section", { class: `exam-box exam-result ${ok ? "pass" : "fail"}` },
      h("div", { class: "exam-score" }, `${a.pct}%`),
      h("p", { class: "exam-verdict" }, ok ? `✅ Aprovado! ${a.right} de ${a.total} acertos.` : `❌ Ainda não: ${a.right} de ${a.total} (precisa de ${EXAM.pass}%).`),
      h("p", { class: "muted" }, `${timeUp ? "⏰ O tempo acabou. " : ""}Tempo usado: ${formatClock(a.seconds)} de ${EXAM.minutes}:00.`),
      ok ? h("p", { class: "exam-stars" }, "⭐".repeat(examStars(a.pct)) + "☆".repeat(3 - examStars(a.pct))) : null,
      ...this.lastLines.map((l) => h("p", { class: "award-line" }, l)),
      recommendReal(this.save.exam.history) ? h("p", { class: "recommend-line" }, `🏅 ${EXAM.recommend}%+ em 2 simulados seguidos: pronto para a PCEP-30-03 de verdade!`) : null));
    this.body.append(h("section", { class: "exam-box" }, h("h3", {}, "📊 Por bloco"),
      ...Object.keys(EXAM.perBlock).filter((b) => a.blocks[b]).map((b) => {
        const r = a.blocks[b];
        const pct = Math.round((100 * r.right) / r.total);
        return h("div", { class: "bar-row" }, h("span", { class: "bar-label" }, BLOCK_PT[b]),
          h("span", { class: "bar" }, h("span", { class: `bar-fill ${pct >= 80 ? "high" : pct >= 60 ? "mid" : "low"}`, style: `width:${pct}%` })),
          h("span", { class: "bar-value" }, `${r.right}/${r.total}`));
      })));
    const wrong = this.drawn.map((d, k) => ({ d, k })).filter(({ d, k }) => !isCorrect(d.q, this.answers[k]));
    const review = h("section", { class: "exam-box exam-review" }, h("h3", {}, wrong.length ? `🔍 Revisão dos erros (${wrong.length})` : "🔍 Nenhum erro. Perfeito!"));
    for (const { d, k } of wrong) {
      const mine = this.answers[k].map((o) => d.q.opcoes[o]);
      review.append(h("details", { class: "exam-wrong" },
        h("summary", {}, `Questão ${k + 1} · ${BLOCK_PT[d.q.bloco]}`),
        h("p", { class: "exam-statement" }, d.q.enunciado),
        d.q.codigo ? h("pre", { class: "exam-code" }, d.q.codigo) : null,
        h("p", {}, h("b", {}, "Sua resposta: "), mine.length ? mine.join(" · ") : "(em branco)"),
        h("p", {}, h("b", {}, "Certa: "), answersOf(d.q).map((o) => d.q.opcoes[o]).join(" · ")),
        h("p", {}, "💡 ", d.q.explicacao_pt),
        h("p", { class: "muted" }, "🇬🇧 ", d.q.explicacao_en)));
    }
    this.body.append(review);
    this.body.append(h("div", { class: "row exam-actions" },
      h("button", { class: "btn primary", onclick: () => this.nav.back() }, this.nav.backLabel),
      h("button", { class: "btn exam-again", onclick: () => this.start() }, "🔁 Fazer outro simulado"),
      h("button", { class: "btn", onclick: () => this.nav.panel() }, "🪪 Painel")));
  }

  /** Atalhos para os testes e2e: responder sem clicar 35 vezes e entregar. */
  testHooks() {
    return {
      state: () => ({ running: this.running, count: this.drawn.length, index: this.i, answered: this.answers.filter((a) => a.length).length,
        blocks: this.drawn.reduce((m, d) => ({ ...m, [d.q.bloco]: (m[d.q.bloco] ?? 0) + 1 }), {} as Record<string, number>), left: (this.deadline - Date.now()) / 1000 }),
      answer: (rightCount: number) => {
        this.drawn.forEach(({ q }, k) => {
          const right = answersOf(q);
          this.answers[k] = k < rightCount ? [...right] : [q.opcoes.findIndex((_, o) => !right.includes(o))];
        });
        if (this.running) this.show();
      },
      rightOf: (k: number) => answersOf(this.drawn[k].q),
      expire: () => { this.deadline = Date.now() - 1; this.tick(); },
    };
  }
}

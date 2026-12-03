// O final (seção 3.2) e os créditos com as estatísticas reais do save.
// A história vem de content/story/endings.json; quem decide qual final aparece é computeEnding().
import { NPC, type Line, type Mission } from "../game/mission";
import { ADAPTABILITY_GOAL, creditStats, type Ending } from "../game/project";
import type { SaveData } from "../state/save";
import { storeSave } from "../state/save";
import { clear, h } from "./dom";
import story from "../../content/story/endings.json";

interface Part { title: string; lines: Line[] }

export interface EndingNav { map: () => void; mission: () => void }

export class EndingScreen {
  private body: HTMLElement;

  constructor(private root: HTMLElement, private ending: Ending, private save: SaveData, private missions: Mission[], private nav: EndingNav) {
    save.projects.ending = ending.id;
    storeSave(save, true);
    this.body = h("div", { class: "ending-body" });
    root.append(h("div", { class: `ending ending-${ending.id}` }, h("div", { class: "ending-stars", "aria-hidden": "true" }), this.body));
    this.story();
  }

  private say(line: Line) {
    const npc = NPC[line.npc] ?? { name: line.npc, icon: "💬" };
    return h("div", { class: "say ending-say" }, h("span", { class: "who", "aria-hidden": "true" }, npc.icon),
      h("div", {}, h("b", {}, npc.name), h("p", {}, line.pt)));
  }

  /** Mostra as falas uma de cada vez (tocar em "Continuar" revela a próxima). */
  private story() {
    const e = this.ending;
    const parts: Part[] = [story[e.id]];
    if (e.secret) parts.push(story.secret);
    const B = this.body;
    clear(B);
    if (e.asked === "federated" && e.id === "central") {
      B.append(h("p", { class: "ending-note" }, story.central.fallback_pt.replace("{a}", String(e.adaptability)).replace("{goal}", String(ADAPTABILITY_GOAL))));
    }
    const queue: (HTMLElement)[] = [];
    for (const p of parts) {
      queue.push(h("h2", { class: "ending-title" }, p.title));
      for (const l of p.lines) queue.push(this.say(l));
    }
    const btn = h("button", { class: "btn primary ending-next" }, "Continuar ▶") as HTMLButtonElement;
    const reveal = () => {
      const el = queue.shift();
      if (el) { B.insertBefore(el, btn); el.scrollIntoView({ block: "nearest", behavior: "smooth" }); }
      if (!queue.length) { btn.textContent = "🎬 Créditos"; btn.onclick = () => this.credits(); }
    };
    btn.onclick = reveal;
    B.append(btn);
    reveal();
    reveal();
  }

  private credits() {
    const s = creditStats(this.save, this.missions);
    const B = this.body;
    clear(B);
    const roll = h("div", { class: "credits-roll" },
      h("h2", {}, "🎬 Correio da Trama"),
      h("p", { class: "muted" }, this.ending.id === "federated" ? "Final Federado" : "Final Central", this.ending.secret ? " · Final secreto desbloqueado" : ""),
      h("h3", {}, "📊 A sua jornada"),
      h("ul", { class: "stat-list credits-stats" },
        h("li", {}, `✍️ Linhas de código escritas: ${s.lines}`),
        h("li", {}, `⏱️ Horas jogadas: ${s.hours}`),
        h("li", {}, `▶️ Programas rodados/testados: ${s.runs}`),
        h("li", {}, `📦 Missões entregues: ${s.missions} · ⭐ ${s.stars} estrelas`),
        h("li", {}, `🔥 Maior sequência de dias: ${s.bestStreak}`),
        h("li", {}, `🐙 Projetos exportados para o GitHub: ${s.exported}`),
        h("li", {}, `🔧 Índice de Adaptabilidade: ${s.adaptability}`),
        h("li", {}, `🎓 Melhor simulado do Exame de Licença: ${s.examBest}%`)),
      h("h3", {}, `🐛 Erros derrotados: ${s.defeatedTotal}`),
      s.defeated.length ? h("ul", { class: "stat-list" }, ...s.defeated.map(([t, n]) => h("li", {}, `${t}: ${n}`))) : h("p", { class: "muted" }, "Nenhum registrado."),
      h("h3", {}, "🧭 Próximos passos na vida real"),
      h("ul", { class: "next-steps" }, ...story.next_steps.map((t) => h("li", {}, t))),
      h("h3", {}, "🙏 Feito com"),
      h("p", { class: "muted" }, "Python (Pyodide), Three.js, CodeMirror · Automate the Boring Stuff (Al Sweigart) · CS50P (Harvard) · PRIMM · Método 5Qs"));
    B.append(roll, h("div", { class: "ending-actions" },
      h("button", { class: "btn", onclick: () => this.nav.mission() }, "🔁 Rever a escolha"),
      h("button", { class: "btn primary ending-map", onclick: () => this.nav.map() }, "🌌 Voltar à Trama")));
  }

  dispose() {
    clear(this.root);
  }
}

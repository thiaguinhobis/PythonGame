// Painel da Licença (seção 7.4): domínio por conceito, prontidão PCEP, sequência, estatísticas e os 5 degraus.
import type { Mission } from "../game/mission";
import { missionStars } from "../game/progress";
import { averageMastery, currentStreak, dueConcepts, today, addDays } from "../state/review.ts";
import type { SaveData } from "../state/save";
import type { ConceptInfo } from "./daily-screen";
import type { World } from "./star-map";
import { modal } from "./overlays";
import { EXAM, passed, recommendReal } from "../game/exam";
import { h } from "./dom";
import { ADAPTABILITY_GOAL, adaptability, diary } from "../game/project";

export interface PanelConcept extends ConceptInfo { pcep: string | null }
export interface PanelData {
  concepts: PanelConcept[];
  pcepWeights: Record<string, number>;
  worlds: (World & { missions_planned?: number })[];
  missions: Mission[];
}

const AREA_PT: Record<string, string> = { fund: "Fundamentos", flow: "Fluxo de controle", coll: "Coleções e textos", func: "Funções e exceções" };
const DEGRAUS = [
  { name: "1 · Prova de conceito", worlds: [0] },
  { name: "2 · Fundamentos", worlds: [1, 2, 3, 4, 5, 6] },
  { name: "3 · Ferramentas", worlds: [7, 8] },
  { name: "4 · Projetos", worlds: [9] },
  { name: "5 · IA", worlds: [10] },
];

/** Prontidão PCEP: média do domínio em cada área do syllabus, ponderada pelo peso da área na prova. */
export function pcepReadiness(save: SaveData, concepts: PanelConcept[], weights: Record<string, number>) {
  const areas = Object.keys(weights).map((a) => {
    const ids = concepts.filter((c) => c.pcep === a).map((c) => c.id);
    return { area: a, weight: weights[a], score: averageMastery(save.mastery, ids) };
  });
  const total = areas.reduce((s, a) => s + a.weight, 0);
  return { total: Math.round(areas.reduce((s, a) => s + a.score * a.weight, 0) / total), areas };
}

const bar = (value: number, label: string, extra = "") =>
  h("div", { class: "bar-row" }, h("span", { class: "bar-label" }, label),
    h("span", { class: "bar", role: "meter", "aria-valuenow": String(value), "aria-valuemin": "0", "aria-valuemax": "100", "aria-label": label },
      h("span", { class: `bar-fill ${value >= 80 ? "high" : value >= 60 ? "mid" : "low"}`, style: `width:${value}%` })),
    h("span", { class: "bar-value" }, `${value}${extra}`));

export function openPanel(save: SaveData, data: PanelData) {
  const date = today();
  const pcep = pcepReadiness(save, data.concepts, data.pcepWeights);
  const streak = currentStreak(save.daily, date);
  const days = Array.from({ length: 14 }, (_, i) => addDays(date, i - 13));
  const lines = Object.values(save.codes).reduce((n, c) => n + c.split("\n").filter((l) => l.trim() && !l.trim().startsWith("#")).length, 0);
  const hours = Math.floor(save.stats.seconds / 3600);
  const mins = Math.floor((save.stats.seconds % 3600) / 60);
  const defeated = Object.entries(save.stats.defeated).sort((a, b) => b[1] - a[1]);
  const due = dueConcepts(save.mastery, date).length;

  const pcepBox = h("section", { class: "panel-box pcep" },
    h("h3", {}, "🎯 Prontidão para o PCEP-30-03"),
    h("div", { class: "pcep-big" }, `${pcep.total}%`),
    h("p", { class: "muted" }, pcep.total >= 85 ? "Domínio alto! Confirme no Exame de Licença do Mundo 6." : "Meta: 85% (o Exame de Licença do Mundo 6 confirma)."),
    ...pcep.areas.map((a) => bar(a.score, `${AREA_PT[a.area]} (${a.weight}%)`, "%")));
  const ex = save.exam;
  const last = ex.history.slice(-5);
  const examBox = h("section", { class: "panel-box exam-panel" },
    h("h3", {}, ex.licensed ? "🎓 Exame de Licença: Licenciado" : "🎓 Exame de Licença"),
    last.length
      ? h("p", {}, `Últimos simulados: ${last.map((a) => `${a.pct}%${passed(a) ? "✅" : "❌"}`).join(" · ")}`)
      : h("p", { class: "muted" }, `Nenhum simulado ainda (${EXAM.questions} questões, ${EXAM.minutes} min, ${EXAM.pass}% para passar).`),
    recommendReal(ex.history)
      ? h("p", { class: "recommend-line" }, `🏅 Recomendado: marque a PCEP-30-03 de verdade! (${EXAM.recommend}%+ em 2 simulados seguidos)`)
      : h("p", { class: "muted" }, `A prova real é recomendada com ${EXAM.recommend}% ou mais em 2 simulados seguidos.`));

  const streakBox = h("section", { class: "panel-box" },
    h("h3", {}, "🔥 Sequência de dias"),
    h("p", {}, h("b", {}, `${streak} dia(s)`), ` · recorde ${save.daily.best} · 1 folga por semana`),
    h("div", { class: "day-strip", "aria-label": "Últimos 14 dias" }, ...days.map((d) => {
      const r = save.daily.history[d];
      return h("span", { class: `day ${r ? "done" : ""} ${d === date ? "today" : ""}`, title: d }, r ? "✓" : "·");
    })),
    h("p", { class: "muted" }, due ? `📦 ${due} conceito(s) esperando revisão hoje no Desafio do Dia.` : "📦 Nenhuma revisão vencida hoje."));

  const statsBox = h("section", { class: "panel-box" },
    h("h3", {}, "📊 Estatísticas"),
    h("ul", { class: "stat-list" },
      h("li", {}, `⏱️ Tempo jogado: ${hours} h ${mins} min`),
      h("li", {}, `✍️ Linhas escritas: ${lines}`),
      h("li", {}, `▶️ Programas rodados/testados: ${save.stats.runs}`),
      h("li", {}, `🎖️ ${save.rank} · ✨ ${save.xp} XP · 🪙 ${save.tips}`)),
    h("h4", {}, "🐛 Erros derrotados"),
    defeated.length ? h("ul", { class: "stat-list" }, ...defeated.map(([t, n]) => h("li", {}, `${t}: ${n}`)))
      : h("p", { class: "muted" }, "Nenhum ainda. Errar e consertar conta ponto aqui!"));

  const done = (w: number) => data.missions.filter((m) => m.world === w && missionStars(save, m) > 0).length;
  const degrausBox = h("section", { class: "panel-box" },
    h("h3", {}, "🪜 Os 5 degraus"),
    ...DEGRAUS.map((d) => {
      const planned = d.worlds.reduce((s, w) => s + (data.worlds[w]?.missions_planned ?? 0), 0);
      const got = d.worlds.reduce((s, w) => s + done(w), 0);
      return bar(planned ? Math.round((100 * got) / planned) : 0, d.name, "%");
    }));

  const masteryBox = h("section", { class: "panel-box mastery-box" }, h("h3", {}, "🧠 Domínio por conceito"));
  const worldsWith = [...new Set(data.missions.map((m) => m.world))].sort((a, b) => a - b);
  for (const w of worldsWith) {
    const cs = data.concepts.filter((c) => c.world === w && data.missions.some((m) => m.world === w && m.concepts?.includes(c.id)));
    if (!cs.length) continue;
    masteryBox.append(h("h4", {}, `Mundo ${w} · ${data.worlds[w]?.name ?? ""} (média ${averageMastery(save.mastery, cs.map((c) => c.id))})`),
      ...cs.map((c) => save.mastery[c.id] ? bar(save.mastery[c.id].score, c.name_pt) : h("div", { class: "bar-row locked" }, h("span", { class: "bar-label" }, c.name_pt), h("span", { class: "muted" }, "🔒 ainda não praticado"))));
  }

  // Seções 5.9 e 5.10: Índice de Adaptabilidade (desafios de melhoria) e Diário de Pacotes (fragmentos da história)
  const a = adaptability(save);
  const pages = diary(save, data.missions);
  const opened = pages.filter((p) => p.open).length;
  const storyBox = h("section", { class: "panel-box story-box" },
    h("h3", {}, "🔧 Índice de Adaptabilidade"),
    bar(Math.min(100, Math.round((100 * a) / ADAPTABILITY_GOAL)), `${a} de ${ADAPTABILITY_GOAL} melhorias`),
    h("p", { class: "muted" }, a >= ADAPTABILITY_GOAL ? "Meta atingida: o final federado está ao seu alcance." : "Cada desafio de melhoria nos projetos do Mundo 9 soma 1. A meta libera o final federado."),
    h("h3", {}, `📔 Diário de Pacotes (${opened}/${pages.length})`),
    pages.length ? h("ol", { class: "diary" }, ...pages.map((p) => p.open && p.mission.fragment
      ? h("li", { class: "diary-page open" }, h("details", {}, h("summary", {}, `🎁 ${p.mission.fragment.title}`), h("p", {}, p.mission.fragment.text_pt)))
      : h("li", { class: "diary-page" }, `🔒 Pacote lacrado no Mundo ${p.mission.world}`)))
      : h("p", { class: "muted" }, "Nenhum pacote misterioso ainda."),
    pages.length && opened === pages.length ? h("p", { class: "recommend-line" }, "🗝️ Diário completo! Algo muda no final...") : null);

  modal("🪪 Painel da Licença", () => {}, h("div", { class: "panel-grid" }, pcepBox, examBox, streakBox, degrausBox, statsBox, storyBox, masteryBox));
}

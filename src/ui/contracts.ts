// F9: Quadro de Contratos. Problemas reais de vagas de emprego, em 3 fases (fácil → difícil).
// Cada fase é uma missão (type "contract") que abre quando o jogador já aprendeu o necessário.
import type { Mission } from "../game/mission";
import { missionLock, missionStars } from "../game/progress";
import type { SaveData } from "../state/save";
import { h } from "./dom";
import { modal } from "./overlays";

export interface Contract { id: string; icon: string; title: string; summary_pt: string; job_pt: string; skills: string[] }

export function contractPhases(c: Contract, missions: Mission[]): Mission[] {
  return missions.filter((m) => m.contract?.id === c.id).sort((a, b) => a.contract!.phase - b.contract!.phase);
}

/** Por que a fase está trancada, em linguagem de jogo ("depois do chefe do Mundo 4"). */
export function contractLock(save: SaveData, m: Mission): string | null {
  const lock = missionLock(save, m, []);
  if (!lock) return null;
  const done = (id: string) => (save.stars[id] ?? 0) > 0;
  const boss = (m.requires_missions ?? []).find((id) => /^W\d+-B/.test(id) && !done(id));
  if (boss) return `Abre quando você vencer o chefe do Mundo ${boss.slice(1, boss.indexOf("-"))}.`;
  const prev = (m.requires_missions ?? []).find((id) => id.startsWith("C") && !done(id));
  if (prev) return `Termine antes a fase ${prev}.`;
  return lock;
}

/** Fases liberadas e ainda sem estrela (o número no botão 📋 Contratos). */
export function openContracts(save: SaveData, missions: Mission[]): number {
  return missions.filter((m) => m.type === "contract" && !contractLock(save, m) && missionStars(save, m) === 0).length;
}

export function openBoard(save: SaveData, contracts: Contract[], missions: Mission[], play: (m: Mission) => void) {
  const say = h("div", { class: "say" }, h("span", { class: "who" }, "📋"), h("div", {}, h("b", {}, "Rubi, despachante de contratos"),
    h("p", {}, "Esses pedidos são de verdade: é o tipo de tarefa que aparece nas vagas remotas. Cada contrato tem 3 fases, do fácil ao difícil, e cada fase abre quando você já aprendeu o que ela usa.")));
  const list = h("div", { class: "contract-list" });
  let wrap: HTMLElement;
  for (const c of contracts) {
    const phases = contractPhases(c, missions);
    const rows = h("ol", { class: "contract-phases" });
    for (const m of phases) {
      const lock = contractLock(save, m);
      const stars = missionStars(save, m);
      rows.append(h("li", { class: `contract-phase ${lock ? "locked" : ""} ${stars ? "done" : ""}`, "data-mission": m.id },
        h("button", { class: "contract-phase-btn", disabled: !!lock, title: lock ?? m.title, onclick: () => { wrap.remove(); play(m); } },
          h("span", { class: "phase-n" }, lock ? "🔒" : `${m.contract!.phase}`),
          h("span", { class: "phase-text" }, h("b", {}, m.title), lock ? h("small", {}, lock) : null),
          h("span", { class: "node-stars", "aria-label": `${stars} estrelas` }, "⭐".repeat(stars) + "☆".repeat(3 - stars)))));
    }
    list.append(h("section", { class: "contract", "data-contract": c.id },
      h("header", {}, h("span", { class: "contract-icon" }, c.icon), h("div", {}, h("h3", {}, `${c.id} · ${c.title}`), h("p", {}, c.summary_pt))),
      h("p", { class: "job-line" }, h("b", {}, "💼 Na vaga: "), c.job_pt),
      h("div", { class: "skill-chips" }, ...c.skills.map((s) => h("span", { class: "chip" }, s))),
      rows));
  }
  wrap = modal("📋 Quadro de Contratos", () => {}, say, list);
  wrap.classList.add("board-wrap");
}

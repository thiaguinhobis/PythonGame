// 👾 Bestiário: os monstros dos erros que o jogador já encontrou e venceu.
// Encontrar = o código deu esse erro; vencer = depois do erro, o código rodou sem erro (stats.defeated, já contado nas missões).
// Os mais encontrados voltam como "Caça ao Bug" no Desafio do Dia turbo (revisão dos pontos fracos).
import bestiaryData from "../../content/bestiary.json";
import type { SaveData } from "../state/save";
import { h } from "./dom";
import { modal } from "./overlays";

export interface Monster { id: string; name: string; types: string[]; about_pt: string; beat_pt: string }
export const BESTIARY = (bestiaryData as unknown as { monsters: Monster[] }).monsters;

const sum = (rec: Record<string, number> | undefined, types: string[]) => types.reduce((n, t) => n + (rec?.[t] ?? 0), 0);

/** Conta um erro encontrado (chamado quando o código quebra). */
export function meetError(save: SaveData, type: string) {
  const met = (save.stats.met ??= {});
  met[type] = (met[type] ?? 0) + 1;
}

/** Tipos de erro que o jogador mais encontrou (para a revisão). */
export function weakErrors(save: SaveData): string[] {
  return Object.entries(save.stats.met ?? {}).sort((a, b) => b[1] - a[1]).map(([t]) => t);
}

export function openBestiary(save: SaveData) {
  const known = BESTIARY.filter((m) => sum(save.stats.met, m.types) + sum(save.stats.defeated, m.types) > 0);
  const cards = BESTIARY.map((m) => {
    const met = sum(save.stats.met, m.types);
    const won = sum(save.stats.defeated, m.types);
    if (!met && !won) {
      return h("li", { class: "beast unknown", "data-beast": m.id },
        h("div", { class: "beast-name" }, "❔ ???"), h("p", { class: "muted" }, "Ainda não apareceu. Quando aparecer, fica registrado aqui."));
    }
    return h("li", { class: "beast", "data-beast": m.id },
      h("div", { class: "beast-name" }, m.name),
      h("div", { class: "beast-count" }, `Encontrado ${met}× · Vencido ${won}×`),
      h("p", {}, m.about_pt),
      h("p", { class: "beast-beat" }, h("b", {}, "Como vencer: "), m.beat_pt),
      h("p", { class: "beast-types" }, m.types.map((t) => t).join(" · ")));
  });
  modal("👾 Bestiário dos erros", () => {},
    h("p", { class: "muted" }, `${known.length} de ${BESTIARY.length} monstros registrados. Errar faz parte: cada monstro vencido é uma coisa a mais que você sabe consertar.`),
    h("ul", { class: "beast-list" }, ...cards));
}

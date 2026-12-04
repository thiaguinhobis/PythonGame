// Recompensas e liberação de missões (seções 2.5, 5.5 e 5.7 do GAME_DESIGN.md).
import { DEV } from "../state/devmode.ts";
import { phasesOf, type Mission } from "./mission";
import type { MissionProgress, SaveData } from "../state/save";
import { averageMastery, practice, today } from "../state/review.ts";

export interface Award { stars: number; lines: string[] }

export function missionStars(save: SaveData, m: Mission): number {
  const phases = phasesOf(m);
  if (phases) {
    const ps = save.progress[m.id]?.phaseStars ?? [];
    return Math.min(...phases.map((_, i) => ps[i] ?? 0));
  }
  return save.stars[m.id] ?? 0;
}

/** Dá as recompensas da missão uma vez só (melhorar as estrelas depois rende +5 🪙 por estrela nova). */
export function awardMission(save: SaveData, m: Mission, prog: MissionProgress): Award {
  const stars = missionStars(save, m);
  if (phasesOf(m)) save.stars[m.id] = Math.max(save.stars[m.id] ?? 0, stars);
  const prev = save.rewarded[m.id] ?? 0;
  const lines: string[] = [];
  const r = m.rewards ?? { tips: 0, xp: 0 };
  if (stars > 0 && prev === 0) {
    const hintCut = Math.min(0.6, 0.2 * prog.hints);
    const tips = Math.round(r.tips * (1 - hintCut) * (prog.mapDone ? 1.1 : 1));
    save.tips += tips;
    save.xp += r.xp;
    const notes = [prog.hints ? `dicas −${Math.round(hintCut * 100)}%` : "", prog.mapDone ? "Mapa 5Qs +10%" : ""].filter(Boolean);
    lines.push(`🪙 +${tips} de gorjeta${notes.length ? ` (${notes.join(", ")})` : ""}`);
    lines.push(`✨ +${r.xp} XP`);
    const pages = (r.manual_pages ?? []).filter((p) => !save.manual.includes(p));
    if (pages.length) { save.manual.push(...pages); lines.push(`📖 ${pages.length} página(s) nova(s) no Manual do Entregador`); }
    if (m.unlocks_seals?.length) lines.push("🛍️ A Tia Nanda abriu um selo novo na lojinha!");
    if (r.cosmetic) lines.push(`🎁 Cosmético: ${r.cosmetic}`);
    if (r.rank) { save.rank = r.rank; lines.push(`🎖️ Novo cargo: ${r.rank}`); }
    // o boss reconecta o próximo mundo; no Mundo 6 quem reconecta é o Exame de Licença
    // no Mundo 8 (Terra) não há boss: a última missão tem reconnects: true
    if (((m.type === "boss" && m.reconnects !== false) || m.type === "exam" || m.reconnects === true) && !save.unlockedWorlds.includes(m.world + 1)) {
      save.unlockedWorlds.push(m.world + 1);
      lines.push(`🌌 O Mundo ${m.world + 1} se reconectou à Trama! O Pardal pode voar até lá.`);
    }
  } else if (stars > prev && prev > 0) {
    const bonus = 5 * (stars - prev);
    save.tips += bonus;
    lines.push(`🪙 +${bonus} por estrela nova`);
  }
  save.rewarded[m.id] = Math.max(prev, stars);
  // domínio: os conceitos da missão entram na revisão espaçada (o primeiro "pacote devolvido" vem amanhã)
  const fresh = (m.concepts ?? []).filter((c) => !save.mastery[c]);
  practice(save.mastery, m.concepts ?? [], stars, today());
  if (stars > 0 && fresh.length && prev === 0) lines.push(`📅 ${fresh.length} conceito(s) entraram na revisão: voltam amanhã no Desafio do Dia`);
  return { stars, lines };
}

/** Uma missão abre quando as anteriores têm pelo menos 1 estrela e o jogador tem os selos. O boss exige todas. */
export function missionLock(save: SaveData, m: Mission, worldMissions: Mission[]): string | null {
  if (DEV) return null; // 🧪 Modo Avaliador: tudo liberado
  const done = (id: string) => (save.stars[id] ?? 0) > 0;
  if (m.type === "boss") {
    const pending = worldMissions.filter((x) => x.type !== "boss" && x.type !== "exam" && x.type !== "final" && x.type !== "contract" && !x.extra && !done(x.id));
    if (pending.length) return `Termine todas as missões do mundo com pelo menos ⭐ (faltam ${pending.length}).`;
    // seção 2.5: domínio médio ≥ 60 nos conceitos do mundo
    const avg = averageMastery(save.mastery, worldConcepts(worldMissions));
    if (avg < MASTERY_GATE) return `Domínio médio do mundo: ${avg}/${MASTERY_GATE}. Faça o Desafio do Dia ou o Treino para revisar.`;
  }
  const req = m.requires_missions ?? [];
  const missing = req.filter((id) => !done(id));
  if (missing.length) return `Termine antes: ${missing.join(", ")}.`;
  const seals = (m.seals_required ?? []).filter((s) => !save.seals.includes(s));
  if (seals.length) return `Precisa do Selo ${seals.map(sealName).join(", ")} (lojinha da Tia Nanda).`;
  return null;
}

export const MASTERY_GATE = 60;

/** Conceitos ensinados nas missões do mundo (sem o boss). */
export function worldConcepts(worldMissions: Mission[]): string[] {
  return [...new Set(worldMissions.filter((m) => m.type !== "boss" && !m.extra).flatMap((m) => m.concepts ?? []))];
}

/** Save antigo (antes da v3): o domínio nasce das estrelas que o jogador já tem. */
export function backfillMastery(save: SaveData, missions: Mission[]) {
  if (Object.keys(save.mastery).length) return;
  for (const m of missions) {
    const stars = missionStars(save, m);
    if (stars > 0) practice(save.mastery, m.concepts ?? [], stars, today());
  }
}

export const SEAL_NAMES: Record<string, string> = {
  badge: "Crachá", voice: "Voz", label: "Etiqueta", choice: "Escolha", persistence: "Persistência", repetition: "Repetição",
  box: "Caixa", silence: "Silêncio", dictionary: "Dicionário", organization: "Organização", shield: "Escudo",
  file: "Arquivo", mold: "Molde", autoroute: "AutoRota",
};
export const sealName = (id: string) => SEAL_NAMES[id] ?? id;

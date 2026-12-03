// Junta dois saves (o deste aparelho e o da nuvem) sem perder progresso de nenhum dos dois.
// Regra geral: o save mexido por último é a "base" (código, gorjetas, configurações);
// o que só cresce (estrelas, selos, mundos, páginas do Manual, XP) fica com o maior dos dois.
import type { SaveData } from "./save";

const clone = <T>(x: T): T => JSON.parse(JSON.stringify(x));
const union = <T>(a: T[] = [], b: T[] = []) => [...new Set([...a, ...b])];
function maxMap(a: Record<string, number> = {}, b: Record<string, number> = {}) {
  const out = { ...a };
  for (const [k, v] of Object.entries(b)) out[k] = Math.max(out[k] ?? 0, v);
  return out;
}
const total = (r: Record<string, number> = {}) => Object.values(r).reduce((s, v) => s + v, 0);

export function mergeSaves(local: SaveData, remote: SaveData): SaveData {
  const [base, other] = (remote.updatedAt ?? 0) > (local.updatedAt ?? 0) ? [clone(remote), local] : [clone(local), remote];
  base.stars = maxMap(base.stars, other.stars);
  base.rewarded = maxMap(base.rewarded, other.rewarded);
  base.seals = union(base.seals, other.seals);
  base.unlockedWorlds = union(base.unlockedWorlds, other.unlockedWorlds).sort((a, b) => a - b);
  base.manual = union(base.manual, other.manual);
  base.codes = { ...clone(other.codes ?? {}), ...base.codes };
  // onde parou em cada missão: o que só o outro tem entra; fases de chefe ficam com a melhor nota
  for (const [id, p] of Object.entries(other.progress ?? {})) {
    const mine = base.progress[id];
    if (!mine) { base.progress[id] = clone(p); continue; }
    const n = Math.max(mine.phaseStars?.length ?? 0, p.phaseStars?.length ?? 0);
    mine.phaseStars = Array.from({ length: n }, (_, i) => Math.max(mine.phaseStars?.[i] ?? 0, p.phaseStars?.[i] ?? 0));
    mine.mapDone = mine.mapDone || p.mapDone;
  }
  if ((other.xp ?? 0) > base.xp) { base.xp = other.xp; base.rank = other.rank; }
  // domínio: vale a prática mais recente de cada conceito
  for (const [c, m] of Object.entries(other.mastery ?? {})) {
    const mine = base.mastery[c];
    if (!mine || m.last > mine.last || (m.last === mine.last && m.score > mine.score)) base.mastery[c] = clone(m);
  }
  // Desafio do Dia: histórico somado; a sequência vem de quem jogou por último
  const od = other.daily;
  if (od) {
    const bd = base.daily;
    if ((od.last ?? "") > (bd.last ?? "")) { bd.last = od.last; bd.streak = od.streak; }
    bd.best = Math.max(bd.best, od.best, bd.streak);
    bd.offWeeks = union(bd.offWeeks, od.offWeeks);
    bd.history = { ...clone(od.history ?? {}), ...bd.history };
  }
  const os = other.stats;
  if (os) {
    base.stats.seconds = Math.max(base.stats.seconds, os.seconds);
    base.stats.runs = Math.max(base.stats.runs, os.runs);
    base.stats.defeated = total(os.defeated) > total(base.stats.defeated) ? clone(os.defeated) : base.stats.defeated;
  }
  if (other.exam) {
    const seen = new Set(base.exam.history.map((x) => x.date + x.right + x.seconds));
    base.exam.history = [...base.exam.history, ...other.exam.history.filter((x) => !seen.has(x.date + x.right + x.seconds))]
      .sort((a, b) => a.date.localeCompare(b.date));
    base.exam.licensed = base.exam.licensed || other.exam.licensed;
  }
  if (other.projects) {
    base.projects.improvements = maxMap(base.projects.improvements, other.projects.improvements);
    base.projects.exported = union(base.projects.exported, other.projects.exported);
    base.projects.ending = base.projects.ending ?? other.projects.ending;
  }
  base.updatedAt = Math.max(local.updatedAt ?? 0, remote.updatedAt ?? 0);
  return base;
}

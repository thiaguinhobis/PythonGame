// Domínio por conceito (0 a 100) e revisão espaçada no sistema Leitner (seção 2.3 do GAME_DESIGN.md).
// Caixas 0..4 = intervalos de 1, 3, 7, 14 e 30 dias. Acertou: sobe uma caixa. Errou: volta para a caixa 0 (1 dia).
// Arquivo sem dependências de navegador: os testes rodam direto no Node (scripts/test-review.mjs).

export interface Mastery {
  score: number;   // 0 a 100
  box: number;     // 0 a 4 (caixa do Leitner)
  due: string;     // próxima revisão, "AAAA-MM-DD"
  seen: number;    // quantas vezes foi revisado
  last: string;    // última prática
}
export type MasteryMap = Record<string, Mastery>;

export const INTERVALS = [1, 3, 7, 14, 30];

/** Data local de hoje no formato AAAA-MM-DD (o dia do jogador, não o UTC). */
export function today(d = new Date()): string {
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

export function addDays(date: string, days: number): string {
  const [y, m, d] = date.split("-").map(Number);
  return today(new Date(y, m - 1, d + days));
}

export function daysBetween(a: string, b: string): number {
  const t = (s: string) => { const [y, m, d] = s.split("-").map(Number); return Date.UTC(y, m - 1, d); };
  return Math.round((t(b) - t(a)) / 86400000);
}

/** Domínio inicial depois de terminar uma missão: 1⭐ = 50, 2⭐ = 60, 3⭐ = 70. */
export const scoreFromStars = (stars: number) => (stars > 0 ? 40 + 10 * Math.min(3, stars) : 0);

/** Missão terminada: cada conceito entra na fila de revisão (revisão amanhã) ou sobe o domínio se melhorou. */
export function practice(map: MasteryMap, concepts: string[], stars: number, date: string) {
  if (stars <= 0) return;
  const base = scoreFromStars(stars);
  for (const c of concepts) {
    const m = map[c];
    if (!m) map[c] = { score: base, box: 0, due: addDays(date, 1), seen: 0, last: date };
    else { m.score = Math.max(m.score, base); m.last = date; }
  }
}

/** Resultado de um pacote devolvido (Desafio do Dia). Fora da data (treino livre) só mexe no domínio, sem pular caixa. */
export function review(map: MasteryMap, concept: string, correct: boolean, date: string) {
  const m = map[concept];
  if (!m) return;
  const scheduled = m.due <= date;
  m.seen += 1;
  m.last = date;
  if (correct) {
    m.score = Math.min(100, m.score + (scheduled ? 10 : 4));
    if (scheduled) {
      m.box = Math.min(INTERVALS.length - 1, m.box + 1);
      m.due = addDays(date, INTERVALS[m.box]);
    }
  } else {
    m.score = Math.max(0, m.score - 15);
    m.box = 0;
    m.due = addDays(date, 1);
  }
}

/** Conceitos com revisão vencida (ou para hoje), os mais atrasados e mais fracos primeiro. */
export function dueConcepts(map: MasteryMap, date: string): string[] {
  return Object.entries(map).filter(([, m]) => m.due <= date)
    .sort(([, a], [, b]) => (a.due < b.due ? -1 : a.due > b.due ? 1 : a.score - b.score)).map(([c]) => c);
}

/** Os conceitos mais fracos (para o treino livre quando nada venceu). */
export function weakestConcepts(map: MasteryMap): string[] {
  return Object.entries(map).sort(([, a], [, b]) => a.score - b.score || (a.due < b.due ? -1 : 1)).map(([c]) => c);
}

/** Domínio médio de uma lista de conceitos (conceito nunca praticado conta como 0). */
export function averageMastery(map: MasteryMap, concepts: string[]): number {
  if (!concepts.length) return 100;
  return Math.round(concepts.reduce((s, c) => s + (map[c]?.score ?? 0), 0) / concepts.length);
}

// ---------- Sequência de dias 🔥 ----------
export interface DailyState {
  last: string | null;               // último dia em que o Desafio do Dia foi terminado
  streak: number;
  best: number;
  offWeeks: string[];                // semanas em que a folga já foi usada
  history: Record<string, { right: number; total: number }>;
}

export const newDaily = (): DailyState => ({ last: null, streak: 0, best: 0, offWeeks: [], history: {} });

/** Semana do ano (segunda a domingo), para a folga semanal. */
/** 🛡️ Seguro da sequência: a folga desta semana ainda está guardada? (faltar 1 dia não zera o 🔥) */
export function shieldReady(d: DailyState, date: string): boolean {
  return !d.offWeeks.includes(weekId(date));
}

export function weekId(date: string): string {
  const [y, m, d] = date.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  const day = (dt.getUTCDay() + 6) % 7;            // segunda = 0
  dt.setUTCDate(dt.getUTCDate() - day + 3);        // quinta-feira desta semana
  const first = new Date(Date.UTC(dt.getUTCFullYear(), 0, 4));
  const week = 1 + Math.round(((dt.getTime() - first.getTime()) / 86400000 - 3 + ((first.getUTCDay() + 6) % 7)) / 7);
  return `${dt.getUTCFullYear()}-S${String(week).padStart(2, "0")}`;
}

/**
 * Termina o Desafio do Dia de hoje. Pulou 1 dia? Usa a folga da semana (se ainda não usou) e a sequência continua.
 * Devolve a gorjeta do dia: 15 🪙 + 2 🪙 por dia de sequência (até 7 dias = +14).
 */
export function finishDaily(d: DailyState, date: string, right: number, total: number): { tips: number; streak: number; usedOff: boolean; first: boolean } {
  if (d.history[date]) {
    d.history[date] = { right: Math.max(d.history[date].right, right), total };
    return { tips: 0, streak: d.streak, usedOff: false, first: false };
  }
  let usedOff = false;
  const gap = d.last ? daysBetween(d.last, date) : Infinity;
  if (gap === 1) d.streak += 1;
  else if (gap === 2 && !d.offWeeks.includes(weekId(addDays(date, -1)))) {
    d.offWeeks.push(weekId(addDays(date, -1)));
    d.streak += 1;
    usedOff = true;
  } else d.streak = 1;
  d.best = Math.max(d.best, d.streak);
  d.last = date;
  d.history[date] = { right, total };
  return { tips: 15 + 2 * Math.min(7, d.streak), streak: d.streak, usedOff, first: true };
}

/** A sequência ainda vale hoje? (perdeu se passou mais de 1 dia sem jogar, contando a folga) */
export function currentStreak(d: DailyState, date: string): number {
  if (!d.last) return 0;
  const gap = daysBetween(d.last, date);
  if (gap <= 1) return d.streak;
  if (gap === 2 && !d.offWeeks.includes(weekId(addDays(date, -1)))) return d.streak;
  return 0;
}

// ---------- Sorteio determinístico (o mesmo desafio no mesmo dia) ----------
export function seededRandom(seed: string): () => number {
  let h = 1779033703 ^ seed.length;
  for (let i = 0; i < seed.length; i++) { h = Math.imul(h ^ seed.charCodeAt(i), 3432918353); h = (h << 13) | (h >>> 19); }
  return () => {
    h = Math.imul(h ^ (h >>> 16), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    h ^= h >>> 16;
    return (h >>> 0) / 4294967296;
  };
}

// Exame de Licença (seção 7.5 do GAME_DESIGN.md): simulado no formato do PCEP-30-03.
// 35 questões sorteadas do banco (content/exam), na proporção dos blocos da prova, 50 minutos, 70% para passar.
import type { ExamAttempt } from "../state/save";

export interface ExamQuestion {
  id: string;
  bloco: string;
  tipo: "single" | "multi" | "predict" | "complete";
  conceito: string;
  enunciado: string;
  codigo?: string;
  saida?: string;
  opcoes: string[];
  resposta: number | number[];
  explicacao_pt: string;
  explicacao_en: string;
}

/** Uma questão do simulado: a questão do banco e a ordem embaralhada das alternativas. */
export interface DrawnQuestion { q: ExamQuestion; order: number[] }

// PCEP-30-03: bloco 1 = 18%, bloco 2 = 29%, bloco 3 = 25%, bloco 4 = 28% de 35 questões
export const EXAM = { questions: 35, minutes: 50, pass: 70, recommend: 85, perBlock: { fund: 6, flow: 10, coll: 9, func: 10 } as Record<string, number> };
export const BLOCK_PT: Record<string, string> = { fund: "Fundamentos", flow: "Controle de fluxo", coll: "Coleções", func: "Funções e exceções" };

/** Gerador pseudoaleatório com semente (mulberry32): o mesmo seed sorteia a mesma prova. */
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffle<T>(items: T[], rand: () => number): T[] {
  const a = [...items];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/** Sorteia a prova: N questões de cada bloco, preferindo as que não caíram na última tentativa. */
export function drawExam(bank: ExamQuestion[], seed: number, recent: Set<string> = new Set()): DrawnQuestion[] {
  const rand = rng(seed);
  const out: DrawnQuestion[] = [];
  for (const [bloco, n] of Object.entries(EXAM.perBlock)) {
    const pool = shuffle(bank.filter((q) => q.bloco === bloco), rand);
    pool.sort((a, b) => Number(recent.has(a.id)) - Number(recent.has(b.id)));
    for (const q of pool.slice(0, n)) out.push({ q, order: shuffle(q.opcoes.map((_, i) => i), rand) });
  }
  return shuffle(out, rand);
}

export const answersOf = (q: ExamQuestion) => (Array.isArray(q.resposta) ? q.resposta : [q.resposta]);

/** chosen = índices no banco (não na ordem embaralhada). Na de várias respostas, precisa acertar todas. */
export function isCorrect(q: ExamQuestion, chosen: number[]): boolean {
  const right = answersOf(q);
  return chosen.length === right.length && right.every((r) => chosen.includes(r));
}

export function scoreExam(drawn: DrawnQuestion[], answers: number[][], date: string, seconds: number): ExamAttempt {
  const blocks: ExamAttempt["blocks"] = {};
  let right = 0;
  drawn.forEach(({ q }, i) => {
    const b = (blocks[q.bloco] ??= { right: 0, total: 0 });
    b.total++;
    if (isCorrect(q, answers[i] ?? [])) { b.right++; right++; }
  });
  return { date, right, total: drawn.length, pct: Math.round((100 * right) / drawn.length), seconds, blocks };
}

export const passed = (a: ExamAttempt) => a.pct >= EXAM.pass;
export const examStars = (pct: number) => (pct >= 90 ? 3 : pct >= 80 ? 2 : pct >= EXAM.pass ? 1 : 0);
/** O painel recomenda a prova real com 85% ou mais em 2 simulados seguidos. */
export function recommendReal(history: ExamAttempt[]): boolean {
  const last = history.slice(-2);
  return last.length === 2 && last.every((a) => a.pct >= EXAM.recommend);
}

export function formatClock(seconds: number): string {
  const s = Math.max(0, Math.ceil(seconds));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

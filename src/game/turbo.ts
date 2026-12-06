// ⚡ Ronda Turbo (Desafio do Dia em 1 a 3 minutos): Caça ao Bug, Duelo de Previsão contra o Zeno e Monta-blocos.
// Lógica pura (sem tela), usada pelo jogo e pelo validador de conteúdo.

export interface TurboItem {
  id: string;
  kind: "bug" | "zeno" | "blocks";
  concepts: string[];
  explain_pt: string;
  // bug
  lines?: string[]; bad?: number; fixes?: string[]; right?: number; error?: string;
  // zeno
  code?: string; portals?: string[];
  // blocks
  task_pt?: string; tokens?: string[]; decoys?: string[]; pre?: string; post?: string;
}

export const TURBO_SIZE = 5;
export const ZENO_SECONDS = 30;

function seeded(seed: string) {
  let h = 2166136261;
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => {
    h = Math.imul(h ^ (h >>> 15), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    return ((h ^= h >>> 16) >>> 0) / 4294967296;
  };
}

/** Embaralha sempre do mesmo jeito para a mesma semente (o mesmo dia mostra a mesma ronda). */
export function shuffleSeeded<T>(arr: T[], seed: string): T[] {
  const rnd = seeded(seed);
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/**
 * Sorteia a ronda: só itens cujos conceitos o jogador já praticou.
 * Caça ao Bug puxa primeiro os erros que mais apareceram para ele (pontos fracos).
 * Ordem: bug, blocos, zeno, blocos, bug (variando quando falta algum tipo).
 */
export function buildTurbo(items: TurboItem[], practiced: (concept: string) => boolean, weak: string[], seed: string): TurboItem[] {
  const pool = items.filter((it) => it.concepts.every(practiced));
  const byKind = (k: TurboItem["kind"]) => shuffleSeeded(pool.filter((it) => it.kind === k), `${seed}|${k}`);
  const bugs = byKind("bug").sort((a, b) => rank(a) - rank(b));
  function rank(it: TurboItem) { const i = weak.indexOf(it.error ?? ""); return i < 0 ? 99 : i; }
  const queues = { bug: bugs, blocks: byKind("blocks"), zeno: byKind("zeno") };
  const order: TurboItem["kind"][] = ["bug", "blocks", "zeno", "blocks", "bug", "zeno", "blocks"];
  const out: TurboItem[] = [];
  for (const k of order) {
    if (out.length >= TURBO_SIZE) break;
    const next = queues[k].shift();
    if (next) out.push(next);
  }
  // completa com o que sobrou, se faltar algum tipo
  for (const it of [...queues.blocks, ...queues.bug, ...queues.zeno]) {
    if (out.length >= TURBO_SIZE) break;
    out.push(it);
  }
  return out;
}

const NO_SPACE_BEFORE = new Set([")", "]", ",", ":", ".", "("]);
const NO_SPACE_AFTER = new Set(["(", "[", "."]);

/** Junta os blocos como uma pessoa escreveria: print("oi"), nome.upper(), if x > 1: */
export function joinTokens(tokens: string[]): string {
  let s = "";
  tokens.forEach((t, i) => {
    const prev = tokens[i - 1];
    const glue = i === 0 || NO_SPACE_BEFORE.has(t) || NO_SPACE_AFTER.has(prev) ? "" : " ";
    s += glue + t;
  });
  return s;
}

/** O programa inteiro do Monta-blocos: linha de antes + blocos montados + linha de depois. */
export function blocksProgram(it: TurboItem, tokens: string[]): string {
  return [it.pre, joinTokens(tokens), it.post].filter((x) => x !== undefined).join("\n") + "\n";
}

/** O programa da Caça ao Bug com a linha defeituosa trocada (fix = índice em fixes; null = original). */
export function bugProgram(it: TurboItem, fix: number | null): string {
  const lines = [...(it.lines ?? [])];
  if (fix !== null) lines[it.bad ?? 0] = it.fixes![fix];
  return lines.join("\n") + "\n";
}

export const ZENO_TAUNTS = [
  "Zeno: \"Aposto que você erra esse portal!\"",
  "Zeno: \"Meu drone é mais rápido que seu raciocínio!\"",
  "Zeno: \"Esse eu fiz difícil. Boa sorte, novato!\"",
];

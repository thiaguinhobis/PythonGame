// Desafio do Dia (seção 7.2 do GAME_DESIGN.md e apêndice C do CURRICULUM.md).
// Itens gerados de templates com parâmetros: "$nome" no código vira um valor sorteado.
// Sem dependências de navegador: o validador e os testes usam este mesmo arquivo no Node.
import { dueConcepts, seededRandom, weakestConcepts, type MasteryMap } from "../state/review.ts";

export type DailyKind = "predict" | "fix" | "complete" | "write";

export interface DailyTemplate {
  id: string;
  concept: string;
  kind: DailyKind;
  echo?: string;                               // eco de boss: só aparece depois de vencer este boss
  params?: Record<string, (string | number)[]>;
  code: string;                                // prever: o código; consertar/completar/escrever: o código inicial
  wrong?: string[];                            // prever: códigos que geram as alternativas erradas
  question_pt?: string;
  task_pt?: string;
  solution?: string;                           // consertar/completar/escrever: a solução (gera a saída esperada)
  inputs?: string[][];                         // cada lista de respostas do input() vira um teste
  explain_pt: string;
  expect_error?: boolean;                      // prever: a resposta certa é "💥 Dá erro"
}

export interface DailyItem {
  key: string;                                 // id do template + valores sorteados
  template: DailyTemplate;
  values: Record<string, string>;
  label: "returned" | "interleaved" | "echo" | "training";
  concept: string;
}

export const LABEL_PT: Record<DailyItem["label"], string> = {
  returned: "📦 Pacote devolvido", interleaved: "🔀 Intercalado", echo: "👑 Eco do boss", training: "🏋️ Treino",
};

/** Troca $nome pelos valores ("$$" escreve um cifrão). Nomes mais longos primeiro ($ab antes de $a). */
export function fill(text: string, values: Record<string, string>): string {
  const keys = Object.keys(values).sort((a, b) => b.length - a.length);
  let out = text.replace(/\$\$/g, "\u0000");
  for (const k of keys) out = out.split("$" + k).join(values[k]);
  return out.replace(/\u0000/g, "$");
}

/** Todas as combinações de parâmetros (o validador roda todas). */
export function allValues(t: DailyTemplate): Record<string, string>[] {
  let combos: Record<string, string>[] = [{}];
  for (const [k, vs] of Object.entries(t.params ?? {})) combos = combos.flatMap((c) => vs.map((v) => ({ ...c, [k]: String(v) })));
  return combos;
}

function pickValues(t: DailyTemplate, rnd: () => number): Record<string, string> {
  const v: Record<string, string> = {};
  for (const [k, vs] of Object.entries(t.params ?? {})) v[k] = String(vs[Math.floor(rnd() * vs.length)]);
  return v;
}

const pick = <T>(arr: T[], rnd: () => number) => arr[Math.floor(rnd() * arr.length)];

export interface DailyContext {
  mastery: MasteryMap;
  bossesBeaten: string[];
  conceptWorld: Record<string, number>;
}

/**
 * Monta o desafio: até 3 pacotes devolvidos (conceitos com revisão vencida), 1 intercalado
 * (um conceito de outro mundo/outro tema) e 1 eco de boss. No treino livre, usa os conceitos mais fracos.
 * Sempre 3 a 5 itens quando há conceitos praticados com templates.
 */
export function buildDaily(templates: DailyTemplate[], ctx: DailyContext, date: string, mode: "daily" | "train" = "daily"): DailyItem[] {
  const rnd = seededRandom(`${date}|${mode}`);
  const practiced = (t: DailyTemplate) => ctx.mastery[t.concept] !== undefined;
  const pool = templates.filter((t) => !t.echo && practiced(t));
  const byConcept = new Map<string, DailyTemplate[]>();
  for (const t of pool) byConcept.set(t.concept, [...(byConcept.get(t.concept) ?? []), t]);
  const items: DailyItem[] = [];
  const used = new Set<string>();
  const add = (t: DailyTemplate, label: DailyItem["label"]) => {
    const values = pickValues(t, rnd);
    items.push({ key: `${t.id}|${Object.values(values).join("|")}`, template: t, values, label, concept: t.concept });
    used.add(t.concept);
  };

  const first = mode === "daily" ? dueConcepts(ctx.mastery, date) : weakestConcepts(ctx.mastery);
  for (const c of first) {
    if (items.length >= 3) break;
    const ts = byConcept.get(c);
    if (ts) add(pick(ts, rnd), mode === "daily" ? "returned" : "training");
  }
  // intercalado: de preferência de um mundo diferente dos já sorteados
  const worlds = new Set(items.map((i) => ctx.conceptWorld[i.concept]));
  const others = pool.filter((t) => !used.has(t.concept));
  const otherWorld = others.filter((t) => !worlds.has(ctx.conceptWorld[t.concept]));
  if (others.length) add(pick(otherWorld.length ? otherWorld : others, rnd), "interleaved");
  // eco de boss
  const echoes = templates.filter((t) => t.echo && ctx.bossesBeaten.includes(t.echo) && practiced(t));
  if (echoes.length) add(pick(echoes, rnd), "echo");
  // completa até 3 com os conceitos mais fracos
  for (const c of weakestConcepts(ctx.mastery)) {
    if (items.length >= 3) break;
    const ts = byConcept.get(c);
    if (ts && !used.has(c)) add(pick(ts, rnd), "training");
  }
  return items.slice(0, 5);
}

/** Embaralha as alternativas sempre do mesmo jeito para o mesmo item. */
export function shuffleFor<T>(key: string, arr: T[]): T[] {
  const rnd = seededRandom(key);
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

/** Testes de um item de código: a saída do jogador tem que bater com a da solução em cada lista de inputs. */
export function dailyTests(t: DailyTemplate, values: Record<string, string>) {
  return (t.inputs?.length ? t.inputs : [[]]).map((inp, i) => ({
    kind: "same_as", solution: fill(t.solution ?? "", values), inputs: inp.map((x) => fill(x, values)),
    label_pt: inp.length ? `Digitando ${inp.map((x) => fill(x, values)).join(", ")}` : `Teste ${i + 1}`,
  }));
}

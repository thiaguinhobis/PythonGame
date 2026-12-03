// Formato das missões (seção 12.1 do GAME_DESIGN.md) e as etapas do fluxo PRIMM.

export interface Line { npc: string; pt: string }

export interface LessonCard {
  title: string;
  body_pt: string;
  example?: string;
  runnable?: boolean;
  example_inputs?: string[];
  expect_output?: string;
  expect_error?: string;
  boxes?: string;                  // caixinhas numeradas sobre cada caractere (Mundo 1)
  boxes_highlight?: [number, number];
}

export interface Predict {
  code: string;
  question_pt: string;
  choices: string[];
  answer: string;
  explain_pt: string;
  inputs?: string[];
}

export interface Choice { question_pt: string; choices: string[]; answer: string; why_pt?: string }
export interface RitualForm {
  entrada: Choice;
  fazer: Choice;
  restricoes: { question_pt: string; options: { text: string; correct: boolean; reveals?: number; why_pt?: string }[] };
  resultado: Choice;
  passos: { question_pt: string; steps: string[] };
}
export interface Ritual { mode: "form" | "comments"; restriction_keywords?: string[][]; form?: RitualForm }

export interface CodeStage {
  title?: string;
  starter_code: string;
  task_pt: string;
  tests: unknown[];
  two_star?: Record<string, unknown>;
  reference_solution?: string;
  ritual?: Ritual;
}

export interface Mission {
  id: string;
  world: number;
  type: "concept" | "practice" | "expedition" | "boss" | "scene" | "reading";
  icon?: string;
  title: string;
  concepts?: string[];
  requires_missions?: string[];
  seals_required?: string[];
  unlocks_seals?: string[];
  scene?: string;
  badge?: boolean;               // as variáveis do crachá mudam o modelo 3D ao vivo
  briefing?: Line[];
  vocab?: { en: string; pt: string }[];
  lesson_cards?: LessonCard[];
  predict?: Predict[];
  investigate?: { code: string; note_pt: string; inputs?: string[]; boxes?: string };
  modify?: CodeStage;
  create?: CodeStage;
  boss?: { name: string; intro: Line[]; ritual?: Ritual; phases: CodeStage[]; victory: Line[] };
  parts?: CodeStage[];           // missão em partes (Parte A, Parte B)
  hints?: string[];
  rewards?: { tips: number; xp: number; manual_pages?: string[]; unlock_shop?: string[]; rank?: string; cosmetic?: string };
  outro?: Line[];
}

export type StepId = "briefing" | "lesson" | "predict" | "investigate" | "modify" | "map" | "create" | `phase${number}` | "deliver";

export const STEP_LABEL: Record<string, string> = {
  briefing: "Briefing", lesson: "Aula", predict: "Prever", investigate: "Investigar",
  modify: "Modificar", map: "Mapa 5Qs", create: "Criar", deliver: "Entregar",
};

export function stepLabel(id: StepId, m?: Mission) {
  if (!id.startsWith("phase")) return STEP_LABEL[id];
  const i = Number(id.slice(5));
  return m && !m.boss ? `Parte ${"ABCDEF"[i]}` : `Fase ${i + 1}`;
}

/** Fases do boss ou partes de uma missão em partes. */
export function phasesOf(m: Mission): CodeStage[] | null {
  return m.boss?.phases ?? m.parts ?? null;
}

/** Etapas desta missão, na ordem (missões de prática pulam a aula; expedições vão direto ao mapa). */
export function stepsOf(m: Mission): StepId[] {
  const s: StepId[] = ["briefing"];
  if (m.lesson_cards?.length) s.push("lesson");
  if (m.predict?.length) s.push("predict");
  if (m.investigate) s.push("investigate");
  if (m.modify) s.push("modify");
  const ritual = m.boss?.ritual ?? m.create?.ritual;
  if (ritual?.mode === "form") s.push("map");
  const phases = phasesOf(m);
  if (phases) phases.forEach((_, i) => s.push(`phase${i}`));
  else if (m.create) s.push("create");
  s.push("deliver");
  return s;
}

/** A etapa de código ligada a uma etapa do fluxo (ou null se a etapa não tem editor próprio). */
export function stageOf(m: Mission, step: StepId): CodeStage | null {
  if (step === "modify") return m.modify ?? null;
  if (step === "create") return m.create ?? null;
  if (step.startsWith("phase")) return phasesOf(m)?.[Number(step.slice(5))] ?? null;
  return null;
}

export function ritualOf(m: Mission): Ritual | undefined {
  return m.boss?.ritual ?? m.create?.ritual;
}

/** Ritual em comentários que vale para esta etapa: o da própria etapa, ou o da missão na etapa Criar / fase 1. */
export function commentRitualFor(m: Mission, step: StepId): Ritual | null {
  const own = stageOf(m, step)?.ritual;
  if (own?.mode === "comments") return own;
  const r = ritualOf(m);
  if (r?.mode === "comments" && (step === "create" || step === "phase0")) return r;
  return null;
}

export const NPC: Record<string, { name: string; icon: string }> = {
  pip: { name: "Pip", icon: "🤖" },
  marga: { name: "Chefe Marga", icon: "👩‍💼" },
  bento: { name: "Seu Bento", icon: "👴" },
  nanda: { name: "Tia Nanda", icon: "🛍️" },
  mimic: { name: "Pacote-Mímico", icon: "📦" },
  client: { name: "Cliente", icon: "🧑‍🚀" },
  sora: { name: "Anciã Sora", icon: "👵" },
  dudu: { name: "Dudu", icon: "👦" },
  mirage: { name: "Miragem do Índice", icon: "🏜️" },
  tiao: { name: "Seu Tião", icon: "👨‍🌾" },
  lia: { name: "Lia", icon: "👩‍🔧" },
  vane: { name: "Cata-vento Contraditório", icon: "🌀" },
};

export const TYPE_ICON: Record<string, string> = {
  concept: "📘", practice: "📦", expedition: "🧭", boss: "👑", scene: "🚀", reading: "🔍",
};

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
  files?: MissionFiles;            // Mundo 7+: arquivos que o exemplo lê
}

/** Mundo 7+: pasta virtual da missão. Texto (.txt/.csv/.py) ou objeto (vira .json). */
export type MissionFiles = Record<string, string | object>;

export interface Predict {
  code: string;
  question_pt: string;
  choices: string[];
  answer: string;
  explain_pt: string;
  inputs?: string[];
}

export interface Choice { question_pt: string; choices: string[]; answer: string; why_pt?: string; wrong_pt?: Record<string, string> } // wrong_pt: por que cada opção errada está errada (Mapa 5Qs)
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
  task_en?: string;              // Mundos 5+: enunciado bilíngue (EN em cima, PT embaixo)
  tests: unknown[];
  two_star?: Record<string, unknown>;
  reference_solution?: string;
  ritual?: Ritual;
  probes?: string[];             // Nym: chamadas que o "Rodar" faz para mostrar o que as funções devolvem
  files?: MissionFiles;          // Mundo 7+: arquivos desta etapa (senão, os da missão)
  carry?: boolean;               // Mundo 9: a parte começa com o código da parte anterior (o projeto cresce)
}

/** Mundo 9: desafio de melhoria depois de entregar um projeto (o jogador escolhe 1 de 3). */
export interface Improvement extends CodeStage { title: string; why_pt: string }

/** Mundo 9: o projeto vira uma pasta para o GitHub (código do jogador + README em inglês + testes). */
export interface ProjectExport {
  repo: string;                  // nome da pasta / do repositório (ex.: water-anomaly-detector)
  main_file: string;             // onde vai o código do jogador (ex.: detector.py)
  readme: string;                // README em inglês; {name}, {date}, {improvement} são preenchidos
  tests_file: string;            // ex.: tests/test_detector.py
  tests: string;                 // testes pytest (importam de main_file)
  requirements?: string;
}

export interface Mission {
  id: string;
  world: number;
  type: "concept" | "practice" | "expedition" | "boss" | "scene" | "reading" | "terra" | "exam" | "project" | "mystery" | "final" | "contract" | "logic" | "clinic";
  order?: string;                // posição no caminho do mundo (padrão: o id). Ex.: T-01 vem depois do boss
  extra?: boolean;               // ⭐extra: opcional, não conta para liberar o boss
  reconnects?: boolean;          // boss: false = não reconecta o próximo mundo (o 1º boss de um mundo com 2); true numa missão comum = reconecta (Mundo 8)
  terra?: TerraTask;             // missão na Terra (no computador do jogador)
  client?: string;               // Mundo 9: NPC que encomendou o projeto
  acceptance?: string[];         // Mundo 9: critérios de aceite (checklist do pedido)
  improvements?: Improvement[];  // Mundo 9: desafio de melhoria (escolhe 1 de 3)
  export?: ProjectExport;        // Mundo 9: exportar para o GitHub
  contract?: ContractPhase;      // F9: fase de um contrato do Quadro de Contratos (problema real de vaga)
  fragment?: { title: string; text_pt: string };  // pacote misterioso: o fragmento que vai para o Diário de Pacotes
  route_call?: string;           // W9-11/W9-12: chamada que devolve a rota (lista de mundos) para animar no Mapa da Trama
  silent?: boolean;              // regra de Nym: print e courier.say proibidos (a informação sai por return)
  exam?: boolean;                // Exame de Licença (abre a tela do simulado)
  files?: MissionFiles;          // Mundo 7+: arquivos da pasta da missão (painel 📁 Arquivos)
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
  logic?: Puzzle[];              // F10: quebra-cabeças de lógica / Clínica de Erros (sem digitar código)
  investigate?: { code: string; note_pt: string; inputs?: string[]; boxes?: string; probes?: string[]; files?: MissionFiles };
  modify?: CodeStage;
  create?: CodeStage;
  boss?: { name: string; intro: Line[]; ritual?: Ritual; phases: CodeStage[]; victory: Line[]; echo_stats?: boolean };  // echo_stats: O Eco mostra os erros que o jogador mais cometeu
  parts?: CodeStage[];           // missão em partes (Parte A, Parte B)
  hints?: string[];
  rewards?: { tips: number; xp: number; manual_pages?: string[]; unlock_shop?: string[]; rank?: string; cosmetic?: string };
  outro?: Line[];
}

// ---- F10: Oficina de Lógica e Clínica de Erros com IA (LOGICA.md) ----
// Quebra-cabeças de tocar (celular primeiro): ninguém precisa digitar código para treinar a lógica.
interface PuzzleBase { title_pt: string; intro_pt?: string; hint_pt?: string; explain_pt: string }
export interface Distractor { text: string; why_pt: string }
/** Problema de Parsons: pôr os passos na ordem certa (com peças que não fazem parte, opcional). */
export interface OrderPuzzle extends PuzzleBase { kind: "order"; items: string[]; distractors?: Distractor[]; code?: boolean }
/** Célula a preencher numa tabela (teste de mesa, tabela-verdade). Com options vira um seletor. */
export interface Blank { answer: string; options?: string[] }
export interface TablePuzzle extends PuzzleBase { kind: "table"; code?: string; columns: string[]; rows: (string | Blank)[][] }
export interface FlowNode { id: string; kind: "start" | "end" | "io" | "step" | "if"; text: string; next?: string; yes?: string; no?: string }
/** Fluxograma + pergunta: seguir o caminho com uma entrada e dizer o que sai. */
export interface FlowPuzzle extends PuzzleBase { kind: "flow"; nodes: FlowNode[]; question_pt: string; choices: string[]; answer: string; wrong_pt?: Record<string, string>; path?: string[] }
export interface ChoicePuzzle extends PuzzleBase { kind: "choice"; question_pt: string; code?: string; choices: string[]; answer: string; wrong_pt?: Record<string, string> }
/** Tocar na linha certa (ex.: a linha do erro numa mensagem do Python). */
export interface LinesPuzzle extends PuzzleBase { kind: "lines"; text: string; answer: number[]; wrong_pt?: Record<string, string> }
/** Montar um bom pedido de ajuda para a IA: marcar o que entra e o que não entra. */
export interface PromptPuzzle extends PuzzleBase { kind: "prompt"; code?: string; error?: string; parts: { text: string; good: boolean; why_pt: string }[] }
/** Avaliar respostas de IA: qual dá para confiar? */
export interface AiPuzzle extends PuzzleBase { kind: "ai"; asked: string; answers: { label: string; text: string; ok: boolean; why_pt: string }[] }
export type Puzzle = OrderPuzzle | TablePuzzle | FlowPuzzle | ChoicePuzzle | LinesPuzzle | PromptPuzzle | AiPuzzle;

/** F9: uma fase de contrato. O contrato (C1, C2...) está em content/contracts.json. */
export interface ContractPhase {
  id: string;                    // C1, C2...
  phase: number;                 // 1 (fácil), 2 (médio), 3 (difícil)
  job_pt: string;                // "Na vaga real": como essa tarefa aparece no trabalho
  model_pt?: string;             // explicação-modelo mostrada na entrega, para comparar com a do jogador
}

/** Missão da Terra: passos no VS Code e um script que gera um código de verificação (o "selo"). */
export interface TerraTask {
  steps: { title: string; body_pt: string; code?: string }[];
  script: string;               // o jogador digita/cola e roda no PC; input() pede o nome
  file?: string;                // nome sugerido do arquivo
  // Mundo 8: o script confere o PC do jogador (venv, git, pytest...) e só então mostra o selo.
  // O jogo não consegue rodar essas conferências; ele calcula o selo esperado com este trecho (só o nome entra).
  seal_script?: string;
  download?: { name: string; content: string };  // arquivo que o jogador baixa do jogo (ex.: um CSV)
}

export type StepId = "briefing" | "lesson" | "predict" | "logic" | "investigate" | "modify" | "map" | "create" | "terra" | `phase${number}` | `improve${number}` | "deliver";

export const STEP_LABEL: Record<string, string> = {
  briefing: "Briefing", lesson: "Aula", predict: "Prever", logic: "Lógica", investigate: "Investigar",
  modify: "Modificar", map: "Mapa 5Qs", create: "Criar", terra: "Na Terra", deliver: "Entregar",
};

export function stepLabel(id: StepId, m?: Mission) {
  if (id.startsWith("improve")) return "Melhoria";
  if (id === "logic" && m?.type === "clinic") return "Clínica";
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
  if (m.terra) return m.lesson_cards?.length ? ["briefing", "lesson", "terra", "deliver"] : ["briefing", "terra", "deliver"];
  const s: StepId[] = ["briefing"];
  if (m.lesson_cards?.length) s.push("lesson");
  if (m.predict?.length) s.push("predict");
  if (m.logic?.length) s.push("logic");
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
  if (step.startsWith("improve")) return m.improvements?.[Number(step.slice(7))] ?? null;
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
  iris: { name: "Mestra Íris-Folha", icon: "🧝‍♀️" },
  r07: { name: "R-07", icon: "🤖" },
  carousel: { name: "Carrossel Infinito", icon: "🎠" },
  oneplus: { name: "Portal Um-a-Mais", icon: "🌀" },
  mare: { name: "Maré", icon: "🪼" },
  ostra: { name: "Capitão Ostra", icon: "🦪" },
  mute: { name: "O Mudo", icon: "🫧" },
  brasa: { name: "Comandante Brasa", icon: "👩‍🚒" },
  faisca: { name: "Faísca", icon: "⚡" },
  fiscal: { name: "Fiscal da Alfândega", icon: "🧾" },
  vespera: { name: "Duquesa Vespera", icon: "👸" },
  porta13: { name: "Porta 13", icon: "🚪" },
  porteiro: { name: "Porteiro Desmemoriado", icon: "💂" },
  nox: { name: "Arquivista Nox", icon: "🧙" },
  lumi: { name: "Lumi", icon: "🔭" },
  corrompido: { name: "Arquivista Corrompido", icon: "📚" },
  zeno: { name: "Zeno", icon: "🧑‍💻" },
  matriz: { name: "MATRIZ", icon: "🔷" },
  colosso: { name: "Colosso da Rota", icon: "⚙️" },
  rubi: { name: "Rubi, despachante de contratos", icon: "📋" },
  gera: { name: "GERA-9", icon: "🤖" },
  eco: { name: "O Eco", icon: "🔁" },
};

export const TYPE_ICON: Record<string, string> = {
  concept: "📘", practice: "📦", expedition: "🧭", boss: "👑", scene: "🚀", reading: "🔍", terra: "🌍", exam: "🎓",
  project: "💼", mystery: "🎁", final: "🌌", contract: "📋", logic: "🧠", clinic: "🩺",
};

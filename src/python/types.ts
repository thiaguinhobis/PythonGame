// Formatos trocados entre a interface e o runtime Python (runtime.py / testing.py)

export type Mode = "run" | "step" | "test";

export interface RunRequest {
  code: string;
  mode: Mode;
  seals: string[];
  scene?: Scene | null;
  inputs?: string[];
  tests?: unknown[];
  two_star?: Record<string, unknown>;
  revealed?: number[];
  ritual_keywords?: string[][];
  api?: string[];
  player_ident?: string;               // Mundo Programável: o nome do jogador no código (thiago)
  unlocked?: string[] | null;          // missões cujos comandos já foram ensinados (null = tudo liberado)
  entities?: Record<string, Record<string, unknown>>; // estado dos objetos (aparência, nave)
  silent?: boolean;
  probes?: string[];
  files?: Record<string, unknown>;    // Mundo 7+: arquivos da pasta da missão (texto ou objeto → .json)
}

export type Var = [name: string, type: string, value: string];
export interface Vars { global: Var[]; local?: Var[]; function?: string }

export interface HistoryEntry { line: number | null; vars: Vars; out: number; act: number; end?: boolean; error?: boolean }

export interface Action {
  type: "walk" | "turn" | "jump" | "bump" | "fall" | "pick_up" | "deliver" | "say" | "fumble" | "activate"
    | "robot_move" | "collect" | "mark" | "read" | "guess" | "set";
  line: number | null;
  fuel: number;
  from?: any;
  to?: any;
  at?: number[];
  dir?: string;
  package?: string;
  text?: string;
  machine?: string;
  ok?: boolean;
  weight?: number;
  value?: unknown;
  n?: number;
  answer?: string;
  obj?: string;        // "set": objeto do registro (player, pardal)
  attr?: string;       // "set": atributo ao vivo
  look?: string | null; // "set": campo da aparência (uniformColor, hasCap, height)
}

export interface PyError {
  type: string;
  line: number | null;
  col: number | null;
  pt: string;
  monster: string;
  original: string;
  rule?: string;
  phase?: string;
  kind?: string;
}

export interface TestResult {
  index: number; visible: boolean; passed: boolean; label: string; revealed: boolean;
  message: string; inputs: string[] | null; kind: string;
}

export interface WorldSummary {
  courier: { pos: number[]; facing: string; carrying: string[] };
  delivered: string[]; packages_total: number; all_delivered: boolean; fuel: number;
}

export interface RunResult {
  mode: Mode;
  status: "ok" | "error" | "need_input" | "tested";
  stdout: string;
  actions: Action[];
  history?: HistoryEntry[];
  history_truncated?: boolean;
  final_vars?: Vars;
  error: PyError | null;
  warnings?: { line: number; pt: string }[];
  steps?: number;
  prompt?: string | null;
  world: WorldSummary | null;
  tests?: TestResult[];
  stars?: boolean[];
  star_count?: number;
  two_star_note?: string;
  ritual?: { complete: boolean; missing: string[]; revealed: number[] } | null;
  probes?: { call: string; value?: string; error?: string }[];
  files?: Record<string, string> | null; // Mundo 7+: a pasta da missão depois de rodar
  entities?: Record<string, Record<string, unknown>>; // Mundo Programável: estado final (aparência, nave)
}

export interface SceneObject { id: string; type: string; at: [number, number]; to?: string; label?: string }
export interface Scene {
  id: string;
  name_pt?: string;
  map: string[];
  start: { at: [number, number]; facing: string };
  objects: SceneObject[];
  decor?: { type: string; at: [number, number]; machines?: string[]; kind?: string; level?: number; rot?: number }[];
  variants?: unknown[];
  theme?: "station" | "desert" | "meadow" | "forest" | "ocean" | "storm" | "castle" | "observatory" | "desk";
  robot?: { at: [number, number, number] };
  readings?: unknown[];
  secret?: number;
  fruit_weights?: Record<string, number>;
  machines?: string[];
  sensors?: Record<string, unknown>;
}

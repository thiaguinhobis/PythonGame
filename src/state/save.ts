// Save do jogo no localStorage, com número de versão e migração.
// Regra: nunca apagar o progresso do jogador. Se o formato mudar, escreva uma migração.
import { DEV } from "./devmode.ts";
import { newDaily, type DailyState, type MasteryMap } from "./review.ts";

export interface SaveData {
  version: number;
  codes: Record<string, string>;      // código de cada missão
  stars: Record<string, number>;      // melhor nota (0 a 3) de cada missão
  seals: string[];                    // selos comprados
  tips: number;                       // gorjetas (🪙)
  xp: number;
  settings: { fontSize: number; speed: number; reducedMotion: boolean; audio: AudioSettings };
  streak: { days: number; last: string | null }; // (v1/v2; a sequência agora mora em daily)
  unlockedWorlds: number[];           // mundos ligados à Trama no mapa estelar
  progress: Record<string, MissionProgress>; // onde parou em cada missão
  manual: string[];                   // páginas do Manual liberadas
  rank: string;                       // cargo (Novato → Entregador → ...)
  rewarded: Record<string, number>;   // estrelas que já renderam gorjeta
  appearance: Record<string, unknown>; // último crachá rodado (W0-03/W0-04) e o que o código mudou ao vivo
  ship?: Record<string, unknown>;     // Mundo Programável: a nave Pardal (pardal.color, pardal.name)
  workshop?: { done: string[] };      // Oficina do Pardal: desafios da parede já cumpridos
  mastery: MasteryMap;                // domínio e revisão espaçada por conceito
  daily: DailyState;                  // Desafio do Dia: sequência 🔥 e histórico
  stats: Stats;                       // Painel da Licença
  exam: ExamState;                    // Exame de Licença (W6-EX)
  projects: ProjectsState;            // Mundo 9+: melhorias, exportações e o final
  updatedAt?: number;                 // quando foi salvo pela última vez (para juntar com o save da nuvem)
}

/** 🔊 Volumes (0 a 1) e opções do áudio (AUDIO.md seção 5). */
export interface AudioSettings {
  master: number; music: number; sfx: number; voices: number;
  muted: boolean; voicesOn: boolean;
  textSpeed: "slow" | "normal" | "fast" | "instant";
  reduceRepetitive: boolean;            // acessibilidade: menos bips e sem tique do passo a passo
}
export const defaultAudio = (): AudioSettings => ({ master: 0.7, music: 0.35, sfx: 0.6, voices: 0.55, muted: false, voicesOn: true, textSpeed: "normal", reduceRepetitive: false });

/** Mundo 9+: desafios de melhoria feitos, projetos exportados e o final escolhido. */
export interface ProjectsState {
  improvements: Record<string, number>; // missão → índice da melhoria concluída
  exported: string[];                   // projetos baixados como pasta para o GitHub
  ending: string | null;                // "federated" | "central" | "secret" (W10-F)
}

export interface ExamAttempt {
  date: string;
  right: number;
  total: number;
  pct: number;
  seconds: number;
  blocks: Record<string, { right: number; total: number }>;
}
export interface ExamState { history: ExamAttempt[]; licensed: boolean }

export interface Stats {
  seconds: number;                    // tempo jogado
  runs: number;                       // vezes que clicou em Rodar/Testar
  defeated: Record<string, number>;   // erros derrotados por tipo (deu erro e depois rodou sem erro)
  met?: Record<string, number>;       // 👾 Bestiário: erros encontrados por tipo
  turboBest?: number;                 // ⚡ recorde da Ronda Turbo perfeita (segundos)
}

export interface MissionProgress {
  step: string;
  visited: string[];
  mapDone: boolean;          // Mapa 5Qs completo (+10% de gorjeta)
  mapSkipped: boolean;
  revealed: number[];        // testes escondidos revelados pelas restrições
  hints: number;             // níveis de dica usados (-20% cada)
  phaseStars: number[];      // boss: estrelas de cada fase
  logicSolved?: number;      // F10: quantos quebra-cabeças da etapa Lógica/Clínica já foram resolvidos
  logicMistakes?: number;    // F10: tentativas erradas (decidem as estrelas quando a missão não tem código)
}

export function newProgress(): MissionProgress {
  return { step: "briefing", visited: ["briefing"], mapDone: false, mapSkipped: false, revealed: [], hints: 0, phaseStars: [] };
}

export const SAVE_VERSION = 3;
// Modo Avaliador (?dev=1) grava em outro lugar: nunca mexe no progresso de verdade
const KEY = DEV ? "correio-da-trama/save-dev" : "correio-da-trama/save";

export function defaultSave(): SaveData {
  return {
    version: SAVE_VERSION,
    codes: {},
    stars: {},
    seals: ["badge"],
    tips: 0,
    xp: 0,
    settings: { fontSize: matchMedia("(max-width: 820px)").matches ? 16 : 15, speed: 1, reducedMotion: matchMedia("(prefers-reduced-motion: reduce)").matches, audio: defaultAudio() },
    streak: { days: 0, last: null },
    unlockedWorlds: [0],
    progress: {},
    manual: [],
    rank: "Novato",
    rewarded: {},
    appearance: {},
    ship: {},
    mastery: {},
    daily: newDaily(),
    stats: { seconds: 0, runs: 0, defeated: {} },
    exam: { history: [], licensed: false },
    projects: { improvements: {}, exported: [], ending: null },
  };
}

// Cada função leva o save da versão N para a N+1.
const MIGRATIONS: Record<number, (old: any) => any> = {
  1: (s) => ({ ...s, version: 2, unlockedWorlds: [0] }),
  // v3: domínio por conceito (preenchido a partir das estrelas no main.ts), Desafio do Dia e estatísticas
  2: (s) => ({ ...s, version: 3, mastery: {}, daily: { ...newDaily(), streak: s.streak?.days ?? 0, last: s.streak?.last ?? null },
    stats: { seconds: 0, runs: 0, defeated: {} } }),
};

export function migrate(raw: any): SaveData {
  let s = raw && typeof raw === "object" ? raw : {};
  if (!s.version) s = { ...defaultSave(), ...s, version: 1 };
  while (s.version < SAVE_VERSION) {
    const step = MIGRATIONS[s.version];
    if (!step) break;
    s = step(s);
  }
  const d = defaultSave();
  return { ...d, ...s, settings: { ...d.settings, ...s.settings, audio: { ...d.settings.audio, ...s.settings?.audio } }, streak: { ...d.streak, ...s.streak },
    daily: { ...d.daily, ...s.daily }, stats: { ...d.stats, ...s.stats }, exam: { ...d.exam, ...s.exam },
    projects: { ...d.projects, ...s.projects } };
}

export function loadSave(): SaveData {
  try {
    const text = localStorage.getItem(KEY);
    return migrate(text ? JSON.parse(text) : null);
  } catch {
    return defaultSave();
  }
}

let timer: number | undefined;
const listeners: ((s: SaveData) => void)[] = [];
/** Avisa quem quiser (a nuvem ☁️) toda vez que o save for gravado. */
export function onSaved(fn: (s: SaveData) => void) { listeners.push(fn); }

export function storeSave(s: SaveData, immediate = false) {
  const write = () => {
    s.updatedAt = Date.now();
    try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* modo privado ou cota cheia: segue sem salvar */ }
    for (const fn of listeners) fn(s);
  };
  clearTimeout(timer);
  if (immediate) write();
  else timer = window.setTimeout(write, 400);
}

export function exportSave(s: SaveData): string {
  return JSON.stringify(s, null, 2);
}

export function importSave(text: string): SaveData {
  return migrate(JSON.parse(text));
}

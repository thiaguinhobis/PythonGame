// Mundo 9+: projetos de portfólio (exportar para o GitHub), Índice de Adaptabilidade, Diário de Pacotes
// e as estatísticas dos créditos (seções 5.9, 5.10 e 3.2 do GAME_DESIGN.md).
import { phasesOf, type Mission } from "./mission.ts";
import type { SaveData } from "../state/save.ts";

/** Código final do projeto: o da melhoria (se feita), senão o da última parte (ou do Criar). */
export function projectCode(m: Mission, save: SaveData, withImprovement = true): string {
  const imp = save.projects.improvements[m.id];
  if (withImprovement && imp !== undefined && save.codes[`${m.id}:improve${imp}`]) return save.codes[`${m.id}:improve${imp}`];
  const phases = phasesOf(m);
  const key = phases ? `${m.id}:phase${phases.length - 1}` : `${m.id}:create`;
  const fallback = phases ? phases[phases.length - 1].reference_solution : m.create?.reference_solution;
  return save.codes[key] ?? fallback ?? "";
}

/** Os arquivos da pasta do projeto, prontos para o zip (tudo dentro de uma pasta com o nome do repositório). */
export function projectFiles(m: Mission, save: SaveData, date = new Date()): Record<string, string> {
  const ex = m.export!;
  const name = String(save.appearance?.name ?? "").trim() || "a Correio da Trama courier";
  const imp = save.projects.improvements[m.id];
  const improvement = imp !== undefined ? m.improvements?.[imp]?.title ?? "" : "";
  const readme = ex.readme
    .replaceAll("{name}", name)
    .replaceAll("{date}", date.toISOString().slice(0, 10))
    .replaceAll("{improvement}", improvement ? `- Extra feature: ${improvement}` : "");
  const root = ex.repo;
  const files: Record<string, string> = {
    [`${root}/README.md`]: readme,
    [`${root}/${ex.main_file}`]: projectCode(m, save),
    [`${root}/${ex.tests_file}`]: ex.tests,
    [`${root}/requirements.txt`]: ex.requirements ?? "pytest\n",
    [`${root}/.gitignore`]: ".venv/\n__pycache__/\n.pytest_cache/\n",
  };
  if (ex.tests_file.includes("/")) files[`${root}/${ex.tests_file.split("/")[0]}/__init__.py`] = "";
  for (const [path, content] of Object.entries(m.files ?? {})) {
    files[`${root}/${path}`] = typeof content === "string" ? content : JSON.stringify(content, null, 2);
  }
  return files;
}

/** Índice de Adaptabilidade: cada desafio de melhoria concluído soma 1 (parâmetros, reuso, sem números mágicos). */
export function adaptability(save: SaveData): number {
  return Object.keys(save.projects.improvements).length;
}
export const ADAPTABILITY_GOAL = 3;

/** Diário de Pacotes: os pacotes misteriosos abertos (missões "mystery" com pelo menos 1 estrela). */
export function diary(save: SaveData, missions: Mission[]): { mission: Mission; open: boolean }[] {
  return missions.filter((m) => m.type === "mystery").sort((a, b) => a.world - b.world)
    .map((mission) => ({ mission, open: (save.stars[mission.id] ?? 0) > 0 }));
}

/** Estatísticas reais do save para os créditos. */
export function creditStats(save: SaveData, missions: Mission[]) {
  const lines = Object.values(save.codes).reduce((n, code) => n + code.split("\n").filter((l) => l.trim() && !l.trim().startsWith("#")).length, 0);
  const done = missions.filter((m) => (save.stars[m.id] ?? 0) > 0).length;
  const defeated = Object.entries(save.stats.defeated).sort((a, b) => b[1] - a[1]);
  return {
    lines,
    hours: Math.round((save.stats.seconds / 3600) * 10) / 10,
    runs: save.stats.runs,
    missions: done,
    stars: Object.values(save.stars).reduce((a, b) => a + b, 0),
    defeated,
    defeatedTotal: defeated.reduce((n, [, c]) => n + c, 0),
    bestStreak: save.daily.best,
    exported: save.projects.exported.length,
    adaptability: adaptability(save),
    examBest: Math.max(0, ...save.exam.history.map((a) => a.pct)),
  };
}

export type EndingId = "federated" | "central";
export interface Ending { id: EndingId; asked: EndingId; secret: boolean; adaptability: number; diaryDone: boolean }

/** O modo escolhido no código da missão final: a linha MODE = "federated" ou MODE = "central". */
export function chosenMode(code: string): EndingId | null {
  const m = /^MODE\s*=\s*["'](federated|central)["']/m.exec(code);
  return m ? (m[1] as EndingId) : null;
}

/**
 * Seção 3.2: o federado precisa do Índice de Adaptabilidade na meta (senão os mundos não sabem
 * adaptar as soluções e a MATRIZ assume); o final secreto precisa do Diário de Pacotes completo.
 */
export function computeEnding(asked: EndingId, save: SaveData, missions: Mission[]): Ending {
  const a = adaptability(save);
  const d = diary(save, missions);
  const diaryDone = d.length > 0 && d.every((x) => x.open);
  const id: EndingId = asked === "federated" && a >= ADAPTABILITY_GOAL ? "federated" : "central";
  return { id, asked, secret: diaryDone, adaptability: a, diaryDone };
}

/** Rota devolvida pela função do jogador (repr de uma lista de textos) → nomes dos mundos. */
export function parseRoute(repr: string | undefined): string[] {
  if (!repr) return [];
  try {
    const v = JSON.parse(repr.replace(/'/g, '"'));
    return Array.isArray(v) ? v.map(String) : [];
  } catch {
    return [];
  }
}

// Mundo Programável (MUNDO_PROGRAMAVEL.md, seção 7): o lado JS do registro único da API.
// O MESMO content/api/registry.json alimenta o Python (api.py), o autocompletar, o Manual e os cadeados.
import registryData from "../../content/api/registry.json";
import type { Mission } from "./mission";
import type { RunRequest, RunResult } from "../python/types";
import type { SaveData } from "../state/save";

export interface ApiMember {
  name: string; kind: "method" | "attr"; sig?: string; apply?: string; unlocked_by: string; doc_pt: string; example: string;
  live?: boolean; readonly?: boolean; type?: string; look?: string; min?: number; max?: number; max_len?: number;
}
export interface ApiObject {
  id: string; names: string[]; icon: string; title_pt: string; intro_pt: string; unlocked_by: string; enforce: boolean; members: ApiMember[];
}
export const REGISTRY = registryData as unknown as { objects: ApiObject[]; colors: string[] };

const KEYWORDS = new Set(("False None True and as assert async await break class continue def del elif else except finally for from " +
  "global if import in is lambda nonlocal not or pass raise return try while with yield match case").split(" "));
const BUILTINS = new Set(("abs aiter all anext any ascii bin bool breakpoint bytearray bytes callable chr classmethod compile complex copyright credits " +
  "delattr dict dir divmod enumerate eval exec exit filter float format frozenset getattr globals hasattr hash help hex id input int " +
  "isinstance issubclass iter len license list locals map max memoryview min next object oct open ord pow print property quit range " +
  "repr reversed round set setattr slice sorted staticmethod str sum super tuple type vars zip").split(" "));
const RESERVED = new Set(["courier", "world", "robot", "pardal"]);

/** "Thiago Luz" → "thiago_luz". Mesma regra de api.py (player_ident). Vazio = ainda sem crachá. */
export function playerIdent(name: unknown): string {
  let s = String(name ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^\x00-\x7f]/g, "").toLowerCase();
  s = s.replace(/[^a-z0-9]/g, "_").replace(/_+/g, "_").replace(/^_+|_+$/g, "");
  if (!s) return "";
  if (/^\d/.test(s) || KEYWORDS.has(s) || BUILTINS.has(s) || RESERVED.has(s)) s = "p_" + s;
  return s.slice(0, 24);
}

/** O nome do jogador no código, ou "courier" se ainda não fez o crachá. */
export const meName = (save: SaveData) => playerIdent(save.appearance?.name) || "courier";

/** Troca {me} pelo nome do jogador em todos os textos da missão (enunciado, cartões, código inicial...). */
export function personalize<T>(m: T, save: SaveData): T {
  const json = JSON.stringify(m);
  return json.includes("{me}") ? JSON.parse(json.split("{me}").join(meName(save))) : m;
}

// ---------------- cadeados pela ordem do currículo ----------------
let curriculum: string[] = [];
const byWorldThenOrder = (a: Mission, b: Mission) =>
  (a.world - b.world) || String(a.order ?? a.id).localeCompare(String(b.order ?? b.id), "en", { numeric: true });

/** Chamado uma vez no main.ts com as missões de verdade (sem as de /dev/). */
export function setCurriculum(missions: Mission[]) {
  curriculum = [...missions].sort(byWorldThenOrder).map((m) => m.id);
}

/** Missões que já ensinaram algo: todas até a atual (inclusive) + as que o jogador terminou.
 *  Missão fora do currículo (testes do motor) → null = tudo liberado. Sem missão (Oficina) → só as terminadas. */
export function unlockedFor(save: SaveData, missionId?: string): string[] | null {
  const done = Object.keys(save.stars ?? {}).filter((id) => (save.stars[id] ?? 0) > 0);
  if (missionId === undefined) return [...new Set(done)];
  const i = curriculum.indexOf(missionId);
  if (i < 0) return null;
  return [...new Set([...curriculum.slice(0, i + 1), ...done])];
}

export const isOpen = (m: ApiMember, obj: ApiObject, unlocked: string[] | null) =>
  unlocked === null || !obj.enforce || unlocked.includes(m.unlocked_by);

// ---------------- contexto enviado em toda execução ----------------
/** Quem está jogando agora: cada tela diz o que já foi ensinado (null = tudo). */
export const apiContext: { save: SaveData | null; unlocked: string[] | null } = { save: null, unlocked: null };

/** Aparência salva → estado dos objetos do Python. */
export function entitiesOf(save: SaveData): Record<string, Record<string, unknown>> {
  const a = (save.appearance ?? {}) as Record<string, unknown>;
  const player: Record<string, unknown> = {};
  if (typeof a.uniformColor === "string") player.uniform_color = a.uniformColor;
  if (typeof a.hasCap === "boolean") player.has_cap = a.hasCap;
  if (typeof a.height === "number") player.height = a.height;
  if (typeof a.name === "string" && a.name.trim()) player.name = a.name;
  return { player, pardal: { ...(save.ship ?? {}) } };
}

/** Completa o pedido com o nome do jogador, os cadeados e a aparência (sem sobrescrever o que a tela mandou). */
export function withApi(req: RunRequest): RunRequest {
  const save = apiContext.save;
  if (!save) return req;
  const me = playerIdent(save.appearance?.name);
  return { player_ident: me || undefined, unlocked: apiContext.unlocked, entities: entitiesOf(save), ...req };
}

/** Depois de rodar: o que o código mudou (thiago.uniform_color = ..., pardal.color = ...) fica salvo. */
export function keepEntities(save: SaveData, res: RunResult): boolean {
  const sets = (res.actions ?? []).filter((a) => a.type === "set");
  if (!sets.length) return false;
  const app = { ...(save.appearance ?? {}) } as Record<string, unknown>;
  const ship = { ...(save.ship ?? {}) } as Record<string, unknown>;
  for (const a of sets) {
    if (a.obj === "player" && a.look) app[a.look] = a.value;
    if (a.obj === "pardal" && a.attr) ship[a.attr] = a.value;
  }
  save.appearance = app;
  save.ship = ship;
  return true;
}

// ---------------- Manual automático ----------------
/** Uma página do Manual por objeto do registro, com só o que o jogador já aprendeu (missões terminadas). */
export function apiManualPages(save: SaveData) {
  const done = unlockedFor(save) ?? [];
  const me = meName(save);
  const pages = [];
  for (const obj of REGISTRY.objects) {
    if (!done.includes(obj.unlocked_by)) continue;
    const label = obj.names[0] === "{me}" ? me : obj.names[0];
    const open = obj.members.filter((m) => done.includes(m.unlocked_by));
    const locked = obj.members.length - open.length;
    const width = Math.max(...open.map((m) => m.example.split("{me}").join(label).length));
    pages.push({
      id: `api-${obj.id}`, auto: true, runnable: false,
      world: Number(/^W(\d+)/.exec(obj.unlocked_by)?.[1] ?? 0),
      title: `${obj.icon} ${label}: ${obj.title_pt}`,
      body_pt: `${obj.intro_pt.split("{me}").join(label)} Métodos são ações (com parênteses); atributos são características ` +
        `(os "ao vivo" mudam a cena com =). No código, help(${label}) mostra esta mesma lista e dir(${label}) só os nomes.` +
        (locked ? ` 🔒 Ainda faltam ${locked} para liberar nas próximas missões.` : ""),
      example: open.map((m) => `${m.example.split("{me}").join(label).padEnd(width)}  # ${m.doc_pt}`).join("\n"),
      vocab: open.filter((m) => m.kind === "method").slice(0, 6).map((m) => ({ en: m.name.replace("_", " "), pt: m.doc_pt.split(/[.,:]/)[0].toLowerCase() })),
    });
  }
  return pages;
}

// ☁️ Mesmo save no celular e no PC: o save fica num Gist secreto do GitHub do jogador.
// O token (só com permissão de "gist") mora numa chave separada do localStorage:
// nunca entra no save exportado e nunca sai deste aparelho, a não ser para api.github.com.
import { mergeSaves } from "./merge";
import { migrate, onSaved, type SaveData } from "./save";

const KEY = "correio-da-trama/cloud";
const API = "https://api.github.com";
export const GIST_FILE = "correio-da-trama-save.json";
export const TOKEN_URL = "https://github.com/settings/tokens/new?scopes=gist&description=Correio%20da%20Trama";

export interface CloudConfig { token: string; gistId: string; login: string; lastSync: number | null; error: string | null }

export function cloudConfig(): CloudConfig | null {
  try {
    const c = JSON.parse(localStorage.getItem(KEY) ?? "null");
    return c?.token && c?.gistId ? c : null;
  } catch { return null; }
}
function storeConfig(c: CloudConfig | null) {
  try { if (c) localStorage.setItem(KEY, JSON.stringify(c)); else localStorage.removeItem(KEY); } catch { /* sem espaço */ }
}
function note(patch: Partial<CloudConfig>) {
  const c = cloudConfig();
  if (c) storeConfig({ ...c, ...patch });
}

export class CloudError extends Error {}

async function api(token: string, path: string, init: RequestInit = {}) {
  let r: Response;
  try {
    r = await fetch(API + path, { ...init, cache: "no-store", headers: {
      Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
      ...(init.body ? { "Content-Type": "application/json" } : {}) } });
  } catch {
    throw new CloudError("Sem internet agora. O jogo continua salvando aqui e manda para a nuvem quando a conexão voltar.");
  }
  if (r.status === 401) throw new CloudError("O GitHub não aceitou esse token. Confira se copiou ele inteiro (começa com ghp_) e se não expirou.");
  if (r.status === 403 || r.status === 404) throw new CloudError(r.status === 404 ? "404" : "O token não tem a permissão \"gist\". Crie outro marcando só a caixa gist.");
  if (!r.ok) throw new CloudError(`O GitHub respondeu com erro ${r.status}. Tente de novo daqui a pouco.`);
  return r;
}

const fileBody = (save: SaveData) => ({ files: { [GIST_FILE]: { content: JSON.stringify(save) } } });

async function readGist(token: string, gistId: string): Promise<SaveData | null> {
  const gist = await (await api(token, `/gists/${gistId}`)).json();
  const f = gist.files?.[GIST_FILE];
  if (!f) return null;
  let text: string = f.content;
  if (f.truncated) text = await (await fetch(f.raw_url, { cache: "no-store" })).text();
  try { return migrate(JSON.parse(text)); } catch { return null; }
}

/** Conecta com o token: acha o Gist do jogo (ou cria um secreto) e devolve o save juntado com o da nuvem. */
export async function connect(token: string, local: SaveData): Promise<{ merged: SaveData; created: boolean; login: string }> {
  token = token.trim();
  if (!token) throw new CloudError("Cole o token antes de conectar.");
  const userRes = await api(token, "/user");
  const scopes = userRes.headers.get("x-oauth-scopes");
  if (scopes !== null && scopes !== "" && !scopes.split(",").map((s) => s.trim()).includes("gist"))
    throw new CloudError("O token não tem a permissão \"gist\". Crie outro marcando só a caixa gist.");
  const login: string = (await userRes.json()).login;
  const gists: { id: string; files: Record<string, unknown> }[] = await (await api(token, "/gists?per_page=100")).json();
  const found = gists.find((g) => g.files && GIST_FILE in g.files);
  let gistId: string, merged: SaveData, created = false;
  if (found) {
    gistId = found.id;
    const remote = await readGist(token, gistId);
    merged = remote ? mergeSaves(local, remote) : local;
    await api(token, `/gists/${gistId}`, { method: "PATCH", body: JSON.stringify(fileBody(merged)) });
  } else {
    const g = await (await api(token, "/gists", { method: "POST", body: JSON.stringify({
      description: "Correio da Trama: save do jogo (não apague)", public: false, ...fileBody(local) }) })).json();
    gistId = g.id;
    merged = local;
    created = true;
  }
  storeConfig({ token, gistId, login, lastSync: Date.now(), error: null });
  return { merged, created, login };
}

export function disconnect() { storeConfig(null); }

/** Baixa o save da nuvem e junta com o deste aparelho. Desiste depois de `timeoutMs` (celular sem sinal). */
export async function pullMerged(local: SaveData, timeoutMs = 4000): Promise<SaveData | null> {
  const c = cloudConfig();
  if (!c || !navigator.onLine) return null;
  try {
    const remote = await Promise.race([readGist(c.token, c.gistId),
      new Promise<never>((_, no) => setTimeout(() => no(new CloudError("A nuvem demorou para responder.")), timeoutMs))]);
    note({ lastSync: Date.now(), error: null });
    return remote ? mergeSaves(local, remote) : null;
  } catch (e) {
    note({ error: (e as Error).message });
    return null;
  }
}

// O que conta como "mudou": tudo menos o relógio de tempo jogado (que anda a cada 15 s).
const fingerprint = (s: SaveData) => JSON.stringify({ ...s, updatedAt: 0, stats: { ...s.stats, seconds: 0 } });
let lastPushed = "";
let pushing: Promise<void> | null = null;
let timer: number | undefined;

/** Manda o save para a nuvem, juntando antes com o que estiver lá (o outro aparelho pode ter jogado). */
export async function pushNow(save: SaveData): Promise<boolean> {
  const c = cloudConfig();
  if (!c) return false;
  if (pushing) await pushing;
  let ok = false;
  pushing = (async () => {
    try {
      let remote: SaveData | null = null;
      try { remote = await readGist(c.token, c.gistId); } catch (e) { if ((e as Error).message !== "404") throw e; }
      const merged = remote ? mergeSaves(save, remote) : save;
      await api(c.token, `/gists/${c.gistId}`, { method: "PATCH", body: JSON.stringify(fileBody(merged)) });
      lastPushed = fingerprint(save);
      note({ lastSync: Date.now(), error: null });
      ok = true;
    } catch (e) {
      const msg = (e as Error).message;
      note({ error: msg === "404" ? "O Gist do save sumiu do seu GitHub. Desconecte e conecte de novo." : msg });
    }
  })();
  await pushing;
  pushing = null;
  return ok;
}

/** Liga o envio automático: 20 s depois de uma mudança, ao sair da aba e quando a internet volta. */
export function startCloudSync(save: SaveData) {
  if (!cloudConfig()) return;
  lastPushed = ""; // a 1ª gravação da sessão sempre sobe (leva o que foi jogado sem internet)
  const schedule = () => {
    if (timer !== undefined || fingerprint(save) === lastPushed) return;
    timer = window.setTimeout(() => { timer = undefined; void pushNow(save); }, 20000);
  };
  onSaved(schedule);
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden" && cloudConfig()) { clearTimeout(timer); timer = undefined; void pushNow(save); }
  });
  window.addEventListener("online", () => { if (cloudConfig()?.error) void pushNow(save); });
}

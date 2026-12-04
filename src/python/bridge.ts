// Ponte entre a interface e o worker do Python.
// Se o Python não responder em 8 s, o worker é encerrado e recriado (timeout duro).
import { withApi } from "../game/api";
import rules from "../../content/errors/translations.json";
import type { RunRequest, RunResult } from "./types";

const RUN_TIMEOUT_MS = 8000;
const PACKAGES_TIMEOUT_MS = 120_000;
export const PACKAGE_IMPORT = /^\s*(import|from)\s+(pandas|numpy)\b/m;

type Pending = { resolve: (v: any) => void; reject: (e: any) => void; timer?: number };

export class PythonBridge {
  private worker!: Worker;
  private nextId = 1;
  private pending = new Map<number, Pending>();
  private readyPromise!: Promise<void>;
  onStatus: (status: "loading" | "ready" | "restarting" | "packages") => void = () => {};
  private packagesLoaded = false;

  constructor() {
    this.spawn();
  }

  private spawn() {
    this.worker = new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });
    this.worker.onmessage = (ev) => this.onMessage(ev.data);
    this.worker.onerror = (ev) => console.error("Erro no worker do Python", ev.message);
    const baseUrl = new URL(import.meta.env.BASE_URL, location.href).href;
    this.onStatus("loading");
    this.packagesLoaded = false;
    this.readyPromise = this.send({ type: "init", baseUrl, rules: JSON.stringify(rules) }).then(() => this.onStatus("ready"));
  }

  private send(msg: object, timeoutMs?: number): Promise<any> {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      const p: Pending = { resolve, reject };
      if (timeoutMs) {
        p.timer = window.setTimeout(() => {
          this.pending.delete(id);
          this.restart();
          reject(new TimeoutError());
        }, timeoutMs);
      }
      this.pending.set(id, p);
      this.worker.postMessage({ ...msg, id });
    });
  }

  private onMessage(msg: any) {
    const p = this.pending.get(msg.id);
    if (!p) return;
    this.pending.delete(msg.id);
    if (p.timer) clearTimeout(p.timer);
    if (msg.type === "fatal") p.reject(new Error(msg.message));
    else p.resolve(msg.type === "result" ? msg.result : undefined);
  }

  /** Mata o worker travado e cria outro (o Pyodide vem do cache do navegador). */
  restart() {
    this.worker.terminate();
    for (const p of this.pending.values()) { if (p.timer) clearTimeout(p.timer); p.reject(new Error("worker reiniciado")); }
    this.pending.clear();
    this.onStatus("restarting");
    this.spawn();
  }

  ready() {
    return this.readyPromise;
  }

  async run(request: RunRequest): Promise<RunResult> {
    await this.readyPromise;
    request = withApi(request); // Mundo Programável: nome do jogador, cadeados e aparência
    // Mundo 7+: pandas é carregado sob demanda, na primeira vez que o código importa (seção 11.7)
    if (!this.packagesLoaded && PACKAGE_IMPORT.test(request.code)) {
      this.onStatus("packages");
      await this.send({ type: "packages", code: request.code }, PACKAGES_TIMEOUT_MS);
      this.packagesLoaded = true;
      this.onStatus("ready");
    }
    return this.send({ type: "run", request }, RUN_TIMEOUT_MS);
  }
}

export class TimeoutError extends Error {
  constructor() {
    super("timeout");
  }
}

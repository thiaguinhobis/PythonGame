// 🎮 Hub andável (modo jogo): o planeta vira uma praça onde o entregador anda livre.
// Em vez de uma lista, as missões ficam presas a lugares: a Chefe Marga dá as entregas, o Seu Bento treina a lógica,
// a Doca de carga tem os terminais que só obedecem à API da Trama e a Carga travada guarda o boss.
// Andar: tocar no chão (o entregador vai sozinho), WASD/setas no computador ou o joystick no celular. Falar: E, Enter ou o botão de ação.
import { GameScene } from "../engine/scene3d";
import type { Appearance } from "../engine/models";
import { TYPE_ICON, type Mission } from "../game/mission";
import { missionLock, missionStars } from "../game/progress";
import { REGISTRY, entitiesOf, meName, unlockedFor, isOpen } from "../game/api";
import { sfx } from "../audio/sfx";
import type { Scene } from "../python/types";
import type { SaveData } from "../state/save";
import { sayBox } from "./dialogue";
import { clear, h } from "./dom";
import type { WorldNav } from "./world-screen";
import { WORKSHOP, workshopOpen } from "./workshop-screen";

export interface Station {
  id: string; name: string; icon: string; at: [number, number]; action: string; hello: string; idle?: string; ship?: boolean;
}
export interface HubData {
  world: number; title: string; scene: Scene; stations: Station[];
  givers: { logic: string; scene: string; boss: string; default: string };
}
export interface HubNav extends WorldNav {
  list: () => void;           // 📋 a lista clássica de missões
  bestiary: () => void;       // 👾 Bestiário
  turbo: () => void;          // ⚡ Ronda Turbo
}

const VOICE: Record<string, string> = { marga: "marga", bento: "bento", nanda: "nanda" };
const NEAR = 1.35;            // distância (em casas) para poder interagir
let lastSpot: { world: number; at: [number, number] } | null = null; // ao voltar de uma missão, reaparece perto de quem deu

export class HubScreen {
  private scene3d: GameScene;
  private near: Station | null = null;
  private actionBtn: HTMLButtonElement;
  private goal: HTMLButtonElement;
  private win: HTMLElement;
  private pills: HTMLElement;
  private marks = new Map<string, HTMLElement>();
  private scan: HTMLElement | null = null;
  private keys = new Set<string>();
  private onKey = (e: KeyboardEvent) => this.key(e);
  private offKey = (e: KeyboardEvent) => { this.keys.delete(e.key.toLowerCase()); this.applyKeys(); };
  private blockedCells = new Set<string>();

  constructor(private root: HTMLElement, private hub: HubData, private missions: Mission[], private save: SaveData, private nav: HubNav) {
    root.classList.add("game-ui");
    this.pills = h("div", { class: "pills" });
    const top = h("header", { class: "topbar" },
      h("button", { class: "btn small back-btn", title: "Voltar ao Mapa da Trama", onclick: () => nav.back() }, "🌌 Trama"),
      h("div", { class: "mission-title" }, `Mundo ${hub.world} · ${hub.title}`),
      this.pills);
    const sceneHost = h("div", { class: "scene-host" });
    this.goal = h("button", { class: "hub-goal", onclick: () => this.goToGoal() }) as HTMLButtonElement;
    this.actionBtn = h("button", { class: "btn primary hub-action", hidden: true, onclick: () => this.interact() }) as HTMLButtonElement;
    this.win = h("section", { class: "hub-win", hidden: true, role: "dialog", "aria-label": "Conversa" });
    const hud = h("div", { class: "hub-hud" },
      h("button", { class: "btn small hub-list", title: "Ver todas as missões numa lista", onclick: () => nav.list() }, "📋 Lista"),
      h("button", { class: "btn small hub-panel", title: "Painel da Licença", onclick: () => nav.panel() }, "🪪 Painel"),
      h("button", { class: "btn small hub-scan", title: "Scanner do Pip: ver os atributos do seu personagem", onclick: () => this.toggleSelfScan() }, "🔍 Scanner"));
    const joy = this.joystick();
    root.append(top, h("main", { class: "hub" }, h("section", { class: "pane-scene hub-scene" }, sceneHost), this.goal, hud, this.win, this.actionBtn, joy,
      h("p", { class: "hub-help" }, "Toque no chão para andar · WASD/setas · E para falar")));

    const lowPower = matchMedia("(max-width: 820px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4;
    this.scene3d = new GameScene(sceneHost, { lowPower, reducedMotion: save.settings.reducedMotion });
    const scene = this.startScene();
    this.scene3d.load(scene);
    const look = save.appearance as Partial<Appearance> & { name?: string };
    this.scene3d.setAppearance(look);
    this.scene3d.setNameTag(look.name ?? null);
    this.scene3d.setShipColor((save.ship?.color as string | undefined) ?? null);
    this.computeBlocked(scene);
    this.scene3d.enableExplore((x, z) => this.blocked(x, z), (x, z) => this.tick(x, z));
    this.scene3d.onTapTile = (x, z) => this.tap(x, z);
    addEventListener("keydown", this.onKey);
    addEventListener("keyup", this.offKey);
    this.refresh();
  }

  /** Começa onde parou (perto de quem deu a última missão) ou no ponto de partida. */
  private startScene(): Scene {
    const s = this.hub.scene;
    if (lastSpot?.world !== this.hub.world) return s;
    return { ...s, start: { ...s.start, at: lastSpot.at } };
  }

  private computeBlocked(scene: Scene) {
    for (const o of scene.objects) this.blockedCells.add(o.at.join(","));
    for (const d of scene.decor ?? []) if (d.type !== "ship" && d.type !== "portal") this.blockedCells.add(d.at.join(","));
    for (const st of this.hub.stations) if (!st.ship) this.blockedCells.add(st.at.join(","));
  }

  private blocked(x: number, z: number) {
    const row = this.hub.scene.map[z];
    const ch = row?.[x];
    return !ch || ch === "~" || ch === "#" || this.blockedCells.has(`${x},${z}`);
  }

  // ---------- missões presas aos moradores ----------
  private giverOf(m: Mission) {
    const g = this.hub.givers;
    if (m.type === "logic") return g.logic;
    if (m.type === "boss") return g.boss;
    if (m.scene) return g.scene;
    return g.default;
  }

  /** A próxima missão (mesma regra da lista: a primeira liberada e ainda sem estrela). */
  private current(): Mission | null {
    for (const m of this.missions) if (!missionLock(this.save, m, this.missions) && missionStars(this.save, m) === 0 && !m.extra) return m;
    return null;
  }

  refresh() {
    const s = this.save;
    clear(this.pills);
    this.pills.append(h("span", { class: "pill" }, `🎖️ ${s.rank}`), h("span", { class: "pill tips-pill" }, `🪙 ${s.tips}`));
    const cur = this.current();
    const giver = cur ? this.giverOf(cur) : null;
    for (const st of this.hub.stations) {
      let mark = this.marks.get(st.id);
      if (!mark) {
        mark = h("div", { class: "hub-mark", "data-station": st.id, onclick: () => this.tap(...st.at) });
        if (st.ship) this.scene3d.addShipLabel(mark, 2.2);
        else this.scene3d.addLabel(mark, st.at[0], st.at[1], 1.75);
        this.marks.set(st.id, mark);
      }
      const isGoal = st.id === giver;
      const locked = st.action === "workshop" && !workshopOpen(s);
      mark.className = `hub-mark${isGoal ? " goal" : ""}${locked ? " locked" : ""}`;
      mark.replaceChildren(h("span", { class: "hub-mark-icon" }, isGoal ? "❗" : locked ? "🔒" : st.icon), h("span", { class: "hub-mark-name" }, st.name));
    }
    if (cur) {
      const st = this.hub.stations.find((x) => x.id === giver);
      this.goal.replaceChildren(h("b", {}, "🎯 Próxima: "), `${cur.id} ${cur.title}`, h("span", { class: "hub-goal-who" }, ` · ${st?.icon ?? ""} ${st?.name ?? ""} (toque para ir)`));
      this.goal.hidden = false;
    } else {
      this.goal.replaceChildren(h("b", {}, "✅ Mundo completo! "), "Viaje pelo portal ou repita entregas para ganhar mais estrelas.");
      this.goal.hidden = false;
    }
  }

  // ---------- andar ----------
  private tick(x: number, z: number) {
    let best: Station | null = null;
    let bd = Infinity;
    for (const st of this.hub.stations) {
      const d = Math.hypot(st.at[0] - x, st.at[1] - z);
      if (d < bd) { bd = d; best = st; }
    }
    const near = best && bd <= (best.ship ? 0.8 : NEAR) ? best : null;
    if (near !== this.near) {
      this.near = near;
      this.actionBtn.hidden = !near;
      if (near) this.actionBtn.textContent = `${near.icon} ${near.action === "missions" || near.action === "shop" ? "Falar com" : "Usar"} ${near.name}`;
      if (!near) this.closeWin();
    }
    this.updateScanner(x, z);
  }

  /** Toque no chão: anda até lá. Toque num morador/estação: anda até o lado dele e já conversa. */
  private tap(x: number, z: number) {
    const st = this.hub.stations.find((s) => s.at[0] === x && s.at[1] === z);
    if (st) { void this.walkToStation(st); return; }
    if (!this.blocked(x, z)) void this.scene3d.walkTo(x, z);
  }

  private async walkToStation(st: Station) {
    const spot = this.standSpot(st);
    if (!spot) return;
    const ok = await this.scene3d.walkTo(spot[0], spot[1]);
    if (!ok) return;
    if (!st.ship) this.scene3d.faceCell(st.at[0], st.at[1]);
    this.near = st;
    this.actionBtn.hidden = false;
    this.interact();
  }

  /** A casa livre mais perto (no caminho) ao lado da estação. */
  private standSpot(st: Station): [number, number] | null {
    if (st.ship) return st.at;
    const [cx, cz] = this.scene3d.courierCell().map(Math.round) as [number, number];
    let best: [number, number] | null = null;
    let bl = Infinity;
    for (const [dx, dz] of [[0, 1], [1, 0], [-1, 0], [0, -1]]) {
      const x = st.at[0] + dx, z = st.at[1] + dz;
      if (this.blocked(x, z)) continue;
      const path = cx === x && cz === z ? [] : this.scene3d.findPath(cx, cz, x, z);
      if (path && path.length < bl) { bl = path.length; best = [x, z]; }
    }
    return best;
  }

  private goToGoal() {
    const cur = this.current();
    const id = cur ? this.giverOf(cur) : "portal";
    const st = this.hub.stations.find((s) => s.id === id);
    if (st) void this.walkToStation(st);
  }

  private key(e: KeyboardEvent) {
    if ((e.target as HTMLElement)?.closest?.("input, textarea, .cm-editor") || document.querySelector(".modal")) return;
    const k = e.key.toLowerCase();
    if (k === "e" || k === "enter" || k === " ") {
      if (this.near) { e.preventDefault(); this.interact(); }
      return;
    }
    if (k === "escape") { this.closeWin(); return; }
    if (["w", "a", "s", "d", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) {
      e.preventDefault();
      this.keys.add(k);
      this.applyKeys();
    }
  }

  private applyKeys() {
    const k = this.keys;
    const x = (k.has("d") || k.has("arrowright") ? 1 : 0) - (k.has("a") || k.has("arrowleft") ? 1 : 0);
    const y = (k.has("w") || k.has("arrowup") ? 1 : 0) - (k.has("s") || k.has("arrowdown") ? 1 : 0);
    const n = Math.hypot(x, y) || 1;
    this.scene3d.setMoveInput(x / n, y / n);
  }

  /** Joystick virtual (só aparece em tela de toque). */
  private joystick() {
    const knob = h("div", { class: "joy-knob" });
    const pad = h("div", { class: "hub-joy", "aria-hidden": "true" }, knob);
    let id: number | null = null;
    const R = 44;
    const move = (e: PointerEvent) => {
      if (e.pointerId !== id) return;
      const r = pad.getBoundingClientRect();
      let dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
      const d = Math.hypot(dx, dy);
      if (d > R) { dx = (dx / d) * R; dy = (dy / d) * R; }
      knob.style.transform = `translate(${dx}px, ${dy}px)`;
      this.scene3d.setMoveInput(dx / R, -dy / R);
    };
    const end = (e: PointerEvent) => {
      if (e.pointerId !== id) return;
      id = null;
      knob.style.transform = "";
      this.scene3d.setMoveInput(0, 0);
    };
    pad.addEventListener("pointerdown", (e) => { id = e.pointerId; pad.setPointerCapture(e.pointerId); move(e); });
    pad.addEventListener("pointermove", move);
    pad.addEventListener("pointerup", end);
    pad.addEventListener("pointercancel", end);
    return pad;
  }

  // ---------- conversar e usar ----------
  interact() {
    const st = this.near;
    if (!st) return;
    sfx("pop");
    lastSpot = { world: this.hub.world, at: this.scene3d.courierCell().map(Math.round) as [number, number] };
    switch (st.action) {
      case "missions": return this.openMissions(st);
      case "shop": return this.talkThen(st, () => this.nav.shop(), "🛍️ Abrir a lojinha");
      case "board": return this.openChoices(st, [["⚡ Ronda Turbo (1 a 3 min)", () => this.nav.turbo()], ["📅 Desafio do Dia", () => this.nav.daily()], ["📋 Contratos", () => this.nav.contracts()]]);
      case "library": return this.openChoices(st, [["📖 Manual do Entregador", () => this.nav.manual()], ["👾 Bestiário", () => this.nav.bestiary()]]);
      case "workshop":
        if (!workshopOpen(this.save)) return this.say(st, `A Oficina abre depois da missão ${WORKSHOP.unlocked_by}. Bip... ainda não!`);
        return this.talkThen(st, () => this.nav.workshop(), "🛠️ Entrar na Oficina");
      case "trama": return this.talkThen(st, () => this.nav.back(), "🌌 Abrir o Mapa da Trama");
    }
  }

  private frame(st: Station, ...body: (HTMLElement | null)[]) {
    clear(this.win);
    this.win.append(
      h("div", { class: "win-head" }, h("span", { class: "win-title" }, `${st.icon} ${st.name}`),
        h("button", { class: "win-min", title: "Fechar", "aria-label": "Fechar", onclick: () => this.closeWin() }, "✕")),
      h("div", { class: "hub-win-body" }, ...body));
    this.win.hidden = false;
  }

  private voice(st: Station) { return VOICE[st.id] ?? "pip"; }

  private say(st: Station, text: string) {
    this.frame(st, sayBox(this.voice(st), text));
  }

  private talkThen(st: Station, go: () => void, label: string) {
    this.frame(st, sayBox(this.voice(st), st.hello), h("button", { class: "btn primary hub-go", onclick: go }, label));
  }

  private openChoices(st: Station, choices: [string, () => void][]) {
    this.frame(st, sayBox(this.voice(st), st.hello),
      h("div", { class: "hub-choices" }, ...choices.map(([label, fn]) => h("button", { class: "btn hub-go", onclick: fn }, label))));
  }

  private openMissions(st: Station) {
    const mine = this.missions.filter((m) => this.giverOf(m) === st.id);
    const cur = this.current();
    const hasNew = mine.some((m) => m === cur);
    const list = h("ul", { class: "hub-missions" }, ...mine.map((m) => {
      const lock = missionLock(this.save, m, this.missions);
      const stars = missionStars(this.save, m);
      const isCur = m === cur;
      return h("li", { class: `${isCur ? "current" : ""} ${lock ? "locked" : ""}`, "data-mission": m.id },
        h("button", { class: "hub-mission-btn", disabled: !!lock, title: lock ?? m.title, onclick: () => !lock && this.nav.play(m) },
          h("span", { class: "node-icon" }, lock ? "🔒" : isCur ? "❗" : m.icon ?? TYPE_ICON[m.type] ?? "📦"),
          h("span", { class: "hub-mission-text" }, h("b", {}, `${m.id} `), m.title, lock ? h("small", {}, lock) : null),
          h("span", { class: "node-stars" }, stars ? "⭐".repeat(stars) + "☆".repeat(3 - stars) : isCur ? "Aceitar ▶" : "")));
    }));
    this.frame(st, sayBox(this.voice(st), hasNew ? st.hello : st.idle ?? st.hello), list);
  }

  private closeWin() {
    this.win.hidden = true;
  }

  // ---------- 🔍 scanner do Pip: atributos com o tipo do Python ----------
  private scanRows(objId: "player" | "pardal") {
    const obj = REGISTRY.objects.find((o) => o.id === objId);
    if (!obj) return null;
    const unlocked = unlockedFor(this.save) ?? [];
    const me = meName(this.save);
    const label = obj.names[0] === "{me}" ? me : obj.names[0];
    if (!unlocked.includes(obj.unlocked_by)) return { label, rows: [h("li", { class: "locked" }, `🔒 o Pip ainda não sabe ler este objeto (missão ${obj.unlocked_by})`)] };
    const state = entitiesOf(this.save)[objId] ?? {};
    const pyType = (m: { type?: string }, v: unknown) => m.type === "color" ? "str" : m.type ?? (typeof v === "number" ? (Number.isInteger(v) ? "int" : "float") : typeof v === "boolean" ? "bool" : "str");
    const show = (v: unknown) => v === undefined ? "…" : typeof v === "string" ? `"${v}"` : typeof v === "boolean" ? (v ? "True" : "False") : String(v);
    const rows = obj.members.filter((m) => m.kind === "attr" && m.name !== "position" && m.name !== "facing").map((m) => {
      if (!isOpen(m, obj, unlocked)) return h("li", { class: "locked" }, `🔒 ${label}.${m.name} (missão ${m.unlocked_by})`);
      const v = state[m.name];
      return h("li", {}, h("code", {}, `${label}.${m.name}`), h("span", { class: "scan-type" }, `: ${pyType(m, v)}`), h("span", { class: "scan-val" }, ` = ${show(v)}`));
    });
    return { label, rows };
  }

  private updateScanner(x: number, z: number) {
    const ship = this.scene3d.shipCell();
    const nearShip = !!ship && Math.hypot(ship[0] - x, ship[1] - z) < 3.1;
    if (nearShip && !this.scan) {
      const info = this.scanRows("pardal");
      if (!info) return;
      this.scan = this.scene3d.addShipLabel(h("div", { class: "scan-card", "data-scan": "pardal" },
        h("div", { class: "scan-head" }, `🔍 Scanner do Pip · ${info.label}`), h("ul", {}, ...info.rows)), 2.9);
    } else if (!nearShip && this.scan?.dataset.scan === "pardal") {
      this.scene3d.removeLabel(this.scan);
      this.scan = null;
    }
  }

  private toggleSelfScan() {
    if (this.scan) { this.scene3d.removeLabel(this.scan); this.scan = null; return; }
    const info = this.scanRows("player");
    if (!info) return;
    sfx("pop");
    this.scan = this.scene3d.addCourierLabel(h("div", { class: "scan-card", "data-scan": "player" },
      h("div", { class: "scan-head" }, `🔍 Scanner do Pip · ${info.label}`), h("ul", {}, ...info.rows)), 3.2);
  }

  testHooks() {
    return {
      walkTo: (id: string) => { const st = this.hub.stations.find((s) => s.id === id); return st ? this.walkToStation(st) : Promise.resolve(); },
      cell: () => this.scene3d.courierCell(),
      near: () => this.near?.id ?? null,
    };
  }

  arrive() {
    return this.scene3d.playArrival();
  }

  dispose() {
    removeEventListener("keydown", this.onKey);
    removeEventListener("keyup", this.offKey);
    this.scene3d.dispose();
    this.root.classList.remove("game-ui");
    clear(this.root);
  }
}

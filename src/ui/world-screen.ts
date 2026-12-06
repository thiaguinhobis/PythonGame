// Mapa do Mundo: a ilha do planeta em 3D e as missões como pontos num caminho, com estrelas e cadeados.
import { WORKSHOP, workshopOpen } from "./workshop-screen";
import { GameScene } from "../engine/scene3d";
import type { Appearance } from "../engine/models";
import { TYPE_ICON, type Mission } from "../game/mission";
import { missionLock, missionStars } from "../game/progress";
import type { Scene } from "../python/types";
import type { SaveData } from "../state/save";
import type { World } from "./star-map";
import { clear, h } from "./dom";

export interface WorldNav {
  back: () => void;
  play: (m: Mission) => void;
  shop: () => void;
  manual: () => void;
  daily: () => void;
  panel: () => void;
  contracts: () => void;
  contractsDue: () => number;
  workshop: () => void;            // 🛠️ Oficina do Pardal (modo livre)
  explore?: () => void;            // 🎮 voltar a andar pelo hub (modo jogo)
  bestiary?: () => void;           // 👾 Bestiário dos erros
}

export class WorldScreen {
  private scene3d: GameScene;
  private list: HTMLElement;
  private pills: HTMLElement;
  private boardBtn: HTMLButtonElement;

  constructor(private root: HTMLElement, world: World, private missions: Mission[], scene: Scene | null,
    private save: SaveData, private nav: WorldNav) {
    this.pills = h("div", { class: "pills" });
    this.boardBtn = h("button", { class: "btn board-btn", onclick: () => nav.contracts() }, "📋 Contratos");
    const top = h("header", { class: "topbar" },
      h("button", { class: "btn small back-btn", title: "Voltar ao Mapa da Trama", onclick: () => nav.back() }, "🌌 Trama"),
      h("div", { class: "mission-title" }, `Mundo ${world.id} · ${world.name}`),
      this.pills);
    const sceneHost = h("div", { class: "scene-host" });
    this.list = h("ol", { class: "mission-path", "aria-label": "Missões do mundo" });
    const panel = h("section", { class: "world-panel" },
      h("div", { class: "world-rule" }, h("b", {}, "🌀 Regra estranha: "), `"${world.rule_pt}"`),
      h("div", { class: "world-actions" },
        h("button", { class: "btn shop-btn", onclick: () => nav.shop() }, "🛍️ Lojinha da Tia Nanda"),
        h("button", { class: "btn manual-btn", onclick: () => nav.manual() }, "📖 Manual"),
        h("button", { class: "btn daily-btn", onclick: () => nav.daily() }, "📅 Desafio do Dia"),
        h("button", { class: "btn panel-btn", onclick: () => nav.panel() }, "🪪 Painel"),
        workshopOpen(save)
          ? h("button", { class: "btn workshop-btn", onclick: () => nav.workshop() }, "🛠️ Oficina do Pardal")
          : h("button", { class: "btn workshop-btn", disabled: true, title: `Abre depois da missão ${WORKSHOP.unlocked_by}` }, `🔒 Oficina (após ${WORKSHOP.unlocked_by})`),
        this.boardBtn,
        nav.bestiary ? h("button", { class: "btn bestiary-btn", onclick: () => nav.bestiary?.() }, "👾 Bestiário") : null,
        nav.explore ? h("button", { class: "btn primary explore-btn", onclick: () => nav.explore?.() }, "🚶 Andar pela Agência") : null),
      this.list);
    root.append(top, h("main", { class: "world" }, h("section", { class: "world-scene" }, sceneHost), panel));

    const lowPower = matchMedia("(max-width: 820px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4;
    this.scene3d = new GameScene(sceneHost, { lowPower, reducedMotion: save.settings.reducedMotion });
    if (scene) this.scene3d.load(scene);
    const look = save.appearance as Partial<Appearance> & { name?: string };
    this.scene3d.setAppearance(look);
    this.scene3d.setNameTag(look.name ?? null);
    this.scene3d.setShipColor((save.ship?.color as string | undefined) ?? null);
    this.refresh();
  }

  refresh() {
    const s = this.save;
    clear(this.pills);
    this.pills.append(h("span", { class: "pill" }, `🎖️ ${s.rank}`), h("span", { class: "pill" }, `✨ ${s.xp} XP`), h("span", { class: "pill tips-pill" }, `🪙 ${s.tips}`));
    const due = this.nav.contractsDue();
    this.boardBtn.textContent = due ? `📋 Contratos (${due} novo${due > 1 ? "s" : ""})` : "📋 Contratos";
    this.boardBtn.classList.toggle("has-new", due > 0);
    clear(this.list);
    let current = false;
    for (const m of this.missions) {
      const stars = missionStars(s, m);
      const lock = missionLock(s, m, this.missions);
      const isCurrent = !lock && stars === 0 && !current && !m.extra;
      if (isCurrent) current = true;
      this.list.append(h("li", { class: `node ${lock ? "locked" : ""} ${isCurrent ? "current" : ""} ${stars ? "done" : ""} ${m.extra ? "extra" : ""}`, "data-mission": m.id },
        h("button", {
          class: "node-btn", disabled: !!lock, title: lock ?? m.title,
          onclick: () => !lock && this.nav.play(m),
        },
          h("span", { class: "node-icon", "aria-hidden": "true" }, lock ? "🔒" : m.icon ?? TYPE_ICON[m.type] ?? "📦"),
          h("span", { class: "node-text" }, h("span", { class: "node-id" }, m.id), h("span", { class: "node-title" }, m.title, m.extra ? h("span", { class: "extra-tag" }, " ⭐extra") : null),
            lock ? h("span", { class: "node-lock" }, lock) : null),
          h("span", { class: "node-stars", "aria-label": `${stars} estrelas` }, "⭐".repeat(stars) + "☆".repeat(3 - stars)))));
    }
  }

  arrive() {
    return this.scene3d.playArrival();
  }

  dispose() {
    this.scene3d.dispose();
    clear(this.root);
  }
}

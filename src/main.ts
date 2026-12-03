// Ponto de entrada do jogo: Mapa da Trama → (viagem) → Mapa do Mundo → Missão.
// Atalhos para testes: ?m=ID abre uma missão direto; ?w=N abre o mapa do mundo N.
import "./styles.css";
import type { Mission } from "./game/mission";
import { missionLock } from "./game/progress";
import { PythonBridge } from "./python/bridge";
import type { Scene } from "./python/types";
import { loadSave, storeSave } from "./state/save";
import { MissionScreen } from "./ui/mission-screen";
import { openManual, openShop, type ManualPage, type ShopItem } from "./ui/overlays";
import { StarMap, travelFlash, type World } from "./ui/star-map";
import { WorldScreen } from "./ui/world-screen";
import worldsData from "../content/worlds/worlds.json";
import shopData from "../content/shop.json";

const scenes = import.meta.glob("../content/scenes/*.json", { eager: true, import: "default" }) as Record<string, Scene>;
const missionFiles = import.meta.glob("../content/missions/**/*.json", { eager: true, import: "default" }) as Record<string, Mission>;
const manualFiles = import.meta.glob("../content/manual/*.json", { eager: true, import: "default" }) as Record<string, { pages: ManualPage[] }>;

const byId = <T extends { id: string }>(items: T[]) => Object.fromEntries(items.map((f) => [f.id, f]));
const SCENES = byId(Object.values(scenes));
const MISSIONS = byId(Object.values(missionFiles));
const WORLDS = worldsData.worlds as World[];
const SHOP = shopData.items as ShopItem[];
const MANUAL = Object.values(manualFiles).flatMap((f) => f.pages);
const order = (a: Mission, b: Mission) => a.id.localeCompare(b.id, "en", { numeric: true });
const worldMissions = (w: number) =>
  Object.entries(missionFiles).filter(([path, m]) => m.world === w && !path.includes("/dev/")).map(([, m]) => m).sort(order);

const save = loadSave();
storeSave(save, true);
const bridge = new PythonBridge();
const app = document.getElementById("app")!;
const lowPower = matchMedia("(max-width: 820px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4;

let current: { dispose(): void } | null = null;
const game = window as unknown as { __game?: unknown };

function fadeIn() {
  const flash = travelFlash();
  requestAnimationFrame(() => {
    flash.style.transition = "opacity 0.7s ease";
    flash.style.opacity = "0";
    setTimeout(() => (flash.style.transition = ""), 800);
  });
}

function openMap() {
  current?.dispose();
  app.className = "app-map";
  const map = new StarMap(app, WORLDS, {
    unlocked: new Set(save.unlockedWorlds),
    tips: save.tips,
    lowPower,
    reducedMotion: save.settings.reducedMotion,
    appearance: save.appearance,
    onTravel: (w) => openWorld(w.id, true),
  });
  current = map;
  game.__game = { screen: "map", select: (id: number) => map.select(id) };
}

function openWorld(id: number, arriving = false) {
  current?.dispose();
  app.className = "app-world";
  const world = WORLDS[id];
  const list = worldMissions(id);
  const screen: WorldScreen = new WorldScreen(app, world, list, SCENES["agency_lobby"] ?? null, save, {
    back: openMap,
    play: (m) => openMission(m.id),
    shop: () => openShop(save, SHOP, MISSIONS, () => screen.refresh()),
    manual: () => openManual(save, MANUAL, bridge),
  });
  current = screen;
  game.__game = { screen: "world", play: (mid: string) => openMission(mid) };
  fadeIn();
  if (arriving) screen.arrive();
}

function nextMission(m: Mission): Mission | null {
  const list = worldMissions(m.world);
  const i = list.findIndex((x) => x.id === m.id);
  const next = list[i + 1];
  return next && !missionLock(save, next, list) ? next : null;
}

function openMission(id: string) {
  current?.dispose();
  app.className = "app-mission";
  const mission = MISSIONS[id] ?? MISSIONS["F1-SANDBOX"];
  const sceneId = mission.scene ?? (mission.world === 0 ? "agency_lobby" : undefined);
  const screen = new MissionScreen(app, bridge, mission, sceneId ? SCENES[sceneId] ?? null : null, save, {
    back: () => openWorld(mission.world),
    backLabel: "🗺️ Mundo",
    get next() {
      const n = nextMission(mission);
      return n ? () => openMission(n.id) : undefined;
    },
    openManual: () => openManual(save, MANUAL, bridge),
  });
  current = screen;
  game.__game = { screen: "mission", ...screen.testHooks() };
  fadeIn();
}

const params = new URLSearchParams(location.search);
if (params.get("m")) openMission(params.get("m")!);
else if (params.get("w")) openWorld(Number(params.get("w")));
else openMap();

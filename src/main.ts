// Ponto de entrada do jogo. Abre o Mapa da Trama; "Viajar" leva à missão do planeta.
// Atalho para testes: ?m=ID abre uma missão direto (sem mapa nem cinemática).
import "./styles.css";
import { PythonBridge } from "./python/bridge";
import type { Scene } from "./python/types";
import { loadSave, storeSave } from "./state/save";
import { MissionScreen, type Mission } from "./ui/mission-screen";
import { StarMap, travelFlash, type World } from "./ui/star-map";
import worldsData from "../content/worlds/worlds.json";

const scenes = import.meta.glob("../content/scenes/*.json", { eager: true, import: "default" }) as Record<string, Scene>;
const missions = import.meta.glob("../content/missions/**/*.json", { eager: true, import: "default" }) as Record<string, Mission>;

const byId = <T extends { id: string }>(files: Record<string, T>) => Object.fromEntries(Object.values(files).map((f) => [f.id, f]));
const SCENES = byId(scenes);
const MISSIONS = byId(missions);
const WORLDS = worldsData.worlds as World[];

const save = loadSave();
storeSave(save, true);
const bridge = new PythonBridge();
const app = document.getElementById("app")!;
const lowPower = matchMedia("(max-width: 820px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4;

let current: { dispose(): void } | null = null;
const game = window as unknown as { __game?: unknown };

function openMap() {
  current?.dispose();
  app.className = "app-map";
  const map = new StarMap(app, WORLDS, {
    unlocked: new Set(save.unlockedWorlds),
    tips: save.tips,
    lowPower,
    reducedMotion: save.settings.reducedMotion,
    onTravel: (w) => openMission(w.first_mission ?? "F1-SANDBOX", true),
  });
  current = map;
  game.__game = { screen: "map", select: (id: number) => map.select(id) };
}

function openMission(id: string, arriving = false) {
  current?.dispose();
  app.className = "app-mission";
  const mission = MISSIONS[id] ?? MISSIONS["F1-SANDBOX"];
  const screen = new MissionScreen(app, bridge, mission, mission.scene ? SCENES[mission.scene] : null, save, openMap);
  current = screen;
  game.__game = { screen: "mission", ...screen.testHooks() };
  // o véu colorido do mergulho some e a nave pousa na ilha
  const flash = travelFlash();
  requestAnimationFrame(() => {
    flash.style.transition = "opacity 0.7s ease";
    flash.style.opacity = "0";
    setTimeout(() => (flash.style.transition = ""), 800);
  });
  if (arriving) screen.arrive();
}

const params = new URLSearchParams(location.search);
const direct = params.get("m");
if (direct) openMission(direct);
else openMap();

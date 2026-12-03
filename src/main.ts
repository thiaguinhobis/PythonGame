// Ponto de entrada do jogo. Na F1 abre direto a oficina de testes do motor.
import "./styles.css";
import { PythonBridge } from "./python/bridge";
import type { Scene } from "./python/types";
import { loadSave, storeSave } from "./state/save";
import { MissionScreen, type Mission } from "./ui/mission-screen";

const scenes = import.meta.glob("../content/scenes/*.json", { eager: true, import: "default" }) as Record<string, Scene>;
const missions = import.meta.glob("../content/missions/**/*.json", { eager: true, import: "default" }) as Record<string, Mission>;

const byId = <T extends { id: string }>(files: Record<string, T>) => Object.fromEntries(Object.values(files).map((f) => [f.id, f]));
const SCENES = byId(scenes);
const MISSIONS = byId(missions);

const save = loadSave();
storeSave(save, true);
const bridge = new PythonBridge();

const params = new URLSearchParams(location.search);
const mission = MISSIONS[params.get("m") ?? "F1-SANDBOX"] ?? MISSIONS["F1-SANDBOX"];
const app = document.getElementById("app")!;
const screen = new MissionScreen(app, bridge, mission, mission.scene ? SCENES[mission.scene] : null, save);
(window as any).__game = screen.testHooks();

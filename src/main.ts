// Ponto de entrada do jogo: Mapa da Trama → (viagem) → Mapa do Mundo → Missão.
// Também: Desafio do Dia / Treino livre e o Painel da Licença.
// Atalhos para testes: ?m=ID abre uma missão direto (?m=W6-EX abre o Exame de Licença); ?w=N abre o mapa do mundo N; ?d=1 abre o Desafio do Dia.
import "./styles.css";
import { setupPwa } from "./pwa";
import type { Mission } from "./game/mission";
import { backfillMastery, missionLock, missionStars } from "./game/progress";
import type { DailyTemplate } from "./game/daily.ts";
import { dueConcepts, today } from "./state/review.ts";
import { DailyScreen } from "./ui/daily-screen";
import { TurboScreen } from "./ui/turbo-screen";
import type { TurboItem } from "./game/turbo";
import turboData from "../content/turbo.json";
import { ExamScreen } from "./ui/exam-screen";
import type { ExamQuestion } from "./game/exam";
import { openPanel, type PanelConcept } from "./ui/panel";
import { PythonBridge } from "./python/bridge";
import type { Scene } from "./python/types";
import { loadSave, storeSave } from "./state/save";
import { DEV, exitDev } from "./state/devmode";
import { cloudConfig, pullMerged, startCloudSync } from "./state/cloud";
import { h } from "./ui/dom";
import { setupAudio, setAudioSettings } from "./audio/mixer";
import { playMusic, setMusicLowPower } from "./audio/music";
import { sfx } from "./audio/sfx";
import { worldTrack } from "./audio/tracks";
import { MissionScreen } from "./ui/mission-screen";
import { WORKSHOP, WorkshopScreen } from "./ui/workshop-screen";
import { apiContext, personalize, setCurriculum, unlockedFor } from "./game/api";
import { openManual, openShop, type ManualPage, type ShopItem } from "./ui/overlays";
import { openSettings } from "./ui/settings";
import { openBoard, openContracts, contractLock, type Contract } from "./ui/contracts";
import contractsData from "../content/contracts.json";
import { StarMap, travelFlash, type World } from "./ui/star-map";
import { WorldScreen } from "./ui/world-screen";
import { HubScreen, type HubData } from "./ui/hub-screen";
import { openBestiary } from "./ui/bestiary";
import { GAME_UI } from "./state/uimode";
import hubW0 from "../content/hubs/w0.json";
import { EndingScreen } from "./ui/ending-screen";
import { computeEnding, type EndingId } from "./game/project";
import worldsData from "../content/worlds/worlds.json";
import shopData from "../content/shop.json";
import conceptsData from "../content/concepts.json";

const scenes = import.meta.glob("../content/scenes/*.json", { eager: true, import: "default" }) as Record<string, Scene>;
const missionFiles = import.meta.glob("../content/missions/**/*.json", { eager: true, import: "default" }) as Record<string, Mission>;
const manualFiles = import.meta.glob("../content/manual/*.json", { eager: true, import: "default" }) as Record<string, { pages: ManualPage[] }>;
const examFiles = import.meta.glob("../content/exam/*.json", { eager: true, import: "default" }) as Record<string, { questions: ExamQuestion[] }>;
const dailyFiles = import.meta.glob("../content/daily/*.json", { eager: true, import: "default" }) as Record<string, { templates: DailyTemplate[] }>;

const byId = <T extends { id: string }>(items: T[]) => Object.fromEntries(items.map((f) => [f.id, f]));
const SCENES = byId(Object.values(scenes));
const MISSIONS = byId(Object.values(missionFiles));
const WORLDS = worldsData.worlds as World[];
const SHOP = shopData.items as ShopItem[];
const MANUAL = Object.values(manualFiles).flatMap((f) => f.pages);
const EXAM_BANK = Object.values(examFiles).flatMap((f) => f.questions);
const DAILY = Object.values(dailyFiles).flatMap((f) => f.templates);
const CONCEPTS = conceptsData.concepts as PanelConcept[];
const CONTRACTS = contractsData.contracts as Contract[];
const CONCEPT_BY_ID = byId(CONCEPTS);
const order = (a: Mission, b: Mission) => (a.order ?? a.id).localeCompare(b.order ?? b.id, "en", { numeric: true });
const worldMissions = (w: number) =>
  Object.entries(missionFiles).filter(([path, m]) => m.world === w && m.type !== "contract" && !path.includes("/dev/")).map(([, m]) => m).sort(order);

const save = loadSave();
if (DEV) setupDev();
const realMissions = Object.entries(missionFiles).filter(([path]) => !path.includes("/dev/")).map(([, m]) => m);
backfillMastery(save, realMissions);
setCurriculum(realMissions);
apiContext.save = save; // toda execução do Python leva o nome do jogador e a aparência
storeSave(save, true);
// tempo jogado (Painel da Licença): conta só com a aba visível
setInterval(() => {
  if (document.visibilityState !== "visible") return;
  save.stats.seconds += 15;
  storeSave(save);
}, 15000);
const bossesBeaten = () => realMissions.filter((m) => m.type === "boss" && missionStars(save, m) > 0).map((m) => m.id);
const panel = () => openPanel(save, { concepts: CONCEPTS, pcepWeights: conceptsData.pcep_weights, worlds: WORLDS, missions: realMissions });
const bridge = new PythonBridge();
const app = document.getElementById("app")!;
setupPwa();
const lowPower = matchMedia("(max-width: 820px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4;
// 🔊 áudio sintetizado (AUDIO.md): acorda no primeiro toque/tecla; volumes vêm do save
setupAudio(save.settings.audio);
setMusicLowPower(lowPower);
let titlePlayed = false;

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

/** route: ids dos mundos da rota achada pelo código do jogador (Mundo 9); back: volta para a missão. */
function openMap(route?: number[], back?: () => void) {
  current?.dispose();
  // 1ª vez na sessão: tema de título (a nave partindo), depois o tema contemplativo do mapa
  if (!titlePlayed) { titlePlayed = true; playMusic("title", "trama_map"); } else playMusic("trama_map");
  app.className = "app-map";
  const map = new StarMap(app, WORLDS, {
    unlocked: new Set(save.unlockedWorlds),
    tips: save.tips,
    lowPower,
    reducedMotion: save.settings.reducedMotion,
    appearance: save.appearance,
    shipColor: (save.ship?.color as string | undefined) ?? null,
    onTravel: (w) => openWorld(w.id, true),
    onDepart: () => sfx("takeoff"),
    onDaily: () => openDaily("daily", () => openMap(), "🌌 Trama"),
    onPanel: panel,
    onSettings: () => openSettings(save, () => { map.setReducedMotion(save.settings.reducedMotion); setAudioSettings(save.settings.audio); }),
    due: dueConcepts(save.mastery, today()).length,
    route,
    onRouteDone: back,
  });
  current = map;
  game.__game = { screen: "map", select: (id: number) => map.select(id) };
}

/** 🎮 Hubs andáveis (modo jogo): por enquanto só a Agência Central (Mundo 0). */
const HUBS: Record<number, HubData> = { 0: hubW0 as unknown as HubData };

function openWorld(id: number, arriving = false, asList = false) {
  current?.dispose();
  const world = WORLDS[id];
  const list = worldMissions(id);
  playMusic(worldTrack(id));
  if (GAME_UI && HUBS[id] && !asList) {
    app.className = "app-hub";
    const hub: HubScreen = new HubScreen(app, HUBS[id], list, save, {
      back: () => openMap(),
      play: (m) => openMission(m.id),
      shop: () => openShop(save, SHOP, MISSIONS, () => hub.refresh()),
      manual: () => { sfx("page"); openManual(save, MANUAL, bridge); },
      daily: () => openDaily("daily", () => openWorld(id), "🗺️ Mundo"),
      turbo: () => openTurbo(() => openWorld(id), "🗺️ Mundo"),
      panel,
      contracts: () => board(id),
      contractsDue: () => openContracts(save, realMissions),
      workshop: () => openWorkshop(id),
      list: () => openWorld(id, false, true),
      bestiary: () => { sfx("page"); openBestiary(save); },
    });
    current = hub;
    game.__game = { screen: "hub", play: (mid: string) => openMission(mid), ...hub.testHooks() };
    fadeIn();
    if (arriving) hub.arrive();
    return;
  }
  app.className = "app-world";
  const screen: WorldScreen = new WorldScreen(app, world, list, SCENES[world.scene ?? "agency_lobby"] ?? null, save, {
    back: () => openMap(),
    play: (m) => openMission(m.id),
    shop: () => openShop(save, SHOP, MISSIONS, () => screen.refresh()),
    manual: () => { sfx("page"); openManual(save, MANUAL, bridge); },
    daily: () => openDaily("daily", () => openWorld(id), "🗺️ Mundo"),
    panel,
    contracts: () => board(id),
    contractsDue: () => openContracts(save, realMissions),
    workshop: () => openWorkshop(id),
    explore: GAME_UI && HUBS[id] ? () => openWorld(id) : undefined,
    bestiary: () => { sfx("page"); openBestiary(save); },
  });
  current = screen;
  game.__game = { screen: "world", play: (mid: string) => openMission(mid) };
  fadeIn();
  if (arriving) screen.arrive();
}

/** Quadro de Contratos aberto a partir do mundo `from`: ao voltar da fase, reabre o quadro ali. */
let boardFrom: number | null = null;
function board(from: number) {
  openBoard(save, CONTRACTS, realMissions, (m) => { boardFrom = from; openMission(m.id); });
}

function nextMission(m: Mission): Mission | null {
  if (m.contract) {
    const next = realMissions.find((x) => x.contract?.id === m.contract!.id && x.contract.phase === m.contract!.phase + 1);
    return next && !contractLock(save, next) ? next : null;
  }
  const list = worldMissions(m.world);
  const i = list.findIndex((x) => x.id === m.id);
  const next = list[i + 1];
  return next && !missionLock(save, next, list) ? next : null;
}

function openMission(id: string) {
  current?.dispose();
  app.className = "app-mission";
  const mission = MISSIONS[id] ?? MISSIONS["F1-SANDBOX"];
  if (mission.exam) return openExam(mission);
  playMusic(mission.boss || mission.type === "boss" ? "boss" : mission.contract ? "agency" : worldTrack(mission.world));
  const sceneId = mission.scene ?? WORLDS[mission.world]?.scene;
  // Mundo Programável: só vale o que já foi ensinado até esta missão; {me} vira o nome do jogador
  apiContext.unlocked = unlockedFor(save, mission.id);
  const screen = new MissionScreen(app, bridge, personalize(mission, save), sceneId ? SCENES[sceneId] ?? null : null, save, {
    back: () => {
      if (!mission.contract) return openWorld(mission.world);
      const from = boardFrom ?? mission.world;
      openWorld(from);
      board(from);
    },
    backLabel: mission.contract ? "📋 Contratos" : "🗺️ Mundo",
    get next() {
      const n = nextMission(mission);
      return n ? () => openMission(n.id) : undefined;
    },
    openManual: () => { sfx("page"); openManual(save, MANUAL, bridge); },
    route: (names) => {
      const ids = names.map((n) => WORLDS.findIndex((w) => w.name.toLowerCase() === n.toLowerCase()));
      openMap(ids.filter((i) => i >= 0), () => openMission(id));
    },
    ending: (asked) => openEnding(asked, id),
  });
  current = screen;
  game.__game = { screen: "mission", open: (mid: string) => openMission(mid), ...screen.testHooks() };
  fadeIn();
}

/** 🛠️ Oficina do Pardal: modo livre (MUNDO_PROGRAMAVEL.md, seção 6). */
function openWorkshop(fromWorld: number) {
  current?.dispose();
  app.className = "app-workshop";
  playMusic(worldTrack(fromWorld));
  const screen = new WorkshopScreen(app, bridge, SCENES[WORKSHOP.scene] ?? null, save, { back: () => openWorld(fromWorld), backLabel: "🗺️ Mundo" });
  current = screen;
  game.__game = { screen: "workshop", ...screen.testHooks() };
  fadeIn();
}

function openEnding(asked: EndingId, missionId: string) {
  current?.dispose();
  app.className = "app-ending";
  const screen = new EndingScreen(app, computeEnding(asked, save, realMissions), save, realMissions, {
    map: () => openMap(),
    mission: () => openMission(missionId),
  });
  current = screen;
  game.__game = { screen: "ending" };
  fadeIn();
}

function openExam(mission: Mission) {
  app.className = "app-exam";
  const screen = new ExamScreen(app, EXAM_BANK, mission, save, { back: () => openWorld(mission.world), backLabel: "🗺️ Mundo", panel });
  current = screen;
  game.__game = { screen: "exam", ...screen.testHooks() };
  fadeIn();
}

function openDaily(mode: "daily" | "train", back: () => void, backLabel: string) {
  current?.dispose();
  app.className = "app-daily";
  apiContext.unlocked = null;
  const screen = new DailyScreen(app, bridge, DAILY, CONCEPT_BY_ID, save, bossesBeaten(), mode,
    { back, backLabel, panel, turbo: () => openTurbo(back, backLabel) });
  current = screen;
  game.__game = { screen: "daily", ...screen.testHooks() };
  fadeIn();
}

/** ⚡ Ronda Turbo: o Desafio do Dia em 1 a 3 minutos (Caça ao Bug, Duelo do Zeno, Monta-blocos). */
function openTurbo(back: () => void, backLabel: string) {
  current?.dispose();
  app.className = "app-daily";
  apiContext.unlocked = null;
  const screen = new TurboScreen(app, bridge, (turboData as unknown as { items: TurboItem[] }).items, save, { back, backLabel, panel });
  current = screen;
  game.__game = { screen: "turbo", ...screen.testHooks() };
  fadeIn();
}

/** 🧪 Modo Avaliador: todos os mundos, selos e páginas do Manual, muitas moedas e um selo na tela para sair. */
function setupDev() {
  save.unlockedWorlds = WORLDS.map((w) => w.id);
  save.seals = [...new Set(["badge", ...SHOP.map((i) => i.seal)])];
  save.manual = [...new Set([...save.manual, ...MANUAL.map((p) => p.id)])];
  save.tips = Math.max(save.tips, 9999);
  if (!save.appearance?.name) save.appearance = { ...save.appearance, name: "Avaliador" };
  storeSave(save, true);
  document.body.append(h("div", { class: "dev-badge", role: "status" },
    "🧪", h("span", { class: "dev-long" }, " Modo Avaliador: tudo liberado, save separado"),
    h("button", { class: "btn small", onclick: exitDev }, "Sair")));
}

// ☁️ Antes de abrir a primeira tela, puxa o progresso do outro aparelho (desiste em 4 s sem sinal)
async function start() {
  if (cloudConfig() && !DEV) { // 🧪 o Modo Avaliador não mexe na nuvem
    app.append(h("p", { class: "cloud-boot" }, "☁️ Buscando seu progresso na nuvem..."));
    const merged = await pullMerged(save);
    app.querySelector(".cloud-boot")?.remove();
    if (merged) {
      Object.assign(save, merged);
      backfillMastery(save, realMissions);
      storeSave(save, true);
    }
    startCloudSync(save);
  }
  const params = new URLSearchParams(location.search);
  if (params.get("d") === "turbo") openTurbo(() => openMap(), "🌌 Trama");
  else if (params.get("d")) openDaily("daily", () => openMap(), "🌌 Trama");
  else if (params.get("m")) openMission(params.get("m")!);
  else if (params.get("w")) openWorld(Number(params.get("w")));
  else if (params.get("o")) openWorkshop(Number(params.get("o")) || 0);
  else openMap();
}
void start();

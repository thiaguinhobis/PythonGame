// Cena 3D da missão: uma ilha flutuante no espaço, montada a partir do JSON da cena,
// e a animação da fila de ações que o Python devolve.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import type { Action, Scene } from "../python/types";
import {
  CourierModel, makeBelt, makeCactus, makeCistern, makeCounter, makeCrop, makeCrystal, makeCrystalRock, makeDome, makeGrass,
  makeMill, makeNpc, NPC_LOOKS, makeBench, makeStall, makeBoard, makeTerminal, makeLockedCrate, makeMonster, makeRobot, makeCoral, makeKelp, makeBubble, makeStormPole, makeTorch, makeDoor, makeTelescope, makeScrollShelf, makeDeskLamp, makeFruit, makeTree, makeMark, makeVault, makePackage, makePip, makePlant, makePortal, makePump, makeShip, paintShip, makeSprinkler,
  PALETTE, rng, rockGeometry, THEMES, type Appearance,
} from "./models";
import { addSpaceBackdrop, Stage } from "./space";

const FACING_ANGLE: Record<string, number> = { south: 0, east: Math.PI / 2, north: Math.PI, west: -Math.PI / 2 };
const STEP_MS = 320;
const BELT_TOP = 0.29;

export interface SceneOptions { lowPower: boolean; reducedMotion: boolean }

export class GameScene {
  private stage: Stage;
  private controls: OrbitControls;
  private root = new THREE.Group();        // tudo que muda ao trocar de cena
  private courier = new CourierModel();
  private pip = makePip();
  private ship: THREE.Group | null = null;
  private sun: THREE.DirectionalLight;
  private hemi = new THREE.HemisphereLight(0xb9c6ff, 0x4a2a3a, 1.1);
  private packages = new Map<string, THREE.Group>();
  private counters = new Map<string, THREE.Group>();
  private machines = new Map<string, THREE.Object3D[]>();  // world.activate("id") → objetos que reagem
  private robot: THREE.Group | null = null;                 // R-07 (Mundo 3)
  private fruits = new Map<string, THREE.Group>();          // "x,z" → fruto
  private vault: THREE.Group | null = null;
  private followRobot = false;
  private data: Scene | null = null;
  private offset = new THREE.Vector2();
  private particles: { mesh: THREE.Mesh; vel: THREE.Vector3; life: number }[] = [];
  private bubble: HTMLDivElement;
  private nameTag: HTMLDivElement;
  private waveUntil = 0;
  private bubbleUntil = 0;
  private flash: HTMLDivElement;
  private follow = false;
  private gridSize: [number, number] | null = null;
  private framedVisible = false;   // já enquadrou com a cena visível (tamanho real)?
  speed = 1;
  private shipLift = 0; // altura extra da nave durante a chegada

  constructor(private container: HTMLElement, private opts: SceneOptions) {
    this.stage = new Stage(container, { lowPower: opts.lowPower });
    const { scene, camera, renderer } = this.stage;
    renderer.domElement.setAttribute("aria-label", "Cena 3D da missão");

    this.controls = new OrbitControls(camera, renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.maxPolarAngle = Math.PI * 0.48;
    this.controls.minDistance = 3;
    this.controls.maxDistance = 30;

    // luz: céu frio + chão quente, sol com sombra e um contorno roxo por trás
    scene.add(this.hemi);
    this.sun = new THREE.DirectionalLight(0xfff1dc, 2.0);
    this.sun.position.set(6, 12, 7);
    this.sun.castShadow = !opts.lowPower;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.bias = -0.0005;
    this.sun.shadow.normalBias = 0.02;
    const rim = new THREE.DirectionalLight(0xb06bff, 1.4);
    rim.position.set(-8, 4, -10);
    scene.add(this.sun, this.sun.target, rim, this.root);
    const animateBackdrop = addSpaceBackdrop(scene, opts.lowPower);

    // balão de fala e flash de erro são HTML por cima do canvas
    this.bubble = document.createElement("div");
    this.bubble.className = "speech-bubble";
    this.flash = document.createElement("div");
    this.flash.className = "scene-flash";
    this.nameTag = document.createElement("div");
    this.nameTag.className = "name-tag";
    this.nameTag.style.display = "none";
    container.append(this.bubble, this.flash, this.nameTag);

    this.stage.onResize = () => {
      // a aba da cena estava escondida (tamanho 0) quando a cena carregou: enquadra agora
      if (!this.framedVisible && this.container.clientWidth > 0 && this.gridSize) {
        this.frameCamera(...this.gridSize);
        if (this.explore) this.frameExplore();
      }
      this.applyInset();
    };
    this.stage.onUpdate((dt, time) => {
      animateBackdrop(dt);
      this.animate(dt, time);
    });
  }

  // ---------- montar a cena ----------
  load(data: Scene) {
    this.data = data;
    this.root.clear();
    this.packages.clear();
    this.counters.clear();
    const depth = data.map.length;
    const width = Math.max(...data.map.map((r) => r.length));
    this.offset.set((width - 1) / 2, (depth - 1) / 2);
    const cell = (x: number, z: number) => data.map[z]?.[x] ?? "~";
    const solid = (x: number, z: number) => cell(x, z) !== "~";
    const rand = rng(data.id.length * 97 + width * 13 + depth);
    const theme = THEMES[data.theme ?? "station"] ?? THEMES.station;

    // 1. ladrilhos do piso (um InstancedMesh só: rápido no celular)
    const tiles: [number, number][] = [];
    for (let z = 0; z < depth; z++) for (let x = 0; x < width; x++) if (solid(x, z)) tiles.push([x, z]);
    const tileMesh = new THREE.InstancedMesh(new RoundedBoxGeometry(0.95, 0.12, 0.95, 2, 0.04),
      new THREE.MeshStandardMaterial({ roughness: 0.62 }), tiles.length);
    const m = new THREE.Matrix4();
    const c = new THREE.Color();
    tiles.forEach(([x, z], i) => {
      m.makeTranslation(this.wx(x), -0.06, this.wz(z));
      tileMesh.setMatrixAt(i, m);
      tileMesh.setColorAt(i, c.set((x + z) % 2 ? theme.deckA : theme.deckB).offsetHSL(0, 0, (rand() - 0.5) * 0.03));
    });
    tileMesh.receiveShadow = true;
    this.root.add(tileMesh);

    // 2. a ilha: laje da borda + pedras penduradas embaixo (mais fundas no meio)
    const edgeDist = (x: number, z: number) => {
      let d = 0;
      while (d < 4 && solid(x - d - 1, z) && solid(x + d + 1, z) && solid(x, z - d - 1) && solid(x, z + d + 1)) d++;
      return d;
    };
    const slabs: THREE.Matrix4[] = [];
    const rocks: THREE.Matrix4[] = [];
    const rims: { x: number; z: number; dx: number; dz: number }[] = [];
    const q = new THREE.Quaternion();
    for (const [x, z] of tiles) {
      slabs.push(new THREE.Matrix4().makeTranslation(this.wx(x), -0.24, this.wz(z)));
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        if (!solid(x + dx, z + dz)) {
          slabs.push(new THREE.Matrix4().compose(new THREE.Vector3(this.wx(x) + dx * 0.32, -0.26, this.wz(z) + dz * 0.32), q.identity(),
            new THREE.Vector3(dx ? 0.42 : 1.02, 0.9, dz ? 0.42 : 1.02)));
          rims.push({ x, z, dx, dz });
        }
      }
      const d = edgeDist(x, z);
      const s = 0.7 + d * 0.15 + rand() * 0.3;
      rocks.push(new THREE.Matrix4().compose(
        new THREE.Vector3(this.wx(x) + (rand() - 0.5) * 0.3, -0.6 - d * 0.5 - rand() * 0.3, this.wz(z) + (rand() - 0.5) * 0.3),
        q.setFromEuler(new THREE.Euler(rand() * 3, rand() * 3, rand() * 3)), new THREE.Vector3(s, s * (1.3 + d * 0.5), s)));
    }
    const slabMesh = new THREE.InstancedMesh(new RoundedBoxGeometry(1.02, 0.36, 1.02, 2, 0.08),
      new THREE.MeshStandardMaterial({ color: theme.rim, roughness: 0.7 }), slabs.length);
    slabs.forEach((mm, i) => slabMesh.setMatrixAt(i, mm));
    slabMesh.receiveShadow = true;
    slabMesh.castShadow = true;
    const rockMesh = new THREE.InstancedMesh(rockGeometry(0.6, 1, 0.4, 21),
      new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, flatShading: true }), rocks.length);
    rocks.forEach((mm, i) => {
      rockMesh.setMatrixAt(i, mm);
      rockMesh.setColorAt(i, c.set(i % 3 ? theme.rock : theme.rockDark));
    });
    this.root.add(slabMesh, rockMesh);

    // 3. enfeites na borda: cristais e plantinhas alienígenas
    rims.forEach((r, i) => {
      if (rand() > 0.33) return;
      const deco = theme.deco === "desert" ? (rand() > 0.5 ? makeCactus(i + 3) : makeCrystal(i + 5))
        : theme.deco === "meadow" ? makeGrass(i + 7) : theme.deco === "forest" ? (rand() > 0.6 ? makeTree(i + 11) : makePlant(i + 7))
        : theme.deco === "ocean" ? (rand() > 0.5 ? makeCoral(i + 3) : makeKelp(i + 5))
        : theme.deco === "storm" ? (rand() > 0.6 ? makeStormPole(i + 3) : makeCrystal(i + 5))
        : theme.deco === "castle" ? (rand() > 0.55 ? makeTorch() : makeCrystal(i + 5))
        : theme.deco === "observatory" ? (rand() > 0.6 ? makeTelescope() : makeCrystal(i + 9))
        : theme.deco === "desk" ? (rand() > 0.7 ? makeDeskLamp() : makePlant(i + 7))
        : rand() > 0.5 ? makeCrystal(i + 3) : makePlant(i + 7);
      const along = (rand() - 0.5) * 0.4;
      deco.position.set(this.wx(r.x) + r.dx * 0.43 + (r.dz ? along : 0), -0.06, this.wz(r.z) + r.dz * 0.43 + (r.dx ? along : 0));
      deco.rotation.y = rand() * 6;
      this.root.add(deco);
    });

    // Nym: bolhas subindo da ilha
    if (theme.deco === "ocean") for (let i = 0; i < 16; i++) {
      const [x, z] = tiles[Math.floor(rand() * tiles.length)];
      const b = makeBubble(i + 1);
      b.position.set(this.wx(x) + (rand() - 0.5) * 0.8, rand() * 3, this.wz(z) + (rand() - 0.5) * 0.8);
      this.root.add(b);
    }

    // 4. terreno que bloqueia: pedras com cristais (#) e esteiras (=)
    for (let z = 0; z < depth; z++) for (let x = 0; x < width; x++) {
      const ch = cell(x, z);
      const obj = ch === "#" ? makeCrystalRock(x * 31 + z * 7 + 1) : ch === "=" ? makeBelt() : null;
      if (obj) { obj.position.set(this.wx(x), 0, this.wz(z)); this.root.add(obj); }
    }

    // 5. pacotes, balcões e decoração
    for (const o of data.objects) {
      const [x, z] = o.at;
      if (o.type === "package") {
        const p = makePackage();
        p.position.set(this.wx(x), cell(x, z) === "=" ? BELT_TOP : 0, this.wz(z));
        this.packages.set(o.id, p);
        this.root.add(p);
      } else if (o.type === "counter") {
        const ct = makeCounter();
        ct.position.set(this.wx(x), 0, this.wz(z));
        this.counters.set(o.id, ct);
        this.root.add(ct);
      }
    }
    // Miral: frutos nas copas "F", o robô R-07 e o cofre
    this.fruits.clear();
    const FRUIT_COLOR: Record<string, number> = { A: 0x5b8cff, G: 0x9b5bff, P: 0xff7ab8 };
    for (let z = 0; z < depth; z++) for (let x = 0; x < width; x++) if ("FAGP".includes(cell(x, z))) {
      const f = makeFruit(x * 7 + z * 3 + 1, FRUIT_COLOR[cell(x, z)]);
      f.position.set(this.wx(x), 0, this.wz(z));
      this.fruits.set(`${x},${z}`, f);
      this.root.add(f);
    }
    this.robot = null;
    if (data.robot) {
      this.robot = makeRobot();
      this.robot.position.set(this.wx(data.robot.at[0]), 0.15 + data.robot.at[1], this.wz(data.robot.at[2]));
      this.root.add(this.robot);
    }
    this.vault = null;
    this.ship = null;
    this.machines.clear();
    for (const [i, d] of (data.decor ?? []).entries()) {
      let obj: THREE.Object3D | null = null;
      if (d.type === "portal") obj = makePortal();
      else if (d.type === "cistern") obj = makeCistern(d.level ?? 0.6);
      else if (d.type === "dome") obj = makeDome(d.at[0] * 7 + d.at[1]);
      else if (d.type === "mill") obj = makeMill();
      else if (d.type === "pump") obj = makePump();
      else if (d.type === "sprinkler") obj = makeSprinkler();
      else if (d.type === "crop") obj = makeCrop(d.kind ?? "milho");
      else if (d.type === "crates") obj = makeCrystalRock(d.at[0] * 5 + d.at[1]);
      else if (d.type === "tree") obj = makeTree(d.at[0] * 13 + d.at[1] * 5 + 2);
      else if (d.type === "vault") obj = this.vault = makeVault();
      else if (d.type === "coral") obj = makeCoral(d.at[0] * 7 + d.at[1] * 3 + 1);
      else if (d.type === "kelp") obj = makeKelp(d.at[0] * 5 + d.at[1] + 2);
      else if (d.type === "pole") obj = makeStormPole(d.at[0] * 3 + d.at[1] + 1);
      else if (d.type === "torch") obj = makeTorch();
      else if (d.type === "door") obj = makeDoor();
      else if (d.type === "telescope") obj = makeTelescope();
      else if (d.type === "shelf") obj = makeScrollShelf(i);
      else if (d.type === "lamp") obj = makeDeskLamp();
      else if (d.type === "npc") obj = makeNpc(NPC_LOOKS[d.kind ?? "bento"] ?? NPC_LOOKS.bento);
      else if (d.type === "bench") obj = makeBench();
      else if (d.type === "stall") obj = makeStall();
      else if (d.type === "board") obj = makeBoard();
      else if (d.type === "terminal") obj = makeTerminal();
      else if (d.type === "crate-locked") obj = makeLockedCrate();
      else if (d.type === "ship") { obj = this.ship = makeShip(); obj.scale.setScalar(1.3); obj.rotation.y = -0.5; paintShip(obj, this.shipColor); }
      if (obj) {
        obj.position.set(this.wx(d.at[0]), d.type === "ship" ? 0.4 : 0, this.wz(d.at[1]));
        if (d.rot) obj.rotation.y = d.rot;
        this.root.add(obj);
        for (const id of d.machines ?? []) this.machines.set(id, [...(this.machines.get(id) ?? []), obj]);
      }
    }

    this.root.add(this.courier.group, this.pip);
    this.placeCourier(data.start.at[0], data.start.at[1], data.start.facing);
    // sombra só onde precisa (fica mais nítida)
    const half = Math.max(width, depth) / 2 + 2;
    Object.assign(this.sun.shadow.camera, { left: -half, right: half, top: half, bottom: -half, near: 1, far: 40 });
    this.sun.shadow.camera.updateProjectionMatrix();
    // a decoração (como a nave) pode ficar fora da grade: o enquadramento inclui tudo
    const xs = [0, width - 1, ...(data.decor ?? []).map((d) => d.at[0])];
    const zs = [0, depth - 1, ...(data.decor ?? []).map((d) => d.at[1])];
    this.bounds = { minX: Math.min(...xs), maxX: Math.max(...xs), minZ: Math.min(...zs), maxZ: Math.max(...zs) };
    this.gridSize = [width, depth];
    this.frameCamera(width, depth);
  }

  private bounds = { minX: 0, maxX: 0, minZ: 0, maxZ: 0 };

  /** Volta tudo para o estado inicial da cena (mantendo a câmera onde está). */
  reset() {
    this.courier.hands.clear();
    this.courier.group.rotation.x = 0;
    if (this.data) {
      const cam = this.stage.camera.position.clone();
      const target = this.controls.target.clone();
      this.load(this.data);
      this.stage.camera.position.copy(cam);
      this.controls.target.copy(target);
    }
    this.hideBubble();
  }

  setAppearance(a: Partial<Appearance>) {
    this.courier.setAppearance(a);
  }

  /** Foto da cena (Oficina do Pardal): PNG em data URL. */
  snapshot(): string {
    const { renderer, scene, camera } = this.stage;
    renderer.render(scene, camera);
    return renderer.domElement.toDataURL("image/png");
  }

  /** Cor da nave Pardal (pardal.color); vale também quando a cena recarrega. */
  shipColor: string | null = null;
  setShipColor(color: string | null) {
    this.shipColor = color;
    if (this.ship) paintShip(this.ship, color);
  }

  private wx(x: number) { return x - this.offset.x; }
  private wz(z: number) { return z - this.offset.y; }

  private placeCourier(x: number, z: number, facing: string) {
    this.courier.group.position.set(this.wx(x), 0, this.wz(z));
    this.courier.group.rotation.y = FACING_ANGLE[facing] ?? 0;
    this.courier.rest();
  }

  private viewInset = 0;
  /** 🎮 Modo jogo no celular: uma gaveta cobre a parte de baixo da tela (fração 0..1).
   *  A imagem sobe e encolhe um pouco para a ilha caber no pedaço que sobra, sem mexer na câmera de verdade. */
  setViewInset(bottom: number) {
    const v = Math.min(Math.max(bottom, 0), 0.8);
    if (Math.abs(v - this.viewInset) < 0.01) return;
    this.viewInset = v;
    this.applyInset();
  }

  private applyInset() {
    const cam = this.stage.camera;
    const w = this.container.clientWidth, h = this.container.clientHeight;
    if (!this.viewInset || !w || !h) {
      cam.clearViewOffset();
      cam.zoom = 1;
    } else {
      cam.setViewOffset(w, h, 0, (h * this.viewInset) / 2, w, h);
      cam.zoom = Math.min(1, (1 - this.viewInset) * 1.5);
    }
    cam.updateProjectionMatrix();
  }

  /** Põe a câmera longe o bastante para a ilha inteira caber na tela (em pé ou deitada). */
  private frameCamera(width: number, depth: number) {
    const cam = this.stage.camera;
    const aspect = Math.max(this.container.clientWidth, 1) / Math.max(this.container.clientHeight, 1);
    const vHalf = THREE.MathUtils.degToRad(cam.fov / 2);
    const hHalf = Math.atan(Math.tan(vHalf) * aspect);
    const b = this.bounds;
    const spanW = Math.max(width, b.maxX - b.minX + 1) + 1.5;
    const spanD = Math.max(depth, b.maxZ - b.minZ + 1) + 3.5;
    const cx = this.wx((b.minX + b.maxX) / 2), cz = this.wz((b.minZ + b.maxZ) / 2);
    const dist = Math.max(spanW / 2 / Math.tan(hHalf), spanD / 2 / Math.tan(vHalf)) * 1.02;
    cam.position.set(cx + dist * 0.18, dist * 0.6, cz + dist * 0.8);
    this.controls.target.set(cx, -0.5, cz);
    this.controls.update();
    this.framedVisible = this.container.clientWidth > 0;
    this.wide = { pos: cam.position.clone(), target: this.controls.target.clone() };
  }

  // ---------- animação das ações ----------
  private tween(ms: number, fn: (t: number) => void): Promise<void> {
    const dur = this.opts.reducedMotion ? 0 : ms / this.speed;
    if (dur <= 0) { fn(1); return Promise.resolve(); }
    return new Promise((resolve) => {
      const t0 = performance.now();
      const tick = () => {
        const t = Math.min(1, (performance.now() - t0) / dur);
        fn(t);
        if (t < 1) requestAnimationFrame(tick);
        else resolve();
      };
      requestAnimationFrame(tick);
    });
  }

  /** Anima uma ação. instant=true só aplica o resultado (usado no passo a passo para trás). */
  async perform(a: Action, instant = false) {
    const g = this.courier.group;
    const run = instant
      ? (fn: (t: number) => void) => { fn(1); return Promise.resolve(); }
      : (fn: (t: number) => void, ms = STEP_MS) => this.tween(ms, fn);
    switch (a.type) {
      case "walk": {
        const from = g.position.clone();
        const to = new THREE.Vector3(this.wx(a.to[0]), 0, this.wz(a.to[2]));
        await run((t) => { g.position.lerpVectors(from, to, ease(t)); this.courier.stride(t); });
        this.courier.rest();
        break;
      }
      case "turn": {
        const r0 = g.rotation.y;
        let r1 = FACING_ANGLE[a.to];
        while (r1 - r0 > Math.PI) r1 -= Math.PI * 2;
        while (r1 - r0 < -Math.PI) r1 += Math.PI * 2;
        await run((t) => { g.rotation.y = r0 + (r1 - r0) * ease(t); }, 220);
        break;
      }
      case "jump": {
        const from = g.position.clone();
        const to = new THREE.Vector3(this.wx(a.to[0]), 0, this.wz(a.to[2]));
        if (!instant) this.courier.thrust(true);
        await run((t) => { g.position.lerpVectors(from, to, t); g.position.y = Math.sin(t * Math.PI) * 0.9; }, 560);
        this.courier.thrust(false);
        break;
      }
      case "bump": {
        if (instant) break;
        const from = g.position.clone();
        const dir = new THREE.Vector3(this.wx(a.to[0]) - from.x, 0, this.wz(a.to[2]) - from.z).multiplyScalar(0.3);
        await run((t) => { g.position.copy(from).addScaledVector(dir, Math.sin(t * Math.PI)); }, 300);
        this.doFlash();
        break;
      }
      case "fall": {
        const from = g.position.clone();
        const to = new THREE.Vector3(this.wx(a.to[0]), -4, this.wz(a.to[2]));
        await run((t) => { g.position.lerpVectors(from, to, t * t); g.rotation.x = t * 1.5; }, 700);
        this.doFlash();
        break;
      }
      case "fumble": {
        if (instant) break;
        const r0 = g.rotation.y;
        await run((t) => { g.rotation.y = r0 + Math.sin(t * Math.PI * 4) * 0.25; }, 400);
        g.rotation.y = r0;
        break;
      }
      case "pick_up": {
        const p = a.package ? this.packages.get(a.package) : undefined;
        if (!p) break;
        const start = p.getWorldPosition(new THREE.Vector3());
        const n = this.courier.hands.children.length;
        await run((t) => {
          const end = this.courier.hands.localToWorld(new THREE.Vector3(0, n * 0.35, 0));
          p.position.copy(this.root.worldToLocal(start.clone().lerp(end, ease(t))));
          p.position.y += Math.sin(t * Math.PI) * 0.4;
        }, 380);
        this.courier.hands.attach(p);
        p.position.set(0, n * 0.35 - 0.1, 0);
        p.rotation.set(0, 0, 0);
        break;
      }
      case "deliver": {
        const p = a.package ? this.packages.get(a.package) : undefined;
        const counter = a.to ? this.counters.get(a.to) : undefined;
        if (!p) break;
        this.root.attach(p);
        const start = p.position.clone();
        const end = counter ? counter.position.clone().setY(counter.userData.dropY ?? 0.66) : start.clone();
        await run((t) => { p.position.lerpVectors(start, end, ease(t)); p.position.y += Math.sin(t * Math.PI) * 0.5; }, 420);
        if (!instant) this.confetti(this.root.localToWorld(end.clone()));
        break;
      }
      case "activate": {
        this.activateMachine(a.machine ?? "");
        await run(() => {}, 500);
        break;
      }
      case "set": {
        // Mundo Programável: atributo ao vivo (thiago.uniform_color = "red", pardal.color = "blue"...)
        if (a.obj === "player" && a.look) {
          this.courier.setAppearance({ [a.look]: a.value } as Partial<Appearance>);
          if (!instant) { this.wave(); this.showBubble(`✨ ${a.attr} = ${typeof a.value === "string" ? `"${a.value}"` : a.value === true ? "True" : a.value === false ? "False" : a.value}`); }
        } else if (a.obj === "pardal" && a.attr === "color") {
          this.setShipColor(String(a.value));
          if (!instant) this.showBubble(`🚀 nave ${a.value}!`);
        } else if (a.obj === "pardal" && a.attr === "name") {
          if (!instant) this.showBubble(`🚀 A nave agora se chama ${a.value}`);
        }
        if (!instant) await run(() => {}, 500);
        break;
      }
      case "say": {
        if (!instant) this.showBubble(a.text ?? "");
        await run(() => {}, 700);
        break;
      }
      case "robot_move": {
        const r = this.robot;
        if (!r) break;
        const from = r.position.clone();
        const to = new THREE.Vector3(this.wx(a.to[0]), 0.15 + a.to[1], this.wz(a.to[2]));
        this.followRobot = true;
        await run((t) => { r.position.lerpVectors(from, to, ease(t)); }, 260);
        break;
      }
      case "collect": {
        const r = this.robot;
        const f = a.at ? this.fruits.get(`${a.at[0]},${a.at[1]}`) : undefined;
        if (!a.ok || !r || !f) {
          if (r && !instant) { const r0 = r.rotation.y; await run((t) => { r.rotation.y = r0 + Math.sin(t * Math.PI * 4) * 0.3; }, 300); r.rotation.y = r0; }
          break;
        }
        const start = f.position.clone();
        await run((t) => {
          f.position.lerpVectors(start, r.position.clone().setY(r.position.y + 0.3), ease(t));
          f.scale.setScalar(1 - t * 0.7);
        }, 320);
        f.visible = false;
        break;
      }
      case "mark": {
        if (!a.at) break;
        const mk = makeMark();
        mk.position.x = this.wx(a.at[0]);
        mk.position.z = this.wz(a.at[1]);
        this.root.add(mk);
        await run((t) => { mk.scale.setScalar(0.3 + t * 0.7); }, 160);
        break;
      }
      case "read": {
        if (!instant) this.showBubble(`📡 ${a.value === null || a.value === undefined ? "None" : String(a.value)}`);
        await run(() => {}, 360);
        break;
      }
      case "guess": {
        if (!instant) this.showBubble(`🔐 ${a.n} → ${a.answer === "correct" ? "✅ abriu!" : a.answer === "higher" ? "⬆️ maior" : "⬇️ menor"}`);
        const dial = this.vault?.getObjectByName("vault-dial");
        await run((t) => { if (dial) dial.rotation.y = t * Math.PI * 2; }, 420);
        if (a.answer === "correct") {
          const light = this.vault?.getObjectByName("vault-light") as THREE.Mesh | undefined;
          if (light) { const m = light.material as THREE.MeshStandardMaterial; m.color.set(0x4cff7a); m.emissive.set(0x4cff7a); }
          if (!instant && this.vault) this.confetti(this.vault.getWorldPosition(new THREE.Vector3()).setY(1));
        }
        break;
      }
      default:
        break;
    }
  }

  /** Toca a fila de ações. onAction é chamado antes de cada uma (para acender a linha). */
  async play(actions: Action[], onAction?: (i: number, a: Action) => void, signal?: { cancelled: boolean }) {
    this.follow = true;
    this.followRobot = false;
    for (let i = 0; i < actions.length; i++) {
      if (signal?.cancelled) break;
      onAction?.(i, actions[i]);
      await this.perform(actions[i]);
    }
    this.follow = false;
  }

  /** Reaplica as n primeiras ações de uma vez (passo a passo para trás). */
  async applyInstant(actions: Action[], n: number) {
    this.reset();
    for (let i = 0; i < n; i++) await this.perform(actions[i], true);
  }

  /** world.activate("id"): moinho muda de velocidade, bomba acende, aspersores espirram, canteiro fica verde. */
  private activateMachine(id: string) {
    const MILL: Record<string, number> = { mill_slow: 1.5, mill_fast: 9, mill_lock: 0 };
    for (const obj of this.machines.get(id) ?? []) {
      if (obj.getObjectByName("mill-blades")) obj.userData.spin = MILL[id] ?? 3;
      const light = obj.getObjectByName("pump-light") as THREE.Mesh | undefined;
      if (light) { const m = light.material as THREE.MeshStandardMaterial; m.color.set(0x4cff7a); m.emissive.set(0x4cff7a); }
      const spray = obj.getObjectByName("spray");
      if (spray) spray.visible = true;
      const crop = obj.userData.cropMat as THREE.MeshStandardMaterial | undefined;
      if (crop) { crop.color.set(0x3fcf5a); crop.emissive.set(0x1f6f2a); crop.emissiveIntensity = 0.5; }
    }
  }

  private confetti(at: THREE.Vector3) {
    const colors = [PALETTE.orange, PALETTE.cyan, PALETTE.yellow, PALETTE.magenta, 0xffffff];
    const geo = new THREE.BoxGeometry(0.06, 0.06, 0.012);
    for (let i = 0; i < (this.stage.lowPower ? 24 : 60); i++) {
      const color = colors[i % colors.length];
      const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 1.2 }));
      mesh.position.copy(at).setY(at.y + 0.4);
      const vel = new THREE.Vector3((Math.random() - 0.5) * 3, 2.5 + Math.random() * 2.5, (Math.random() - 0.5) * 3);
      this.stage.scene.add(mesh);
      this.particles.push({ mesh, vel, life: 1.6 });
    }
  }

  private doFlash() {
    this.flash.classList.remove("on");
    void this.flash.offsetWidth;
    this.flash.classList.add("on");
  }

  private showBubble(text: string) {
    this.bubble.textContent = text;
    this.bubble.style.display = "block";
    this.bubbleUntil = performance.now() + 2200 / this.speed;
  }

  hideBubble() {
    this.bubble.style.display = "none";
  }

  // ---------- animações contínuas (a cada quadro) ----------
  private animate(dt: number, time: number) {
    const cam = this.stage.camera;
    this.courier.update(time);
    const cp = this.courier.group.position;
    // Pip flutua perto do entregador
    this.pip.position.lerp(new THREE.Vector3(cp.x + 0.6, 1.55 + Math.sin(time * 2.2) * 0.08, cp.z + 0.35), 0.06);
    this.pip.lookAt(cam.position);
    // a nave paira e os motores tremulam
    if (this.ship) {
      this.ship.position.y = 0.4 + this.shipLift + Math.sin(time * 1.4) * 0.12;
      this.ship.rotation.z = Math.sin(time * 1.1) * 0.05;
    }
    this.root.traverse((o) => {
      if (o.name === "belt-arrows") o.children.forEach((a) => { a.position.x = ((a.position.x + 0.5 + dt * 0.5) % 1) - 0.5; });
      else if (o.name === "portal-beam") o.scale.set(1 + Math.sin(time * 3) * 0.04, 1, 1 + Math.sin(time * 3) * 0.04);
      else if (o.name === "ship-fire") o.scale.y = 0.8 + Math.random() * 0.4;
      else if (o.name === "mill-blades") o.rotation.z -= dt * (o.parent?.userData.spin ?? 0);
      else if (o.name === "spray" && o.visible) o.children.forEach((d, i) => {
        const t = (time * 1.6 + i * 0.1) % 1;
        const a = d.userData.a + time * 0.5;
        d.position.set(Math.cos(a) * t * 0.5, Math.sin(t * Math.PI) * 0.35, Math.sin(a) * t * 0.5);
      });
      else if (o.name === "kelp") o.rotation.z = Math.sin(time * 1.3 + o.id) * 0.25;
      else if (o.name === "bubble") {
        o.position.y += dt * (0.35 + (o.id % 5) * 0.06);
        if (o.position.y > 3) o.position.y = 0;
      }
      else if (o.name === "storm-bulb") o.visible = Math.sin(time * 7 + o.id) > -0.85;
      else if (o.name === "flame") o.scale.set(1, 0.85 + Math.random() * 0.3, 1);
      else if (o.name === "door-eye") o.scale.y = (time + o.id * 0.37) % 4 < 0.12 ? 0.1 : 1;
      else if (o.name === "telescope-head") o.rotation.y = Math.sin(time * 0.25 + o.id) * 0.9;
      else if (o.name === "lamp-bulb") o.scale.setScalar(0.92 + Math.sin(time * 2 + o.id) * 0.08);
      else if (o.name === "holo") ((o as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = 0.28 + Math.sin(time * 5) * 0.06;
      else if (o.name === "terminal-screen" || o.name === "crate-lock") o.scale.setScalar(0.94 + Math.sin(time * 3 + o.id) * 0.06);
    });
    if (this.robot) {
      const prop = this.robot.getObjectByName("robot-prop");
      if (prop) prop.rotation.y += dt * 18;
    }
    if (this.explore) this.stepExplore(dt);
    this.animateMonster(dt, time);
    this.updateLabels();
    if (this.explore && !this.shot) {
      // câmera em terceira pessoa: alvo e câmera andam juntos atrás do entregador (o jogador ainda pode girar e dar zoom)
      const delta = new THREE.Vector3(cp.x, 0.3, cp.z).sub(this.controls.target).multiplyScalar(Math.min(1, dt * 6));
      this.controls.target.add(delta);
      cam.position.add(delta);
    }
    if (this.shot) this.stepShot(dt);
    if (this.follow && this.followRobot && this.robot) {
      const rp = this.robot.position;
      this.controls.target.lerp(new THREE.Vector3(rp.x, Math.max(-0.3, rp.y - 0.8), rp.z), 0.08);
    } else if (this.follow) this.controls.target.lerp(new THREE.Vector3(cp.x, -0.3, cp.z), 0.08);
    for (const p of this.particles) {
      p.vel.y -= 6 * dt;
      p.mesh.position.addScaledVector(p.vel, dt);
      p.mesh.rotation.x += dt * 8;
      p.life -= dt;
    }
    for (const p of this.particles.filter((q) => q.life <= 0)) this.stage.scene.remove(p.mesh);
    this.particles = this.particles.filter((p) => p.life > 0);
    if (performance.now() < this.waveUntil) this.courier.waveArm(time);
    if (this.nameTag.style.display === "block") {
      const v = this.courier.group.getWorldPosition(new THREE.Vector3()).setY(2.05 * this.courier.heightScale).project(cam);
      this.nameTag.style.left = `${(v.x * 0.5 + 0.5) * this.container.clientWidth}px`;
      this.nameTag.style.top = `${(-v.y * 0.5 + 0.5) * this.container.clientHeight}px`;
    }
    if (this.bubble.style.display === "block") {
      if (performance.now() > this.bubbleUntil) this.hideBubble();
      else {
        const v = this.courier.group.getWorldPosition(new THREE.Vector3()).setY(1.75).project(cam);
        this.bubble.style.left = `${(v.x * 0.5 + 0.5) * this.container.clientWidth}px`;
        // com o crachá flutuando, o balão sobe para não ficar escondido atrás dele
        const lift = this.nameTag.style.display === "block" ? this.nameTag.offsetHeight + 6 : 0;
        this.bubble.style.top = `${(-v.y * 0.5 + 0.5) * this.container.clientHeight - lift}px`;
      }
    }
    this.controls.update();
  }

  /** Crachá: nome flutuando sobre o entregador (null esconde). */
  setNameTag(text: string | null) {
    this.nameTag.textContent = text ? `🪪 ${text}` : "";
    this.nameTag.style.display = text ? "block" : "none";
  }

  /** O entregador acena (crachá novo). */
  wave() {
    this.waveUntil = performance.now() + 1600;
  }

  /** Confete em cima do entregador (missão entregue). */
  celebrate() {
    this.confetti(this.courier.group.getWorldPosition(new THREE.Vector3()).setY(1.2));
    this.wave();
  }

  /** Chegada ao planeta: a nave desce do céu e o entregador pula para a posição inicial. */
  async playArrival() {
    if (!this.ship || this.opts.reducedMotion) return;
    const g = this.courier.group;
    const start = g.position.clone();
    const door = this.ship.position.clone().setY(0.2);
    g.visible = false;
    await this.tween(1300, (t) => { this.shipLift = (1 - ease(t)) * 9; });
    this.shipLift = 0;
    g.visible = true;
    this.courier.thrust(true);
    await this.tween(650, (t) => {
      g.position.lerpVectors(door, start, t);
      g.position.y = Math.sin(t * Math.PI) * 1.1;
    });
    this.courier.thrust(false);
    g.position.copy(start);
    this.showBubble("Cheguei! 📦");
  }

  // ---------- 🎮 exploração: andar livre pelo hub (toque no chão, WASD ou joystick) ----------
  private explore: {
    blocked: (x: number, z: number) => boolean;
    path: THREE.Vector3[];
    input: THREE.Vector2;
    phase: number;
    moving: boolean;
    arrive: ((ok: boolean) => void) | null;
    onTick?: (x: number, z: number) => void;
  } | null = null;
  /** Toque/clique num ladrilho (sem arrastar): quem usa decide o que fazer (andar, falar...). */
  onTapTile: ((x: number, z: number) => void) | null = null;

  /** Liga o modo exploração. blocked(x, z) diz quais casas não dá para pisar (fora da ilha, balcões, pedras). */
  enableExplore(blocked: (x: number, z: number) => boolean, onTick?: (x: number, z: number) => void) {
    this.explore = { blocked, path: [], input: new THREE.Vector2(), phase: 0, moving: false, arrive: null, onTick };
    this.controls.enablePan = false;
    this.controls.minDistance = 4;
    this.controls.maxDistance = 16;
    const el = this.stage.renderer.domElement;
    let down: { x: number; y: number; t: number } | null = null;
    el.addEventListener("pointerdown", (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
    el.addEventListener("pointerup", (e) => {
      if (!down) return;
      const tap = Math.hypot(e.clientX - down.x, e.clientY - down.y) < 10 && performance.now() - down.t < 600;
      down = null;
      if (!tap) return;
      const tile = this.tileAt(e.clientX, e.clientY);
      if (tile) this.onTapTile?.(tile[0], tile[1]);
    });
    this.frameExplore();
  }

  /** Câmera de exploração: perto do entregador, um pouco de cima (em pé no celular fica mais longe). */
  private frameExplore() {
    const cp = this.courier.group.position;
    const aspect = Math.max(this.container.clientWidth, 1) / Math.max(this.container.clientHeight, 1);
    const dist = aspect < 0.8 ? 12 : 9;
    this.controls.target.set(cp.x, 0.3, cp.z);
    this.stage.camera.position.set(cp.x + dist * 0.2, dist * 0.68, cp.z + dist * 0.72);
    this.controls.update();
  }

  /** Joystick/WASD: x = direita, y = para a frente (em relação à câmera), de -1 a 1. */
  setMoveInput(x: number, y: number) {
    if (!this.explore) return;
    this.explore.input.set(x, y);
    if (this.explore.input.lengthSq() > 0.01 && this.explore.path.length) this.stopPath(false);
  }

  /** Casa (x, z) da grade onde o entregador está agora (pode ser fracionária no meio do passo). */
  courierCell(): [number, number] {
    const p = this.courier.group.position;
    return [p.x + this.offset.x, p.z + this.offset.y];
  }

  /** Raio do toque até o chão → casa da grade, ou null fora da ilha. */
  tileAt(clientX: number, clientY: number): [number, number] | null {
    const r = this.stage.renderer.domElement.getBoundingClientRect();
    const ndc = new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
    const ray = new THREE.Raycaster();
    ray.setFromCamera(ndc, this.stage.camera);
    const hit = new THREE.Vector3();
    if (!ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hit)) return null;
    const x = Math.round(hit.x + this.offset.x), z = Math.round(hit.z + this.offset.y);
    const map = this.data?.map;
    if (!map || z < 0 || z >= map.length || x < 0 || x >= (map[z]?.length ?? 0) || map[z][x] === "~") return null;
    return [x, z];
  }

  /** Anda sozinho até a casa (x, z) pelo caminho mais curto. Resolve true ao chegar, false se foi interrompido. */
  walkTo(x: number, z: number): Promise<boolean> {
    const e = this.explore;
    if (!e) return Promise.resolve(false);
    this.stopPath(false);
    const [cx, cz] = this.courierCell().map(Math.round) as [number, number];
    const path = this.findPath(cx, cz, x, z);
    if (!path) return Promise.resolve(false);
    e.path = path.map(([px, pz]) => new THREE.Vector3(this.wx(px), 0, this.wz(pz)));
    if (!e.path.length) return Promise.resolve(true);
    return new Promise((res) => { e.arrive = res; });
  }

  private stopPath(ok: boolean) {
    const e = this.explore;
    if (!e) return;
    e.path = [];
    const a = e.arrive;
    e.arrive = null;
    a?.(ok);
  }

  /** Busca em largura na grade (as casas são poucas: rápido até no celular). */
  findPath(sx: number, sz: number, tx: number, tz: number): [number, number][] | null {
    const e = this.explore;
    if (!e || e.blocked(tx, tz)) return null;
    const key = (x: number, z: number) => `${x},${z}`;
    const prev = new Map<string, string | null>([[key(sx, sz), null]]);
    const queue: [number, number][] = [[sx, sz]];
    while (queue.length) {
      const [x, z] = queue.shift()!;
      if (x === tx && z === tz) {
        const out: [number, number][] = [];
        let k: string | null = key(x, z);
        while (k && k !== key(sx, sz)) { const [a, b] = k.split(",").map(Number); out.unshift([a, b]); k = prev.get(k) ?? null; }
        return out;
      }
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx, nz = z + dz;
        if (prev.has(key(nx, nz)) || e.blocked(nx, nz)) continue;
        prev.set(key(nx, nz), key(x, z));
        queue.push([nx, nz]);
      }
    }
    return null;
  }

  /** Vira o entregador para olhar a casa (x, z) (ao falar com alguém). */
  faceCell(x: number, z: number) {
    const g = this.courier.group;
    g.rotation.y = Math.atan2(this.wx(x) - g.position.x, this.wz(z) - g.position.z);
  }

  private lastExplore = 0;
  private stepExplore(frameDt: number) {
    const e = this.explore!;
    // tempo real (não o do quadro, que é limitado): em aparelho lento o passo continua na mesma velocidade
    const now = performance.now();
    const dt = this.lastExplore ? Math.min(0.25, (now - this.lastExplore) / 1000) : frameDt;
    this.lastExplore = now;
    const g = this.courier.group;
    const cam = this.stage.camera;
    const SPEED = 3.4;
    const dir = new THREE.Vector3();
    let free = false;
    if (e.input.lengthSq() > 0.01) {
      const fwd = new THREE.Vector3().subVectors(this.controls.target, cam.position).setY(0).normalize();
      const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0));
      dir.addScaledVector(fwd, e.input.y).addScaledVector(right, e.input.x);
      free = true;
    } else if (e.path.length) {
      const next = e.path[0];
      dir.subVectors(next, g.position).setY(0);
      if (dir.length() < SPEED * dt + 0.02) {
        g.position.set(next.x, 0, next.z);
        e.path.shift();
        if (!e.path.length) this.stopPath(true);
        dir.set(0, 0, 0);
        if (e.path.length) dir.subVectors(e.path[0], g.position).setY(0);
      }
    }
    if (dir.lengthSq() > 1e-6) {
      const mag = free ? Math.min(1, e.input.length()) : 1;
      const step = dir.normalize().multiplyScalar(SPEED * dt * mag);
      const blockedAt = (wx: number, wz: number) => e.blocked(Math.round(wx + this.offset.x), Math.round(wz + this.offset.y));
      // anda eixo por eixo: encostar numa parede escorrega em vez de travar
      const pad = 0.28;
      if (!free || !blockedAt(g.position.x + step.x + Math.sign(step.x) * pad, g.position.z)) g.position.x += step.x;
      if (!free || !blockedAt(g.position.x, g.position.z + step.z + Math.sign(step.z) * pad)) g.position.z += step.z;
      let a = Math.atan2(step.x, step.z) - g.rotation.y;
      while (a > Math.PI) a -= Math.PI * 2;
      while (a < -Math.PI) a += Math.PI * 2;
      g.rotation.y += a * Math.min(1, dt * 12);
      e.phase += dt * 2.4 * mag;
      this.courier.stride(e.phase % 1);
      e.moving = true;
    } else if (e.moving) {
      e.moving = false;
      this.courier.rest();
    }
    e.onTick?.(g.position.x + this.offset.x, g.position.z + this.offset.y);
  }

  // ---------- etiquetas HTML presas a pontos do mundo (❗ dos moradores, nomes, scanner do Pip) ----------
  private labels: { el: HTMLElement; at: () => THREE.Vector3 }[] = [];

  /** Prende um elemento HTML acima da casa (x, z) na altura y. */
  addLabel(el: HTMLElement, x: number, z: number, y = 1.6) {
    const p = new THREE.Vector3(this.wx(x), y, this.wz(z));
    return this.attachLabel(el, () => p);
  }

  /** Prende um elemento HTML acima do entregador (acompanha quando ele anda). */
  addCourierLabel(el: HTMLElement, y = 2.4) {
    return this.attachLabel(el, () => this.courier.group.getWorldPosition(new THREE.Vector3()).setY(y * this.courier.heightScale));
  }

  /** Prende um elemento HTML acima da nave Pardal (se a cena tiver uma). */
  addShipLabel(el: HTMLElement, y = 1.9) {
    return this.attachLabel(el, () => (this.ship ? this.ship.getWorldPosition(new THREE.Vector3()).setY(y) : new THREE.Vector3(0, -99, 0)));
  }

  private attachLabel(el: HTMLElement, at: () => THREE.Vector3) {
    el.classList.add("scene-label");
    this.container.append(el);
    this.labels.push({ el, at });
    return el;
  }

  removeLabel(el: HTMLElement) {
    this.labels = this.labels.filter((l) => l.el !== el);
    el.remove();
  }

  /** Posição (x, z) da nave na grade, ou null. */
  shipCell(): [number, number] | null {
    if (!this.ship) return null;
    return [this.ship.position.x + this.offset.x, this.ship.position.z + this.offset.y];
  }

  private updateLabels() {
    if (!this.labels.length) return;
    const cam = this.stage.camera;
    const w = this.container.clientWidth, hgt = this.container.clientHeight;
    for (const l of this.labels) {
      const v = l.at().clone().project(cam); // clone: project() muda o próprio vetor
      const off = v.z > 1 || Math.abs(v.x) > 1.2 || Math.abs(v.y) > 1.2;
      l.el.style.visibility = off ? "hidden" : "visible";
      l.el.style.left = `${(v.x * 0.5 + 0.5) * w}px`;
      l.el.style.top = `${(-v.y * 0.5 + 0.5) * hgt}px`;
    }
  }

  // ---------- 🎬 câmera cinematográfica (modo jogo): planos que deslizam com interpolação ----------
  private shot: { kind: "wide" | "shoulder" | "action"; pos: THREE.Vector3; target: THREE.Vector3 } | null = null;
  private wide: { pos: THREE.Vector3; target: THREE.Vector3 } | null = null;

  /** wide = a ilha inteira; shoulder = atrás do entregador olhando o objetivo; action = perto, seguindo a ação. */
  setShot(kind: "wide" | "shoulder" | "action") {
    if (this.opts.reducedMotion || !this.data) return;
    const cp = this.courier.group.position.clone();
    if (kind === "wide") {
      if (!this.wide) return;
      this.shot = { kind, pos: this.wide.pos.clone(), target: this.wide.target.clone() };
    } else if (kind === "shoulder") {
      const goal = this.goalPoint();
      const dir = goal.clone().sub(cp).setY(0);
      if (dir.lengthSq() < 0.5) dir.set(0, 0, -1);
      dir.normalize();
      const side = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 1, 0));
      const pos = cp.clone().addScaledVector(dir, -4.3).addScaledVector(side, 1.2).setY(4.3);
      this.shot = { kind, pos, target: cp.clone().lerp(goal, 0.55).setY(0.2) };
    } else {
      const w = this.wide ?? { pos: this.stage.camera.position.clone(), target: this.controls.target.clone() };
      const off = w.pos.clone().sub(w.target).multiplyScalar(0.55);
      this.shot = { kind, pos: cp.clone().add(off), target: cp.clone().setY(0.3) };
    }
  }

  /** Para onde o entregador deveria olhar: o primeiro balcão, pacote ou portal da cena (ou o centro da ilha). */
  private goalPoint() {
    const first = [...this.counters.values()][0] ?? [...this.packages.values()][0];
    if (first) return first.position.clone();
    return new THREE.Vector3(0, 0, 0);
  }

  private stepShot(dt: number) {
    const s = this.shot!;
    const cam = this.stage.camera;
    if (s.kind === "action") {
      // segue o entregador durante a animação
      const cp = this.courier.group.position;
      const w = this.wide ?? { pos: cam.position, target: this.controls.target };
      s.target.set(cp.x, 0.3, cp.z);
      s.pos.copy(s.target).add(w.pos.clone().sub(w.target).multiplyScalar(0.55));
    }
    const k = Math.min(1, dt * 3);
    cam.position.lerp(s.pos, k);
    this.controls.target.lerp(s.target, k);
    if (s.kind !== "action" && cam.position.distanceTo(s.pos) < 0.03 && this.controls.target.distanceTo(s.target) < 0.03) this.shot = null;
  }

  // ---------- 🚨 alerta e 👾 monstros dos erros ----------
  private alertOn = false;
  private monster: THREE.Group | null = null;
  private monsterBorn = 0;

  /** Luz vermelha de alerta (erro no código). */
  alert(on: boolean) {
    if (this.alertOn === on) return;
    this.alertOn = on;
    this.hemi.color.set(on ? 0xff6a6a : 0xb9c6ff);
    this.hemi.groundColor.set(on ? 0x5a1010 : 0x4a2a3a);
    this.sun.color.set(on ? 0xff9a8a : 0xfff1dc);
    this.container.classList.toggle("scene-alert", on);
  }

  /** O monstro do erro aparece ao lado do entregador. */
  showMonster(kind: string) {
    this.removeMonster();
    const m = makeMonster(kind);
    const cp = this.courier.group.position;
    const cam = this.stage.camera;
    const fwd = new THREE.Vector3().subVectors(this.controls.target, cam.position).setY(0).normalize();
    const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0));
    // na frente do entregador (um pouco à esquerda): fica no meio da tela, longe das janelas do canto
    m.position.copy(cp).addScaledVector(fwd, 1.3).addScaledVector(right, -0.55);
    m.userData.baseY = 0;
    m.userData.kind = kind;
    m.scale.setScalar(0.01);
    this.stage.scene.add(m);
    this.monster = m;
    this.monsterBorn = performance.now();
  }

  /** Some com o monstro. defeated = o jogador consertou o código: poeirinha de vitória. */
  hideMonster(defeated = false) {
    if (!this.monster) return;
    if (defeated) this.confetti(this.monster.position.clone().setY(0.5));
    this.removeMonster();
  }

  get monsterKind(): string | null { return (this.monster?.userData.kind as string | undefined) ?? null; }

  private removeMonster() {
    if (this.monster) this.stage.scene.remove(this.monster);
    this.monster = null;
  }

  private animateMonster(dt: number, time: number) {
    const m = this.monster;
    if (!m) return;
    const age = (performance.now() - this.monsterBorn) / 1000;
    const pop = this.opts.reducedMotion ? 1 : Math.min(1, age * 3);
    m.scale.setScalar(pop < 1 ? pop * (1 + Math.sin(pop * Math.PI) * 0.3) : 1);
    m.position.y = Math.abs(Math.sin(time * 3)) * 0.08;
    m.lookAt(this.stage.camera.position.x, m.position.y, this.stage.camera.position.z);
    m.traverse((o) => {
      if (o.name === "monster-spin") o.rotation.y += dt * 2.5;
      else if (o.name === "monster-jaw") o.rotation.x = -0.3 - Math.abs(Math.sin(time * 6)) * 0.5;
    });
  }

  dispose() {
    for (const l of this.labels) l.el.remove();
    this.labels = [];
    this.stage.dispose();
  }
}

function ease(t: number) {
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
}

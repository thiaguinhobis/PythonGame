// Cena 3D (Three.js): monta a grade a partir do JSON da cena e anima a fila de ações.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import type { Action, Scene } from "../python/types";
import { CourierModel, makeBelt, makeCounter, makeCrates, makePackage, makePip, makePortal, PALETTE, type Appearance } from "./models";

const FACING_ANGLE: Record<string, number> = { south: 0, east: Math.PI / 2, north: Math.PI, west: -Math.PI / 2 };
const STEP_MS = 320;

export interface SceneOptions { lowPower: boolean; reducedMotion: boolean }

export class GameScene {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera: THREE.PerspectiveCamera;
  private controls: OrbitControls;
  private root = new THREE.Group();       // tudo que muda ao trocar de cena
  private courier = new CourierModel();
  private pip = makePip();
  private packages = new Map<string, THREE.Group>();
  private counters = new Map<string, THREE.Group>();
  private data: Scene | null = null;
  private offset = new THREE.Vector2();
  private timer = new THREE.Timer();
  private particles: { mesh: THREE.Mesh; vel: THREE.Vector3; life: number }[] = [];
  private bubble: HTMLDivElement;
  private bubbleUntil = 0;
  private flash: HTMLDivElement;
  private follow = false;
  private gridSize: [number, number] | null = null;
  private framedVisible = false;  // já enquadrou com a cena visível (tamanho real)?
  private running = true;
  speed = 1;

  constructor(private container: HTMLElement, private opts: SceneOptions) {
    this.renderer = new THREE.WebGLRenderer({ antialias: !opts.lowPower, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, opts.lowPower ? 1.5 : 2));
    this.renderer.shadowMap.enabled = !opts.lowPower;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.appendChild(this.renderer.domElement);
    this.renderer.domElement.setAttribute("aria-label", "Cena 3D da missão");

    this.scene.background = new THREE.Color(0x1b2a38);
    this.scene.fog = new THREE.Fog(0x1b2a38, 14, 30);
    this.camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.maxPolarAngle = Math.PI * 0.47;
    this.controls.minDistance = 4;
    this.controls.maxDistance = 30;

    const hemi = new THREE.HemisphereLight(0xfff4e0, 0x3a4a5a, 1.6);
    const sun = new THREE.DirectionalLight(0xffffff, 1.8);
    sun.position.set(5, 10, 6);
    sun.castShadow = !opts.lowPower;
    sun.shadow.mapSize.set(1024, 1024);
    Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 });
    this.scene.add(hemi, sun, this.root);

    // balão de fala e flash de erro são HTML por cima do canvas
    this.bubble = document.createElement("div");
    this.bubble.className = "speech-bubble";
    this.flash = document.createElement("div");
    this.flash.className = "scene-flash";
    container.append(this.bubble, this.flash);

    new ResizeObserver(() => this.resize()).observe(container);
    this.resize();
    this.loop();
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

    // chão: um InstancedMesh para todos os ladrilhos (rápido no celular)
    const tiles: [number, number][] = [];
    data.map.forEach((row, z) => [...row].forEach((ch, x) => { if (ch !== "~") tiles.push([x, z]); }));
    const tileGeo = new THREE.BoxGeometry(0.98, 0.12, 0.98);
    const floor = new THREE.InstancedMesh(tileGeo, new THREE.MeshStandardMaterial({ roughness: 0.9 }), tiles.length);
    const m = new THREE.Matrix4();
    const c = new THREE.Color();
    tiles.forEach(([x, z], i) => {
      m.setPosition(this.wx(x), -0.06, this.wz(z));
      floor.setMatrixAt(i, m);
      floor.setColorAt(i, c.set((x + z) % 2 ? PALETTE.floorA : PALETTE.floorB));
    });
    floor.receiveShadow = true;
    this.root.add(floor);

    // base escura em volta (a "plataforma" da Agência)
    const base = new THREE.Mesh(new THREE.BoxGeometry(width + 0.6, 0.3, depth + 0.6), new THREE.MeshStandardMaterial({ color: PALETTE.tealDark }));
    base.position.y = -0.28;
    base.receiveShadow = true;
    this.root.add(base);

    data.map.forEach((row, z) => [...row].forEach((ch, x) => {
      let obj: THREE.Object3D | null = null;
      if (ch === "#") obj = makeCrates();
      else if (ch === "=") obj = makeBelt();
      if (obj) { obj.position.set(this.wx(x), 0, this.wz(z)); this.root.add(obj); }
    }));

    for (const o of data.objects) {
      const [x, z] = o.at;
      const onBelt = data.map[z]?.[x] === "=";
      if (o.type === "package") {
        const p = makePackage();
        p.position.set(this.wx(x), onBelt ? 0.38 : 0, this.wz(z));
        this.packages.set(o.id, p);
        this.root.add(p);
      } else if (o.type === "counter") {
        const ct = makeCounter();
        ct.position.set(this.wx(x), 0, this.wz(z));
        this.counters.set(o.id, ct);
        this.root.add(ct);
      }
    }
    for (const d of data.decor ?? []) {
      const obj = d.type === "portal" ? makePortal() : d.type === "crates" ? makeCrates() : null;
      if (obj) { obj.position.set(this.wx(d.at[0]), 0, this.wz(d.at[1])); this.root.add(obj); }
    }
    this.root.add(this.courier.group, this.pip);
    this.placeCourier(data.start.at[0], data.start.at[1], data.start.facing);
    this.gridSize = [width, depth];
    this.frameCamera(width, depth);
  }

  /** Volta tudo para o estado inicial da cena. */
  reset() {
    if (this.data) {
      const cam = this.camera.position.clone();
      const target = this.controls.target.clone();
      this.load(this.data);
      this.camera.position.copy(cam);
      this.controls.target.copy(target);
    }
    this.hideBubble();
  }

  setAppearance(a: Partial<Appearance>) {
    this.courier.setAppearance(a);
  }

  private wx(x: number) { return x - this.offset.x; }
  private wz(z: number) { return z - this.offset.y; }

  private placeCourier(x: number, z: number, facing: string) {
    this.courier.group.position.set(this.wx(x), 0, this.wz(z));
    this.courier.group.rotation.y = FACING_ANGLE[facing] ?? 0;
    this.courier.rest();
  }

  /** Põe a câmera longe o bastante para a grade inteira caber na tela (em pé ou deitada). */
  private frameCamera(width: number, depth: number) {
    const aspect = Math.max(this.container.clientWidth, 1) / Math.max(this.container.clientHeight, 1);
    const vHalf = THREE.MathUtils.degToRad(this.camera.fov / 2);
    const hHalf = Math.atan(Math.tan(vHalf) * aspect);
    const fitW = (width + 1.5) / 2 / Math.tan(hHalf);
    const fitD = (depth + 2.5) / 2 / Math.tan(vHalf);
    const dist = Math.max(fitW, fitD) * 1.05;
    this.camera.position.set(0, dist * 0.72, dist * 0.7);
    this.scene.fog = new THREE.Fog(0x1b2a38, dist * 1.4, dist * 3);
    this.controls.target.set(0, 0, 0);
    this.controls.update();
    this.framedVisible = this.container.clientWidth > 0;
  }

  // ---------- animação ----------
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
    const run = instant ? (fn: (t: number) => void) => { fn(1); return Promise.resolve(); } : (fn: (t: number) => void, ms = STEP_MS) => this.tween(ms, fn);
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
        await run((t) => { g.position.lerpVectors(from, to, t); g.position.y = Math.sin(t * Math.PI) * 0.9; }, 520);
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
        const to = new THREE.Vector3(this.wx(a.to[0]), -2, this.wz(a.to[2]));
        await run((t) => { g.position.lerpVectors(from, to, t * t); }, 600);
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
          const end = this.courier.hands.localToWorld(new THREE.Vector3(0, n * 0.33, 0));
          p.position.lerpVectors(start, end, ease(t));
          p.position.y += Math.sin(t * Math.PI) * 0.4;
        }, 380);
        this.courier.hands.attach(p);
        p.position.set(0, n * 0.33, 0);
        p.rotation.set(0, 0, 0);
        break;
      }
      case "deliver": {
        const p = a.package ? this.packages.get(a.package) : undefined;
        const counter = a.to ? this.counters.get(a.to) : undefined;
        if (!p) break;
        this.root.attach(p);
        const start = p.position.clone();
        const end = counter ? counter.position.clone().setY(0.76) : start.clone();
        await run((t) => { p.position.lerpVectors(start, end, ease(t)); p.position.y += Math.sin(t * Math.PI) * 0.5; }, 420);
        if (!instant) this.confetti(end);
        break;
      }
      case "say": {
        if (!instant) this.showBubble(a.text ?? "");
        await run(() => {}, 700);
        break;
      }
      default:
        break;
    }
  }

  /** Toca a fila de ações. onAction é chamado antes de cada uma (para acender a linha). */
  async play(actions: Action[], onAction?: (i: number, a: Action) => void, signal?: { cancelled: boolean }) {
    this.follow = true;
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

  private confetti(at: THREE.Vector3) {
    const colors = [PALETTE.orange, PALETTE.teal, 0xf1c40f, 0xe74c3c, 0xffffff];
    const geo = new THREE.BoxGeometry(0.06, 0.06, 0.01);
    for (let i = 0; i < (this.opts.lowPower ? 20 : 50); i++) {
      const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: colors[i % colors.length] }));
      mesh.position.copy(at).setY(at.y + 0.4);
      const vel = new THREE.Vector3((Math.random() - 0.5) * 3, 2.5 + Math.random() * 2.5, (Math.random() - 0.5) * 3);
      this.scene.add(mesh);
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

  // ---------- laço de renderização ----------
  private resize() {
    const w = this.container.clientWidth || 1;
    const h = this.container.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.renderer.domElement.style.width = "100%";
    this.renderer.domElement.style.height = "100%";
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    // a aba da cena estava escondida (tamanho 0) quando a cena carregou: enquadra agora
    if (!this.framedVisible && this.container.clientWidth > 0 && this.gridSize) this.frameCamera(...this.gridSize);
  }

  private loop = () => {
    if (!this.running) return;
    requestAnimationFrame(this.loop);
    this.timer.update();
    const dt = Math.min(this.timer.getDelta(), 0.05);
    const time = this.timer.getElapsed();
    // Pip flutua perto do entregador
    const cp = this.courier.group.position;
    this.pip.position.lerp(new THREE.Vector3(cp.x + 0.55, 1.45 + Math.sin(time * 2.2) * 0.08, cp.z + 0.35), 0.06);
    this.pip.lookAt(this.camera.position);
    if (this.follow) this.controls.target.lerp(new THREE.Vector3(cp.x, 0, cp.z), 0.08);
    for (const p of this.particles) {
      p.vel.y -= 6 * dt;
      p.mesh.position.addScaledVector(p.vel, dt);
      p.mesh.rotation.x += dt * 8;
      p.life -= dt;
    }
    for (const p of this.particles.filter((q) => q.life <= 0)) this.scene.remove(p.mesh);
    this.particles = this.particles.filter((p) => p.life > 0);
    if (this.bubble.style.display === "block") {
      if (performance.now() > this.bubbleUntil) this.hideBubble();
      else {
        const v = this.courier.group.position.clone().setY(1.6).project(this.camera);
        this.bubble.style.left = `${(v.x * 0.5 + 0.5) * this.container.clientWidth}px`;
        this.bubble.style.top = `${(-v.y * 0.5 + 0.5) * this.container.clientHeight}px`;
      }
    }
    this.root.traverse((o) => { if (o.name === "portal-inner") o.rotation.z = time; });
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  };

  dispose() {
    this.running = false;
    this.renderer.dispose();
  }
}

function ease(t: number) {
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
}

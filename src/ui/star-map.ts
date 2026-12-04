// Mapa da Trama: os mundos como planetas numa espiral até a Estação, no centro da rede.
// Tocar num planeta mostra o problema dele. "Viajar" toca a cinemática: embarcar, decolar,
// atravessar o espaço, o planeta crescer e o mergulho até a civilização.
import * as THREE from "three";
import { typeInto } from "./dialogue";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { CourierModel, makeShip, paintShip, PALETTE, type Appearance } from "../engine/models";
import { Asteroids, glowTexture, makeStars, planetTexture, Stage } from "../engine/space";
import { clear, h } from "./dom";
import { canInstall, install, onInstallChange } from "../pwa";

export interface World {
  id: number;
  name: string;
  biome_pt: string;
  rule_pt: string;
  problem_pt: string;
  python_pt: string;
  boss: string;
  style: string;
  colors: string[];
  first_mission: string | null;
  scene?: string;              // cena 3D do mapa do mundo e fundo das missões
  missions_planned?: number;
}

export interface StarMapOptions {
  unlocked: Set<number>;
  tips: number;
  lowPower: boolean;
  reducedMotion: boolean;
  appearance?: Partial<Appearance>;
  shipColor?: string | null;          // Mundo Programável: pardal.color
  onTravel: (world: World) => void;
  onDepart?: () => void;              // 🔊 ronco da nave decolando
  onDaily?: () => void;
  onPanel?: () => void;
  onSettings?: () => void;
  due?: number;               // revisões vencidas hoje
  route?: number[];           // Mundo 9: rota encontrada pela BFS/Dijkstra do jogador (ids dos mundos)
  onRouteDone?: () => void;   // botão "Voltar à missão" do cartaz da rota
}

interface PlanetView { world: World; group: THREE.Group; hit: THREE.Mesh; radius: number; label: HTMLButtonElement; locked: boolean }

const ease = (t: number) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

export class StarMap {
  private stage: Stage;
  private controls: OrbitControls;
  private planets: PlanetView[] = [];
  private ship = makeShip();
  private shipHome = new THREE.Vector3();
  private courier = new CourierModel();
  private speedLines: THREE.LineSegments;
  private layer: HTMLElement;
  private card: HTMLElement;
  private skipBtn: HTMLButtonElement;
  private installBtn: HTMLButtonElement;
  private offInstall: () => void;
  private host: HTMLElement;
  private traveling = false;
  private skip = false;
  private glowTex = glowTexture();
  private routeRunner: { mesh: THREE.Mesh; curve: THREE.CatmullRomCurve3; t: number } | null = null;

  constructor(private root: HTMLElement, private worlds: World[], private opts: StarMapOptions) {
    this.host = h("div", { class: "starmap-host" });
    this.layer = h("div", { class: "planet-labels" });
    this.card = h("div", { class: "planet-card", hidden: true, role: "dialog", "aria-label": "Detalhes do planeta" });
    this.skipBtn = h("button", { class: "btn skip-btn", hidden: true, onclick: () => (this.skip = true) }, "Pular ⏭");
    // F8: "📲 Instalar" só aparece quando o navegador deixa instalar (Android/Chrome)
    this.installBtn = h("button", { class: "btn small install-btn", hidden: !canInstall(), title: "Pôr o jogo na tela inicial (funciona offline)", onclick: () => install() }, "📲 Instalar");
    this.offInstall = onInstallChange(() => { this.installBtn.hidden = !canInstall(); });
    const top = h("header", { class: "topbar" },
      h("div", { class: "brand" }, h("span", { class: "logo" }, "📦"), h("span", {}, "Correio da Trama")),
      h("div", { class: "mission-title" }, "🗺️ Mapa da Trama"),
      h("div", { class: "pills" },
        opts.onDaily ? h("button", { class: "btn small daily-btn", onclick: () => opts.onDaily!() }, `📅 Desafio${opts.due ? ` (${opts.due})` : ""}`) : null,
        opts.onPanel ? h("button", { class: "btn small panel-btn", onclick: () => opts.onPanel!() }, "🪪 Painel") : null,
        this.installBtn,
        opts.onSettings ? h("button", { class: "btn small settings-btn", "aria-label": "Configurações", title: "Configurações", onclick: () => opts.onSettings!() }, "⚙️") : null,
        h("span", { class: "pill" }, `🪙 ${opts.tips}`)));
    const hintText = h("span", {});
    const hint = h("div", { class: "map-hint" }, "👩‍💼 ", h("b", {}, "Marga: "), hintText);
    typeInto(hintText, "Novato! Toque num planeta para ver o problema de lá. O seu primeiro destino é a Agência Central.", "marga", hint);
    const screen = h("div", { class: "starmap" }, this.host, this.layer, hint, this.card, this.skipBtn);
    root.append(top, screen);

    this.stage = new Stage(this.host, { lowPower: opts.lowPower });
    const { scene, camera, renderer } = this.stage;
    renderer.domElement.setAttribute("aria-label", "Mapa 3D da Trama");
    scene.add(camera);
    this.controls = new OrbitControls(camera, renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.maxPolarAngle = Math.PI * 0.45;
    this.controls.minDistance = 6;
    this.controls.maxDistance = 140;
    this.controls.screenSpacePanning = false;

    scene.add(new THREE.HemisphereLight(0xc9d4ff, 0x2a1838, 1.0));
    const sun = new THREE.PointLight(0xfff0d8, 430, 0, 1.6);
    sun.position.set(-10, 14, 12);
    scene.add(sun);
    scene.add(makeStars(opts.lowPower ? 900 : 2000, 160, 1.6, 21), makeStars(opts.lowPower ? 150 : 350, 160, 2.8, 22));
    // cinturão de pedrinhas abaixo da espiral (escala pequena: fundo, não primeiro plano)
    const asteroids = new Asteroids(opts.lowPower ? 40 : 90, 9, [
      { center: new THREE.Vector3(0, -12, 0), spread: new THREE.Vector3(110, 14, 100) },
    ]);
    asteroids.mesh.scale.setScalar(0.35);
    scene.add(asteroids.mesh);

    this.buildPlanets();
    this.buildShip();
    this.speedLines = this.buildSpeedLines();
    camera.add(this.speedLines);

    renderer.domElement.addEventListener("pointerup", (e) => this.onTap(e));
    this.stage.onResize = () => this.frame();
    this.stage.onUpdate((dt, time) => {
      asteroids.update(dt);
      this.animate(dt, time);
    });
    this.frame();
    if (opts.route && opts.route.length > 1) this.showRoute(opts.route);
  }

  /** Seção 5.11: a rota que o código do jogador achou vira um fio dourado com uma luz percorrendo. */
  private showRoute(ids: number[]) {
    const pts = ids.map((id) => this.position(id).add(new THREE.Vector3(0, 0.9, 0)));
    const curve = new THREE.CatmullRomCurve3(pts, false, "catmullrom", 0.2);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 40 * ids.length, 0.09, 8),
      new THREE.MeshStandardMaterial({ color: PALETTE.yellow, emissive: 0xffb020, emissiveIntensity: 1.2 }));
    tube.name = "route";
    this.stage.scene.add(tube);
    const runner = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0xffd27a, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    halo.scale.setScalar(2.2);
    runner.add(halo);
    this.stage.scene.add(runner);
    this.routeRunner = { mesh: runner, curve, t: 0 };
    const names = ids.map((id) => this.worlds[id]?.name ?? `?${id}`);
    const banner = h("div", { class: "route-banner", role: "status" },
      h("b", {}, `🧭 Rota com ${ids.length - 1} salto(s): `), names.join(" → "),
      this.opts.onRouteDone ? h("button", { class: "btn small primary route-back", onclick: () => this.opts.onRouteDone!() }, "↩ Voltar à missão") : null);
    this.host.parentElement?.append(banner);
  }

  // ---------- montar ----------
  /** Espiral: o Mundo 0 na borda, cada mundo um pouco mais perto do centro, a Estação (10) no meio. */
  private position(i: number) {
    if (i >= 10) return new THREE.Vector3(0, 0.4, 0);
    const a = Math.PI * 0.5 - i * 0.66;
    const r = 4.8 + (9 - i) * 0.98;
    return new THREE.Vector3(Math.cos(a) * r, Math.sin(i * 1.4) * 0.6, Math.sin(a) * r);
  }

  private buildPlanets() {
    const scene = this.stage.scene;
    const points = this.worlds.map((w) => this.position(w.id));
    // fios de luz da Trama entre mundos vizinhos
    for (let i = 0; i < points.length - 1; i++) {
      const lit = this.opts.unlocked.has(i) && this.opts.unlocked.has(i + 1);
      const mid = points[i].clone().lerp(points[i + 1], 0.5).add(new THREE.Vector3(0, 0.8, 0));
      const curve = new THREE.QuadraticBezierCurve3(points[i], mid, points[i + 1]);
      const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, lit ? 0.045 : 0.025, 6),
        lit ? new THREE.MeshStandardMaterial({ color: PALETTE.cyan, emissive: PALETTE.cyan, emissiveIntensity: 0.7 })
          : new THREE.MeshBasicMaterial({ color: 0x5a5f80, transparent: true, opacity: 0.35 }));
      scene.add(tube);
    }
    for (const w of this.worlds) {
      const locked = !this.opts.unlocked.has(w.id);
      const radius = w.style === "core" ? 1.3 : w.style === "station" ? 0.95 : 0.7 + ((w.id * 37) % 5) * 0.09;
      const group = this.makePlanet(w, radius, locked);
      group.position.copy(points[w.id]);
      scene.add(group);
      // esfera invisível maior: fácil de tocar no celular
      const hit = new THREE.Mesh(new THREE.SphereGeometry(radius * 1.6, 12, 8), new THREE.MeshBasicMaterial({ visible: false }));
      hit.userData.worldId = w.id;
      group.add(hit);
      const label = h("button", { class: `planet-label${locked ? " locked" : ""}`, "data-world": String(w.id), onclick: () => this.select(w.id) },
        h("span", { class: "num" }, String(w.id)), `${locked ? "🔒 " : ""}${w.name}`);
      this.layer.append(label);
      this.planets.push({ world: w, group, hit, radius, label, locked });
    }
  }

  private makePlanet(w: World, r: number, locked: boolean) {
    const g = new THREE.Group();
    const dim = (hex: string) => (locked ? new THREE.Color(hex).multiplyScalar(0.35) : new THREE.Color(hex));
    const accent = new THREE.Color(w.colors[1]);
    if (w.style === "core") {
      // Estação da Trama: anel com raios e um núcleo que pulsa
      const ringMat = new THREE.MeshStandardMaterial({ color: dim("#e8ecf8"), metalness: 0.5, roughness: 0.3 });
      const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.14, 12, 48), ringMat);
      ring.rotation.x = Math.PI / 2;
      g.add(ring);
      for (let i = 0; i < 4; i++) {
        const spoke = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, r * 2, 8), ringMat);
        spoke.rotation.set(Math.PI / 2, 0, (i * Math.PI) / 4);
        g.add(spoke);
      }
      const core = new THREE.Mesh(new THREE.IcosahedronGeometry(r * 0.38, 1),
        new THREE.MeshStandardMaterial({ color: dim("#a46bff"), emissive: locked ? 0x221133 : 0xa46bff, emissiveIntensity: 0.6, flatShading: true }));
      core.name = "spin";
      g.add(core);
    } else {
      const tex = planetTexture(w.style === "station" ? "earth" : w.style, w.style === "station" ? ["#f6b26b", "#1a9c9c", "#ffe2bf"] : w.colors, w.id + 1);
      const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 });
      if (locked) mat.color.setScalar(0.3);
      const planet = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), mat);
      planet.name = "spin";
      g.add(planet);
      if (w.style === "station") {
        // Agência Central: estação em órbita do planeta
        const ring = new THREE.Mesh(new THREE.TorusGeometry(r * 1.45, 0.06, 8, 64),
          new THREE.MeshStandardMaterial({ color: PALETTE.orange, emissive: PALETTE.orange, emissiveIntensity: 0.8 }));
        ring.rotation.x = Math.PI / 2.3;
        ring.name = "orbit";
        for (let i = 0; i < 6; i++) {
          const pod = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.12, 0.18), new THREE.MeshStandardMaterial({ color: 0xf2f4fa, metalness: 0.3 }));
          const a = (i / 6) * Math.PI * 2;
          pod.position.set(Math.cos(a) * r * 1.45, Math.sin(a) * r * 1.45, 0);
          ring.add(pod);
        }
        g.add(ring);
      }
      if (w.style === "bands" || w.style === "metal") {
        const ring = new THREE.Mesh(new THREE.RingGeometry(r * 1.3, r * 1.75, 48),
          new THREE.MeshBasicMaterial({ color: dim(w.colors[1]), transparent: true, opacity: 0.55, side: THREE.DoubleSide }));
        ring.rotation.x = -Math.PI / 2.5;
        g.add(ring);
      }
    }
    // atmosfera (brilho em volta)
    const atmo = new THREE.Sprite(new THREE.SpriteMaterial({
      map: this.glowTex, color: locked ? 0x333344 : accent, transparent: true, opacity: locked ? 0.18 : 0.22,
      blending: THREE.AdditiveBlending, depthWrite: false,
    }));
    atmo.scale.setScalar(r * 3.4);
    g.add(atmo);
    if (locked) {
      // névoa: mundos ainda desconectados da Trama
      const fog = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0x8a8fb0, transparent: true, opacity: 0.35, depthWrite: false }));
      fog.scale.setScalar(r * 2.6);
      g.add(fog);
    }
    return g;
  }

  private buildShip() {
    const hub = this.position(0);
    this.shipHome.copy(hub).add(new THREE.Vector3(1.9, 0.3, 1.2));
    this.ship.scale.setScalar(0.55);
    paintShip(this.ship, this.opts.shipColor);
    this.ship.position.copy(this.shipHome);
    this.ship.rotation.y = -2.4;
    this.courier.setAppearance(this.opts.appearance ?? {});
    this.courier.group.scale.setScalar(0.45);
    this.courier.group.position.copy(this.shipHome).add(new THREE.Vector3(0.55, -0.35, 0.45));
    this.courier.group.rotation.y = -0.6;
    // plataforma de pouso onde a nave e o entregador esperam
    const pad = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.0, 0.12, 32), new THREE.MeshStandardMaterial({ color: PALETTE.metal, metalness: 0.6, roughness: 0.3 }));
    pad.position.copy(this.shipHome).add(new THREE.Vector3(0.2, -0.42, 0.2));
    const padRing = new THREE.Mesh(new THREE.TorusGeometry(0.85, 0.03, 8, 40), new THREE.MeshStandardMaterial({ color: PALETTE.cyan, emissive: PALETTE.cyan, emissiveIntensity: 1.2 }));
    padRing.rotation.x = Math.PI / 2;
    padRing.position.copy(pad.position).add(new THREE.Vector3(0, 0.07, 0));
    this.stage.scene.add(this.ship, this.courier.group, pad, padRing);
  }

  private buildSpeedLines() {
    const n = 140;
    const pos = new Float32Array(n * 6);
    const rand = Math.random;
    for (let i = 0; i < n; i++) {
      const a = rand() * Math.PI * 2, r = 0.8 + rand() * 3.5, z = -rand() * 30;
      const x = Math.cos(a) * r, y = Math.sin(a) * r;
      pos.set([x, y, z, x, y, z - 1.2 - rand() * 1.5], i * 6);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const lines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0xbfefff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
    lines.frustumCulled = false;
    return lines;
  }

  /** Câmera de visão geral: toda a espiral cabe na tela (em pé ou deitada). */
  private frame() {
    if (this.traveling) return;
    const cam = this.stage.camera;
    const box = new THREE.Box3();
    this.planets.forEach((p) => box.expandByPoint(p.group.position));
    box.expandByPoint(this.shipHome);
    box.expandByPoint(this.position(0).add(new THREE.Vector3(0, 0, 3))); // espaço para o rótulo do Mundo 0
    box.expandByScalar(1.6);
    box.min.x -= 1.6; box.max.x += 1.6; // rótulos saem para os lados
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    const aspect = Math.max(this.host.clientWidth, 1) / Math.max(this.host.clientHeight, 1);
    const vHalf = THREE.MathUtils.degToRad(cam.fov / 2);
    const hHalf = Math.atan(Math.tan(vHalf) * aspect);
    // vista inclinada (~55°): a profundidade aparece encurtada na vertical
    const dist = Math.max(size.x / 2 / Math.tan(hHalf), (size.z * 0.82) / 2 / Math.tan(vHalf)) * (aspect < 1 ? 1.0 : 1.12);
    cam.position.set(center.x, center.y + dist * 0.82, center.z + dist * 0.57);
    this.controls.target.copy(center);
    this.controls.update();
  }

  // ---------- interação ----------
  private onTap(e: PointerEvent) {
    if (this.traveling) return;
    const rect = this.stage.renderer.domElement.getBoundingClientRect();
    const ndc = new THREE.Vector2(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
    const ray = new THREE.Raycaster();
    ray.setFromCamera(ndc, this.stage.camera);
    const hit = ray.intersectObjects(this.planets.map((p) => p.hit))[0];
    if (hit) this.select(hit.object.userData.worldId);
  }

  select(id: number) {
    const p = this.planets[id];
    if (!p || this.traveling) return;
    this.planets.forEach((q) => q.label.classList.toggle("selected", q === p));
    const w = p.world;
    clear(this.card);
    this.card.append(
      h("button", { class: "card-close", "aria-label": "Fechar", onclick: () => this.closeCard() }, "✕"),
      h("div", { class: "card-title" }, h("span", { class: "num" }, String(w.id)), w.name),
      h("p", { class: "card-biome" }, w.biome_pt),
      h("div", { class: "card-problem" }, h("b", {}, "⚠️ Problema: "), w.problem_pt),
      h("p", {}, h("b", {}, "🌀 Regra estranha: "), `"${w.rule_pt}"`),
      h("p", {}, h("b", {}, "🐍 Python: "), w.python_pt),
      h("p", {}, h("b", {}, "👑 Chefe: "), w.boss),
      p.locked
        ? h("div", { class: "card-locked" }, w.id === 0 ? "" : `🔒 Desconectado da Trama. Vença o chefe do Mundo ${w.id - 1} para liberar.`)
        : h("button", { class: "btn primary travel-btn", onclick: () => this.travel(p) }, "🚀 Viajar"),
    );
    this.card.hidden = false;
  }

  private closeCard() {
    this.card.hidden = true;
    this.planets.forEach((q) => q.label.classList.remove("selected"));
  }

  // ---------- cinemática de viagem ----------
  private tween(ms: number, fn: (t: number) => void): Promise<void> {
    if (this.skip || this.opts.reducedMotion) { fn(1); return Promise.resolve(); }
    return new Promise((resolve) => {
      const t0 = performance.now();
      const tick = () => {
        if (this.skip) { fn(1); return resolve(); }
        const t = Math.min(1, (performance.now() - t0) / ms);
        fn(t);
        if (t < 1) requestAnimationFrame(tick);
        else resolve();
      };
      requestAnimationFrame(tick);
    });
  }

  async travel(p: PlanetView) {
    if (this.traveling) return;
    this.traveling = true;
    this.skip = false;
    this.opts.onDepart?.();
    this.card.hidden = true;
    this.layer.hidden = true;
    this.root.querySelector(".map-hint")?.setAttribute("hidden", "");
    this.skipBtn.hidden = false;
    this.controls.enabled = false;
    const cam = this.stage.camera;
    const ship = this.ship;
    const c = this.courier.group;
    const flash = travelFlash();
    flash.style.background = `radial-gradient(circle, ${p.world.colors[2] ?? "#fff"} 0%, ${p.world.colors[0]} 70%)`;

    // 1. câmera chega perto da nave
    const camFrom = cam.position.clone();
    const tgtFrom = this.controls.target.clone();
    const closeCam = this.shipHome.clone().add(new THREE.Vector3(2.4, 1.2, 2.6));
    await this.tween(1000, (t) => {
      cam.position.lerpVectors(camFrom, closeCam, ease(t));
      cam.lookAt(tgtFrom.clone().lerp(this.shipHome, ease(t)));
    });

    // 2. o entregador pula para dentro da cabine (com o jetpack)
    const cFrom = c.position.clone();
    const cockpit = this.shipHome.clone().add(new THREE.Vector3(0, 0.15, 0));
    this.courier.thrust(true);
    await this.tween(800, (t) => {
      c.position.lerpVectors(cFrom, cockpit, t);
      c.position.y += Math.sin(t * Math.PI) * 0.8;
      c.scale.setScalar(0.45 * (1 - Math.max(0, t - 0.7) / 0.3));
      cam.lookAt(this.shipHome);
    });
    this.courier.thrust(false);
    c.visible = false;

    // 3. decolagem
    const up = this.shipHome.clone().add(new THREE.Vector3(0, 1.6, 0));
    await this.tween(700, (t) => {
      ship.position.lerpVectors(this.shipHome, up, ease(t));
      ship.rotation.z = Math.sin(t * Math.PI) * 0.15;
      cam.lookAt(ship.position);
    });

    // 4. viagem pela Trama até o planeta (a câmera vai atrás da nave)
    const target = p.group.position.clone();
    const approach = target.clone().add(new THREE.Vector3(0, p.radius * 0.6, p.radius * 2.6));
    const isHub = p.world.id === 0;
    const mid = isHub
      ? up.clone().add(new THREE.Vector3(-4, 2.5, 4))
      : up.clone().lerp(approach, 0.5).add(new THREE.Vector3(0, 3, 0));
    const curve = new THREE.CatmullRomCurve3([up, mid, approach]);
    const lineMat = this.speedLines.material as THREE.LineBasicMaterial;
    await this.tween(2600, (t) => {
      const k = ease(t);
      const pt = curve.getPointAt(k);
      const tan = curve.getTangentAt(Math.min(k, 0.999)).normalize();
      ship.position.copy(pt);
      orientAlong(ship, tan);
      const camPos = pt.clone().addScaledVector(tan, -2.2).add(new THREE.Vector3(0, 0.7, 0));
      cam.position.lerp(camPos, t < 0.15 ? t / 0.15 : 1);
      cam.lookAt(pt.clone().addScaledVector(tan, 3));
      lineMat.opacity = Math.sin(t * Math.PI) * 0.8;
      this.speedLines.position.z = (performance.now() * 0.02) % 10;
    });
    lineMat.opacity = 0;

    // 5. o planeta cresce e a nave mergulha na atmosfera
    const dive0 = ship.position.clone();
    const cam0 = cam.position.clone();
    await this.tween(1300, (t) => {
      const k = t * t;
      ship.position.lerpVectors(dive0, target, k * 0.85);
      ship.scale.setScalar(0.55 * (1 - k * 0.6));
      cam.position.lerpVectors(cam0, target.clone().add(new THREE.Vector3(0, p.radius * 0.3, p.radius * 1.25)), ease(t));
      cam.lookAt(target);
      flash.style.opacity = String(Math.max(0, (t - 0.45) / 0.55));
    });
    flash.style.opacity = "1";
    this.opts.onTravel(p.world);
  }

  // ---------- quadro a quadro ----------
  private animate(dt: number, time: number) {
    for (const p of this.planets) {
      p.group.traverse((o) => {
        if (o.name === "spin") o.rotation.y += dt * 0.15;
        else if (o.name === "orbit") o.rotation.z += dt * 0.3;
      });
    }
    if (!this.traveling) {
      this.ship.position.y = this.shipHome.y + Math.sin(time * 1.5) * 0.06;
      this.courier.update(time);
      this.controls.update();
      this.placeLabels();
    }
    if (this.routeRunner) {
      const r = this.routeRunner;
      r.t = (r.t + dt * (this.opts.reducedMotion ? 0.05 : 0.18)) % 1;
      r.mesh.position.copy(r.curve.getPointAt(r.t));
    }
    this.ship.traverse((o) => { if (o.name === "ship-fire") o.scale.y = 0.8 + Math.random() * 0.5; });
  }

  private placeLabels() {
    const cam = this.stage.camera;
    const w = this.host.clientWidth, hgt = this.host.clientHeight;
    const v = new THREE.Vector3();
    // 1) onde cada rótulo cairia (logo abaixo do planeta)
    const spots: { p: PlanetView; x: number; y: number; bw: number; bh: number }[] = [];
    for (const p of this.planets) {
      v.copy(p.group.position).add(new THREE.Vector3(0, -p.radius - 0.35, 0)).project(cam);
      const visible = v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1;
      p.label.style.display = visible ? "" : "none";
      if (!visible) continue;
      const bw = p.label.offsetWidth, bh = p.label.offsetHeight;
      const x = Math.min(Math.max((v.x * 0.5 + 0.5) * w, bw / 2 + 4), w - bw / 2 - 4);
      spots.push({ p, x, y: (-v.y * 0.5 + 0.5) * hgt, bw, bh });
    }
    // 2) na tela estreita do celular, rótulos vizinhos se encavalam: desce o de baixo até não cobrir o de cima
    spots.sort((a, b) => a.y - b.y);
    const placed: typeof spots = [];
    for (const s of spots) {
      for (let moved = true, tries = 0; moved && tries < 6; tries++) {
        moved = false;
        for (const o of placed) {
          const overlapX = Math.abs(s.x - o.x) < (s.bw + o.bw) / 2 + 2;
          const overlapY = s.y < o.y + o.bh + 2 && s.y + s.bh > o.y - 2;
          if (overlapX && overlapY) { s.y = o.y + o.bh + 3; moved = true; }
        }
      }
      placed.push(s);
      s.p.label.style.transform = `translate(-50%, 0) translate(${s.x}px, ${s.y}px)`;
    }
  }

  /** Configurações: "menos animação" vale já na próxima viagem. */
  setReducedMotion(v: boolean) { this.opts.reducedMotion = v; }

  dispose() {
    this.offInstall();
    this.traveling = true; // para os laços de animação pendentes
    this.stage.dispose();
    clear(this.root);
  }
}

/** Aponta o nariz da nave (+X) na direção do voo, mantendo as asas niveladas. */
function orientAlong(obj: THREE.Object3D, dir: THREE.Vector3) {
  const x = dir.clone().normalize();
  const z = new THREE.Vector3().crossVectors(x, new THREE.Vector3(0, 1, 0));
  if (z.lengthSq() < 1e-6) z.set(0, 0, 1);
  z.normalize();
  const y = new THREE.Vector3().crossVectors(z, x);
  obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
}

/** Véu colorido que cobre a tela no mergulho e some quando a missão abre. */
export function travelFlash(): HTMLDivElement {
  let el = document.getElementById("travel-flash") as HTMLDivElement | null;
  if (!el) {
    el = document.createElement("div");
    el.id = "travel-flash";
    document.body.append(el);
  }
  return el;
}

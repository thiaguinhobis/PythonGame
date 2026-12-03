// Palco espacial compartilhado: renderizador com bloom, céu, estrelas, asteroides e planetas de fundo.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { rng, rockGeometry } from "./models";

export interface StageOptions { lowPower: boolean }

/** Renderizador + cena + câmera + laço de animação. O bloom faz as luzes brilharem (desligado no modo leve). */
export class Stage {
  renderer: THREE.WebGLRenderer;
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(45, 1, 0.1, 400);
  private composer: EffectComposer | null = null;
  private bloom: UnrealBloomPass | null = null;
  private updaters: ((dt: number, time: number) => void)[] = [];
  private timer = new THREE.Timer();
  private running = true;
  private observer: ResizeObserver;

  constructor(private container: HTMLElement, private opts: StageOptions) {
    const r = (this.renderer = new THREE.WebGLRenderer({ antialias: !opts.lowPower, powerPreference: "high-performance" }));
    r.setPixelRatio(Math.min(window.devicePixelRatio, opts.lowPower ? 1.5 : 2));
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 0.95;
    r.shadowMap.enabled = !opts.lowPower;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.domElement.style.display = "block";
    r.domElement.style.touchAction = "none";
    container.appendChild(r.domElement);

    // reflexos suaves (visor do capacete, cabine da nave)
    const pmrem = new THREE.PMREMGenerator(r);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.35;
    this.scene.background = makeSkyTexture();

    if (!opts.lowPower) {
      this.composer = new EffectComposer(r);
      this.composer.addPass(new RenderPass(this.scene, this.camera));
      this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.3, 0.3, 0.9) // força, raio, limiar: só o que é bem claro brilha, sem estourar;
      this.composer.addPass(this.bloom);
      this.composer.addPass(new OutputPass());
    }
    this.observer = new ResizeObserver(() => this.resize());
    this.observer.observe(container);
    this.resize();
    this.loop();
  }

  get lowPower() { return this.opts.lowPower; }

  onUpdate(fn: (dt: number, time: number) => void) {
    this.updaters.push(fn);
  }

  /** Chamado quando a área muda de tamanho (inclusive quando a aba da cena aparece no celular). */
  onResize: (w: number, h: number) => void = () => {};

  resize() {
    const w = this.container.clientWidth || 1;
    const h = this.container.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.renderer.domElement.style.width = "100%";
    this.renderer.domElement.style.height = "100%";
    this.composer?.setSize(w, h);
    this.composer?.setPixelRatio(this.renderer.getPixelRatio());
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.onResize(w, h);
  }

  private loop = () => {
    if (!this.running) return;
    requestAnimationFrame(this.loop);
    this.timer.update();
    const dt = Math.min(this.timer.getDelta(), 0.05);
    const time = this.timer.getElapsed();
    for (const fn of this.updaters) fn(dt, time);
    if (this.composer) this.composer.render();
    else this.renderer.render(this.scene, this.camera);
  };

  dispose() {
    this.running = false;
    this.observer.disconnect();
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }
}

/** Céu: degradê do azul-noite para o roxo, como fundo da cena. */
export function makeSkyTexture() {
  const c = document.createElement("canvas");
  c.width = 4;
  c.height = 256;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, "#04050f");
  grad.addColorStop(0.45, "#0b0c24");
  grad.addColorStop(0.62, "#1a1240");
  grad.addColorStop(1, "#0a0718");
  g.fillStyle = grad;
  g.fillRect(0, 0, 4, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** Estrelas numa esfera grande em volta de tudo. */
export function makeStars(count: number, radius: number, size: number, seed: number) {
  const rand = rng(seed);
  const pos = new Float32Array(count * 3);
  const col = new Float32Array(count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const u = rand() * 2 - 1, t = rand() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    pos.set([radius * s * Math.cos(t), radius * u, radius * s * Math.sin(t)], i * 3);
    c.setHSL(0.55 + rand() * 0.2, 0.6, 0.75 + rand() * 0.25);
    col.set([c.r, c.g, c.b], i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  return new THREE.Points(geo, new THREE.PointsMaterial({ size, sizeAttenuation: false, vertexColors: true, transparent: true, opacity: 0.95, depthWrite: false }));
}

/** Cinturão de asteroides roxos que giram devagar. */
export class Asteroids {
  mesh: THREE.InstancedMesh;
  private items: { pos: THREE.Vector3; rot: THREE.Euler; spin: THREE.Vector3; scale: THREE.Vector3 }[] = [];
  private m = new THREE.Matrix4();
  private q = new THREE.Quaternion();

  constructor(count: number, seed: number, clusters: { center: THREE.Vector3; spread: THREE.Vector3 }[]) {
    const rand = rng(seed);
    const geo = rockGeometry(1, 0, 0.45, seed);
    const mat = new THREE.MeshStandardMaterial({ color: 0x7c6ad6, roughness: 0.75, flatShading: true });
    this.mesh = new THREE.InstancedMesh(geo, mat, count);
    const tint = new THREE.Color();
    for (let i = 0; i < count; i++) {
      const cl = clusters[i % clusters.length];
      const pos = cl.center.clone().add(new THREE.Vector3((rand() - 0.5) * cl.spread.x, (rand() - 0.5) * cl.spread.y, (rand() - 0.5) * cl.spread.z));
      const s = 0.25 + Math.pow(rand(), 2.2) * 1.6;
      const scale = new THREE.Vector3(s * (0.8 + rand() * 0.6), s * (0.5 + rand() * 0.4), s * (0.8 + rand() * 0.6));
      this.items.push({ pos, scale, rot: new THREE.Euler(rand() * 3, rand() * 3, rand() * 3), spin: new THREE.Vector3((rand() - 0.5) * 0.3, (rand() - 0.5) * 0.3, 0) });
      this.mesh.setColorAt(i, tint.setHSL(0.7 + rand() * 0.05, 0.45, 0.45 + rand() * 0.2));
    }
    this.update(0);
  }

  update(dt: number) {
    this.items.forEach((it, i) => {
      it.rot.x += it.spin.x * dt;
      it.rot.y += it.spin.y * dt;
      this.m.compose(it.pos, this.q.setFromEuler(it.rot), it.scale);
      this.mesh.setMatrixAt(i, this.m);
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Planeta com anel brilhante (fundo da cena). */
export function makeRingedPlanet(radius: number, colorA: string, colorB: string) {
  const g = new THREE.Group();
  const tex = bandTexture([colorA, colorB, colorA, "#ffffff"], 7);
  const planet = new THREE.Mesh(new THREE.SphereGeometry(radius, 48, 32),
    new THREE.MeshStandardMaterial({ map: tex, emissive: new THREE.Color(colorA), emissiveIntensity: 0.3, emissiveMap: tex, roughness: 0.9 }));
  g.add(planet);
  const ringTex = ringTexture();
  const ring = new THREE.Mesh(new THREE.RingGeometry(radius * 1.35, radius * 2.3, 96, 1),
    new THREE.MeshBasicMaterial({ map: ringTex, transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.55 }));
  // UVs radiais para o degradê do anel
  const pos = ring.geometry.attributes.position as THREE.BufferAttribute;
  const uv = ring.geometry.attributes.uv as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    uv.setXY(i, (v.length() - radius * 1.35) / (radius * 0.95), 0.5);
  }
  ring.rotation.x = -Math.PI / 2.4;
  ring.rotation.y = 0.35;
  g.add(ring);
  return g;
}

/** Textura de faixas (atmosfera de planeta gasoso), gerada num canvas. */
export function bandTexture(colors: string[], seed: number, size = 256) {
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const g = c.getContext("2d")!;
  const rand = rng(seed);
  for (let y = 0; y < size; y += 2) {
    const t = y / size;
    const idx = Math.floor((t * colors.length * 1.5 + Math.sin(t * 18 + seed) * 0.4) % colors.length + colors.length) % colors.length;
    g.fillStyle = colors[idx];
    g.globalAlpha = 0.5 + rand() * 0.5;
    g.fillRect(0, y, size, 2);
  }
  g.globalAlpha = 1;
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function ringTexture() {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 4;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 256, 0);
  grad.addColorStop(0, "rgba(255,120,200,0)");
  grad.addColorStop(0.15, "rgba(255,110,190,0.9)");
  grad.addColorStop(0.4, "rgba(255,190,90,0.85)");
  grad.addColorStop(0.55, "rgba(255,240,170,0.5)");
  grad.addColorStop(0.75, "rgba(255,140,210,0.8)");
  grad.addColorStop(1, "rgba(255,120,200,0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 256, 4);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** Monta o fundo espacial completo numa cena. Devolve a função de animação. */
export function addSpaceBackdrop(scene: THREE.Scene, lowPower: boolean) {
  const group = new THREE.Group();
  group.add(makeStars(lowPower ? 900 : 1800, 150, 1.6, 11), makeStars(lowPower ? 150 : 300, 150, 2.8, 12));
  const asteroids = new Asteroids(lowPower ? 26 : 60, 5, [
    { center: new THREE.Vector3(-16, -4, -18), spread: new THREE.Vector3(20, 6, 12) },
    { center: new THREE.Vector3(16, -12, -6), spread: new THREE.Vector3(16, 6, 18) },
  ]);
  group.add(asteroids.mesh);
  const saturn = makeRingedPlanet(7, "#ffcf3a", "#ff8a2a");
  saturn.position.set(-30, -24, -55);
  const moon = new THREE.Mesh(new THREE.SphereGeometry(6, 40, 28),
    new THREE.MeshStandardMaterial({ map: bandTexture(["#5b3fb8", "#7a5ad8", "#3d2a8a"], 3), roughness: 0.8 }));
  moon.position.set(34, -36, -40);
  group.add(saturn, moon);
  scene.add(group);
  return (dt: number) => {
    asteroids.update(dt);
    saturn.rotation.y += dt * 0.03;
    moon.rotation.y += dt * 0.02;
  };
}

/** Textura de planeta gerada num canvas, conforme o estilo do bioma. */
export function planetTexture(style: string, colors: string[], seed: number) {
  const W = 512, H = 256;
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const g = c.getContext("2d")!;
  const rand = rng(seed * 7 + 3);
  const [a, b, d] = colors;
  const blob = (color: string, count: number, rMin: number, rMax: number, alpha: number) => {
    g.fillStyle = color;
    for (let i = 0; i < count; i++) {
      const x = rand() * W, y = H * 0.12 + rand() * H * 0.76, r = rMin + rand() * (rMax - rMin);
      g.globalAlpha = alpha * (0.5 + rand() * 0.5);
      for (const dx of [-W, 0, W]) { g.beginPath(); g.ellipse(x + dx, y, r * 1.6, r, 0, 0, Math.PI * 2); g.fill(); }
    }
    g.globalAlpha = 1;
  };
  const bands = (cols: string[], n: number, wobble: number) => {
    for (let y = 0; y < H; y++) {
      const t = y / H + Math.sin(y * 0.09 + seed) * wobble;
      g.fillStyle = cols[Math.floor(Math.abs(t * n)) % cols.length];
      g.fillRect(0, y, W, 1);
    }
  };
  switch (style) {
    case "ocean":
      bands([a, a, d], 9, 0.02); blob(b, 40, 4, 14, 0.5); blob("#ffffff", 30, 8, 30, 0.18); break;
    case "earth":
      g.fillStyle = b; g.fillRect(0, 0, W, H); blob(a, 26, 14, 46, 0.95); blob(d, 18, 6, 18, 0.6); blob("#ffffff", 40, 10, 34, 0.35);
      g.fillStyle = "#f4fbff"; g.fillRect(0, 0, W, 14); g.fillRect(0, H - 14, W, 14); break;
    case "storm":
      bands([a, d, a, "#262b38"], 14, 0.04); g.strokeStyle = b; g.lineWidth = 2;
      for (let i = 0; i < 18; i++) { g.globalAlpha = 0.7; g.beginPath(); let x = rand() * W, y = rand() * H; g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (rand() - 0.3) * 30; y += (rand() - 0.5) * 30; g.lineTo(x, y); } g.stroke(); }
      g.globalAlpha = 1; break;
    case "jungle":
      g.fillStyle = a; g.fillRect(0, 0, W, H); blob(d, 50, 6, 24, 0.7); blob(b, 22, 4, 12, 0.6); break;
    case "rocky":
      bands([a, d, a, b], 7, 0.03); blob(b, 30, 4, 16, 0.45); blob(d, 25, 3, 9, 0.5); break;
    case "stone":
      g.fillStyle = a; g.fillRect(0, 0, W, H); blob(d, 60, 4, 16, 0.6); blob(b, 12, 3, 7, 0.9); break;
    case "metal":
      g.fillStyle = a; g.fillRect(0, 0, W, H);
      for (let y = 0; y < H; y += 16) { g.fillStyle = y % 32 ? d : a; g.fillRect(0, y, W, 2); }
      blob(b, 40, 1.5, 3, 1); break;
    default:
      bands(colors, 10, 0.03);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** Brilho redondo (atmosfera, estrela) para usar num Sprite. */
export function glowTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, "rgba(255,255,255,1)");
  grad.addColorStop(0.35, "rgba(255,255,255,0.55)");
  grad.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

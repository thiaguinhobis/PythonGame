// Modelos 3D do tema espacial, todos gerados por código (sem arquivos externos).
// Estilo: indie cartoon, formas arredondadas, cores fortes e peças que brilham (o bloom faz o brilho).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

// ---------- utilidades ----------
export function rng(seed: number) {
  // gerador de números aleatórios com semente: a cena fica sempre igual
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const std = (color: number | string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, ...o });
// GLOW_SCALE: as intensidades foram pensadas com um bloom forte; 0.55 evita que as luzes estourem em branco
const GLOW_SCALE = 0.55;
const glow = (color: number, intensity = 2) => std(color, { emissive: color, emissiveIntensity: intensity * GLOW_SCALE, roughness: 0.4 });
const rbox = (w: number, h: number, d: number, r = 0.05, seg = 3) => new RoundedBoxGeometry(w, h, d, seg, r);

function mesh(geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

/** Pedra low-poly: icosaedro com os vértices empurrados ao acaso. */
export function rockGeometry(radius: number, detail: number, jitter: number, seed: number) {
  const g = new THREE.IcosahedronGeometry(radius, detail);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const rand = rng(seed);
  const moved = new Map<string, number>();
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const key = `${v.x.toFixed(3)},${v.y.toFixed(3)},${v.z.toFixed(3)}`;
    if (!moved.has(key)) moved.set(key, 1 + (rand() - 0.5) * jitter);
    v.multiplyScalar(moved.get(key)!);
    pos.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  return g;
}

export const PALETTE = {
  deckA: 0xd98c5f, deckB: 0xcb7d52, rim: 0xb86a43, rock: 0x7a4430, rockDark: 0x5c3224,
  suit: 0xf3f5fb, accent: 0x20b8c8, orange: 0xff8a2a, cyan: 0x5ff3ff, magenta: 0xff5fd2,
  purple: 0x7b68d9, metal: 0x8d9ab5, dark: 0x252b44, yellow: 0xffd23f, green: 0x6fdc6f,
};

// ---------- o herói (astronauta chibi) ----------
export interface Appearance {
  height: number;          // em metros (1.78 = escala 1)
  uniformColor: string;    // cor dos detalhes do traje: nome de cor ou #hex
  hasCap: boolean;         // antena no capacete
  backpackStyle: "classic" | "sport" | "vintage";
}
export const DEFAULT_APPEARANCE: Appearance = { height: 1.7, uniformColor: "#20b8c8", hasCap: true, backpackStyle: "classic" };

export class CourierModel {
  group = new THREE.Group();      // posição e direção no mundo
  private body = new THREE.Group(); // escala, balanço
  private accentMat = std(PALETTE.accent, { roughness: 0.45 });
  private packMat = std(0xb8c2d6, { metalness: 0.3, roughness: 0.4 });
  private legs: THREE.Group[] = [];
  private arms: THREE.Group[] = [];
  private eyes: THREE.Mesh[] = [];
  private antenna = new THREE.Group();
  private helmet = new THREE.Group();
  private flames: THREE.Mesh[] = [];
  private nextBlink = 2;
  private walking = 0;
  hands = new THREE.Group();      // onde as caixas carregadas ficam

  constructor() {
    const suit = new THREE.MeshPhysicalMaterial({ color: PALETTE.suit, roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.4 });
    const dark = std(PALETTE.dark, { roughness: 0.6 });

    // pernas com botas
    for (const x of [-0.095, 0.095]) {
      const leg = new THREE.Group();
      leg.position.set(x, 0.3, 0);
      leg.add(mesh(new THREE.CapsuleGeometry(0.075, 0.1, 6, 12), suit, 0, -0.1, 0));
      leg.add(mesh(rbox(0.16, 0.1, 0.21, 0.045), dark, 0, -0.25, 0.025));
      this.legs.push(leg);
      this.body.add(leg);
    }
    // tronco, cinto e painel do peito
    this.body.add(mesh(new THREE.CapsuleGeometry(0.2, 0.13, 8, 16), suit, 0, 0.52, 0));
    const belt = mesh(new THREE.TorusGeometry(0.195, 0.028, 8, 24), this.accentMat, 0, 0.41, 0);
    belt.rotation.x = Math.PI / 2;
    this.body.add(belt);
    this.body.add(mesh(rbox(0.19, 0.12, 0.06, 0.025), this.accentMat, 0, 0.56, 0.175));
    [PALETTE.cyan, PALETTE.yellow, PALETTE.magenta].forEach((c, i) =>
      this.body.add(mesh(new THREE.SphereGeometry(0.017, 8, 6), glow(c, 2.5), -0.05 + i * 0.05, 0.56, 0.208)));
    // braços com luvas (o grupo gira no ombro)
    for (const side of [-1, 1]) {
      const arm = new THREE.Group();
      arm.position.set(side * 0.22, 0.66, 0);
      const upper = mesh(new THREE.CapsuleGeometry(0.06, 0.14, 6, 10), suit, side * 0.02, -0.12, 0);
      upper.rotation.z = side * 0.18;
      arm.add(upper, mesh(new THREE.SphereGeometry(0.075, 12, 10), this.accentMat, side * 0.045, -0.27, 0));
      this.arms.push(arm);
      this.body.add(arm);
    }
    this.body.add(mesh(new THREE.TorusGeometry(0.15, 0.035, 8, 20), std(PALETTE.metal, { metalness: 0.6, roughness: 0.3 }), 0, 0.73, 0)).children.at(-1)!.rotation.x = Math.PI / 2;

    // capacete grande (cabeça grande = fofo)
    this.helmet.position.y = 0.98;
    this.helmet.add(mesh(new THREE.SphereGeometry(0.3, 32, 24), suit));
    const visorMat = new THREE.MeshPhysicalMaterial({
      color: 0x101735, roughness: 0.06, metalness: 0.4, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 2,
    });
    const visor = mesh(new THREE.SphereGeometry(0.306, 32, 20, Math.PI / 2 - 0.95, 1.9, Math.PI * 0.3, Math.PI * 0.4), visorMat);
    visor.castShadow = false;
    this.helmet.add(visor);
    // olhos de LED no visor + sorriso
    const eyeMat = glow(PALETTE.cyan, 3);
    for (const x of [-0.085, 0.085]) {
      const eye = mesh(new THREE.CapsuleGeometry(0.028, 0.045, 4, 8), eyeMat, x, 0.01, 0.297);
      eye.castShadow = false;
      this.eyes.push(eye);
      this.helmet.add(eye);
    }
    const smile = mesh(new THREE.TorusGeometry(0.035, 0.009, 6, 14, Math.PI), eyeMat, 0, -0.075, 0.297);
    smile.rotation.z = Math.PI;
    this.helmet.add(smile);
    // "orelhas" do capacete
    for (const side of [-1, 1]) {
      const ear = mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.07, 20), this.accentMat, side * 0.29, 0, 0);
      ear.rotation.z = Math.PI / 2;
      this.helmet.add(ear, mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.075, 16), glow(PALETTE.orange, 1.5), side * 0.3, 0, 0));
      this.helmet.children.at(-1)!.rotation.z = Math.PI / 2;
    }
    // antena (vale como o "boné" do crachá)
    const stick = mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.18, 6), std(PALETTE.metal, { metalness: 0.7 }), 0, 0.09, 0);
    this.antenna.add(stick, mesh(new THREE.SphereGeometry(0.04, 12, 10), glow(PALETTE.orange, 2.5), 0, 0.2, 0));
    this.antenna.position.set(0.13, 0.25, -0.04);
    this.antenna.rotation.z = -0.35;
    this.helmet.add(this.antenna);
    this.body.add(this.helmet);

    // jetpack com chamas
    const pack = new THREE.Group();
    pack.position.set(0, 0.56, -0.23);
    pack.add(mesh(rbox(0.32, 0.34, 0.17, 0.06), this.packMat));
    pack.add(mesh(rbox(0.2, 0.05, 0.03, 0.015), glow(PALETTE.cyan, 2), 0, 0.08, -0.09));
    for (const x of [-0.08, 0.08]) {
      pack.add(mesh(new THREE.CylinderGeometry(0.05, 0.065, 0.1, 14), std(PALETTE.dark, { metalness: 0.6 }), x, -0.21, 0));
      const flame = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.25, 12),
        new THREE.MeshBasicMaterial({ color: 0xffa84a, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
      flame.position.set(x, -0.38, 0);
      flame.rotation.x = Math.PI;
      flame.scale.setScalar(0.001);
      this.flames.push(flame);
      pack.add(flame);
    }
    this.body.add(pack);

    this.hands.position.set(0, 0.52, 0.34);
    this.body.add(this.hands);
    this.group.add(this.body);
  }

  setAppearance(a: Partial<Appearance>) {
    const full = { ...DEFAULT_APPEARANCE, ...a };
    this.body.scale.setScalar(THREE.MathUtils.clamp(full.height / 1.78, 0.6, 1.35));
    try { this.accentMat.color.set(full.uniformColor); } catch { this.accentMat.color.set(PALETTE.accent); }
    this.antenna.visible = full.hasCap;
    this.packMat.color.set(full.backpackStyle === "sport" ? 0xff5a4f : full.backpackStyle === "vintage" ? 0xb08d57 : 0xb8c2d6);
  }

  get heightScale() { return this.body.scale.y; }

  /** Braço direito acenando (chamado a cada quadro enquanto dura o aceno). */
  waveArm(time: number) {
    this.arms[1].rotation.x = -2.6;
    this.arms[1].rotation.z = 0.4 + Math.sin(time * 14) * 0.35;
  }

  /** Passo de caminhada (t de 0 a 1). */
  stride(t: number) {
    this.walking = 1;
    const s = Math.sin(t * Math.PI * 2);
    this.legs[0].rotation.x = s * 0.6;
    this.legs[1].rotation.x = -s * 0.6;
    if (!this.carrying) { this.arms[0].rotation.x = -s * 0.5; this.arms[1].rotation.x = s * 0.5; }
    this.body.position.y = Math.abs(s) * 0.05;
  }

  rest() {
    this.walking = 0;
    this.legs.forEach((l) => (l.rotation.x = 0));
    this.body.position.y = 0;
  }

  thrust(on: boolean) {
    this.flames.forEach((f) => f.scale.setScalar(on ? 1 : 0.001));
  }

  private get carrying() {
    return this.hands.children.length > 0;
  }

  /** Animações contínuas: respirar, piscar, braços segurando a caixa. */
  update(time: number) {
    if (!this.walking) {
      this.body.position.y = Math.sin(time * 2.4) * 0.012;
      this.helmet.rotation.z = Math.sin(time * 1.3) * 0.04;
    }
    this.arms[1].rotation.z *= 0.85;
    const armTarget = this.carrying ? -1.25 : this.walking ? null : 0;
    if (armTarget !== null) this.arms.forEach((a) => (a.rotation.x += (armTarget - a.rotation.x) * 0.2));
    if (time > this.nextBlink) {
      this.eyes.forEach((e) => (e.scale.y = 0.15));
      if (time > this.nextBlink + 0.12) {
        this.eyes.forEach((e) => (e.scale.y = 1));
        this.nextBlink = time + 2 + Math.random() * 3;
      }
    }
    this.flames.forEach((f) => { if (f.scale.x > 0.01) f.scale.y = 0.8 + Math.random() * 0.5; });
  }
}

// ---------- objetos do mundo ----------

/** Caixa de suprimentos (o "pacote"). */
export function makePackage(): THREE.Group {
  const g = new THREE.Group();
  const shell = std(0xe8edf6, { metalness: 0.25, roughness: 0.35 });
  g.add(mesh(rbox(0.42, 0.34, 0.42, 0.05), shell, 0, 0.17, 0));
  for (const y of [0.08, 0.26]) g.add(mesh(rbox(0.435, 0.04, 0.435, 0.015), std(PALETTE.orange), 0, y, 0));
  g.add(mesh(rbox(0.2, 0.06, 0.02, 0.01), glow(PALETTE.cyan, 2.2), 0, 0.17, 0.215));
  const handle = mesh(new THREE.TorusGeometry(0.07, 0.015, 6, 14, Math.PI), std(PALETTE.dark), 0, 0.34, 0);
  g.add(handle);
  return g;
}

/** Balcão holográfico com a Chefe Marga (de headset, como no suporte ao cliente). */
export function makeCounter(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(0.95, 0.6, 0.7, 0.08), std(0x3b3f73, { roughness: 0.4 }), 0, 0.3, 0.05));
  g.add(mesh(rbox(1.0, 0.06, 0.78, 0.03), std(0xd8deea, { metalness: 0.3, roughness: 0.3 }), 0, 0.62, 0.05));
  g.add(mesh(rbox(0.9, 0.05, 0.02, 0.01), glow(PALETTE.cyan, 2), 0, 0.42, 0.405));
  // tela holográfica
  const holo = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.26),
    new THREE.MeshBasicMaterial({ color: 0x5ff3ff, transparent: true, opacity: 0.2, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }));
  holo.position.set(-0.22, 0.9, 0.2);
  holo.rotation.y = 0.3;
  holo.name = "holo";
  g.add(holo);
  // Marga (atrás do balcão, olhando para +z)
  const m = new THREE.Group();
  m.position.set(0.12, 0.3, -0.18);
  const skin = std(0xc98b5e), hair = std(0x3a2418);
  m.add(mesh(new THREE.CapsuleGeometry(0.19, 0.2, 8, 14), std(0x8a4fd8), 0, 0.5, 0));
  m.add(mesh(new THREE.SphereGeometry(0.22, 24, 18), skin, 0, 0.93, 0));
  m.add(mesh(new THREE.SphereGeometry(0.235, 24, 18, 0, Math.PI * 2, 0, Math.PI * 0.55), hair, 0, 0.95, -0.01));
  m.add(mesh(new THREE.SphereGeometry(0.1, 14, 10), hair, 0, 1.15, -0.12));
  for (const x of [-0.075, 0.075]) {
    m.add(mesh(new THREE.SphereGeometry(0.03, 10, 8), std(0x15151f), x, 0.92, 0.2));
    m.add(mesh(new THREE.SphereGeometry(0.009, 6, 6), glow(0xffffff, 1), x + 0.01, 0.935, 0.226));
  }
  const headset = mesh(new THREE.TorusGeometry(0.235, 0.018, 6, 20, Math.PI), std(PALETTE.dark), 0, 0.95, 0);
  headset.rotation.z = 0;
  m.add(headset, mesh(new THREE.SphereGeometry(0.05, 10, 8), std(PALETTE.orange), 0.23, 0.92, 0));
  const mic = mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.16, 6), std(PALETTE.dark), 0.2, 0.86, 0.1);
  mic.rotation.x = Math.PI / 2.6;
  m.add(mic);
  g.add(m);
  g.userData.dropY = 0.66;
  return g;
}

/** Pedra com cristais (as casas "#" do mapa). */
export function makeCrystalRock(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const rock = mesh(rockGeometry(0.38, 1, 0.35, seed), std(0x6a5a9a, { flatShading: true, roughness: 0.8 }), 0, 0.22, 0);
  rock.scale.set(1.1, 0.75, 1.0);
  g.add(rock);
  const colors = [PALETTE.cyan, PALETTE.magenta, 0x9b7bff];
  for (let i = 0; i < 4; i++) {
    const h = 0.35 + rand() * 0.4;
    const c = mesh(new THREE.OctahedronGeometry(0.11, 0), glow(colors[i % 3], 1.4), (rand() - 0.5) * 0.4, 0.38 + h * 0.3, (rand() - 0.5) * 0.4);
    c.scale.set(1, h * 3, 1);
    c.rotation.set((rand() - 0.5) * 0.7, rand() * 3, (rand() - 0.5) * 0.7);
    g.add(c);
  }
  return g;
}

/** Esteira com setas amarelas que andam. */
export function makeBelt(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(1, 0.26, 0.86, 0.05), std(PALETTE.metal, { metalness: 0.5, roughness: 0.35 }), 0, 0.13, 0));
  g.add(mesh(rbox(1.0, 0.03, 0.72, 0.01), std(0x22263b, { roughness: 0.8 }), 0, 0.27, 0));
  const s = new THREE.Shape();
  s.moveTo(-0.1, 0.16); s.lineTo(0.06, 0); s.lineTo(-0.1, -0.16); s.lineTo(-0.02, -0.16); s.lineTo(0.14, 0); s.lineTo(-0.02, 0.16); s.closePath();
  const geo = new THREE.ShapeGeometry(s);
  geo.rotateX(-Math.PI / 2);
  const mat = glow(PALETTE.yellow, 1.6);
  const arrows = new THREE.Group();
  arrows.name = "belt-arrows";
  for (let i = 0; i < 3; i++) {
    const a = new THREE.Mesh(geo, mat);
    a.position.set(-0.33 + i * 0.33, 0.29, 0);
    arrows.add(a);
  }
  g.add(arrows);
  return g;
}

/** Plataforma de teletransporte. */
export function makePortal(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(new THREE.CylinderGeometry(0.45, 0.5, 0.1, 32), std(PALETTE.metal, { metalness: 0.6, roughness: 0.3 }), 0, 0.05, 0));
  const ring = mesh(new THREE.TorusGeometry(0.36, 0.035, 10, 36), glow(PALETTE.cyan, 3), 0, 0.11, 0);
  ring.rotation.x = Math.PI / 2;
  g.add(ring);
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 1.6, 32, 1, true),
    new THREE.MeshBasicMaterial({ color: 0x8ffcff, transparent: true, opacity: 0.2, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  beam.position.y = 0.9;
  beam.name = "portal-beam";
  g.add(beam);
  return g;
}

/** Plantinha alienígena (enfeite da borda da ilha). */
export function makePlant(seed: number): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const pink = rand() > 0.5;
  const mat = std(pink ? 0xff6fae : 0x58c978, { roughness: 0.5 });
  const n = 2 + Math.floor(rand() * 3);
  for (let i = 0; i < n; i++) {
    const h = 0.12 + rand() * 0.22;
    const stem = mesh(new THREE.CapsuleGeometry(0.035, h, 4, 8), mat, (rand() - 0.5) * 0.14, h / 2 + 0.03, (rand() - 0.5) * 0.14);
    stem.rotation.set((rand() - 0.5) * 0.6, 0, (rand() - 0.5) * 0.6);
    g.add(stem);
    if (pink) g.add(mesh(new THREE.SphereGeometry(0.04, 8, 6), glow(0xffd1ec, 1.2), stem.position.x, h + 0.07, stem.position.z));
  }
  return g;
}

/** Cristal solto (enfeite da borda). */
export function makeCrystal(seed: number): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const color = [PALETTE.cyan, PALETTE.magenta, 0x9b7bff][Math.floor(rand() * 3)];
  for (let i = 0; i < 3; i++) {
    const h = 0.15 + rand() * 0.25;
    const c = mesh(new THREE.OctahedronGeometry(0.06, 0), glow(color, 1.6), (rand() - 0.5) * 0.12, h * 0.6, (rand() - 0.5) * 0.12);
    c.scale.set(1, h * 6, 1);
    c.rotation.set((rand() - 0.5) * 0.8, rand() * 3, (rand() - 0.5) * 0.8);
    g.add(c);
  }
  return g;
}

/** A nave Pardal: pequena, redonda, com cabine de vidro e motores acesos. */
export function makeShip(): THREE.Group {
  const g = new THREE.Group();
  const hull = new THREE.MeshPhysicalMaterial({ color: 0xd9dde8, roughness: 0.45, clearcoat: 0.4, clearcoatRoughness: 0.3 });
  const body = mesh(new THREE.CapsuleGeometry(0.32, 0.9, 10, 20), hull);
  body.rotation.z = Math.PI / 2;
  body.name = "ship-hull";
  g.add(body);
  for (const x of [-0.15, 0.25]) {
    const band = mesh(new THREE.TorusGeometry(0.325, 0.03, 8, 28), std(PALETTE.orange), x, 0, 0);
    band.rotation.y = Math.PI / 2;
    g.add(band);
  }
  const glass = new THREE.MeshPhysicalMaterial({ color: 0x7fe9ff, roughness: 0.05, metalness: 0.1, transmission: 0, clearcoat: 1, emissive: 0x1a6f8a, emissiveIntensity: 0.25 });
  g.add(mesh(new THREE.SphereGeometry(0.22, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), glass, 0.35, 0.18, 0));
  // asas
  const wing = new THREE.Shape();
  wing.moveTo(0, 0); wing.lineTo(0.55, 0); wing.lineTo(0.25, 0.55); wing.lineTo(0.05, 0.55); wing.closePath();
  const wingGeo = new THREE.ExtrudeGeometry(wing, { depth: 0.05, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 });
  for (const side of [-1, 1]) {
    const w = mesh(wingGeo, std(PALETTE.orange, { roughness: 0.45 }), -0.35, -0.05, side * 0.25);
    w.rotation.x = side * Math.PI / 2;
    g.add(w);
  }
  const fin = mesh(wingGeo, std(PALETTE.accent), -0.45, 0.2, -0.025);
  fin.scale.set(0.7, 0.6, 1);
  g.add(fin);
  // motores
  for (const z of [-0.14, 0.14]) {
    const eng = mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.22, 16), std(PALETTE.dark, { metalness: 0.6, roughness: 0.3 }), -0.72, -0.05, z);
    eng.rotation.z = Math.PI / 2;
    g.add(eng);
    const fire = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.4, 12),
      new THREE.MeshBasicMaterial({ color: 0xff9a3c, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false }));
    fire.position.set(-0.98, -0.05, z);
    fire.rotation.z = Math.PI / 2;
    fire.name = "ship-fire";
    g.add(fire);
  }
  return g;
}

/** Mundo Programável: pardal.color = "red" pinta o casco da nave. */
export function paintShip(ship: THREE.Object3D, color: string | null | undefined) {
  const hull = ship.getObjectByName("ship-hull") as THREE.Mesh | undefined;
  if (!hull) return;
  const mat = hull.material as THREE.MeshPhysicalMaterial;
  try { mat.color.set(color && color !== "white" ? color : 0xd9dde8); } catch { mat.color.set(0xd9dde8); }
}

/** Pip, o drone: esfera branca com faixa de visor e um olho que brilha. */
export function makePip(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(new THREE.SphereGeometry(0.14, 24, 18), new THREE.MeshPhysicalMaterial({ color: 0xf5f7fc, roughness: 0.3, clearcoat: 1 })));
  const band = mesh(new THREE.SphereGeometry(0.143, 24, 8, Math.PI / 2 - 0.9, 1.8, Math.PI * 0.38, Math.PI * 0.22), std(0x121a33, { roughness: 0.1, metalness: 0.4 }));
  g.add(band);
  g.add(mesh(new THREE.SphereGeometry(0.035, 12, 10), glow(PALETTE.cyan, 3), 0, 0.005, 0.135));
  const ring = mesh(new THREE.TorusGeometry(0.18, 0.012, 6, 28), glow(PALETTE.orange, 1.2));
  ring.rotation.x = Math.PI / 2;
  ring.name = "pip-ring";
  g.add(ring);
  g.add(mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.1, 6), std(PALETTE.metal), 0, 0.18, 0), mesh(new THREE.SphereGeometry(0.022, 8, 6), glow(PALETTE.magenta, 2), 0, 0.24, 0));
  return g;
}

// ---------- Mundos 1 e 2: deserto de Tarsis e campos de Vela ----------
export interface Theme { deckA: number; deckB: number; rim: number; rock: number; rockDark: number; deco: "space" | "desert" | "meadow" | "forest" | "ocean" | "storm" | "castle" | "observatory" | "desk" }
export const THEMES: Record<string, Theme> = {
  station: { deckA: PALETTE.deckA, deckB: PALETTE.deckB, rim: PALETTE.rim, rock: PALETTE.rock, rockDark: PALETTE.rockDark, deco: "space" },
  desert: { deckA: 0xe8c07a, deckB: 0xdcb26a, rim: 0xc99a52, rock: 0x9a6a3a, rockDark: 0x7a4f2a, deco: "desert" },
  meadow: { deckA: 0x86c46a, deckB: 0x79b85e, rim: 0x8a6a44, rock: 0x6e5236, rockDark: 0x523c28, deco: "meadow" },
  forest: { deckA: 0x4fae7a, deckB: 0x45a06f, rim: 0x5a4632, rock: 0x4a3b2c, rockDark: 0x352a20, deco: "forest" },
  ocean: { deckA: 0x3d8fb8, deckB: 0x347fa6, rim: 0x2a5d78, rock: 0x1f4a63, rockDark: 0x16364a, deco: "ocean" },
  storm: { deckA: 0x5a6274, deckB: 0x4f5768, rim: 0x3a4152, rock: 0x2c3140, rockDark: 0x20242f, deco: "storm" },
  castle: { deckA: 0x8a8ca4, deckB: 0x7c7e96, rim: 0x5c5e78, rock: 0x45475e, rockDark: 0x34364a, deco: "castle" },
  observatory: { deckA: 0xb8875a, deckB: 0xa8784e, rim: 0x8a5e38, rock: 0x5e4630, rockDark: 0x463424, deco: "observatory" },
  desk: { deckA: 0xc9a27a, deckB: 0xbd956c, rim: 0x9a7350, rock: 0x6e5238, rockDark: 0x56402c, deco: "desk" },
  hangar: { deckA: 0x8f9bb0, deckB: 0x818da2, rim: 0x5d6880, rock: 0x434c60, rockDark: 0x313848, deco: "space" },
  core: { deckA: 0x5b4f8a, deckB: 0x51467c, rim: 0x3c3366, rock: 0x2c2650, rockDark: 0x1f1a3c, deco: "space" },
};

/** Cisterna de Tarsis: tanque com a água aparecendo pela janela de vidro. */
export function makeCistern(level = 0.6): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(new THREE.CylinderGeometry(0.36, 0.4, 0.9, 20), std(0xd9b98a, { roughness: 0.7 }), 0, 0.45, 0));
  g.add(mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.06, 20), std(0x9a6a3a), 0, 0.92, 0));
  const water = mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.8 * level, 20), glow(0x3fb8ff, 0.6), 0, 0.05 + 0.4 * level, 0.08);
  water.material = new THREE.MeshStandardMaterial({ color: 0x3fb8ff, emissive: 0x1f6fbf, emissiveIntensity: 0.6, transparent: true, opacity: 0.85 });
  g.add(water);
  for (const y of [0.25, 0.65]) {
    const ring = mesh(new THREE.TorusGeometry(0.385, 0.02, 6, 24), std(PALETTE.metal, { metalness: 0.6 }), 0, y, 0);
    ring.rotation.x = Math.PI / 2;
    g.add(ring);
  }
  return g;
}

/** Cúpula (casa) de Tarsis. */
export function makeDome(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const s = 0.38 + rand() * 0.12;
  g.add(mesh(new THREE.SphereGeometry(s, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(0xf2e0c0, { roughness: 0.6 }), 0, 0, 0));
  g.add(mesh(new THREE.CircleGeometry(0.12, 16), std(0x3a2a20), 0, 0.12, s - 0.01));
  const win = mesh(new THREE.CircleGeometry(0.06, 12), glow(PALETTE.yellow, 1.4), 0.18, s * 0.6, s * 0.72);
  win.lookAt(0.5, s * 0.9, 2);
  g.add(win);
  return g;
}

/** Cacto (enfeite do deserto). */
export function makeCactus(seed: number): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const mat = std(0x4f9a52, { roughness: 0.6 });
  const h = 0.25 + rand() * 0.2;
  g.add(mesh(new THREE.CapsuleGeometry(0.05, h, 4, 8), mat, 0, h / 2 + 0.05, 0));
  if (rand() > 0.4) {
    const arm = mesh(new THREE.CapsuleGeometry(0.03, 0.1, 4, 8), mat, 0.07, h * 0.6, 0);
    arm.rotation.z = -0.5;
    g.add(arm);
  }
  return g;
}

/** Tufo de grama com florzinha (enfeite do campo). */
export function makeGrass(seed: number): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const mat = std(0x5fae4a, { roughness: 0.7 });
  for (let i = 0; i < 4; i++) {
    const b = mesh(new THREE.ConeGeometry(0.025, 0.16 + rand() * 0.1, 4), mat, (rand() - 0.5) * 0.12, 0.09, (rand() - 0.5) * 0.12);
    b.rotation.set((rand() - 0.5) * 0.5, 0, (rand() - 0.5) * 0.5);
    g.add(b);
  }
  if (rand() > 0.5) g.add(mesh(new THREE.SphereGeometry(0.035, 8, 6), glow(rand() > 0.5 ? 0xffe14a : 0xff7ab8, 0.8), 0, 0.2, 0));
  return g;
}

/** Moinho de Vela: as pás giram conforme a máquina ligada (lento, rápido, travado). */
export function makeMill(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(new THREE.CylinderGeometry(0.14, 0.24, 1.3, 10), std(0xe9e1d0, { roughness: 0.6 }), 0, 0.65, 0));
  g.add(mesh(new THREE.ConeGeometry(0.2, 0.25, 10), std(0xb5543a), 0, 1.42, 0));
  const hub = new THREE.Group();
  hub.name = "mill-blades";
  hub.position.set(0, 1.2, 0.2);
  for (let i = 0; i < 4; i++) {
    const blade = mesh(new THREE.BoxGeometry(0.1, 0.55, 0.02), std(0xf6efe2), 0, 0.3, 0);
    const arm = new THREE.Group();
    arm.add(blade);
    arm.rotation.z = (i * Math.PI) / 2;
    hub.add(arm);
  }
  hub.add(mesh(new THREE.SphereGeometry(0.05, 8, 6), std(PALETTE.metal), 0, 0, 0));
  g.add(hub);
  g.userData.spin = 0.4;
  return g;
}

/** Bomba d'água: a luz fica verde quando liga. */
export function makePump(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(0.5, 0.4, 0.4, 0.06), std(0x3c6fa8, { metalness: 0.3, roughness: 0.4 }), 0, 0.2, 0));
  g.add(mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.5, 10), std(PALETTE.metal, { metalness: 0.6 }), 0.18, 0.5, 0));
  const light = mesh(new THREE.SphereGeometry(0.06, 10, 8), glow(0xff5a4a, 1.6), -0.12, 0.45, 0.12);
  light.name = "pump-light";
  g.add(light);
  return g;
}

/** Aspersor: espirra água quando a bomba liga. */
export function makeSprinkler(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.3, 8), std(PALETTE.metal, { metalness: 0.6 }), 0, 0.15, 0));
  g.add(mesh(new THREE.SphereGeometry(0.05, 8, 6), std(0x3c6fa8), 0, 0.32, 0));
  const spray = new THREE.Group();
  spray.name = "spray";
  spray.visible = false;
  const mat = new THREE.MeshBasicMaterial({ color: 0x9fe0ff, transparent: true, opacity: 0.8 });
  for (let i = 0; i < 10; i++) {
    const drop = new THREE.Mesh(new THREE.SphereGeometry(0.025, 6, 4), mat);
    drop.userData.a = (i / 10) * Math.PI * 2;
    spray.add(drop);
  }
  spray.position.y = 0.32;
  g.add(spray);
  return g;
}

/** Canteiro de uma cultura (milho, feijão, braquiária). Quando irrigado, fica mais verde. */
export function makeCrop(kind: string): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(0.9, 0.1, 0.9, 0.03), std(0x6b4a2e, { roughness: 0.9 }), 0, 0.05, 0));
  const color = kind === "milho" ? 0xd8c24a : kind === "feijao" ? 0x7aa84a : 0x9fbf5a;
  const mat = std(color, { roughness: 0.6 });
  g.userData.cropMat = mat;
  for (let i = 0; i < 9; i++) {
    const x = ((i % 3) - 1) * 0.27, z = (Math.floor(i / 3) - 1) * 0.27;
    const h = kind === "milho" ? 0.4 : kind === "feijao" ? 0.22 : 0.16;
    g.add(mesh(new THREE.ConeGeometry(0.06, h, 5), mat, x, 0.1 + h / 2, z));
  }
  return g;
}

// ---------- Mundo 3 (Miral): robô R-07, frutos, árvores flutuantes e o cofre ----------
/** R-07, o robô coletor: corpo de caixinha, cabeça redonda, um olho só e antena. */
export function makeRobot(): THREE.Group {
  const g = new THREE.Group();
  const body = new THREE.MeshPhysicalMaterial({ color: 0xf4b740, roughness: 0.35, clearcoat: 0.6 });
  g.add(mesh(rbox(0.36, 0.3, 0.3, 0.08), body, 0, 0.2, 0));
  g.add(mesh(new THREE.SphereGeometry(0.17, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xf7f2e6, roughness: 0.3, clearcoat: 1 }), 0, 0.48, 0));
  const eye = mesh(new THREE.SphereGeometry(0.06, 14, 10), glow(0x55e0ff, 2.5), 0, 0.5, 0.14);
  eye.name = "robot-eye";
  g.add(eye);
  g.add(mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.16, 6), std(PALETTE.metal, { metalness: 0.6 }), 0, 0.72, 0));
  g.add(mesh(new THREE.SphereGeometry(0.035, 10, 8), glow(0xff5a7a, 2), 0, 0.81, 0));
  // hélice embaixo (ele flutua)
  const prop = new THREE.Group();
  prop.name = "robot-prop";
  for (const r of [0, Math.PI / 2]) {
    const blade = mesh(rbox(0.4, 0.02, 0.06, 0.01), std(0x6b7280, { metalness: 0.4 }));
    blade.rotation.y = r;
    prop.add(blade);
  }
  prop.position.y = 0.02;
  g.add(prop);
  g.add(mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0x6b7280), 0, 0.04, 0));
  return g;
}

/** Fruto de Miral (maçã-azul) com folhinha. */
export function makeFruit(seed = 1, fixed?: number): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const color = fixed ?? [0x5b8cff, 0x7b6bff, 0xff7ab8][Math.floor(rand() * 3)];
  g.add(mesh(new THREE.SphereGeometry(0.15, 18, 14), std(color, { emissive: color, emissiveIntensity: 0.25, roughness: 0.35 }), 0, 0.2, 0));
  const leaf = mesh(new THREE.SphereGeometry(0.06, 8, 6), std(0x3fae5a), 0.05, 0.37, 0);
  leaf.scale.set(1.4, 0.4, 0.8);
  g.add(leaf);
  g.add(mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.06, 5), std(0x5a4632), 0, 0.36, 0));
  g.name = "fruit";
  return g;
}

/** Árvore flutuante: tronco curto e copa de bolas, com raízes soltas embaixo. */
export function makeTree(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  g.add(mesh(new THREE.CylinderGeometry(0.08, 0.12, 0.7, 8), std(0x6b4a2e, { roughness: 0.9 }), 0, 0.35, 0));
  const leafMat = std([0x3f9f5f, 0x4fb86a, 0x2f8a55][Math.floor(rand() * 3)], { flatShading: true, roughness: 0.7 });
  for (let i = 0; i < 4; i++) {
    const r = 0.28 + rand() * 0.14;
    g.add(mesh(new THREE.IcosahedronGeometry(r, 0), leafMat, (rand() - 0.5) * 0.35, 0.8 + rand() * 0.3, (rand() - 0.5) * 0.35));
  }
  return g;
}

/** Marca de copa visitada (anel brilhante no chão). */
export function makeMark(): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.04, 8, 28), glow(0x7dffb0, 2.2));
  m.rotation.x = Math.PI / 2;
  m.position.y = 0.04;
  m.name = "mark";
  return m;
}

/** Cofre dos robôs: caixa com visor que mostra o último chute. */
export function makeVault(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(0.7, 0.8, 0.6, 0.08), std(0x4a5578, { metalness: 0.5, roughness: 0.35 }), 0, 0.4, 0));
  const dial = mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.05, 20), std(PALETTE.metal, { metalness: 0.7 }), 0, 0.42, 0.31);
  dial.rotation.x = Math.PI / 2;
  dial.name = "vault-dial";
  g.add(dial);
  const light = mesh(new THREE.SphereGeometry(0.05, 10, 8), glow(0xff5a5a, 2), 0.22, 0.68, 0.3);
  light.name = "vault-light";
  g.add(light);
  return g;
}

/** Nym: coral bioluminescente (galhos que brilham). */
export function makeCoral(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const color = [0xff7a9c, 0xffa94d, 0x38e0ff, 0xb48cff][Math.floor(rand() * 4)];
  const mat = glow(color, 0.9);
  const n = 3 + Math.floor(rand() * 3);
  for (let i = 0; i < n; i++) {
    const h = 0.15 + rand() * 0.3;
    const b = mesh(new THREE.CapsuleGeometry(0.03, h, 4, 8), mat, (rand() - 0.5) * 0.15, h / 2 + 0.03, (rand() - 0.5) * 0.15);
    b.rotation.set((rand() - 0.5) * 0.9, 0, (rand() - 0.5) * 0.9);
    g.add(b);
  }
  return g;
}

/** Nym: alga comprida que balança (o nome "kelp" faz a cena animar). */
export function makeKelp(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const mat = std(0x2fae6a, { roughness: 0.6 });
  for (let i = 0; i < 3; i++) {
    const h = 0.4 + rand() * 0.5;
    const k = mesh(new THREE.CapsuleGeometry(0.025, h, 4, 6), mat, (rand() - 0.5) * 0.12, h / 2, (rand() - 0.5) * 0.12);
    k.name = "kelp";
    g.add(k);
  }
  return g;
}

/** Nym: bolha que sobe (a cena faz subir e recomeçar). */
export function makeBubble(seed = 1): THREE.Mesh {
  const rand = rng(seed);
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.04 + rand() * 0.05, 10, 8),
    new THREE.MeshStandardMaterial({ color: 0xbff4ff, transparent: true, opacity: 0.45, roughness: 0.1 }));
  m.name = "bubble";
  return m;
}

/** Caligo: poste para-raios com lâmpada que pisca. */
export function makeStormPole(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const rand = rng(seed);
  const h = 0.6 + rand() * 0.4;
  g.add(mesh(new THREE.CylinderGeometry(0.025, 0.04, h, 8), std(PALETTE.metal, { metalness: 0.7, roughness: 0.3 }), 0, h / 2, 0));
  const bulb = mesh(new THREE.SphereGeometry(0.05, 10, 8), glow(rand() > 0.5 ? 0xff3df0 : 0x6be4ff, 2.2), 0, h + 0.04, 0);
  bulb.name = "storm-bulb";
  g.add(bulb);
  return g;
}

/** Castelo: tocha com chama que tremula. */
export function makeTorch(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.5, 8), std(0x5a3d26, { roughness: 0.9 }), 0, 0.25, 0));
  const flame = mesh(new THREE.ConeGeometry(0.07, 0.18, 8), glow(0xffa53d, 2.4), 0, 0.6, 0);
  flame.name = "flame";
  g.add(flame);
  return g;
}

/** Orun: telescópio de bronze num tripé (o tubo gira devagar procurando registros no céu). */
export function makeTelescope(): THREE.Group {
  const g = new THREE.Group();
  const bronze = std(0xc8893f, { roughness: 0.35, metalness: 0.6 });
  const dark = std(0x5a3d26, { roughness: 0.8 });
  for (let i = 0; i < 3; i++) {
    const leg = mesh(new THREE.CylinderGeometry(0.02, 0.025, 0.62, 6), dark, 0, 0.28, 0);
    leg.rotation.set(0.32, (i * Math.PI * 2) / 3, 0, "YXZ");
    leg.position.set(Math.sin((i * Math.PI * 2) / 3) * 0.1, 0.28, Math.cos((i * Math.PI * 2) / 3) * 0.1);
    g.add(leg);
  }
  const head = new THREE.Group();
  head.name = "telescope-head";
  head.position.y = 0.6;
  const tube = mesh(new THREE.CylinderGeometry(0.06, 0.085, 0.62, 12), bronze, 0, 0, 0);
  tube.rotation.z = Math.PI / 2.6;
  head.add(tube);
  const lens = mesh(new THREE.CircleGeometry(0.06, 12), glow(0x9fe0ff, 1.6), 0, 0, 0);
  lens.position.set(-0.27, 0.13, 0);
  lens.rotation.y = -Math.PI / 2;
  head.add(lens);
  g.add(head);
  return g;
}

/** Orun: estante com pergaminhos (.txt), tabelas (.csv) e cristais de dados (.json). */
export function makeScrollShelf(seed = 1): THREE.Group {
  const g = new THREE.Group();
  const wood = std(0x6e4a2c, { roughness: 0.85 });
  g.add(mesh(rbox(0.8, 0.06, 0.28, 0.02), wood, 0, 0.03, 0));
  g.add(mesh(rbox(0.8, 0.05, 0.28, 0.02), wood, 0, 0.42, 0));
  g.add(mesh(rbox(0.8, 0.05, 0.28, 0.02), wood, 0, 0.82, 0));
  g.add(mesh(rbox(0.05, 0.85, 0.28, 0.02), wood, -0.38, 0.42, 0));
  g.add(mesh(rbox(0.05, 0.85, 0.28, 0.02), wood, 0.38, 0.42, 0));
  const colors = [0xf2e3c2, 0xe8d3a8, 0x9fd7c7, 0xc9b3f0];
  for (let row = 0; row < 2; row++) {
    for (let k = 0; k < 4; k++) {
      const c = colors[(seed + row * 3 + k) % colors.length];
      const scroll = mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.22, 10), std(c, { roughness: 0.7 }), -0.25 + k * 0.17, 0.12 + row * 0.4, 0);
      scroll.rotation.z = Math.PI / 2;
      g.add(scroll);
    }
  }
  return g;
}

/** Terra: luminária de mesa (a luz pisca quando o selo é conferido). */
export function makeDeskLamp(): THREE.Group {
  const g = new THREE.Group();
  const metal = std(0x2d3b48, { roughness: 0.4, metalness: 0.5 });
  g.add(mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.04, 16), metal, 0, 0.02, 0));
  const arm = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.5, 6), metal, 0, 0.27, 0);
  arm.rotation.z = 0.25;
  g.add(arm);
  const shade = mesh(new THREE.ConeGeometry(0.11, 0.14, 14, 1, true), std(0xf28c28, { roughness: 0.5, side: THREE.DoubleSide }), -0.08, 0.53, 0);
  shade.rotation.z = -0.9;
  g.add(shade);
  const bulb = mesh(new THREE.SphereGeometry(0.035, 10, 8), glow(0xfff2a8, 2.2), -0.11, 0.5, 0);
  bulb.name = "lamp-bulb";
  g.add(bulb);
  return g;
}

/** Castelo: porta viva (arco de pedra com porta roxa e olhinhos que piscam). */
export function makeDoor(): THREE.Group {
  const g = new THREE.Group();
  const stone = std(0x6c6e88, { roughness: 0.8, flatShading: true });
  g.add(mesh(rbox(0.16, 1.0, 0.2, 0.03), stone, -0.38, 0.5, 0));
  g.add(mesh(rbox(0.16, 1.0, 0.2, 0.03), stone, 0.38, 0.5, 0));
  g.add(mesh(rbox(0.92, 0.18, 0.22, 0.03), stone, 0, 1.05, 0));
  const door = mesh(rbox(0.6, 0.9, 0.08, 0.03), std(0x7a3fbf, { roughness: 0.5 }), 0, 0.45, 0);
  door.name = "door-leaf";
  g.add(door);
  for (const x of [-0.12, 0.12]) {
    const eye = mesh(new THREE.SphereGeometry(0.045, 10, 8), glow(0xfff2a8, 2), x, 0.62, 0.05);
    eye.name = "door-eye";
    g.add(eye);
  }
  return g;
}

// ---------- 🎮 hub andável: moradores e estações ----------

export interface NpcLook { skin: number; hair: number; shirt: number; beard?: boolean; apron?: number; hat?: number; bun?: boolean; glasses?: boolean }

/** Morador chibi (Seu Bento, Tia Nanda...): mesmo estilo da Marga, olhando para +z. */
export function makeNpc(look: NpcLook): THREE.Group {
  const g = new THREE.Group();
  const skin = std(look.skin), hair = std(look.hair);
  g.add(mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.28, 10), std(0x2d3550), -0.08, 0.14, 0));
  g.add(mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.28, 10), std(0x2d3550), 0.08, 0.14, 0));
  g.add(mesh(new THREE.CapsuleGeometry(0.19, 0.22, 8, 14), std(look.shirt), 0, 0.5, 0));
  if (look.apron) g.add(mesh(rbox(0.3, 0.32, 0.04, 0.02), std(look.apron), 0, 0.45, 0.19));
  for (const side of [-1, 1]) g.add(mesh(new THREE.CapsuleGeometry(0.055, 0.2, 6, 10), std(look.shirt), side * 0.24, 0.5, 0)).children.at(-1)!.rotation.z = side * 0.25;
  g.add(mesh(new THREE.SphereGeometry(0.22, 24, 18), skin, 0, 0.93, 0));
  g.add(mesh(new THREE.SphereGeometry(0.235, 24, 18, 0, Math.PI * 2, 0, Math.PI * 0.5), hair, 0, 0.96, -0.01));
  if (look.bun) g.add(mesh(new THREE.SphereGeometry(0.1, 14, 10), hair, 0, 1.17, -0.1));
  if (look.beard) g.add(mesh(new THREE.SphereGeometry(0.15, 16, 12, 0, Math.PI * 2, Math.PI * 0.5, Math.PI * 0.5), hair, 0, 0.87, 0.07));
  if (look.hat) {
    g.add(mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.03, 20), std(look.hat), 0, 1.1, 0));
    g.add(mesh(new THREE.CylinderGeometry(0.16, 0.18, 0.14, 18), std(look.hat), 0, 1.18, 0));
  }
  for (const x of [-0.075, 0.075]) {
    g.add(mesh(new THREE.SphereGeometry(0.03, 10, 8), std(0x15151f), x, 0.94, 0.2));
    g.add(mesh(new THREE.SphereGeometry(0.009, 6, 6), glow(0xffffff, 1), x + 0.01, 0.955, 0.226));
    if (look.glasses) g.add(mesh(new THREE.TorusGeometry(0.045, 0.01, 6, 14), std(0x222222), x, 0.94, 0.215));
  }
  g.name = "npc";
  return g;
}

export const NPC_LOOKS: Record<string, NpcLook> = {
  bento: { skin: 0x8d5a3b, hair: 0xd9d9d9, shirt: 0x4f7a4a, beard: true, hat: 0x8a6a3c, glasses: true },
  nanda: { skin: 0xe0ac85, hair: 0x7a2f1d, shirt: 0xe0567a, apron: 0xfff1d6, bun: true },
  zeno: { skin: 0xf0c8a0, hair: 0x1d1d2b, shirt: 0xd23c3c },
};

/** Bancada do Seu Bento: mesa de madeira com o Mapa 5Qs aberto e uma lupa. */
export function makeBench(): THREE.Group {
  const g = new THREE.Group();
  const wood = std(0x8a5a32, { roughness: 0.8 });
  g.add(mesh(rbox(1.0, 0.06, 0.6, 0.02), wood, 0, 0.62, 0));
  for (const [x, z] of [[-0.44, -0.24], [0.44, -0.24], [-0.44, 0.24], [0.44, 0.24]]) g.add(mesh(rbox(0.06, 0.6, 0.06, 0.01), wood, x, 0.3, z));
  const paper = mesh(new THREE.PlaneGeometry(0.5, 0.36), std(0xf6ecd2, { roughness: 0.9, side: THREE.DoubleSide }), -0.1, 0.656, 0.02);
  paper.rotation.x = -Math.PI / 2;
  paper.rotation.z = 0.12;
  g.add(paper);
  for (let i = 0; i < 5; i++) g.add(mesh(rbox(0.3 - i * 0.03, 0.004, 0.025, 0.002), std([0xff8a2a, 0x20b8c8, 0x7b68d9, 0x6fdc6f, 0xffd23f][i]), -0.12, 0.66, -0.1 + i * 0.055));
  const lens = mesh(new THREE.TorusGeometry(0.06, 0.012, 8, 18), std(0xc9a227, { metalness: 0.7, roughness: 0.3 }), 0.28, 0.68, 0.05);
  lens.rotation.x = -Math.PI / 2;
  g.add(lens);
  return g;
}

/** Lojinha da Tia Nanda: balcão com toldo listrado e selos brilhando. */
export function makeStall(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(1.0, 0.6, 0.55, 0.06), std(0xc0563a, { roughness: 0.6 }), 0, 0.3, 0.1));
  g.add(mesh(rbox(1.06, 0.05, 0.62, 0.02), std(0xf5e6c8), 0, 0.62, 0.1));
  for (const x of [-0.48, 0.48]) g.add(mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.3, 8), std(0xd8deea, { metalness: 0.5 }), x, 0.65, 0.34));
  for (let i = 0; i < 6; i++) {
    const s = mesh(rbox(0.18, 0.04, 0.5, 0.01), std(i % 2 ? 0xfff1d6 : 0xe0567a), -0.45 + i * 0.18, 1.32, 0.15);
    s.rotation.x = -0.35;
    g.add(s);
  }
  [PALETTE.cyan, PALETTE.yellow, PALETTE.magenta].forEach((c, i) => {
    const seal = mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.02, 16), glow(c, 2), -0.25 + i * 0.25, 0.67, 0.25);
    g.add(seal);
  });
  return g;
}

/** Quadro de avisos: Desafio do Dia e Contratos pregados. */
export function makeBoard(): THREE.Group {
  const g = new THREE.Group();
  const wood = std(0x6e4a2c, { roughness: 0.85 });
  for (const x of [-0.42, 0.42]) g.add(mesh(rbox(0.06, 1.2, 0.06, 0.01), wood, x, 0.6, 0));
  g.add(mesh(rbox(0.95, 0.65, 0.05, 0.02), std(0x3b5b3f, { roughness: 0.9 }), 0, 0.95, 0.02));
  [[0xfff1a8, -0.25, 1.05], [0xa8e8ff, 0.05, 0.98], [0xffc8d8, 0.27, 1.08], [0xffffff, -0.1, 0.8]].forEach(([c, x, y], i) => {
    const note = mesh(new THREE.PlaneGeometry(0.2, 0.18), std(c, { side: THREE.DoubleSide }), x, y, 0.05 + i * 0.001);
    note.rotation.z = (i - 1.5) * 0.08;
    g.add(note);
  });
  return g;
}

/** Terminal de controle (painel com tela que pulsa): obstáculos que só respondem à API da Trama. */
export function makeTerminal(color = PALETTE.cyan): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(0.36, 0.9, 0.3, 0.05), std(0x3a4366, { metalness: 0.4, roughness: 0.4 }), 0, 0.45, 0));
  const screen = mesh(rbox(0.3, 0.22, 0.02, 0.01), glow(color, 1.8), 0, 0.72, 0.16);
  screen.rotation.x = -0.25;
  screen.name = "terminal-screen";
  g.add(screen);
  g.add(mesh(rbox(0.28, 0.04, 0.12, 0.01), std(0x252b44), 0, 0.5, 0.17));
  return g;
}

/** Carga travada (o boss do mundo): caixa grande com correntes e um olho que brilha. */
export function makeLockedCrate(): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(rbox(0.75, 0.6, 0.75, 0.06), std(0x9a6a3a, { roughness: 0.7 }), 0, 0.3, 0));
  for (const y of [0.15, 0.45]) g.add(mesh(rbox(0.78, 0.05, 0.78, 0.02), std(0x5d6478, { metalness: 0.7, roughness: 0.3 }), 0, y, 0));
  const lock = mesh(rbox(0.18, 0.18, 0.06, 0.03), glow(0xff3b5c, 1.6), 0, 0.32, 0.39);
  lock.name = "crate-lock";
  g.add(lock);
  return g;
}

// ---------- 👾 monstros dos erros (aparecem ao lado do entregador quando o código quebra) ----------

/** kind: o tipo do erro do Python. Cada um tem uma forma que lembra o problema. */
export function makeMonster(kind: string): THREE.Group {
  const g = new THREE.Group();
  g.name = "monster";
  const eyes = (y: number, z: number, spread = 0.09, size = 0.05) => {
    for (const x of [-spread, spread]) {
      g.add(mesh(new THREE.SphereGeometry(size, 12, 10), std(0xffffff), x, y, z));
      g.add(mesh(new THREE.SphereGeometry(size * 0.5, 10, 8), std(0x111111), x, y, z + size * 0.7));
    }
  };
  if (kind === "TypeError" || kind === "ValueError") {
    // 📦 Pacote-Mímico: uma caixa com dentes (diz que é número, mas é texto)
    g.add(mesh(rbox(0.5, 0.3, 0.5, 0.05), std(0xc08a4a), 0, 0.15, 0));
    const lid = mesh(rbox(0.52, 0.12, 0.52, 0.04), std(0xd59a55), 0, 0.36, -0.05);
    lid.rotation.x = -0.5;
    lid.name = "monster-jaw";
    g.add(lid);
    for (let i = 0; i < 5; i++) g.add(mesh(new THREE.ConeGeometry(0.03, 0.08, 4), std(0xffffff), -0.18 + i * 0.09, 0.33, 0.24)).children.at(-1)!.rotation.x = Math.PI;
    eyes(0.48, 0.05, 0.1, 0.06);
  } else if (kind === "Timeout" || kind === "StepLimit" || kind === "InfiniteLoop" || kind === "RecursionError") {
    // 🎠 Carrossel Infinito: um cavalinho girando num poste
    g.add(mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.0, 8), std(0xffd23f, { metalness: 0.6 }), 0, 0.5, 0));
    g.add(mesh(new THREE.ConeGeometry(0.4, 0.2, 16), std(0xff5fd2), 0, 1.05, 0));
    const ring = new THREE.Group();
    ring.name = "monster-spin";
    for (let i = 0; i < 3; i++) {
      const a = (i / 3) * Math.PI * 2;
      ring.add(mesh(new THREE.CapsuleGeometry(0.07, 0.14, 6, 10), std([0xff8a2a, 0x5ff3ff, 0x6fdc6f][i]), Math.cos(a) * 0.3, 0.55, Math.sin(a) * 0.3));
    }
    g.add(ring);
  } else if (kind === "IndexError" || kind === "KeyError") {
    // 🌀 Portal Um-a-Mais: um anel que leva para uma posição que não existe
    const ring = mesh(new THREE.TorusGeometry(0.32, 0.06, 10, 28), glow(kind === "KeyError" ? 0xffd23f : PALETTE.purple, 2), 0, 0.45, 0);
    ring.name = "monster-spin";
    g.add(ring);
    eyes(0.45, 0.02, 0.1, 0.06);
  } else if (kind === "NameError" || kind === "AttributeError" || kind === "LockedError") {
    // 👻 Fantasma do Nome: procura algo que não existe
    g.add(mesh(new THREE.SphereGeometry(0.28, 20, 16, 0, Math.PI * 2, 0, Math.PI * 0.6), std(0xe8ecff, { transparent: true, opacity: 0.85 }), 0, 0.5, 0));
    g.add(mesh(new THREE.CylinderGeometry(0.28, 0.33, 0.35, 20, 1, true), std(0xe8ecff, { transparent: true, opacity: 0.85, side: THREE.DoubleSide }), 0, 0.3, 0));
    eyes(0.58, 0.22, 0.09, 0.05);
  } else if (kind === "SyntaxError" || kind === "IndentationError") {
    // 🧾 Fiscal da Alfândega: cacos de símbolos flutuando em volta de um carimbo
    g.add(mesh(rbox(0.3, 0.4, 0.3, 0.05), std(0x7b68d9), 0, 0.35, 0));
    const shards = new THREE.Group();
    shards.name = "monster-spin";
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      shards.add(mesh(new THREE.TetrahedronGeometry(0.07), glow([PALETTE.magenta, PALETTE.cyan, PALETTE.yellow][i % 3], 2), Math.cos(a) * 0.38, 0.4 + (i % 2) * 0.15, Math.sin(a) * 0.38));
    }
    g.add(shards);
    eyes(0.42, 0.16, 0.07, 0.045);
  } else {
    // 🐛 bichinho genérico (os outros erros)
    for (let i = 0; i < 4; i++) g.add(mesh(new THREE.SphereGeometry(0.13 - i * 0.015, 14, 10), std(i % 2 ? 0x6fdc6f : 0x4fb84f), 0, 0.14, -i * 0.17));
    eyes(0.24, 0.1, 0.06, 0.04);
  }
  return g;
}

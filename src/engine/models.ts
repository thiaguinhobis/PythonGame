// Modelos low-poly feitos só de primitivas (cápsulas, esferas, caixas). Sem assets externos.
import * as THREE from "three";

const mat = (color: number | string, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.7, flatShading: true, ...extra });

export const PALETTE = {
  floorA: 0xf2e3c9, floorB: 0xe8d3b0, orange: 0xf28c28, teal: 0x1a9c9c, tealDark: 0x0f6a70,
  wood: 0xb5733d, cardboard: 0xc99a5b, tape: 0xe8d9a8, belt: 0x37474f, metal: 0x90a4ae, skin: 0xf1c27d,
};

export interface Appearance {
  height: number;          // em metros (1.78 = escala 1)
  uniformColor: string;    // nome de cor ou #hex
  hasCap: boolean;
  backpackStyle: "classic" | "sport" | "vintage";
}

export const DEFAULT_APPEARANCE: Appearance = { height: 1.7, uniformColor: "#1a9c9c", hasCap: true, backpackStyle: "classic" };

/** O entregador: corpo em cápsula, cabeça, boné, mochila. Olha para +z. */
export class CourierModel {
  group = new THREE.Group();     // posição e rotação no mundo
  private body = new THREE.Group(); // escala (altura) e animação de passo
  private uniformMat = mat(PALETTE.teal);
  private cap: THREE.Group;
  private backpack: THREE.Mesh;
  hands = new THREE.Group();     // onde os pacotes carregados ficam

  constructor() {
    const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.32, 4, 10), this.uniformMat);
    torso.position.y = 0.48;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), mat(PALETTE.skin));
    head.position.y = 0.93;
    const eyeMat = mat(0x222222);
    for (const x of [-0.07, 0.07]) {
      const eye = new THREE.Mesh(new THREE.SphereGeometry(0.028, 8, 6), eyeMat);
      eye.position.set(x, 0.96, 0.18);
      this.body.add(eye);
    }
    // pernas
    const legMat = mat(0x34495e);
    for (const x of [-0.1, 0.1]) {
      const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.16, 3, 6), legMat);
      leg.position.set(x, 0.14, 0);
      leg.name = "leg";
      this.body.add(leg);
    }
    // boné
    this.cap = new THREE.Group();
    const capTop = new THREE.Mesh(new THREE.SphereGeometry(0.205, 14, 6, 0, Math.PI * 2, 0, Math.PI / 2), mat(PALETTE.orange));
    const brim = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.025, 0.16), mat(PALETTE.orange));
    brim.position.set(0, 0.0, 0.2);
    this.cap.add(capTop, brim);
    this.cap.position.y = 0.97;
    // mochila
    this.backpack = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.34, 0.16), mat(PALETTE.wood));
    this.backpack.position.set(0, 0.55, -0.24);
    this.hands.position.set(0, 0.62, 0.32);
    this.body.add(torso, head, this.cap, this.backpack, this.hands);
    this.body.traverse((o) => { o.castShadow = true; });
    this.group.add(this.body);
  }

  setAppearance(a: Partial<Appearance>) {
    const full = { ...DEFAULT_APPEARANCE, ...a };
    const s = THREE.MathUtils.clamp(full.height / 1.78, 0.6, 1.35);
    this.body.scale.setScalar(s);
    try { this.uniformMat.color.set(full.uniformColor); } catch { this.uniformMat.color.set(PALETTE.teal); }
    this.cap.visible = full.hasCap;
    const bp = this.backpack.material as THREE.MeshStandardMaterial;
    bp.color.set(full.backpackStyle === "sport" ? 0xe74c3c : full.backpackStyle === "vintage" ? 0x8d6e63 : PALETTE.wood);
  }

  /** Balanço de caminhada (t de 0 a 1). */
  stride(t: number) {
    const swing = Math.sin(t * Math.PI * 2) * 0.5;
    let i = 0;
    this.body.children.forEach((c) => { if (c.name === "leg") { c.rotation.x = i++ ? swing : -swing; } });
    this.body.position.y = Math.abs(Math.sin(t * Math.PI * 2)) * 0.05;
  }

  rest() {
    this.body.children.forEach((c) => { if (c.name === "leg") c.rotation.x = 0; });
    this.body.position.y = 0;
  }
}

export function makePackage(): THREE.Group {
  const g = new THREE.Group();
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.32, 0.42), mat(PALETTE.cardboard));
  box.position.y = 0.16;
  const tape = new THREE.Mesh(new THREE.BoxGeometry(0.43, 0.02, 0.08), mat(PALETTE.tape));
  tape.position.y = 0.325;
  const label = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.1), mat(0xffffff));
  label.position.set(0, 0.18, 0.212);
  g.add(box, tape, label);
  g.traverse((o) => { o.castShadow = true; });
  return g;
}

export function makeCounter(): THREE.Group {
  const g = new THREE.Group();
  const desk = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.7, 0.8), mat(PALETTE.orange));
  desk.position.y = 0.35;
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.06, 0.86), mat(PALETTE.wood));
  top.position.y = 0.73;
  // Chefe Marga atrás do balcão (de primitivas)
  const marga = new THREE.Group();
  const mBody = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.3, 4, 8), mat(0x8e44ad));
  mBody.position.y = 0.95;
  const mHead = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 8), mat(0xd9a066));
  mHead.position.y = 1.38;
  const hair = new THREE.Mesh(new THREE.SphereGeometry(0.19, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2.2), mat(0x5d4037));
  hair.position.y = 1.41;
  marga.add(mBody, mHead, hair);
  marga.position.z = 0.0;
  g.add(desk, top, marga);
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  return g;
}

export function makeCrates(): THREE.Group {
  const g = new THREE.Group();
  const m = mat(PALETTE.wood);
  const a = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.6, 0.8), m);
  a.position.y = 0.3;
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.45, 0.55), mat(PALETTE.cardboard));
  b.position.set(0.05, 0.82, 0.02);
  b.rotation.y = 0.4;
  g.add(a, b);
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  return g;
}

export function makeBelt(): THREE.Group {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.BoxGeometry(1, 0.35, 0.8), mat(PALETTE.metal));
  base.position.y = 0.17;
  const band = new THREE.Mesh(new THREE.BoxGeometry(1, 0.04, 0.7), mat(PALETTE.belt));
  band.position.y = 0.36;
  g.add(base, band);
  g.traverse((o) => { o.receiveShadow = true; });
  return g;
}

export function makePortal(): THREE.Group {
  const g = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.07, 8, 24),
    mat(PALETTE.teal, { emissive: PALETTE.teal, emissiveIntensity: 0.6 }));
  ring.position.y = 0.6;
  const inner = new THREE.Mesh(new THREE.CircleGeometry(0.37, 24),
    new THREE.MeshBasicMaterial({ color: 0x7fffd4, transparent: true, opacity: 0.45, side: THREE.DoubleSide }));
  inner.position.y = 0.6;
  inner.name = "portal-inner";
  g.add(ring, inner);
  return g;
}

/** Pip, o drone: esfera com um olho, flutuando. */
export function makePip(): THREE.Group {
  const g = new THREE.Group();
  const shell = new THREE.Mesh(new THREE.SphereGeometry(0.14, 14, 10), mat(0xecf0f1, { metalness: 0.3 }));
  const eye = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), mat(0x1abc9c, { emissive: 0x1abc9c, emissiveIntensity: 0.9 }));
  eye.position.z = 0.11;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.015, 6, 20), mat(PALETTE.orange));
  ring.rotation.x = Math.PI / 2;
  g.add(shell, eye, ring);
  return g;
}

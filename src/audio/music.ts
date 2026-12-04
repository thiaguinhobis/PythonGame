// Tocador de trilhas: lê as partituras de tracks.ts e agenda as notas um pouco à frente (sem atrasos nem estalos).
// Troca de faixa com crossfade de 1 s; camadas "calmas" enquanto o jogador escreve código; vitória por cima de tudo.
import { audio, bus, envelope, freq, logAudio, noise, onUnlock } from "./mixer";
import { TRACKS, type Inst, type Layer, type Track } from "./tracks";

interface Ev { notes: number[]; steps: number }   // notas (Hz) e quantos passos dura

function parseBar(bar: string): (Ev | "k" | "s" | "h" | "c" | null)[] {
  const toks = bar.trim().split(/\s+/);
  const out: (Ev | "k" | "s" | "h" | "c" | null)[] = [];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === "." || t === "_") { out.push(null); continue; }
    if (/^[kshc]$/.test(t)) { out.push(t as "k"); continue; }
    let steps = 1;
    while (toks[i + steps] === "_") steps++;
    out.push({ notes: t.split("+").map(freq), steps });
  }
  return out;
}

interface Compiled { track: Track; layers: { layer: Layer; steps: ReturnType<typeof parseBar> }[]; length: number }
const cache: Record<string, Compiled> = {};
function compile(name: string): Compiled {
  if (cache[name]) return cache[name];
  const track = TRACKS[name];
  const layers = track.layers.map((layer) => ({ layer, steps: layer.bars.flatMap(parseBar) }));
  return (cache[name] = { track, layers, length: Math.max(...layers.map((l) => l.steps.length)) });
}

class Player {
  gain: GainNode;
  layerGains: GainNode[];
  step = 0;
  next: number;
  done = false;
  loops = 0;
  constructor(public name: string, public c: AudioContext, out: AudioNode, fadeIn: number, public onEnd?: () => void) {
    this.gain = c.createGain();
    this.gain.gain.setValueAtTime(0.0001, c.currentTime);
    this.gain.gain.exponentialRampToValueAtTime(1, c.currentTime + fadeIn);
    this.gain.connect(out);
    const comp = compile(name);
    this.layerGains = comp.layers.map(({ layer }) => {
      const g = c.createGain();
      g.gain.value = layer.gain * (calm && layer.melody ? 0 : 1);
      g.connect(this.gain);
      return g;
    });
    this.next = c.currentTime + 0.08;
  }
  get comp() { return compile(this.name); }
  stop(fade = 1) {
    if (this.done) return;
    this.done = true;
    const t = this.c.currentTime;
    this.gain.gain.cancelScheduledValues(t);
    this.gain.gain.setValueAtTime(Math.max(this.gain.gain.value, 0.0001), t);
    this.gain.gain.exponentialRampToValueAtTime(0.0001, t + fade);
    setTimeout(() => this.gain.disconnect(), fade * 1000 + 600);
  }
  /** Agenda as notas que cabem nos próximos 150 ms. */
  tick() {
    const { track, layers, length } = this.comp;
    const dt = 60 / track.bpm / 4;
    while (!this.done && this.next < this.c.currentTime + 0.15) {
      layers.forEach(({ layer, steps }, i) => {
        const ev = steps[this.step % steps.length];
        if (!ev) return;
        if (typeof ev === "string") drum(this.c, this.layerGains[i], ev, this.next);
        else play(this.c, this.layerGains[i], layer.inst, ev.notes, this.next, ev.steps * dt);
      });
      this.next += dt;
      if (++this.step >= length) {
        this.step = 0;
        this.loops++;
        if (!track.loop) { this.done = true; setTimeout(() => { this.gain.disconnect(); this.onEnd?.(); }, 1500); }
        else if (this.onEnd && this.loops >= loopsBeforeEnd) { const end = this.onEnd; this.onEnd = undefined; end(); }
      }
    }
  }
  setCalm(on: boolean) {
    const t = this.c.currentTime;
    this.comp.layers.forEach(({ layer }, i) => {
      if (layer.melody) this.layerGains[i].gain.setTargetAtTime(on ? 0 : layer.gain, t, 0.6);
    });
  }
  setLayerBoost(inst: Inst, mult: number) {
    const t = this.c.currentTime;
    this.comp.layers.forEach(({ layer }, i) => {
      if (layer.inst === inst && !(calm && layer.melody)) this.layerGains[i].gain.setTargetAtTime(layer.gain * mult, t, 0.4);
    });
  }
}

// ---- instrumentos ----
function play(c: AudioContext, out: AudioNode, inst: Inst, notes: number[], t: number, dur: number) {
  for (const f of notes) {
    if (inst === "pad") {
      const g = c.createGain(), lp = c.createBiquadFilter();
      lp.type = "lowpass"; lp.frequency.value = 1100;
      g.gain.setValueAtTime(0.0001, t);
      g.gain.linearRampToValueAtTime(0.12, t + Math.min(0.5, dur / 2));
      g.gain.setValueAtTime(0.12, t + Math.max(dur - 0.1, 0.5));
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.6);
      for (const cents of lowPower ? [0] : [-8, 8]) {
        const o = c.createOscillator();
        o.type = "sawtooth"; o.frequency.value = f; o.detune.value = cents;
        o.connect(lp); o.start(t); o.stop(t + dur + 0.7);
      }
      lp.connect(g).connect(out);
      continue;
    }
    if (inst === "marimba" || inst === "bell") {
      const ratio = inst === "bell" ? 2.76 : 4;
      const decay = inst === "bell" ? 1.6 : 0.3;
      for (const [mult, amp] of [[1, 0.3], [ratio, 0.08]] as const) {
        const o = c.createOscillator(), g = c.createGain();
        o.type = "sine"; o.frequency.value = f * mult;
        envelope(g, t, amp, 0.004, mult === 1 ? decay : decay / 3);
        o.connect(g).connect(out); o.start(t); o.stop(t + decay + 0.1);
      }
      continue;
    }
    const o = c.createOscillator(), g = c.createGain();
    o.type = inst === "bass" ? "triangle" : inst === "leadSaw" ? "sawtooth" : inst === "arp" ? "sine" : "square";
    o.frequency.value = f;
    const peak = inst === "bass" ? 0.32 : inst === "arp" ? 0.18 : 0.1;
    const len = inst === "arp" ? Math.min(dur, 0.3) : Math.max(dur * 0.92, 0.06);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(peak, t + 0.01);
    g.gain.setValueAtTime(peak, t + Math.max(len - 0.04, 0.012));
    g.gain.exponentialRampToValueAtTime(0.0001, t + len + 0.06);
    let node: AudioNode = o;
    if (inst === "leadSaw" || inst === "lead") {
      const lp = c.createBiquadFilter();
      lp.type = "lowpass"; lp.frequency.value = inst === "lead" ? 2600 : 3200;
      o.connect(lp); node = lp;
      if (!lowPower) { // vibrato leve
        const lfo = c.createOscillator(), d = c.createGain();
        lfo.frequency.value = 5.5; d.gain.value = f * 0.006;
        lfo.connect(d).connect(o.frequency); lfo.start(t + 0.15); lfo.stop(t + len + 0.1);
      }
    }
    node.connect(g).connect(out);
    o.start(t); o.stop(t + len + 0.1);
  }
}

function drum(c: AudioContext, out: AudioNode, kind: "k" | "s" | "h" | "c", t: number) {
  if (kind === "k") {
    const o = c.createOscillator(), g = c.createGain();
    o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(45, t + 0.12);
    envelope(g, t, 0.55, 0.003, 0.16);
    o.connect(g).connect(out); o.start(t); o.stop(t + 0.22);
    return;
  }
  if (lowPower && kind === "h") return;
  const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
  src.buffer = noise(c);
  f.type = kind === "h" ? "highpass" : "bandpass";
  f.frequency.value = kind === "h" ? 7000 : kind === "s" ? 1800 : 1200;
  const dur = kind === "h" ? 0.035 : 0.12;
  envelope(g, t, kind === "h" ? 0.08 : 0.25, 0.002, dur);
  src.connect(f).connect(g).connect(out);
  src.start(t, Math.random() * 0.5); src.stop(t + dur + 0.05);
}

// ---- controle ----
let current: Player | null = null;
let stinger: Player | null = null;
let wanted: string | null = null;
let calm = false;
let lowPower = false;
let loopsBeforeEnd = 2;
let timer: number | undefined;

function ensureTimer() {
  if (timer !== undefined) return;
  timer = window.setInterval(() => { current?.tick(); stinger?.tick(); }, 30);
}

export function setMusicLowPower(v: boolean) { lowPower = v; }

/** Toca a faixa `name` (crossfade de 1 s). `then`: depois de 2 voltas, passa para outra faixa (título → mapa). */
export function playMusic(name: string, then?: string) {
  wanted = name;
  onUnlock(() => {
    if (wanted !== name) return;
    const c = audio(), out = bus("music");
    if (!c || !out || !TRACKS[name]) return;
    if (current && current.name === name && !current.done) return;
    current?.stop(1);
    current = new Player(name, c, out, 1, then ? () => playMusic(then) : undefined);
    ensureTimer();
    logAudio("music", name);
  });
}

export function currentMusic() { return wanted; }

/** Fase Criar: só pad e baixo (pouca distração). Ao rodar o código, a melodia volta. */
export function setCalm(on: boolean) {
  if (calm === on) return;
  calm = on;
  current?.setCalm(on);
  logAudio("music", on ? "calm" : "full");
}

/** Boss: a bateria cresce conforme ele perde vida (0 = cheio de vida, 1 = quase derrotado). */
export function setBossIntensity(x: number) {
  current?.setLayerBoost("drums", 1 + x * 0.9);
}

/** Vitória por cima: a faixa atual abaixa enquanto a fanfarra toca. */
export function playStinger(name = "victory") {
  const c = audio(), out = bus("music");
  if (!c || !out || c.state !== "running") return;
  stinger?.stop(0.2);
  const back = current;
  back?.gain.gain.setTargetAtTime(0.15, c.currentTime, 0.1);
  stinger = new Player(name, c, out, 0.02, () => { if (back && !back.done) back.gain.gain.setTargetAtTime(1, c.currentTime, 0.8); });
  ensureTimer();
  logAudio("music", name);
}

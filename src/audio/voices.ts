// Vozes "bip por letra" (AUDIO.md 4.2): cada personagem tem forma de onda, altura, ritmo e jeito próprios.
// Vozes originais, sintetizadas na hora. Um bip curto (40 a 70 ms) a cada N letras, sem bip em espaço e pontuação.
import { audio, bus, envelope, freq, logAudio, noise, audioSettings } from "./mixer";

export interface Voice {
  wave: OscillatorType | "noise" | "pulse" | "none";
  base: string;            // nota base
  every: number;           // bip a cada N letras
  ms: number;              // duração do bip
  speed: number;           // 1.5 = fala 1.5× mais rápido
  jitter: number;          // variação em semitons (0 = MATRIZ, perfeita demais)
  bend?: number;           // semitons de "subida" no fim do bip (Pip curioso)
  vibrato?: number;        // Hz do vibrato lento (Bento)
  tremolo?: number;        // Hz do tremolo (Nox)
  chorus?: boolean;        // dois osciladores levemente desafinados (Tia Nanda)
  detune?: number;         // centavos fora do tom (Seu Tião)
  crush?: boolean;         // pula entre 2 notas e às vezes falha (R-07)
  echo?: boolean;          // repete com atraso (Anciã Sora, O Eco)
  drive?: boolean;         // distorção leve (Comandante Brasa)
  endBlip?: boolean;       // bip metálico extra no fim da frase (Zeno)
  hm?: boolean;            // "hm!" no começo da fala (Tia Nanda)
  pulse?: boolean;         // sem som: o balão pulsa em cores (Maré, mundo do silêncio)
  shake?: boolean;         // bosses: letras tremendo
  gain?: number;
}

const V = (v: Partial<Voice> & Pick<Voice, "wave" | "base">): Voice => ({ every: 2, ms: 55, speed: 1, jitter: 1, ...v });

export const VOICES: Record<string, Voice> = {
  player: V({ wave: "triangle", base: "A4" }),
  pip: V({ wave: "square", base: "E5", bend: 3, ms: 50, gain: 0.5 }),
  marga: V({ wave: "sawtooth", base: "D4", every: 1, ms: 38, speed: 1.5, gain: 0.42 }),
  bento: V({ wave: "sine", base: "G3", every: 3, ms: 75, speed: 0.7, vibrato: 5, gain: 1 }),
  zeno: V({ wave: "pulse", base: "C5", endBlip: true, gain: 0.45 }),
  nanda: V({ wave: "triangle", base: "F4", chorus: true, hm: true }),
  sora: V({ wave: "sine", base: "A3", every: 3, ms: 70, speed: 0.8, echo: true }),
  tiao: V({ wave: "triangle", base: "F3", detune: 35 }),
  r07: V({ wave: "square", base: "A5", every: 1, ms: 35, crush: true, gain: 0.4 }),
  mare: V({ wave: "none", base: "A4", pulse: true }),
  brasa: V({ wave: "sawtooth", base: "E3", drive: true, gain: 0.5 }),
  porta13: V({ wave: "noise", base: "C4", every: 3, ms: 70 }),
  nox: V({ wave: "sine", base: "C4", tremolo: 9, speed: 0.85 }),
  matriz: V({ wave: "sine", base: "B4", jitter: 0 }),
  eco: V({ wave: "triangle", base: "A4", echo: true }),
  // NPCs sem linha própria no AUDIO.md: vozes vizinhas
  rubi: V({ wave: "triangle", base: "G4", speed: 1.2 }),
  gera: V({ wave: "square", base: "D5", jitter: 0.5, gain: 0.45 }),
  lia: V({ wave: "triangle", base: "C5" }),
  dudu: V({ wave: "square", base: "G5", speed: 1.2, gain: 0.4 }),
  iris: V({ wave: "sine", base: "E4", vibrato: 4 }),
  lumi: V({ wave: "triangle", base: "D5" }),
  ostra: V({ wave: "sawtooth", base: "G3", gain: 0.45 }),
  faisca: V({ wave: "square", base: "B4", speed: 1.3, gain: 0.45 }),
  vespera: V({ wave: "triangle", base: "E4", speed: 0.9 }),
  porteiro: V({ wave: "sine", base: "D4", speed: 0.85 }),
  client: V({ wave: "triangle", base: "B4" }),
  fiscal: V({ wave: "sawtooth", base: "A3", gain: 0.45 }),
  // bosses: mais graves e com letras tremendo
  mimic: V({ wave: "sawtooth", base: "C3", shake: true, gain: 0.5 }),
  mirage: V({ wave: "sine", base: "D3", echo: true, shake: true }),
  vane: V({ wave: "triangle", base: "F3", vibrato: 7, shake: true }),
  carousel: V({ wave: "square", base: "C4", vibrato: 6, shake: true, gain: 0.45 }),
  oneplus: V({ wave: "pulse", base: "D3", shake: true }),
  mute: V({ wave: "none", base: "A3", pulse: true, shake: true }),
  corrompido: V({ wave: "sawtooth", base: "B2", crush: true, shake: true, gain: 0.5 }),
  colosso: V({ wave: "sawtooth", base: "A2", drive: true, shake: true, gain: 0.5 }),
};

export const voiceOf = (npc: string) => VOICES[npc] ?? VOICES.player;

// "língua" própria: o bip de cada letra tem sempre a mesma altura (a, e, o soam diferentes de forma estável)
const LETTER = "aeioubcdfghjklmnpqrstvwxyz";
function semitoneFor(ch: string, v: Voice) {
  if (v.jitter === 0) return 0;
  const k = LETTER.indexOf(ch.toLowerCase().normalize("NFD")[0]);
  const step = k < 0 ? Math.random() * 2 - 1 : ((k * 7) % 5) / 2 - 1; // -1 .. +1
  return step * v.jitter;
}

let pulseWave: PeriodicWave | null = null;
function pulse12(c: AudioContext) {
  if (pulseWave) return pulseWave;
  // onda de pulso com largura de 12% (série de Fourier)
  const n = 32, re = new Float32Array(n), im = new Float32Array(n), w = 0.12;
  for (let k = 1; k < n; k++) im[k] = (2 / (k * Math.PI)) * Math.sin(k * Math.PI * w);
  pulseWave = c.createPeriodicWave(re, im);
  return pulseWave;
}

let crushFail = 0;
/** Toca um bip da voz `v` para a letra `ch`. */
export function blip(npc: string, ch: string, opts: { code?: boolean } = {}) {
  const v = voiceOf(npc);
  const c = audio();
  const out = bus("voices");
  if (!c || !out || c.state !== "running" || v.wave === "none") return;
  if (v.crush && ++crushFail % 9 === 0) return; // R-07: às vezes o bip "falha"
  const t = c.currentTime + 0.005;
  const dur = (opts.code ? 30 : v.ms) / 1000;
  let f = freq(v.base) * 2 ** (semitoneFor(ch, v) / 12);
  if (v.crush && ch.charCodeAt(0) % 2) f *= 2 ** (5 / 12);
  if (opts.code) f = freq("C6");
  const g = c.createGain();
  const peak = (v.gain ?? 0.6) * 0.5;
  envelope(g, t, peak, 0.004, dur);
  let tail: AudioNode = g;
  if (v.drive) {
    const ws = c.createWaveShaper();
    const curve = new Float32Array(256);
    for (let i = 0; i < 256; i++) { const x = i / 128 - 1; curve[i] = Math.tanh(2.5 * x); }
    ws.curve = curve;
    g.connect(ws); tail = ws;
  }
  if (v.echo) {
    const d = c.createDelay(0.5), fb = c.createGain();
    d.delayTime.value = 0.16; fb.gain.value = 0.35;
    tail.connect(d); d.connect(fb).connect(d); d.connect(out);
    setTimeout(() => { d.disconnect(); fb.disconnect(); }, 1200);
  }
  tail.connect(out);
  const stopAt = t + dur + 0.05;
  if (v.wave === "noise") {
    const src = c.createBufferSource();
    src.buffer = noise(c);
    const bp = c.createBiquadFilter();
    bp.type = "bandpass"; bp.Q.value = 6;
    bp.frequency.setValueAtTime(500 + Math.random() * 300, t);
    bp.frequency.linearRampToValueAtTime(1400, t + dur); // rangido de porta
    src.connect(bp).connect(g);
    src.start(t, Math.random() * 0.5); src.stop(stopAt);
  } else {
    const oscs = v.chorus ? [-7, 7] : [0];
    for (const cents of oscs) {
      const o = c.createOscillator();
      if (v.wave === "pulse") o.setPeriodicWave(pulse12(c)); else o.type = v.wave;
      o.frequency.setValueAtTime(f, t);
      o.detune.value = cents + (v.detune ?? 0);
      if (v.bend) o.frequency.exponentialRampToValueAtTime(f * 2 ** (v.bend / 12), t + dur);
      if (v.vibrato || v.tremolo) {
        const lfo = c.createOscillator(), depth = c.createGain();
        lfo.frequency.value = v.vibrato ?? v.tremolo!;
        depth.gain.value = v.vibrato ? f * 0.03 : peak * 0.6;
        lfo.connect(depth).connect(v.vibrato ? o.frequency : g.gain);
        lfo.start(t); lfo.stop(stopAt);
      }
      o.connect(g);
      o.start(t); o.stop(stopAt);
    }
  }
  logAudio("voice", npc);
}

/** Extras do começo/fim da fala (o "hm!" da Tia Nanda, o bip metálico do Zeno). */
export function voiceStart(npc: string) {
  const v = voiceOf(npc);
  if (v.hm) { blip(npc, "h"); setTimeout(() => blip(npc, "m"), 70); }
}
export function voiceEnd(npc: string) {
  const v = voiceOf(npc);
  const c = audio(), out = bus("voices");
  if (!v.endBlip || !c || !out || c.state !== "running") return;
  const t = c.currentTime + 0.02, o = c.createOscillator(), g = c.createGain();
  o.type = "square"; o.frequency.value = freq("C7");
  envelope(g, t, 0.12, 0.002, 0.05);
  o.connect(g).connect(out); o.start(t); o.stop(t + 0.1);
}

/** Bips a cada N letras (menos bips com "reduzir sons repetitivos"). */
export function blipEvery(npc: string) {
  return voiceOf(npc).every * (audioSettings().reduceRepetitive ? 2 : 1);
}

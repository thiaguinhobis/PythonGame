// Efeitos sonoros sintetizados, estilo sfxr (AUDIO.md seção 3). Curtos, com envelope suave (sem estalo).
import { audio, audioSettings, bus, envelope, freq, logAudio, noise } from "./mixer";

export type Sfx = "run" | "tick" | "testPass" | "testFail" | "error" | "star1" | "star2" | "star3" | "coins" | "stamp"
  | "pop" | "deliver" | "bossHit" | "bossDown" | "takeoff" | "page" | "fire";

type Tone = { wave: OscillatorType; from: number; to?: number; at: number; dur: number; gain?: number };

function tones(c: AudioContext, out: AudioNode, t0: number, list: Tone[]) {
  for (const n of list) {
    const o = c.createOscillator(), g = c.createGain();
    const t = t0 + n.at;
    o.type = n.wave;
    o.frequency.setValueAtTime(n.from, t);
    if (n.to) o.frequency.exponentialRampToValueAtTime(n.to, t + n.dur);
    envelope(g, t, n.gain ?? 0.3, 0.006, n.dur);
    o.connect(g).connect(out);
    o.start(t); o.stop(t + n.dur + 0.05);
  }
}

function burst(c: AudioContext, out: AudioNode, t: number, dur: number, opts: { type?: BiquadFilterType; from: number; to?: number; q?: number; gain?: number }) {
  const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
  src.buffer = noise(c);
  f.type = opts.type ?? "bandpass"; f.Q.value = opts.q ?? 1;
  f.frequency.setValueAtTime(opts.from, t);
  if (opts.to) f.frequency.exponentialRampToValueAtTime(opts.to, t + dur);
  envelope(g, t, opts.gain ?? 0.3, 0.004, dur);
  src.connect(f).connect(g).connect(out);
  src.start(t, Math.random() * 0.5); src.stop(t + dur + 0.05);
}

const N = (n: string) => freq(n);
let lastTick = 0;

export function sfx(name: Sfx) {
  const c = audio(), out = bus("sfx");
  if (!c || !out || c.state !== "running") return;
  if (name === "tick") {
    if (audioSettings().reduceRepetitive || performance.now() - lastTick < 60) return;
    lastTick = performance.now();
  }
  const t = c.currentTime + 0.01;
  switch (name) {
    case "run": // clique + whoosh subindo
      tones(c, out, t, [{ wave: "square", from: N("C6"), at: 0, dur: 0.025, gain: 0.15 }]);
      burst(c, out, t + 0.02, 0.22, { from: 400, to: 3200, q: 2, gain: 0.18 });
      tones(c, out, t, [{ wave: "triangle", from: N("C4"), to: N("C5"), at: 0.02, dur: 0.2, gain: 0.18 }]);
      break;
    case "tick":
      tones(c, out, t, [{ wave: "sine", from: N("A6"), at: 0, dur: 0.02, gain: 0.05 }]);
      break;
    case "testPass": // blip ascendente
      tones(c, out, t, [{ wave: "square", from: N("C5"), at: 0, dur: 0.07, gain: 0.14 }, { wave: "square", from: N("G5"), at: 0.07, dur: 0.1, gain: 0.14 }]);
      break;
    case "testFail": // descendente suave, nunca punitivo
      tones(c, out, t, [{ wave: "triangle", from: N("E4"), to: N("C4"), at: 0, dur: 0.22, gain: 0.22 }]);
      break;
    case "error": // glitch: 20 ms de ruído + queda de pitch
      burst(c, out, t, 0.02, { type: "highpass", from: 1500, gain: 0.25 });
      tones(c, out, t, [{ wave: "sawtooth", from: N("A4"), to: N("A2"), at: 0.02, dur: 0.16, gain: 0.12 }]);
      break;
    case "star1": case "star2": case "star3": { // 1, 2 ou 3 notas
      const k = Number(name.slice(4));
      tones(c, out, t, ["E5", "G5", "C6"].slice(0, k).map((n, i) => ({ wave: "triangle" as OscillatorType, from: N(n), at: i * 0.12, dur: 0.25, gain: 0.25 })));
      break;
    }
    case "coins":
      for (let i = 0; i < 3; i++) tones(c, out, t, [{ wave: "square", from: N("B5"), at: i * 0.07, dur: 0.04, gain: 0.08 }, { wave: "square", from: N("E6"), at: i * 0.07 + 0.04, dur: 0.12, gain: 0.08 }]);
      break;
    case "stamp": // carimbo + brilho
      burst(c, out, t, 0.08, { type: "lowpass", from: 600, gain: 0.5 });
      tones(c, out, t, [{ wave: "sine", from: N("G2"), to: N("C2"), at: 0, dur: 0.1, gain: 0.4 }, { wave: "triangle", from: N("C6"), at: 0.12, dur: 0.18, gain: 0.12 }, { wave: "triangle", from: N("G6"), at: 0.18, dur: 0.25, gain: 0.1 }]);
      break;
    case "pop":
      tones(c, out, t, [{ wave: "sine", from: N("C5"), to: N("C6"), at: 0, dur: 0.06, gain: 0.25 }]);
      break;
    case "deliver": // sininho de entrega
      tones(c, out, t, [{ wave: "sine", from: N("E6"), at: 0, dur: 0.4, gain: 0.18 }, { wave: "sine", from: N("B6"), at: 0.08, dur: 0.5, gain: 0.1 }]);
      break;
    case "bossHit": // estilhaço
      burst(c, out, t, 0.25, { type: "highpass", from: 2500, to: 800, gain: 0.3 });
      tones(c, out, t, [{ wave: "square", from: N("C5"), to: N("C3"), at: 0, dur: 0.18, gain: 0.12 }]);
      break;
    case "bossDown": // brilho + acorde maior
      burst(c, out, t, 0.6, { from: 3000, to: 300, gain: 0.25 });
      tones(c, out, t, ["C4", "E4", "G4", "C5"].map((n, i) => ({ wave: "triangle" as OscillatorType, from: N(n), at: 0.1 + i * 0.03, dur: 1.2, gain: 0.14 })));
      break;
    case "takeoff": // ronco subindo + túnel
      burst(c, out, t, 1.4, { type: "lowpass", from: 120, to: 2400, q: 4, gain: 0.35 });
      tones(c, out, t, [{ wave: "sawtooth", from: 50, to: 160, at: 0, dur: 1.2, gain: 0.12 }]);
      break;
    case "page":
      burst(c, out, t, 0.12, { type: "highpass", from: 2000, to: 5000, gain: 0.12 });
      break;
    case "fire":
      for (let i = 0; i < 5; i++) burst(c, out, t + i * 0.06 + Math.random() * 0.03, 0.05, { from: 1200 + Math.random() * 2000, q: 3, gain: 0.12 });
      break;
  }
  logAudio("sfx", name);
}

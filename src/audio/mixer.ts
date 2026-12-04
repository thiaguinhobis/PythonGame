// 🔊 Mesa de som: um AudioContext só, com canais separados (música, efeitos, vozes) e volumes salvos no save.
// Navegadores só liberam som depois de um toque/tecla do jogador: o contexto nasce "suspenso" e acorda no 1º gesto.
// Tudo é sintetizado (Web Audio API): nenhum arquivo de som para baixar.
import { defaultAudio, type AudioSettings } from "../state/save";

export type Bus = "music" | "sfx" | "voices";

let ctx: AudioContext | null = null;
let master: GainNode, buses: Record<Bus, GainNode>;
let duckGain: GainNode;
let settings: AudioSettings = defaultAudio();
const unlockFns: (() => void)[] = [];

/** Registro leve do que tocou (usado pelos testes no navegador para conferir que o som disparou). */
export const audioLog: { kind: string; name: string; t: number }[] = [];
export function logAudio(kind: string, name: string) {
  audioLog.push({ kind, name, t: Math.round(performance.now()) });
  if (audioLog.length > 400) audioLog.shift();
}
(window as unknown as { __audio?: unknown }).__audio = { log: audioLog, state: () => ctx?.state ?? "none" };

export function audio(): AudioContext | null {
  if (ctx) return ctx;
  const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AC) return null;
  ctx = new AC({ latencyHint: "interactive" });
  master = ctx.createGain();
  // limitador suave: evita estalos quando muitos sons somam
  const comp = ctx.createDynamicsCompressor();
  comp.threshold.value = -10; comp.knee.value = 8; comp.ratio.value = 6; comp.attack.value = 0.003; comp.release.value = 0.15;
  master.connect(comp).connect(ctx.destination);
  duckGain = ctx.createGain();
  duckGain.connect(master);
  buses = { music: ctx.createGain(), sfx: ctx.createGain(), voices: ctx.createGain() };
  buses.music.connect(duckGain);
  buses.sfx.connect(master);
  buses.voices.connect(master);
  applyVolumes();
  return ctx;
}

export function bus(name: Bus): GainNode | null {
  return audio() ? buses[name] : null;
}

export function audioSettings() { return settings; }

/** Lê os volumes do save (e de novo sempre que o jogador mexer nas Configurações). */
export function setAudioSettings(s: AudioSettings) {
  settings = s;
  applyVolumes();
}

function applyVolumes() {
  if (!ctx) return;
  const t = ctx.currentTime;
  const s = settings;
  // curva quadrática: o slider fica mais natural para o ouvido
  const v = (x: number) => x * x;
  master.gain.setTargetAtTime(s.muted ? 0 : v(s.master), t, 0.05);
  buses.music.gain.setTargetAtTime(v(s.music), t, 0.05);
  buses.sfx.gain.setTargetAtTime(v(s.sfx), t, 0.05);
  buses.voices.gain.setTargetAtTime(s.voicesOn ? v(s.voices) : 0, t, 0.05);
}

/** Ducking: enquanto o jogador digita, a música cai para 40%. */
let duckTimer: number | undefined;
export function duckMusic() {
  if (!ctx || ctx.state !== "running") return;
  duckGain.gain.setTargetAtTime(0.4, ctx.currentTime, 0.12);
  clearTimeout(duckTimer);
  duckTimer = window.setTimeout(() => { if (ctx) duckGain.gain.setTargetAtTime(1, ctx.currentTime, 0.6); }, 1800);
}

export function isRunning() { return ctx?.state === "running"; }
export function onUnlock(fn: () => void) { if (isRunning()) fn(); else unlockFns.push(fn); }

/** Liga os ouvintes de 1º gesto e pausa o som quando a aba some (economiza bateria no celular). */
export function setupAudio(s: AudioSettings) {
  settings = s;
  const unlock = () => {
    const c = audio();
    if (!c) return;
    void c.resume().then(() => {
      if (c.state !== "running") return;
      for (const fn of unlockFns.splice(0)) fn();
      logAudio("system", "unlocked");
    });
  };
  for (const ev of ["pointerdown", "keydown", "touchend"]) window.addEventListener(ev, unlock, { capture: true, passive: true });
  document.addEventListener("visibilitychange", () => {
    if (!ctx) return;
    if (document.visibilityState === "hidden") void ctx.suspend();
    else if (unlockFns.length === 0) void ctx.resume();
  });
}

/** Ruído branco reaproveitado (bateria, glitch, rangido). */
let noiseBuf: AudioBuffer | null = null;
export function noise(c: AudioContext) {
  if (noiseBuf) return noiseBuf;
  noiseBuf = c.createBuffer(1, c.sampleRate, c.sampleRate);
  const d = noiseBuf.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  return noiseBuf;
}

/** Nota → frequência ("A4" = 440 Hz; também aceita número MIDI). */
export function freq(note: string | number): number {
  if (typeof note === "number") return 440 * 2 ** ((note - 69) / 12);
  const m = note.match(/^([A-G])(#|b)?(-?\d)$/);
  if (!m) return 440;
  const base = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[m[1] as "C"]!;
  const midi = base + (m[2] === "#" ? 1 : m[2] === "b" ? -1 : 0) + (Number(m[3]) + 1) * 12;
  return 440 * 2 ** ((midi - 69) / 12);
}

/** Envelope curto sem estalo: sobe em `a` segundos, cai exponencialmente até quase zero. */
export function envelope(g: GainNode, t: number, peak: number, a: number, d: number) {
  g.gain.cancelScheduledValues(t);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.linearRampToValueAtTime(peak, t + a);
  g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
}

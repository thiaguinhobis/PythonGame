// Marcação dos diálogos (AUDIO.md 4.1): {shake}..{/shake}, {wave}..{/wave}, {slow}..{/slow},
// {color=#hex}..{/color}, {pause=500} e `código` (aparece inteiro de uma vez, em fonte de código).
// Sem DOM aqui: dá para testar no Node (npm run test:review).

export interface Glyph {
  text: string;            // uma letra, ou o trecho inteiro de código
  code?: boolean;
  shake?: boolean; wave?: boolean; slow?: boolean; color?: string;
  pause?: number;          // pausa extra antes desta letra (ms), vinda de {pause=N}
}

const seg = typeof Intl !== "undefined" && "Segmenter" in Intl ? new Intl.Segmenter("pt", { granularity: "grapheme" }) : null;
function grapheme(src: string, i: number): string {
  if (!seg) return String.fromCodePoint(src.codePointAt(i)!);
  const first = seg.segment(src.slice(i, i + 16))[Symbol.iterator]().next().value;
  return first?.segment ?? src[i];
}

const TAG = /\{(\/?)(shake|wave|slow|color|pause)(?:=([^}]+))?\}/y;

export function parseMarkup(src: string): Glyph[] {
  const out: Glyph[] = [];
  const fx = { shake: false, wave: false, slow: false, color: undefined as string | undefined };
  let pause = 0;
  for (let i = 0; i < src.length;) {
    TAG.lastIndex = i;
    const m = TAG.exec(src);
    if (m) {
      const [, close, name, val] = m;
      if (name === "pause") pause += Number(val) || 0;
      else if (name === "color") fx.color = close ? undefined : /^#[0-9a-fA-F]{3,8}$/.test(val ?? "") ? val : undefined;
      else fx[name as "shake"] = !close;
      i = TAG.lastIndex;
      continue;
    }
    if (src[i] === "`") {
      const end = src.indexOf("`", i + 1);
      if (end > i) {
        out.push({ text: src.slice(i + 1, end), code: true, pause: pause || undefined });
        pause = 0;
        i = end + 1;
        continue;
      }
    }
    // emoji e acentos compostos contam como uma letra só
    const ch = grapheme(src, i);
    const j = i + ch.length;
    const g: Glyph = { text: ch };
    if (fx.shake) g.shake = true;
    if (fx.wave) g.wave = true;
    if (fx.slow) g.slow = true;
    if (fx.color) g.color = fx.color;
    if (pause) { g.pause = pause; pause = 0; }
    out.push(g);
    i = j;
  }
  return out;
}

/** Texto sem marcação (o que um leitor de tela e os testes leem). */
export const plainText = (src: string) => parseMarkup(src).map((g) => g.text).join("");

export const isVoiced = (ch: string) => /[\p{L}\p{N}]/u.test(ch);

export const TEXT_SPEED_MS = { slow: 55, normal: 32, fast: 16, instant: 0 } as const;

/** Quanto esperar depois de mostrar `g` (pausas de fala: vírgula 120 ms, ponto 300 ms, reticências 150 ms por ponto). */
export function delayAfter(glyphs: Glyph[], i: number, baseMs: number, speed = 1): number {
  if (baseMs <= 0) return 0;
  const g = glyphs[i];
  const next = glyphs[i + 1]?.text;
  let d = baseMs / speed;
  if (g.slow) d *= 3;
  if (g.code) d = baseMs * 2;
  const t = g.text;
  if (t === "." && (next === "." || glyphs[i - 1]?.text === ".")) d += 150;
  else if (t === "," || t === ";" || t === ":") d += 120;
  else if ((t === "." || t === "!" || t === "?" || t === "…") && next !== undefined && !/[.!?"”)]/.test(next)) d += 300;
  return d;
}

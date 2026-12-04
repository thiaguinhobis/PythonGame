// Caixa de diálogo com texto letra por letra e voz de bip (AUDIO.md 4.1).
// O texto inteiro já está no HTML desde o começo (as letras só ficam invisíveis até chegar a vez delas):
// o balão não muda de tamanho enquanto digita e quem lê o texto (testes, leitor de tela) não precisa esperar.
// As falas entram numa fila: uma termina, a próxima começa. Tocar num balão (ou Espaço/Enter) mostra tudo na hora.
import { NPC } from "../game/mission";
import { delayAfter, isVoiced, parseMarkup, TEXT_SPEED_MS } from "../audio/markup";
import { audioSettings } from "../audio/mixer";
import { blip, blipEvery, voiceEnd, voiceOf, voiceStart } from "../audio/voices";
import { h } from "./dom";

interface Job { p: HTMLElement; npc: string; box: HTMLElement }
const queue: Job[] = [];
let running = false;
let skipAll = false;

/** Monta o texto do balão com as letras escondidas e põe na fila para digitar. */
export function typeInto(p: HTMLElement, text: string, npc: string, box: HTMLElement = p) {
  const glyphs = parseMarkup(text);
  p.classList.add("tw");
  p.replaceChildren(...glyphs.map((g, i) => {
    const el = g.code ? h("code", { class: "tw-code" }, g.text) : h("span", {}, g.text);
    el.classList.add("tw-h");
    if (g.shake || (voiceOf(npc).shake && !g.code && isVoiced(g.text))) el.classList.add("tw-shake");
    if (g.wave) el.classList.add("tw-wave");
    if (g.color) el.style.color = g.color;
    if (g.shake || g.wave) el.style.setProperty("--i", String(i));
    return el;
  }));
  (p as HTMLElement & { _glyphs?: unknown })._glyphs = glyphs;
  if (TEXT_SPEED_MS[audioSettings().textSpeed] === 0) { reveal(p); return; }
  box.addEventListener("click", skipNow);
  queue.push({ p, npc, box });
  if (!running) void pump();
}

/** Balão pronto: ícone, nome e fala digitando. */
export function sayBox(npc: string, text: string, extraClass = ""): HTMLElement {
  const info = NPC[npc] ?? { name: npc, icon: "💬" };
  const p = h("p", {});
  const box = h("div", { class: `say${extraClass ? " " + extraClass : ""}`, "data-npc": npc },
    h("span", { class: "who", "aria-hidden": "true" }, info.icon), h("div", {}, h("b", {}, info.name), p));
  typeInto(p, text, npc, box);
  return box;
}

function reveal(p: HTMLElement) {
  for (const el of Array.from(p.children)) el.classList.remove("tw-h");
  p.classList.add("tw-done");
}

export function skipNow() { if (running) skipAll = true; }

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function pump() {
  running = true;
  // espera o balão entrar na tela (quem chamou ainda vai fazer o append)
  await wait(0);
  while (queue.length) {
    const job = queue.shift()!;
    if (!job.p.isConnected || skipAll) { reveal(job.p); continue; }
    await typeJob(job);
  }
  running = false;
  skipAll = false;
}

async function typeJob({ p, npc, box }: Job) {
  const glyphs = (p as HTMLElement & { _glyphs?: ReturnType<typeof parseMarkup> })._glyphs ?? [];
  const els = Array.from(p.children);
  const v = voiceOf(npc);
  const base = TEXT_SPEED_MS[audioSettings().textSpeed];
  const every = blipEvery(npc);
  if (v.pulse) box.classList.add("voice-pulse");
  box.classList.add("speaking");
  voiceStart(npc);
  let voiced = 0;
  for (let i = 0; i < glyphs.length; i++) {
    if (skipAll || !p.isConnected) break;
    const g = glyphs[i];
    if (g.pause) await wait(g.pause);
    els[i]?.classList.remove("tw-h");
    if (g.code) blip(npc, "c", { code: true });
    else if (isVoiced(g.text) && ++voiced % every === 0) blip(npc, g.text);
    const d = delayAfter(glyphs, i, base, v.speed);
    if (d > 0) await wait(d);
  }
  reveal(p);
  box.classList.remove("speaking", "voice-pulse");
  box.removeEventListener("click", skipNow);
  voiceEnd(npc);
  if (!skipAll) await wait(180);
}

// Espaço/Enter completa a fala (só quando o foco não está num campo de texto ou no editor)
window.addEventListener("keydown", (e) => {
  if (!running || (e.key !== " " && e.key !== "Enter")) return;
  const t = e.target as HTMLElement | null;
  if (t && (t.closest("input, textarea, select, button, [contenteditable], .cm-editor"))) return;
  e.preventDefault();
  skipNow();
});

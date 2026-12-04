// F10: quebra-cabeças da Oficina de Lógica e da Clínica de Erros com IA (LOGICA.md).
// Tudo é de tocar (celular primeiro): pôr passos em ordem, preencher o teste de mesa, seguir o fluxograma,
// achar a linha do erro, montar o pedido para a IA e decidir em qual resposta de IA confiar.
// Cada "Conferir" errado chama onResult(false) (conta como tentativa); o acerto chama onResult(true) uma vez.
import type { AiPuzzle, Blank, ChoicePuzzle, FlowNode, FlowPuzzle, LinesPuzzle, OrderPuzzle, PromptPuzzle, Puzzle, TablePuzzle } from "../game/mission";
import { shuffleFor } from "../game/daily";
import { sfx } from "../audio/sfx";
import { h } from "./dom";

type Result = (ok: boolean) => void;

export const KIND_LABEL: Record<Puzzle["kind"], string> = {
  order: "🧩 Ponha em ordem", table: "📋 Teste de mesa", flow: "🔀 Fluxograma", choice: "🤔 Pense e escolha",
  lines: "🔎 Ache a linha", prompt: "💬 Pedido para a IA", ai: "🤖 Avalie a IA",
};

/** Monta o quebra-cabeça. `key` deixa o embaralhamento sempre igual para o mesmo quebra-cabeça. */
export function renderPuzzle(p: Puzzle, key: string, onResult: Result): HTMLElement {
  const fb = h("div", { class: "pz-feedback", hidden: true, "aria-live": "polite" });
  let solved = false;
  let misses = 0;
  const say = (ok: boolean, ...msg: (string | Node)[]) => {
    fb.hidden = false;
    fb.className = `pz-feedback ${ok ? "ok" : "bad"}`;
    fb.replaceChildren(...msg.filter((m) => m !== "").map((m) => (typeof m === "string" ? h("p", {}, m) : m)));
    // no celular o retorno pode ficar abaixo da dobra: rola até ele
    requestAnimationFrame(() => fb.scrollIntoView?.({ block: "nearest", behavior: "smooth" }));
  };
  const win = (...extra: (string | Node)[]) => {
    if (solved) return;
    solved = true;
    sfx("testPass");
    say(true, h("b", {}, "✅ Isso!"), ...extra, p.explain_pt);
    box.classList.add("solved");
    box.querySelectorAll<HTMLButtonElement | HTMLInputElement | HTMLSelectElement>("button, input, select").forEach((el) => { el.disabled = true; });
    onResult(true);
  };
  const miss = (...msg: (string | Node)[]) => {
    if (solved) return;
    misses++;
    sfx("testFail");
    const hint = misses >= 1 && p.hint_pt ? [h("p", { class: "pz-hint" }, `💡 Dica: ${p.hint_pt}`)] : [];
    say(false, ...msg, ...hint);
    onResult(false);
  };

  const body = p.kind === "order" ? order(p, key, win, miss)
    : p.kind === "table" ? table(p, win, miss)
    : p.kind === "flow" ? flow(p, win, miss)
    : p.kind === "choice" ? choice(p, win, miss)
    : p.kind === "lines" ? lines(p, win, miss)
    : p.kind === "prompt" ? prompt(p, win, miss)
    : ai(p, key, win, miss);

  const box = h("section", { class: "puzzle", "data-kind": p.kind },
    h("p", { class: "pz-kind" }, KIND_LABEL[p.kind]),
    h("h4", {}, p.title_pt),
    p.intro_pt ? h("p", { class: "pz-intro" }, p.intro_pt) : null,
    body, fb);
  return box;
}

type Win = (...extra: (string | Node)[]) => void;
type Miss = (...msg: (string | Node)[]) => void;

const norm = (s: string) => s.trim().toLowerCase().replace(/[“”]/g, '"').replace(/[‘’]/g, "'").replace(/\s+/g, " ");

// ---------- 🧩 ordenar (problema de Parsons) ----------
function order(p: OrderPuzzle, key: string, win: Win, miss: Miss) {
  const pieces = [...p.items, ...(p.distractors ?? []).map((d) => d.text)];
  let shuffled = shuffleFor(key, pieces);
  if (shuffled.slice(0, p.items.length).every((t, i) => t === p.items[i])) shuffled = [...shuffled.slice(1), shuffled[0]];
  const seq = h("ol", { class: "pz-seq", "aria-label": "Sua sequência" });
  const pool = h("div", { class: "pz-pool", "aria-label": "Peças" });
  const empty = h("li", { class: "pz-empty" }, "Toque nas peças abaixo, na ordem em que acontecem.");
  const cls = `pz-piece${p.code ? " code" : ""}`;
  const refresh = () => { empty.hidden = seq.querySelectorAll(".pz-piece").length > 0; };
  const place = (btn: HTMLButtonElement) => {
    const li = h("li", {}, btn);
    seq.append(li);
    btn.onclick = () => { li.remove(); pool.append(btn); btn.onclick = () => place(btn); refresh(); };
    refresh();
  };
  seq.append(empty);
  for (const t of shuffled) {
    const btn = h("button", { class: cls, type: "button" }, t);
    btn.onclick = () => place(btn);
    pool.append(btn);
  }
  const check = h("button", { class: "btn primary pz-check", type: "button", onclick: () => {
    const got = Array.from(seq.querySelectorAll(".pz-piece")).map((b) => b.textContent ?? "");
    const wrongPiece = (p.distractors ?? []).find((d) => got.includes(d.text));
    if (wrongPiece) return miss(`"${wrongPiece.text}" não faz parte: ${wrongPiece.why_pt}`);
    if (got.length < p.items.length) return miss(`Faltam peças: use ${p.items.length} no total (você pôs ${got.length}).`);
    const firstBad = got.findIndex((t, i) => t !== p.items[i]);
    if (firstBad === -1) return win();
    seq.querySelectorAll("li")[firstBad + 1]?.classList.add("pz-wrong");
    setTimeout(() => seq.querySelectorAll(".pz-wrong").forEach((x) => x.classList.remove("pz-wrong")), 1500);
    miss(firstBad === 0 ? "O 1º passo já não está certo. O que precisa acontecer antes de tudo?"
      : `Os ${firstBad} primeiros estão certos. O ${firstBad + 1}º não: pense no que precisa estar pronto antes dele.`);
  } }, "Conferir");
  return h("div", { class: "pz-order" }, seq, h("p", { class: "pz-label" }, "Peças:"), pool, check);
}

// ---------- 📋 tabela (teste de mesa, tabela-verdade) ----------
function table(p: TablePuzzle, win: Win, miss: Miss) {
  const cells: { el: HTMLInputElement | HTMLSelectElement; blank: Blank }[] = [];
  const tb = h("table", { class: "pz-table" },
    h("thead", {}, h("tr", {}, ...p.columns.map((c) => h("th", {}, c)))),
    h("tbody", {}, ...p.rows.map((row) => h("tr", {}, ...row.map((cell) => {
      if (typeof cell === "string") return h("td", {}, cell);
      let el: HTMLInputElement | HTMLSelectElement;
      if (cell.options) {
        el = h("select", { class: "pz-cell", "aria-label": "valor" }, h("option", { value: "" }, "?"), ...cell.options.map((o) => h("option", { value: o }, o)));
      } else el = h("input", { class: "pz-cell", autocomplete: "off", autocapitalize: "off", spellcheck: "false", "aria-label": "valor" });
      cells.push({ el, blank: cell });
      return h("td", { class: "blank" }, el);
    })))));
  const check = h("button", { class: "btn primary pz-check", type: "button", onclick: () => {
    let bad = 0, empty = 0;
    for (const { el, blank } of cells) {
      const v = el.value;
      const ok = norm(v) === norm(blank.answer);
      el.parentElement!.classList.toggle("ok", ok);
      el.parentElement!.classList.toggle("bad", !ok && v !== "");
      if (!v) empty++; else if (!ok) bad++;
    }
    if (!bad && !empty) return win();
    miss(empty ? `Ainda há ${empty} casa(s) vazia(s).` : "", bad ? `${bad} casa(s) em vermelho não batem. Refaça a linha de cima para baixo, uma de cada vez.` : "");
  } }, "Conferir");
  return h("div", { class: "pz-table-wrap" }, p.code ? h("pre", { class: "code-sample pz-code" }, p.code) : null, h("div", { class: "pz-scroll" }, tb), check);
}

// ---------- 🔀 fluxograma ----------
function flow(p: FlowPuzzle, win: Win, miss: Miss) {
  const num = new Map(p.nodes.map((n, i) => [n.id, i + 1]));
  const ref = (id?: string) => (id ? `vá para ${num.get(id)}` : "");
  const shape: Record<FlowNode["kind"], string> = { start: "⏺", end: "⏹", io: "⌨️", step: "⚙️", if: "❓" };
  const chart = h("ol", { class: "pz-flow" }, ...p.nodes.map((n, i) => {
    const next = n.kind === "if" ? null : n.next ?? p.nodes[i + 1]?.id;
    return h("li", { class: `fnode f-${n.kind}`, "data-node": n.id },
      h("span", { class: "fnum" }, String(i + 1)),
      h("div", { class: "fbox" }, h("span", { "aria-hidden": "true" }, `${shape[n.kind]} `), n.text,
        n.kind === "if" ? h("div", { class: "fbranch" }, h("span", { class: "yes" }, `Sim → ${ref(n.yes)}`), h("span", { class: "no" }, `Não → ${ref(n.no)}`)) : null),
      next && n.kind !== "end" && next !== p.nodes[i + 1]?.id ? h("span", { class: "fjump" }, `↪ ${ref(next)}`) : null);
  }));
  const choicesEl = choiceButtons(p.question_pt, p.choices, p.answer, p.wrong_pt, () => {
    for (const id of p.path ?? []) chart.querySelector(`[data-node="${id}"]`)?.classList.add("on-path");
    win(p.path?.length ? `O caminho: ${p.path.map((id) => num.get(id)).join(" → ")}.` : "");
  }, miss);
  return h("div", { class: "pz-flow-wrap" }, chart, choicesEl);
}

function choiceButtons(q: string, choices: string[], answer: string, wrong: Record<string, string> | undefined, win: () => void, miss: Miss) {
  const wrap = h("div", { class: "choices" });
  for (const c of choices) {
    wrap.append(h("button", { class: "btn choice", type: "button", onclick: (e: Event) => {
      const b = e.currentTarget as HTMLButtonElement;
      if (c === answer) { b.classList.add("right"); win(); }
      else { b.classList.add("wrong"); b.disabled = true; miss(wrong?.[c] ?? "Não é essa. Releia com calma."); }
    } }, c));
  }
  return h("div", { class: "pz-choice" }, h("p", { class: "pz-q" }, q), wrap);
}

// ---------- 🤔 escolha ----------
function choice(p: ChoicePuzzle, win: Win, miss: Miss) {
  return h("div", {}, p.code ? h("pre", { class: "code-sample pz-code" }, p.code) : null,
    choiceButtons(p.question_pt, p.choices, p.answer, p.wrong_pt, () => win(), miss));
}

// ---------- 🔎 tocar na linha ----------
function lines(p: LinesPuzzle, win: Win, miss: Miss) {
  const wrap = h("div", { class: "pz-lines", role: "group", "aria-label": "Linhas" });
  p.text.split("\n").forEach((line, i) => {
    wrap.append(h("button", { class: "pz-line", type: "button", "data-line": String(i), onclick: (e: Event) => {
      const b = e.currentTarget as HTMLButtonElement;
      if (p.answer.includes(i)) { b.classList.add("right"); win(); }
      else { b.classList.add("wrong"); miss(p.wrong_pt?.[String(i)] ?? "Não é essa linha."); setTimeout(() => b.classList.remove("wrong"), 1200); }
    } }, line || " "));
  });
  return wrap;
}

// ---------- 💬 montar o pedido para a IA ----------
function prompt(p: PromptPuzzle, win: Win, miss: Miss) {
  const boxes = p.parts.map((part) => {
    const input = h("input", { type: "checkbox", class: "pz-part" }) as HTMLInputElement;
    return { input, part, el: h("label", { class: "pz-part-row" }, input, h("span", {}, part.text)) };
  });
  const out = h("pre", { class: "pz-prompt-out", hidden: true });
  const check = h("button", { class: "btn primary pz-check", type: "button", onclick: () => {
    const missing = boxes.filter((b) => b.part.good && !b.input.checked);
    const extra = boxes.filter((b) => !b.part.good && b.input.checked);
    boxes.forEach((b) => b.el.classList.toggle("bad", (b.part.good && !b.input.checked) || (!b.part.good && b.input.checked)));
    if (!missing.length && !extra.length) {
      out.hidden = false;
      out.textContent = boxes.filter((b) => b.part.good).map((b) => b.part.text).join("\n");
      return win(h("p", {}, "Seu pedido ficou assim (dá para copiar e usar numa IA de verdade):"), out);
    }
    miss(...extra.map((b) => `❌ "${b.part.text}": ${b.part.why_pt}`), ...missing.map((b) => `➕ Faltou: "${b.part.text}". ${b.part.why_pt}`));
  } }, "Conferir");
  return h("div", { class: "pz-prompt" },
    p.code ? h("div", {}, h("p", { class: "pz-label" }, "Seu código:"), h("pre", { class: "code-sample pz-code" }, p.code)) : null,
    p.error ? h("div", {}, h("p", { class: "pz-label" }, "O erro:"), h("pre", { class: "code-sample pz-error" }, p.error)) : null,
    h("p", { class: "pz-label" }, "Marque o que vai no pedido (pode ser mais de um):"),
    h("div", { class: "pz-parts" }, ...boxes.map((b) => b.el)), check);
}

// ---------- 🤖 avaliar respostas de IA ----------
function ai(p: AiPuzzle, key: string, win: Win, miss: Miss) {
  const list = h("div", { class: "pz-ai-list" });
  for (const a of shuffleFor(key, p.answers)) {
    list.append(h("div", { class: "pz-ai", "data-label": a.label },
      h("p", { class: "pz-ai-who" }, `🤖 ${a.label}`),
      h("pre", { class: "pz-ai-text" }, a.text),
      h("button", { class: "btn pz-trust", type: "button", onclick: (e: Event) => {
        const b = e.currentTarget as HTMLButtonElement;
        if (a.ok) {
          b.closest(".pz-ai")!.classList.add("right");
          win(...p.answers.filter((x) => !x.ok).map((x) => h("p", {}, `${x.label}: ${x.why_pt}`)), h("p", {}, `${a.label}: ${a.why_pt}`));
        } else {
          b.closest(".pz-ai")!.classList.add("wrong");
          b.disabled = true;
          miss(`${a.label}: ${a.why_pt}`);
        }
      } }, "Confio nesta")));
  }
  return h("div", { class: "pz-ai-wrap" }, h("p", { class: "pz-label" }, "O pedido feito à IA:"), h("pre", { class: "pz-asked" }, p.asked), list);
}

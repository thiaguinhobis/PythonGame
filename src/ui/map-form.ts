// Mapa 5Qs em formulário guiado (Mundo 0, até a W0-06). Seu Bento comenta cada resposta.
// As respostas certas vão montando os comentários do mapa: é o mesmo formato que o jogador
// vai escrever sozinho a partir da W0-07.
import type { Choice, RitualForm } from "../game/mission";
import type { MissionProgress } from "../state/save";
import { clear, h } from "./dom";

interface Callbacks { done: (revealed: number[]) => void; skip: () => void; restart: () => void }

export function renderMapForm(root: HTMLElement, form: RitualForm, prog: MissionProgress, cb: Callbacks) {
  clear(root);
  const bento = (text: string, cls = "") => h("div", { class: `say bento ${cls}` }, h("span", { class: "who", "aria-hidden": "true" }, "👴"),
    h("div", {}, h("b", {}, "Seu Bento"), h("p", {}, text)));

  if (prog.mapDone) {
    root.append(bento(`Mapa pronto! Isso vale +10% de gorjeta, e o Pip vai testar ${prog.revealed.length} caso(s) escondido(s) que você descobriu.`),
      h("button", { class: "btn small", onclick: cb.restart }, "↺ Refazer o mapa"));
    return;
  }

  root.append(bento("Antes de pegar no código, todo bom entregador faz o mapa da entrega. Cinco perguntas, rapidinho."));
  const sheet = h("pre", { class: "map-sheet", "aria-label": "Mapa 5Qs montado até agora" }, "# MAPA 5Qs\n");
  const area = h("div", { class: "map-q" });
  const skip = h("button", { class: "btn small link skip-map", onclick: () => {
    if (confirm("Pular o Mapa 5Qs? Você perde o bônus de +10% e nenhum teste escondido é revelado.")) cb.skip();
  } }, "Pular o mapa");
  root.append(sheet, area, skip);

  const write = (label: string, text: string) => { sheet.textContent += `# ${label}: ${text}\n`; };
  const revealed: number[] = [];
  const order: (() => void)[] = [];
  const next = () => { const f = order.shift(); if (f) f(); else cb.done(revealed); };

  const askChoice = (label: string, q: Choice) => () => {
    clear(area);
    const fb = h("div", { class: "map-feedback" });
    const box = h("div", { class: "choices" });
    for (const c of q.choices) {
      box.append(h("button", {
        class: "btn choice", onclick: (e) => {
          const b = e.currentTarget as HTMLButtonElement;
          clear(fb);
          if (c === q.answer) {
            b.classList.add("right");
            write(label, c);
            fb.append(bento(q.why_pt ?? "Isso!", "ok"));
            box.querySelectorAll("button").forEach((x) => ((x as HTMLButtonElement).disabled = true));
            fb.append(h("button", { class: "btn primary small map-next", onclick: next }, "Próxima ▶"));
          } else {
            b.classList.add("wrong");
            b.disabled = true;
            fb.append(bento("Hum, não é bem isso. Releia o pedido com calma: o que ele diz, exatamente?"));
          }
        },
      }, c));
    }
    area.append(h("h4", {}, `${label}: ${q.question_pt}`), box, fb);
  };

  order.push(askChoice("ENTRADA", form.entrada), askChoice("FAZER", form.fazer));

  order.push(() => {
    clear(area);
    const r = form.restricoes;
    const fb = h("div", { class: "map-feedback" });
    const checks = r.options.map((o, i) => {
      const input = h("input", { type: "checkbox", id: `rq${i}` });
      return { o, input, row: h("label", { class: "check-row", for: `rq${i}` }, input, " ", o.text) };
    });
    const conferir = h("button", { class: "btn primary small", onclick: () => {
      clear(fb);
      const wrong = checks.filter((c) => c.input.checked !== c.o.correct);
      if (!wrong.length) {
        const chosen = checks.filter((c) => c.o.correct);
        chosen.forEach((c) => { if (c.o.reveals !== undefined) revealed.push(c.o.reveals); });
        write("RESTRIÇÕES", chosen.map((c) => c.o.text).join("; "));
        checks.forEach((c) => (c.input.disabled = true));
        (conferir as HTMLButtonElement).disabled = true;
        fb.append(bento(revealed.length ? `Boa! Cada restrição dessas vira um teste do Pip: ${revealed.length} revelado(s).` : "Boa! Restrições anotadas.", "ok"),
          h("button", { class: "btn primary small map-next", onclick: next }, "Próxima ▶"));
      } else {
        const w = wrong[0];
        fb.append(bento(w.o.why_pt ?? (w.o.correct ? "Faltou marcar uma restrição importante." : "Essa não é uma restrição deste pedido.")));
      }
    } }, "Conferir");
    area.append(h("h4", {}, `RESTRIÇÕES: ${r.question_pt}`), h("p", { class: "muted" }, "Marque todas as que valem."),
      h("div", { class: "checks" }, ...checks.map((c) => c.row)), conferir, fb);
  });

  order.push(askChoice("RESULTADO", form.resultado));

  order.push(() => {
    clear(area);
    const steps = form.passos.steps;
    const shuffled = steps.map((s, i) => ({ s, k: (i * 7 + 3) % steps.length })).sort((a, b) => a.k - b.k).map((x) => x.s);
    let placed = 0;
    const fb = h("div", { class: "map-feedback" });
    const list = h("ol", { class: "placed-steps" });
    const chips = h("div", { class: "chips" });
    for (const s of shuffled) {
      chips.append(h("button", { class: "btn chip", onclick: (e) => {
        const b = e.currentTarget as HTMLButtonElement;
        clear(fb);
        if (s === steps[placed]) {
          placed++;
          b.remove();
          list.append(h("li", {}, s));
          if (placed === steps.length) {
            write("PASSOS", "");
            steps.forEach((st, i) => (sheet.textContent += `# ${i + 1}. ${st}\n`));
            fb.append(bento("Mapa completo! Agora o código fica fácil: é só seguir os passos.", "ok"),
              h("button", { class: "btn primary small map-next", onclick: next }, "Concluir mapa ✔"));
          }
        } else {
          b.classList.add("shake");
          setTimeout(() => b.classList.remove("shake"), 400);
          fb.append(bento("Esse passo vem depois. O que precisa acontecer primeiro?"));
        }
      } }, s));
    }
    area.append(h("h4", {}, `PASSOS: ${form.passos.question_pt}`), h("p", { class: "muted" }, "Toque nos passos na ordem certa."), list, chips, fb);
  });

  next();
}

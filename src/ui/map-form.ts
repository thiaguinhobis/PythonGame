// Mapa 5Qs em formulário guiado (Mundo 0, até a W0-06). Seu Bento comenta cada resposta.
// As respostas certas vão montando os comentários do mapa: é o mesmo formato que o jogador
// vai escrever sozinho a partir da W0-07.
import type { Choice, RitualForm } from "../game/mission";
import type { MissionProgress } from "../state/save";
import { clear, h } from "./dom";

interface Callbacks { done: (revealed: number[]) => void; skip: () => void; restart: () => void }

/** O que cada pergunta quer dizer, em linguagem de gente (comparando com uma receita de bolo). */
const HELP: Record<string, { name: string; what: string; hint: string; cafe: string }> = {
  ENTRADA: { cafe: "a moeda e o botão que você aperta.", name: "o que entra",
    what: "Como os ingredientes de uma receita: as informações com que o programa trabalha (frases, nomes, números). Elas podem estar escritas no próprio pedido ou ser digitadas por alguém.",
    hint: "Releia o pedido aí em cima: com quais informações o programa vai trabalhar?" },
  FAZER: { cafe: "esquentar a água e passar o café.", name: "o que o programa faz",
    what: "Como o modo de preparo: qual é o trabalho do programa, em uma frase.",
    hint: "Releia o pedido: qual é a tarefa, do jeito que o cliente pediu?" },
  "RESTRIÇÕES": { cafe: "só aceita moeda de R$ 1 e não pode transbordar o copo.", name: "as regras e cuidados",
    what: "Como 'não deixe queimar' numa receita: as regras do pedido que não podem ser quebradas. Cada regra certa que você marcar vira um teste extra do Pip.",
    hint: "" },
  RESULTADO: { cafe: "o café pronto no copo.", name: "o que aparece no fim",
    what: "Como o bolo pronto: o que a gente vê quando o programa termina (no console ou na cena).",
    hint: "Imagine o programa já pronto e rodando: o que aparece na tela no final?" },
  PASSOS: { cafe: "1) recebe a moeda, 2) esquenta a água, 3) serve no copo.", name: "a ordem",
    what: "Como a receita passo a passo: o que acontece primeiro, depois e por último. Vira o roteiro do seu código.",
    hint: "" },
};
const LABELS = ["ENTRADA", "FAZER", "RESTRIÇÕES", "RESULTADO", "PASSOS"];
const heading = (label: string, question: string) => {
  const help = HELP[label];
  return h("div", { class: "map-head" },
    h("div", { class: "map-progress" }, `Pergunta ${LABELS.indexOf(label) + 1} de 5 · ${label} (${help.name})`),
    h("h4", {}, question),
    h("p", { class: "map-what" }, "💡 ", help.what),
    h("p", { class: "map-cafe" }, "☕ Na máquina de café: ", help.cafe));
};

export function renderMapForm(root: HTMLElement, form: RitualForm, prog: MissionProgress, cb: Callbacks, task?: string) {
  clear(root);
  const bento = (text: string, cls = "") => h("div", { class: `say bento ${cls}` }, h("span", { class: "who", "aria-hidden": "true" }, "👴"),
    h("div", {}, h("b", {}, "Seu Bento"), h("p", {}, text)));

  if (prog.mapDone) {
    root.append(bento(`Mapa pronto! Isso vale +10% de gorjeta, e o Pip vai testar ${prog.revealed.length} caso(s) escondido(s) que você descobriu.`),
      h("button", { class: "btn small", onclick: cb.restart }, "↺ Refazer o mapa"));
    return;
  }

  root.append(bento("Antes de pegar no código, todo bom entregador faz o mapa da entrega. Não tem pegadinha: as respostas estão no pedido."));
  // POR QUE o mapa existe, com um exemplo do dia a dia (fica aberto; dá para fechar)
  root.append(h("details", { class: "map-why", open: true }, h("summary", {}, "🗺️ Por que existe o Mapa 5Qs? (leia uma vez)"),
    h("p", {}, h("b", {}, "Isto é lógica de programação."), " Programar tem duas partes: ", h("b", {}, "pensar a solução"), " (lógica) e ",
      h("b", {}, "escrever a solução"), " numa linguagem (Python). O Python só cuida da segunda. O mapa treina a primeira, que nenhuma linguagem faz por você."),
    h("p", {}, h("b", {}, "Por que vale a pena:")),
    h("ol", {},
      h("li", {}, h("b", {}, "Evita o erro nº 1 de iniciante:"), " sair digitando sem entender o pedido e travar no meio."),
      h("li", {}, h("b", {}, "Dá vantagem no jogo:"), " cada restrição certa revela um teste escondido do Pip (você descobre antes onde pode errar) e o mapa completo dá +10% de moedas."),
      h("li", {}, h("b", {}, "Serve fora do jogo:"), " na prova PCEP, em entrevista de emprego (em inglês: ", h("i", {}, "input, output, constraints"),
        ") e no seu trabalho: um chamado de cliente tem o que ele relatou (entrada), o que fazer, as regras do atendimento, o problema resolvido (resultado) e a ordem dos passos.")),
    h("p", {}, "Todo programa funciona como uma ", h("b", {}, "máquina de café"), ":"),
    h("ul", {},
      h("li", {}, h("b", {}, "ENTRADA"), " (o que entra): a moeda e o botão."),
      h("li", {}, h("b", {}, "FAZER"), " (o trabalho): esquentar a água e passar o café."),
      h("li", {}, h("b", {}, "RESTRIÇÕES"), " (as regras): só moeda de R$ 1; não pode transbordar."),
      h("li", {}, h("b", {}, "RESULTADO"), " (o que sai): o café no copo."),
      h("li", {}, h("b", {}, "PASSOS"), " (a ordem): recebe a moeda → esquenta → serve.")),
    h("p", {}, h("b", {}, "As primeiras missões são fáceis de propósito:"), " você treina o método num problema pequeno, como treinar o passe antes do jogo. ",
      "Suas respostas viram comentários (#) no topo do código: o Python ignora, é só o seu roteiro. A partir da W0-07 você escreve o roteiro sozinho, e quando os problemas ficarem grandes (Mundo 3 em diante) é ele que te salva.")));
  // o pedido fica sempre à vista para reler (no celular a aba do código não está aberta)
  if (task) root.append(h("details", { class: "map-task", open: true }, h("summary", {}, "📦 O pedido (releia quando quiser)"), h("p", {}, task)));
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
            fb.append(bento(q.wrong_pt?.[c] ? `${q.wrong_pt[c]} ${HELP[label].hint}` : `Hum, não é bem isso. ${HELP[label].hint}`));
          }
        },
      }, c));
    }
    area.append(heading(label, q.question_pt), box, fb);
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
    area.append(heading("RESTRIÇÕES", r.question_pt), h("p", { class: "muted" }, "Marque todas as que valem (pode ser mais de uma)."),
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
    area.append(heading("PASSOS", form.passos.question_pt), h("p", { class: "muted" }, "Toque nos passos na ordem certa."), list, chips, fb);
  });

  next();
}

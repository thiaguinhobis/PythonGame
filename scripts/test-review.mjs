// Testes da revisão espaçada (Leitner), da sequência de dias e do sorteio do Desafio do Dia. Uso: npm run test:review
import { readFileSync } from "node:fs";
import { addDays, currentStreak, dueConcepts, finishDaily, newDaily, practice, review, weekId, averageMastery } from "../src/state/review.ts";
import { buildDaily, fill } from "../src/game/daily.ts";

let fail = 0, pass = 0;
const eq = (name, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  if (ok) pass++; else { fail++; console.log(`❌ ${name}: veio ${JSON.stringify(got)}, esperado ${JSON.stringify(want)}`); }
};

// datas
eq("addDays vira o mês", addDays("2026-12-31", 1), "2027-01-01");
eq("addDays negativo", addDays("2026-03-01", -1), "2026-02-28");
eq("semana ISO", weekId("2026-12-03"), "2026-S49");

// Leitner: 1, 3, 7, 14, 30 dias; errou volta para 1 dia
const m = {};
practice(m, ["print", "string"], 3, "2026-12-03");
eq("missão 3⭐ → domínio 70", m.print.score, 70);
eq("primeira revisão amanhã", m.print.due, "2026-12-04");
eq("nada vence hoje", dueConcepts(m, "2026-12-03"), []);
eq("vence amanhã", dueConcepts(m, "2026-12-04").sort(), ["print", "string"]);
let d = "2026-12-04";
const dues = [];
for (let i = 0; i < 5; i++) { review(m, "print", true, d); dues.push(m.print.due); d = m.print.due; }
eq("intervalos 3, 7, 14, 30, 30", dues, ["2026-12-07", "2026-12-14", "2026-12-28", "2027-01-27", "2027-02-26"]);
eq("domínio sobe até 100", m.print.score, 100);
review(m, "print", false, "2027-02-26");
eq("errou: caixa 0", m.print.box, 0);
eq("errou: volta para 1 dia", m.print.due, "2027-02-27");
eq("errou: perde 15", m.print.score, 85);
review(m, "string", true, "2026-12-03"); // treino antes da hora: não pula caixa
eq("treino fora da data não muda a caixa", [m.string.box, m.string.due, m.string.score], [0, "2026-12-04", 74]);
practice(m, ["string"], 1, "2026-12-05");
eq("refazer com menos estrelas não baixa o domínio", m.string.score, 74);
eq("média com conceito não praticado = 0", averageMastery(m, ["string", "nunca"]), 37);

// sequência 🔥 com 1 folga por semana
const s = newDaily();
eq("1º dia", finishDaily(s, "2026-12-01", 3, 4).streak, 1);
eq("2º dia seguido", finishDaily(s, "2026-12-02", 3, 4).streak, 2);
eq("repetir no mesmo dia não paga de novo", finishDaily(s, "2026-12-02", 4, 4).tips, 0);
const off = finishDaily(s, "2026-12-04", 2, 4); // pulou 03/12 (quinta)
eq("pulou 1 dia: usa a folga", [off.streak, off.usedOff], [3, true]);
eq("folga já usada nesta semana: perde", currentStreak(s, "2026-12-06"), 0);
eq("pulou 2 dias zera", finishDaily(s, "2026-12-07", 1, 4).streak, 1);
eq("recorde guardado", s.best, 3);
eq("gorjeta: 15 + 2 por dia (até 7)", finishDaily(newDaily(), "2026-12-01", 1, 3).tips, 17);

// sorteio do Desafio do Dia
eq("fill troca parâmetros e $$", fill('print("$nome tem R$$ $n")', { nome: "Ana", n: "5" }), 'print("Ana tem R$ 5")');
eq("fill troca o nome mais longo primeiro", fill("$ab $a", { a: "1", ab: "2" }), "2 1");
const templates = JSON.parse(readFileSync("content/daily/w0.json", "utf8")).templates;
const concepts = JSON.parse(readFileSync("content/concepts.json", "utf8")).concepts;
const conceptWorld = Object.fromEntries(concepts.map((c) => [c.id, c.world]));
const mm = {};
practice(mm, ["print", "string-ops", "variables", "arithmetic", "modulo", "f-strings"], 2, "2026-12-01");
const ctx = { mastery: mm, bossesBeaten: [], conceptWorld };
const a = buildDaily(templates, ctx, "2026-12-02");
eq("3 a 5 itens", a.length >= 3 && a.length <= 5, true);
eq("mesmo dia = mesmo desafio", buildDaily(templates, ctx, "2026-12-02").map((i) => i.key), a.map((i) => i.key));
eq("só conceitos praticados", a.every((i) => mm[i.concept]), true);
eq("tem pacotes devolvidos", a.filter((i) => i.label === "returned").length, 3);
eq("tem intercalado", a.some((i) => i.label === "interleaved"), true);
eq("sem eco antes do boss", a.some((i) => i.label === "echo"), false);
practice(mm, ["conversion"], 3, "2026-12-01");
const b = buildDaily(templates, { ...ctx, bossesBeaten: ["W0-B"] }, "2026-12-02");
eq("eco do boss depois de vencer", b.some((i) => i.label === "echo"), true);
eq("nada praticado = nenhum item", buildDaily(templates, { mastery: {}, bossesBeaten: [], conceptWorld }, "2026-12-02").length, 0);
const t = buildDaily(templates, ctx, "2026-12-01", "train");
eq("treino livre funciona mesmo sem revisão vencida", t.length >= 3, true);

// migração do save: v1 e v2 chegam na v3 sem perder nada
globalThis.matchMedia = () => ({ matches: false });
const { migrate, SAVE_VERSION } = await import("../src/state/save.ts");
const v2 = { version: 2, stars: { "W0-01": 3 }, tips: 120, seals: ["badge", "voice"], streak: { days: 4, last: "2026-12-02" }, unlockedWorlds: [0, 1] };
const v3 = migrate(v2);
eq("save v2 → versão atual", v3.version, SAVE_VERSION);
eq("save v2 mantém estrelas, gorjetas e mundos", [v3.stars["W0-01"], v3.tips, v3.unlockedWorlds], [3, 120, [0, 1]]);
eq("save v2: sequência vai para daily", [v3.daily.streak, v3.daily.last], [4, "2026-12-02"]);
eq("save v2 ganha domínio e estatísticas vazios", [v3.mastery, v3.stats.runs], [{}, 0]);
eq("save v1 também chega", migrate({ version: 1, tips: 7 }).version, SAVE_VERSION);

console.log(`${pass} ok, ${fail} falharam`);
process.exit(fail ? 1 : 0);

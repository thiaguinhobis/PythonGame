// Testes da revisão espaçada (Leitner), da sequência de dias e do sorteio do Desafio do Dia. Uso: npm run test:review
import { readFileSync } from "node:fs";
import { addDays, currentStreak, dueConcepts, finishDaily, newDaily, practice, review, weekId, averageMastery } from "../src/state/review.ts";
import { buildDaily, fill } from "../src/game/daily.ts";
import { crc32, makeZip } from "../src/game/zip.ts";
import { adaptability, chosenMode, computeEnding, parseRoute, projectFiles } from "../src/game/project.ts";
import { defaultSave } from "../src/state/save.ts";
import { mergeSaves } from "../src/state/merge.ts";
import { parseMarkup, plainText, delayAfter, isVoiced } from "../src/audio/markup.ts";
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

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

// ---------- F7: exportar .zip, rota, finais ----------
eq("crc32 padrão", crc32(new TextEncoder().encode("123456789")).toString(16), "cbf43926");
{
  const dir = mkdtempSync(join(tmpdir(), "zip-"));
  const zp = join(dir, "p.zip");
  writeFileSync(zp, makeZip({ "proj/README.md": "# Olá ção\n", "proj/tests/__init__.py": "", "proj/a.py": "print(1)\n" }));
  const out = execFileSync("python3", ["-I", "-c", "import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); print(z.testzip(), sorted(z.namelist()), z.read('proj/README.md').decode())", zp]).toString();
  eq("zip abre no Python (CRC certo, acentos em UTF-8)", out.trim(), "None ['proj/README.md', 'proj/a.py', 'proj/tests/__init__.py'] # Olá ção");
}
eq("rota do repr do Python", parseRoute("['Agência Central', 'Terra']"), ["Agência Central", "Terra"]);
eq("rota inválida vira lista vazia", parseRoute("None"), []);
eq("modo do final", [chosenMode('x = 1\nMODE = "federated"\n'), chosenMode("MODE = 'central'"), chosenMode('# MODE = "federated"')], ["federated", "central", null]);
{
  const mys = [{ id: "W1-M", world: 1, type: "mystery" }, { id: "W2-M", world: 2, type: "mystery" }];
  const s = defaultSave();
  eq("federado sem adaptabilidade vira central", computeEnding("federated", s, mys).id, "central");
  s.projects.improvements = { "W9-P1": 0, "W9-P2": 1, "W9-P3": 2 };
  s.stars["W1-M"] = 1;
  const e = computeEnding("federated", s, mys);
  eq("federado com 3 melhorias; diário incompleto, sem secreto", [e.id, e.secret, adaptability(s)], ["federated", false, 3]);
  s.stars["W2-M"] = 2;
  eq("diário completo libera o secreto (também no central)", computeEnding("central", s, mys).secret, true);
  const p1 = JSON.parse(readFileSync("content/missions/W9/W9-P1.json", "utf8"));
  s.appearance = { ...(s.appearance ?? {}), name: "Thiago" };
  s.projects.improvements = { "W9-P1": 1 };
  const files = projectFiles(p1, s, new Date("2026-12-03T12:00:00Z"));
  const readme = files[`${p1.export.repo}/README.md`];
  eq("README do projeto preenchido", [readme.includes("Thiago"), readme.includes("2026-12-03"), readme.includes(p1.improvements[1].title), readme.includes("{")], [true, true, true, false]);
  eq("pasta tem código, testes, requirements e .gitignore", [`${p1.export.repo}/${p1.export.main_file}`, `${p1.export.repo}/${p1.export.tests_file}`, `${p1.export.repo}/requirements.txt`, `${p1.export.repo}/.gitignore`].every((k) => k in files), true);
}

// ☁️ juntar o save do celular com o do PC sem perder nada
{
  const pc = defaultSave(), cel = defaultSave();
  pc.updatedAt = 1000; cel.updatedAt = 2000;
  pc.stars = { "W0-01": 3, "W0-02": 1 }; cel.stars = { "W0-02": 2, "W1-01": 3 };
  pc.seals = ["badge", "func"]; cel.seals = ["badge", "loop"];
  pc.unlockedWorlds = [0, 1, 2]; cel.unlockedWorlds = [0, 1];
  pc.codes = { "W0-01": "print('pc')", "W0-02": "pc" }; cel.codes = { "W0-02": "cel" };
  pc.tips = 80; cel.tips = 30;
  pc.xp = 500; pc.rank = "Entregador"; cel.xp = 200; cel.rank = "Novato";
  pc.mastery = { print: { score: 70, box: 2, due: "2026-12-10", seen: 2, last: "2026-12-01" } };
  cel.mastery = { print: { score: 50, box: 1, due: "2026-12-04", seen: 3, last: "2026-12-03" }, if: { score: 70, box: 1, due: "2026-12-04", seen: 1, last: "2026-12-03" } };
  pc.progress = { "W0-B": { step: "deliver", visited: [], mapDone: true, mapSkipped: false, revealed: [], hints: 0, phaseStars: [3, 0] } };
  cel.progress = { "W0-B": { step: "create", visited: [], mapDone: false, mapSkipped: false, revealed: [], hints: 0, phaseStars: [1, 2] } };
  pc.daily = { last: "2026-12-01", streak: 4, best: 4, offWeeks: [], history: { "2026-12-01": { right: 3, total: 4 } } };
  cel.daily = { last: "2026-12-03", streak: 1, best: 2, offWeeks: ["2026-S49"], history: { "2026-12-03": { right: 4, total: 4 } } };
  pc.exam = { history: [{ date: "2026-11-30", right: 20, total: 35, pct: 57, seconds: 900, blocks: {} }], licensed: false };
  cel.exam = { history: [{ date: "2026-12-02", right: 30, total: 35, pct: 86, seconds: 1200, blocks: {} }], licensed: true };
  const m = mergeSaves(pc, cel);
  eq("nuvem: estrelas ficam com a melhor de cada missão", m.stars, { "W0-02": 2, "W1-01": 3, "W0-01": 3 });
  eq("nuvem: selos somados", m.seals.sort(), ["badge", "func", "loop"]);
  eq("nuvem: mundos ligados somados", m.unlockedWorlds, [0, 1, 2]);
  eq("nuvem: código do save mais recente vence; o que só o outro tem entra", m.codes, { "W0-01": "print('pc')", "W0-02": "cel" });
  eq("nuvem: gorjetas do save mais recente (gastos na loja contam)", m.tips, 30);
  eq("nuvem: XP e cargo do maior", [m.xp, m.rank], [500, "Entregador"]);
  eq("nuvem: domínio pela prática mais recente", [m.mastery.print.last, Object.keys(m.mastery).sort()], ["2026-12-03", ["if", "print"]]);
  eq("nuvem: fases do chefe ficam com a melhor nota", [m.progress["W0-B"].phaseStars, m.progress["W0-B"].mapDone], [[3, 2], true]);
  eq("nuvem: Desafio do Dia com histórico somado e recorde mantido", [m.daily.last, m.daily.streak, m.daily.best, Object.keys(m.daily.history).length], ["2026-12-03", 1, 4, 2]);
  eq("nuvem: exames dos dois aparelhos, licença mantida", [m.exam.history.length, m.exam.licensed], [2, true]);
  eq("nuvem: juntar não estraga os originais", [Object.keys(pc.stars).length, Object.keys(cel.stars).length], [2, 2]);
  const canon = (x) => JSON.stringify(x, (k, v) => (v && typeof v === "object" && !Array.isArray(v) ? Object.fromEntries(Object.entries(v).sort()) : v));
  eq("nuvem: juntar de novo não muda nada", canon(mergeSaves(m, cel)), canon(m));
  eq("nuvem: a ordem não muda as estrelas", mergeSaves(cel, pc).stars, m.stars);
}

// 🔊 diálogo letra por letra: marcação e pausas de fala (AUDIO.md 4.1)
{
  const g = parseMarkup("Oi, {shake}Pip{/shake}! Use `print(1)`.{pause=500}Fim");
  eq("marcação: texto limpo sem as tags", plainText("Oi, {shake}Pip{/shake}! Use `print(1)`.{pause=500}Fim"), "Oi, Pip! Use print(1).Fim");
  eq("marcação: {shake} só nas letras de dentro", g.filter((x) => x.shake).map((x) => x.text).join(""), "Pip");
  eq("marcação: código entre crases vem inteiro, de uma vez", g.filter((x) => x.code).map((x) => x.text), ["print(1)"]);
  eq("marcação: {pause=500} vai na letra seguinte", g.find((x) => x.pause)?.text, "F");
  eq("marcação: {color=#ffd27a}", parseMarkup("{color=#ffd27a}print{/color} x").filter((x) => x.color).length, 5);
  eq("marcação: cor inválida é ignorada", parseMarkup("{color=red;x}a{/color}")[0].color, undefined);
  eq("marcação: emoji composto conta como 1 letra", parseMarkup("👩‍💼a").length, 2);
  eq("marcação: acento é letra com voz; espaço e pontuação não", [isVoiced("ç"), isVoiced(" "), isVoiced("!")], [true, false, false]);
  const t = parseMarkup("a, b. c... d");
  const d = (i) => delayAfter(t, i, 32);
  eq("pausas: letra 32 ms, vírgula +120, ponto +300", [d(0), d(1), d(4)], [32, 152, 332]);
  eq("pausas: reticências 150 ms por ponto", [d(7), d(8), d(9)], [182, 182, 182]);
  eq("pausas: Marga fala 1.5× mais rápido", delayAfter(t, 0, 30, 1.5), 20);
  eq("pausas: velocidade instantânea não espera", delayAfter(t, 1, 0), 0);
}

console.log(`${pass} ok, ${fail} falharam`);
process.exit(fail ? 1 : 0);

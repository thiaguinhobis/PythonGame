// Validador de conteúdo (seção 13 do GAME_DESIGN.md). Uso: npm run validate
// Para cada missão:
//  1. confere os campos obrigatórios (schema)
//  2. roda a solução de referência no MESMO runner do jogo e exige 3 estrelas
//  3. a solução só pode usar os selos da missão (o runner bloqueia o resto)
//  4. todo conceito em "concepts" precisa ter sido apresentado (lesson_cards) nesta missão ou antes
//  5. roda os exemplos dos cartões e das questões de "prever" e confere as respostas
//  6. (F2) relatório de cobertura do checklist do CURRICULUM.md
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { createRuntime, loadScene } from "./lib/pyrun.mjs";
import { allValues, dailyTests, fill } from "../src/game/daily.ts";
import { EXAM } from "../src/game/exam.ts";
import { blocksProgram, bugProgram, joinTokens } from "../src/game/turbo.ts";

const MISSION_DIR = "content/missions";
const TEST_KINDS = new Set(["same_as", "stdout", "call", "world", "variables", "no_print", "ast", "file", "steps", "tests_vs", "comment_keywords", "state"]);
const SEAL_ORDER = ["badge", "voice", "label", "choice", "persistence", "repetition", "box", "silence",
  "dictionary", "organization", "shield", "file", "mold", "autoroute"];

// Mundo 7+: se alguma missão usa pandas, o runner carrega o pacote antes (dos .whl locais)
const anyPandas = readdirSync(MISSION_DIR).some((d) => readdirSync(join(MISSION_DIR, d)).some((f) => /import pandas|from pandas/.test(readFileSync(join(MISSION_DIR, d, f), "utf8"))));
const rt0 = await createRuntime({ packages: anyPandas ? ["pandas"] : [] });
// Mundo Programável: cada missão roda só com a API liberada até ela (registry.json, unlocked_by) e com o
// jogador "thiago" ({me} no texto vira thiago). Usar um método antes da missão que o ensina dá erro 🔒.
const UNLOCK = { current: null };
const ME = "thiago";
const rt = { run: (req) => rt0.run({ player_ident: ME, unlocked: UNLOCK.current, ...req, code: String(req.code ?? "").replaceAll("{me}", ME) }) };
// pasta virtual da missão (Mundo 7+): os arquivos da etapa ou os da missão; undefined nas missões sem pasta
const hasFiles = (m) => !!(m.files || (m.improvements ?? []).some((p) => p.files) || m.investigate?.files || m.modify?.files || m.create?.files || (m.parts ?? []).some((p) => p.files) || (m.boss?.phases ?? []).some((p) => p.files));
const filesOf = (m, stage) => (hasFiles(m) ? stage?.files ?? m.files ?? {} : undefined);
const problems = [];
let checked = 0;
const bad = (id, msg) => problems.push(`${id}: ${msg}`);
const contractIds = new Set(JSON.parse(readFileSync("content/contracts.json", "utf8")).contracts.map((c) => c.id));

function loadMissions() {
  const out = [];
  for (const dir of readdirSync(MISSION_DIR).sort()) {
    for (const f of readdirSync(join(MISSION_DIR, dir)).filter((f) => f.endsWith(".json")).sort()) {
      const path = join(MISSION_DIR, dir, f);
      try { out.push({ dir, path, m: JSON.parse(readFileSync(path, "utf8")) }); }
      catch (e) { bad(path, `JSON inválido: ${e.message}`); }
    }
  }
  return out;
}

function checkSchema({ m, path }) {
  const id = m.id ?? path;
  for (const k of ["id", "world", "type", "title"]) if (m[k] === undefined) bad(id, `falta o campo "${k}"`);
  for (const s of m.seals_required ?? []) if (!SEAL_ORDER.includes(s)) bad(id, `selo desconhecido "${s}"`);
  if (m.scene && !existsSync(`content/scenes/${m.scene}.json`)) bad(id, `cena "${m.scene}" não existe`);
  for (const [part, p] of codeStages(m)) {
    if (!p) continue;
    if (typeof p.starter_code !== "string") bad(id, `${part}.starter_code ausente`);
    if (!Array.isArray(p.tests) || !p.tests.length) bad(id, `${part}.tests vazio`);
    for (const t of p.tests ?? []) if (!TEST_KINDS.has(t.kind ?? "stdout")) bad(id, `${part}: tipo de teste "${t.kind}" desconhecido`);
    for (const t of p.tests ?? []) if (t.visible === false && !t.label_pt) bad(id, `${part}: teste escondido sem label_pt`);
  }
  for (const [part, p] of codeStages(m)) if (typeof p.reference_solution !== "string") bad(id, `${part}.reference_solution ausente`);
  if (m.terra) {
    if (!(m.terra.steps ?? []).length) bad(id, "missão da Terra sem passos");
    if (!m.terra.script?.includes("input(")) bad(id, "o script da Terra precisa pedir o nome com input()");
    // antes do Mundo 8 a Terra é opcional; do Mundo 8 em diante ela faz parte do caminho (W10-08 Portfólio)
    if (!m.extra && m.world < 8) bad(id, "missões da Terra são opcionais antes do Mundo 8: marque extra: true");
    if (m.terra.seal_script && !m.terra.seal_script.includes("input(")) bad(id, "o seal_script precisa pedir o nome com input()");
  } else if (m.exam) {
    if (m.type !== "exam") bad(id, "missão com exam: true precisa do type \"exam\"");
  } else if (m.type !== "logic" && !codeStages(m).some(([part]) => part !== "modify")) bad(id, "a missão não tem etapa Criar (create, parts ou boss.phases)");
  checkRitual(m);
  checkProjectSchema(m);
}

const WORLD_NAMES = JSON.parse(readFileSync("content/worlds/worlds.json", "utf8")).worlds.map((w) => w.name.toLowerCase());
const lastStage = (m) => (m.parts?.length ? m.parts[m.parts.length - 1] : m.boss?.phases?.length ? m.boss.phases[m.boss.phases.length - 1] : m.create);

// Mundo 9+: projetos (melhorias + exportação), pacotes misteriosos, missão final e rotas no mapa
function checkProjectSchema(m) {
  const id = m.id;
  if (m.type === "project") {
    if (!m.client) bad(id, "projeto sem client (quem fez o pedido)");
    if (!(m.acceptance ?? []).length) bad(id, "projeto sem critérios de aceite");
    if ((m.improvements ?? []).length !== 3) bad(id, "projeto precisa de 3 desafios de melhoria");
  }
  for (const [i, imp] of (m.improvements ?? []).entries()) if (!imp.title || !imp.why_pt) bad(id, `melhoria ${i + 1} sem title/why_pt`);
  if (m.export) {
    const ex = m.export;
    for (const k of ["repo", "main_file", "readme", "tests_file", "tests"]) if (!ex[k]) bad(id, `export sem "${k}"`);
    if (!/^[a-z0-9-]+$/.test(ex.repo ?? "")) bad(id, "export.repo: use só letras minúsculas, números e hífen");
    for (const k of ["{name}", "{date}", "{improvement}", "## How to run", "pytest"]) if (!ex.readme?.includes(k)) bad(id, `README do export sem "${k}"`);
    if (/\b(você|não|arquivo|função)\b/i.test(ex.readme ?? "")) bad(id, "README do export precisa estar em inglês");
  }
  if (m.type === "contract") {
    // F9: fase de contrato. Abre depois de um chefe (o jogador já aprendeu o que ela usa) e da fase anterior
    const c = m.contract;
    if (!c?.id || !c.phase || !c.job_pt) bad(id, "contrato: falta contract.id, contract.phase ou contract.job_pt");
    if (!contractIds.has(c?.id)) bad(id, `contrato "${c?.id}" não está em content/contracts.json`);
    const req = m.requires_missions ?? [];
    if (!req.some((r) => /^W\d+-B/.test(r))) bad(id, "contrato: requires_missions precisa ter um chefe (Wn-B), para não cobrar o que não foi ensinado");
    const boss = req.find((r) => /^W\d+-B/.test(r));
    if (boss && Number(boss.slice(1, boss.indexOf("-"))) !== m.world) bad(id, `contrato: world (${m.world}) deve ser o mundo do chefe que libera (${boss})`);
    if (c?.phase > 1 && !req.includes(`${c.id}-${c.phase - 1}`)) bad(id, `contrato: a fase ${c.phase} precisa exigir a fase anterior (${c.id}-${c.phase - 1})`);
    const kinds = codeStages(m).flatMap(([, p]) => p.tests ?? []).map((t) => t.kind);
    if (kinds.includes("comment_keywords") && !c?.model_pt) bad(id, "contrato com explicação escrita precisa de contract.model_pt (explicação-modelo)");
    for (const [part, p] of codeStages(m)) {
      // o código inicial NÃO pode ganhar estrela: senão o contrato não ensina nada
      const r = rt.run({ code: p.starter_code, mode: "test", seals: m.seals_required ?? ["badge"], files: filesOf(m, p), tests: p.tests, two_star: {}, revealed: [] });
      if (r.status === "tested" && r.star_count > 0) bad(id, `${part}: o código inicial já ganha ${r.star_count} estrela(s)`);
      for (const t of p.tests ?? []) if (t.kind === "tests_vs" && t.expect === "fail" && !t.impl && !t.impl_name) bad(id, `${part}: tests_vs "fail" sem impl/impl_name`);
    }
  }
  if (m.type === "mystery") {
    if (!m.extra) bad(id, "pacote misterioso é opcional: marque extra: true");
    if (!m.fragment?.title || !m.fragment?.text_pt) bad(id, "pacote misterioso sem fragment {title, text_pt}");
  }
  if (m.type === "final" && !/^MODE\s*=\s*["'](federated|central)["']/m.test(m.create?.reference_solution ?? "")) bad(id, "missão final: a solução precisa terminar com MODE = \"federated\" ou \"central\"");
}

// O pacote exportado funciona no PC: os testes pytest do export passam com o código final (referência e cada melhoria)
function checkExport({ m }) {
  if (!m.export) return;
  const ex = m.export;
  const module = ex.main_file.replace(/\.py$/, "");
  const runner = `${ex.tests}\n\n_ok = 0\nfor _n, _f in list(globals().items()):\n    if _n.startswith("test_") and callable(_f):\n        _f()\n        _ok += 1\nprint("PYTEST_OK", _ok)\n`;
  const codes = [["referência", lastStage(m)?.reference_solution], ...(m.improvements ?? []).map((p, i) => [`melhoria ${i + 1}`, p.reference_solution])];
  for (const [label, code] of codes) {
    if (!code) continue;
    const r = rt.run({ code: `${runner}\n# ===== arquivo: ${module}.py =====\n${code}`, mode: "run", seals: SEAL_ORDER, files: filesOf(m, lastStage(m)) ?? {} });
    if (r.error) bad(m.id, `export (${label}): os testes de ${ex.tests_file} falharam: ${r.error.pt}`);
    else if (!/PYTEST_OK [1-9]/.test(r.stdout)) bad(m.id, `export (${label}): ${ex.tests_file} não tem funções test_*`);
  }
}

// Rota animada no Mapa da Trama: a função do jogador devolve uma lista de nomes de mundos
function checkRoute({ m }) {
  if (!m.route_call) return;
  const st = lastStage(m);
  const r = rt.run({ code: st.reference_solution, mode: "run", seals: m.seals_required ?? [], probes: [m.route_call], files: filesOf(m, st) });
  const v = r.probes?.[0]?.value;
  let names = [];
  try { names = JSON.parse(String(v).replace(/'/g, '"')); } catch { /* inválido */ }
  if (!Array.isArray(names) || names.length < 2) bad(m.id, `route_call não devolveu uma lista de mundos (veio ${v ?? r.probes?.[0]?.error})`);
  else for (const n of names) if (!WORLD_NAMES.includes(String(n).toLowerCase())) bad(m.id, `route_call: "${n}" não é um mundo do Mapa da Trama`);
}

// Etapas com código: modify, create, parts[i] (Parte A, B...) e boss.phases[i]
function codeStages(m) {
  const out = [];
  if (m.modify) out.push(["modify", m.modify]);
  if (m.create) out.push(["create", m.create]);
  (m.parts ?? []).forEach((p, i) => out.push([`parte ${"ABCDEF"[i]}`, p]));
  (m.boss?.phases ?? []).forEach((p, i) => out.push([`fase ${i + 1}`, p]));
  (m.improvements ?? []).forEach((p, i) => out.push([`melhoria ${i + 1}`, p]));
  return out;
}

// Ritual em comentários que vale para a etapa (o da própria etapa, ou o da missão na etapa Criar / fase 1)
function commentRitual(m, part, stage) {
  if (stage.ritual?.mode === "comments") return stage.ritual;
  const r = m.boss?.ritual ?? m.create?.ritual;
  if (r?.mode === "comments" && (part === "create" || part === "fase 1")) return r;
  return null;
}

// Mapa 5Qs: formulário coerente; todo teste escondido com revealed_by pode ser revelado por alguma restrição
function checkRitual(m) {
  const id = m.id;
  const rituals = [m.boss?.ritual, m.create?.ritual, ...(m.parts ?? []).map((p) => p.ritual)].filter(Boolean);
  const revealable = new Set();
  for (const r of rituals) {
    if (r.mode === "form") {
      const f = r.form;
      if (!f) { bad(id, "ritual form sem o campo form"); continue; }
      for (const k of ["entrada", "fazer", "resultado"]) {
        if (!f[k]?.choices?.includes(f[k]?.answer)) bad(id, `Mapa 5Qs: a resposta de ${k.toUpperCase()} não está entre as opções`);
        // quem erra precisa aprender POR QUE errou (pedido do Thiago: "precisa agregar, não confundir")
        for (const c of f[k]?.choices ?? []) if (c !== f[k].answer && !f[k].wrong_pt?.[c]) bad(id, `Mapa 5Qs: a opção errada "${c}" de ${k.toUpperCase()} não tem explicação (wrong_pt)`);
        const cs = f[k]?.choices ?? [];
        for (const c of cs) if (cs.some((d) => d !== c && d.includes(c))) bad(id, `Mapa 5Qs: a opção "${c}" está dentro de outra opção de ${k.toUpperCase()} (confunde e quebra os testes)`);
      }
      const opts = f.restricoes?.options ?? [];
      if (!opts.some((o) => o.correct)) bad(id, "Mapa 5Qs: RESTRIÇÕES sem nenhuma opção correta");
      for (const o of opts) {
        if (o.reveals !== undefined && !o.correct) bad(id, `Mapa 5Qs: a opção errada "${o.text}" revela um teste`);
        if (!o.correct && !o.why_pt) bad(id, `Mapa 5Qs: a restrição errada "${o.text}" não explica por que está errada (why_pt)`);
        if (o.reveals !== undefined) revealable.add(o.reveals);
      }
      if ((f.passos?.steps ?? []).length < 2) bad(id, "Mapa 5Qs: PASSOS precisa de pelo menos 2 passos");
    } else if (r.mode === "comments") {
      (r.restriction_keywords ?? []).forEach((g, i) => { if (g.length) revealable.add(i); });
    } else bad(id, `ritual com modo desconhecido "${r.mode}"`);
  }
  for (const [part, p] of codeStages(m)) {
    for (const t of p.tests ?? []) {
      if (t.revealed_by !== undefined && !revealable.has(t.revealed_by)) bad(id, `${part}: o teste "${t.label_pt}" tem revealed_by ${t.revealed_by}, mas nenhuma restrição revela esse número`);
    }
  }
}

function checkSolutions({ m }) {
  for (const [part, p] of codeStages(m)) {
    const sol = p.reference_solution;
    if (!sol) continue;
    const ritual = commentRitual(m, part, p);
    // a solução de referência revela todos os testes do formulário (como um jogador que fez o mapa certo)
    const formReveals = [m.create?.ritual, m.boss?.ritual].filter((r) => r?.mode === "form")
      .flatMap((r) => r.form.restricoes.options.filter((o) => o.reveals !== undefined).map((o) => o.reveals));
    const r = rt.run({
      code: sol, mode: "test", seals: m.seals_required ?? ["badge"], silent: m.silent ?? false, files: filesOf(m, p),
      scene: m.scene ? loadScene(m.scene) : null, tests: p.tests, two_star: part === "modify" ? {} : p.two_star ?? {},
      revealed: formReveals, ritual_keywords: ritual ? ritual.restriction_keywords ?? [] : undefined,
    });
    if (r.status === "error") { bad(m.id, `${part}: a solução de referência deu erro: ${r.error.pt}`); continue; }
    for (const t of r.tests.filter((t) => !t.passed)) bad(m.id, `${part}: a solução falha em "${t.label}": ${t.message}`);
    if (part !== "modify" && r.star_count !== 3) bad(m.id, `${part}: a solução tem ${r.star_count} estrela(s), precisa de 3 (${r.two_star_note})`);
    if (ritual) {
      if (!r.ritual?.complete) bad(m.id, `${part}: a solução de referência não tem o Mapa 5Qs completo (falta ${r.ritual?.missing?.join(", ")})`);
      const groups = (ritual.restriction_keywords ?? []).map((g, i) => (g.length ? i : -1)).filter((i) => i >= 0);
      const missing = groups.filter((g) => !r.ritual?.revealed?.includes(g));
      if (missing.length) bad(m.id, `${part}: as RESTRIÇÕES da solução de referência não revelam o(s) grupo(s) ${missing.join(", ")}`);
    }
  }
}

// Sondas (o Rodar mostra os valores devolvidos): rodam sem erro com a solução. Em Nym (silent) são obrigatórias.
function checkSilence({ m }) {
  const anyProbes = m.investigate?.probes || codeStages(m).some(([, p]) => p.probes);
  if (!m.silent && !anyProbes) return;
  const seals = m.seals_required ?? ["badge"];
  const scene = m.scene ? loadScene(m.scene) : null;
  const silent = m.silent ?? false;
  if (m.investigate) {
    const r = rt.run({ code: m.investigate.code, mode: "run", seals, silent, scene, inputs: m.investigate.inputs ?? [], probes: m.investigate.probes, files: filesOf(m, m.investigate) });
    if (r.error) bad(m.id, `investigar: o código dá erro${silent ? " em silêncio" : ""}: ${r.error.pt}`);
    for (const pr of r.probes ?? []) if (pr.error) bad(m.id, `investigar: a sonda ${pr.call} deu erro: ${pr.error}`);
  }
  for (const [part, p] of codeStages(m)) {
    if (!p.reference_solution) continue;
    if (silent && !p.probes?.length && !p.tests.some((t) => t.kind === "world")) bad(m.id, `${part}: missão silenciosa sem probes (o Rodar não mostraria nada)`);
    if (!p.probes?.length) continue;
    const r = rt.run({ code: p.reference_solution, mode: "run", seals, silent, scene, inputs: [], probes: p.probes, files: filesOf(m, p) });
    if (r.status === "need_input") continue;
    if (r.error) { bad(m.id, `${part}: a solução dá erro ao Rodar: ${r.error.pt}`); continue; }
    for (const pr of r.probes ?? []) if (pr.error) bad(m.id, `${part}: a sonda ${pr.call} deu erro com a solução: ${pr.error}`);
  }
}

function checkExamples({ m }) {
  const seals = SEAL_ORDER; // exemplos podem mostrar erros de propósito; só conferimos a saída declarada
  for (const [i, card] of (m.lesson_cards ?? []).entries()) {
    if (!card.example || card.runnable === false) continue;
    const r = rt.run({ code: card.example, mode: "run", seals, inputs: card.example_inputs ?? [], scene: m.scene ? loadScene(m.scene) : null, files: hasFiles(m) ? card.files ?? m.files ?? {} : undefined });
    if (r.status === "need_input") bad(m.id, `cartão ${i + 1}: o exemplo pede input() e não tem example_inputs suficientes`);
    if (card.expect_output !== undefined && r.stdout.trimEnd() !== card.expect_output.trimEnd()) {
      bad(m.id, `cartão ${i + 1}: saída ${JSON.stringify(r.stdout)} ≠ esperada ${JSON.stringify(card.expect_output)}`);
    }
    if (card.expect_error && r.error?.type !== card.expect_error) bad(m.id, `cartão ${i + 1}: esperava erro ${card.expect_error}, veio ${r.error?.type ?? "nenhum"}`);
    if (!card.expect_error && r.error) bad(m.id, `cartão ${i + 1}: o exemplo deu erro inesperado: ${r.error.pt}`);
  }
  for (const [i, q] of (m.predict ?? []).entries()) {
    if (!q.choices?.includes(q.answer) && q.choices) bad(m.id, `prever ${i + 1}: a resposta não está entre as opções`);
    if (!q.code || q.check === false) continue;
    const r = rt.run({ code: q.code, mode: "run", seals, inputs: q.inputs ?? [], scene: m.scene ? loadScene(m.scene) : null, files: filesOf(m, q) });
    const out = r.stdout.trimEnd();
    const isErrorAnswer = /^erro/i.test(q.answer);
    if (isErrorAnswer && !r.error) bad(m.id, `prever ${i + 1}: a resposta é "${q.answer}", mas o código não dá erro`);
    // só confere quando a resposta é uma saída literal (opções como "as duas linhas na ordem" ficam de fora)
    if (!isErrorAnswer && q.answer_is_output !== false && (q.choices ?? []).some((c) => c === out) && out !== q.answer) {
      bad(m.id, `prever ${i + 1}: o código mostra ${JSON.stringify(out)}, mas a resposta marcada é ${JSON.stringify(q.answer)}`);
    }
  }
}

// F10: quebra-cabeças da Oficina de Lógica e da Clínica de Erros (LOGICA.md).
// Toda resposta precisa existir entre as opções, toda opção errada precisa de explicação
// e nenhuma peça "intrusa" pode ser igual a um passo certo.
function checkLogic({ m }) {
  const id = m.id;
  if ((m.type === "logic" || m.type === "clinic") && !(m.logic ?? []).length) bad(id, `missão "${m.type}" sem quebra-cabeças em "logic"`);
  if (m.type === "logic" && (m.create || m.parts || m.boss)) bad(id, "missão de lógica não tem código: as estrelas vêm das tentativas");
  (m.logic ?? []).forEach((p, i) => {
    const at = `lógica ${i + 1} (${p.kind})`;
    if (!p.title_pt || !p.explain_pt) bad(id, `${at}: precisa de title_pt e explain_pt`);
    const wrongs = (choices, answer, wrong) => {
      if (!choices?.includes(answer)) bad(id, `${at}: a resposta não está entre as opções`);
      if (new Set(choices).size !== choices?.length) bad(id, `${at}: opções repetidas`);
      for (const c of choices ?? []) if (c !== answer && !wrong?.[c]) bad(id, `${at}: falta wrong_pt para a opção errada "${c}"`);
    };
    switch (p.kind) {
      case "order":
        if ((p.items ?? []).length < 3) bad(id, `${at}: precisa de pelo menos 3 passos`);
        if (new Set(p.items).size !== p.items?.length) bad(id, `${at}: passos repetidos (a ordem ficaria ambígua)`);
        for (const d of p.distractors ?? []) {
          if (p.items.includes(d.text)) bad(id, `${at}: a peça intrusa "${d.text}" é igual a um passo certo`);
          if (!d.why_pt) bad(id, `${at}: peça intrusa sem why_pt`);
        }
        break;
      case "table": {
        const blanks = (p.rows ?? []).flat().filter((c) => typeof c === "object");
        if (!blanks.length) bad(id, `${at}: a tabela não tem nenhuma casa para preencher`);
        for (const r of p.rows ?? []) if (r.length !== p.columns?.length) bad(id, `${at}: linha com ${r.length} casas para ${p.columns?.length} colunas`);
        for (const b of blanks) if (b.options && !b.options.includes(b.answer)) bad(id, `${at}: a resposta "${b.answer}" não está nas opções da casa`);
        break;
      }
      case "flow": {
        const ids = new Set((p.nodes ?? []).map((n) => n.id));
        if (ids.size !== p.nodes?.length) bad(id, `${at}: ids de caixinha repetidos`);
        for (const n of p.nodes ?? []) {
          for (const ref of [n.next, n.yes, n.no]) if (ref && !ids.has(ref)) bad(id, `${at}: a seta de "${n.id}" aponta para "${ref}", que não existe`);
          if (n.kind === "if" && (!n.yes || !n.no)) bad(id, `${at}: a pergunta "${n.id}" precisa dos dois caminhos (yes e no)`);
        }
        for (const ref of p.path ?? []) if (!ids.has(ref)) bad(id, `${at}: o caminho passa por "${ref}", que não existe`);
        wrongs(p.choices, p.answer, p.wrong_pt);
        break;
      }
      case "choice":
        wrongs(p.choices, p.answer, p.wrong_pt);
        break;
      case "lines": {
        const n = (p.text ?? "").split("\n").length;
        if (!(p.answer ?? []).length || p.answer.some((x) => x < 0 || x >= n)) bad(id, `${at}: a linha certa está fora do texto`);
        break;
      }
      case "prompt":
        if (!p.parts?.some((x) => x.good) || !p.parts?.some((x) => !x.good)) bad(id, `${at}: precisa de partes que entram e partes que não entram`);
        for (const x of p.parts ?? []) if (!x.why_pt) bad(id, `${at}: parte sem why_pt`);
        break;
      case "ai":
        if ((p.answers ?? []).filter((a) => a.ok).length !== 1) bad(id, `${at}: precisa de exatamente 1 resposta de IA confiável`);
        for (const a of p.answers ?? []) if (!a.why_pt) bad(id, `${at}: resposta "${a.label}" sem why_pt`);
        break;
      default:
        bad(id, `${at}: tipo de quebra-cabeça desconhecido`);
    }
  });
}

// Conceitos: só podem ser cobrados depois de apresentados (lesson_cards)
function checkConcepts(entries) {
  const taught = new Set();
  for (const { m, dir } of entries) {
    if (dir === "dev") continue;
    const hasLesson = (m.lesson_cards ?? []).length > 0;
    for (const c of m.concepts ?? []) {
      if (hasLesson) taught.add(c);
      else if (!taught.has(c)) bad(m.id, `conceito "${c}" é cobrado mas ainda não foi apresentado em nenhuma aula`);
    }
  }
}

// Selos: uma missão não pode exigir selo que só é liberado mais adiante no currículo
function checkSealOrder(entries) {
  const unlocked = new Set(["badge"]);
  for (const { m, dir } of entries) {
    if (dir === "dev") continue;
    for (const s of m.seals_required ?? []) if (!unlocked.has(s) && !(m.unlocks_seals ?? []).includes(s)) {
      bad(m.id, `exige o selo "${s}", que ainda não foi liberado (nenhuma missão anterior tem unlocks_seals: ["${s}"])`);
    }
    for (const s of m.unlocks_seals ?? []) unlocked.add(s);
  }
}

// 6. Cobertura: cada item do checklist do CURRICULUM.md aparece nas missões listadas.
// Mundos ainda não construídos aparecem como pendentes (⏳); num mundo já construído, faltar missão é erro.
function coverageReport(entries) {
  const md = readFileSync("CURRICULUM.md", "utf8");
  const start = md.indexOf("## Mapa de cobertura");
  const table = md.slice(start, md.indexOf("\n---", start)).split("\n").filter((l) => l.startsWith("| ") && !l.startsWith("| Tema") && !l.startsWith("|---"));
  const have = new Set(entries.map((e) => e.m.id));
  const builtWorlds = new Set(entries.filter((e) => e.dir !== "dev").map((e) => e.m.world));
  const expand = (txt) => txt.split(",").map((x) => x.trim()).flatMap((x) => {
    const r = x.match(/^(W\d+|T)-(\d+) a (?:W\d+-|T-)?(\d+)$/);
    if (!r) return [x];
    const out = [];
    for (let n = Number(r[2]); n <= Number(r[3]); n++) out.push(`${r[1]}-${String(n).padStart(2, "0")}`);
    return out;
  });
  let done = 0, pending = 0;
  const lines = [];
  for (const row of table) {
    const [, tema, , missoes] = row.split("|").map((c) => c.trim());
    const ids = expand(missoes);
    const marks = ids.map((mid) => {
      const w = mid.startsWith("T") ? 2 : Number(mid.slice(1, mid.indexOf("-")));
      if (have.has(mid)) return `${mid} ✅`;
      if (builtWorlds.has(w) && !mid.startsWith("T")) { bad("cobertura", `"${tema}": a missão ${mid} está no checklist, mas não existe`); return `${mid} ❌`; }
      return `${mid} ⏳`;
    });
    const all = ids.every((mid) => have.has(mid));
    all ? done++ : pending++;
    lines.push(`  ${all ? "✅" : "⏳"} ${tema}: ${marks.join(" · ")}`);
  }
  console.log(`\nCobertura do checklist (CURRICULUM.md): ${done} tema(s) completo(s), ${pending} com missões de mundos futuros`);
  if (process.argv.includes("--cobertura")) console.log(lines.join("\n"));
  else console.log(lines.filter((l) => l.includes("✅") ).slice(0, 12).join("\n") + "\n  (use --cobertura para ver tudo)");
}

// Páginas do Manual citadas nas recompensas precisam existir
function checkManual(entries) {
  const ids = new Set(readdirSync("content/manual").filter((f) => f.endsWith(".json"))
    .flatMap((f) => JSON.parse(readFileSync(join("content/manual", f), "utf8")).pages.map((p) => p.id)));
  for (const { m } of entries) for (const p of m.rewards?.manual_pages ?? []) if (!ids.has(p)) bad(m.id, `página do Manual "${p}" não existe`);
}

// 7. (F3) Conceitos registrados em content/concepts.json e templates do Desafio do Dia:
// cada combinação de parâmetros roda; no "prever", as alternativas erradas são diferentes da certa;
// nos itens de código, a solução passa e o código inicial não; só usa selos que o jogador já tem naquele conceito.
export function predictOutput(r) {
  return r.error ? "💥 Dá erro" : r.stdout.trimEnd() || "(nada)";
}
function checkDaily(entries) {
  const registry = JSON.parse(readFileSync("content/concepts.json", "utf8")).concepts;
  const known = new Set(registry.map((c) => c.id));
  for (const { m, dir } of entries) if (dir !== "dev") for (const c of m.concepts ?? []) if (!known.has(c)) bad(m.id, `conceito "${c}" não está em content/concepts.json`);
  // selos que o jogador tem quando aprende cada conceito
  const sealsAt = {};
  const owned = new Set(["badge"]);
  const byId = {};
  for (const { m, dir } of entries) {
    if (dir === "dev") continue;
    byId[m.id] = m;
    for (const s of m.seals_required ?? []) owned.add(s);
    for (const c of m.concepts ?? []) if (!sealsAt[c]) sealsAt[c] = [...owned];
  }
  let n = 0, runs = 0;
  for (const f of readdirSync("content/daily").filter((f) => f.endsWith(".json")).sort()) {
    const ids = new Set();
    for (const t of JSON.parse(readFileSync(join("content/daily", f), "utf8")).templates) {
      n++;
      const id = `diário ${t.id}`;
      if (ids.has(t.id)) bad(id, "id repetido");
      ids.add(t.id);
      if (!known.has(t.concept)) { bad(id, `conceito "${t.concept}" não está em content/concepts.json`); continue; }
      if (!sealsAt[t.concept]) { bad(id, `conceito "${t.concept}" ainda não é ensinado em nenhuma missão`); continue; }
      if (t.echo && !byId[t.echo]) { bad(id, `eco de boss "${t.echo}" não existe`); continue; }
      const seals = t.echo ? [...new Set(["badge", ...(byId[t.echo].seals_required ?? [])])] : sealsAt[t.concept];
      if (!t.explain_pt) bad(id, "falta explain_pt");
      const combos = allValues(t);
      if (combos.length > 80) bad(id, `${combos.length} combinações de parâmetros (máximo 80)`);
      for (const v of combos) {
        const tag = Object.keys(v).length ? ` com ${JSON.stringify(v)}` : "";
        const texts = [t.code, t.solution, t.task_pt, ...(t.wrong ?? []), ...(t.inputs ?? []).flat()].filter(Boolean).map((x) => fill(x, v));
        const loose = texts.join("\n").match(/\$[a-z]\w*/);
        if (loose) { bad(id, `parâmetro ${loose[0]} sem valor em params${tag}`); break; }
        if (t.kind === "predict") {
          const run = (code) => { runs++; return rt.run({ code: fill(code, v), mode: "run", seals, inputs: [] }); };
          const right = run(t.code);
          if (right.error && !t.expect_error) { bad(id, `o código dá erro${tag}: ${right.error.pt}`); continue; }
          if (!right.error && t.expect_error) { bad(id, `expect_error, mas o código não dá erro${tag}`); continue; }
          const correct = predictOutput(right);
          const wrong = new Set((t.wrong ?? []).map((w) => predictOutput(run(w))));
          if (wrong.has(correct)) bad(id, `uma alternativa errada mostra a mesma coisa que a certa${tag}: ${JSON.stringify(correct)}`);
          if (wrong.size < 1 || (t.wrong ?? []).length < 2) bad(id, "o prever precisa de pelo menos 2 alternativas erradas");
        } else if (["fix", "complete", "write"].includes(t.kind)) {
          if (!t.solution || !t.task_pt) { bad(id, "falta solution ou task_pt"); break; }
          const tests = dailyTests(t, v);
          runs += 2;
          const ok = rt.run({ code: fill(t.solution, v), mode: "test", seals, tests });
          if (ok.status === "error") bad(id, `a solução dá erro${tag}: ${ok.error.pt}`);
          else if (ok.star_count < 1) bad(id, `a solução não passa${tag}: ${ok.tests.find((x) => !x.passed)?.message}`);
          const starter = rt.run({ code: fill(t.code, v), mode: "test", seals, tests });
          if (starter.star_count > 0) bad(id, `o código inicial já passa nos testes${tag} (não sobra nada para o jogador fazer)`);
        } else bad(id, `kind desconhecido "${t.kind}"`);
      }
    }
  }
  console.log(`Desafio do Dia: ${n} template(s), ${runs} execuções conferidas.`);
  checkTurbo(known, sealsAt);
}

// 7b. ⚡ Ronda Turbo (content/turbo.json): conceitos já ensinados; Caça ao Bug = o código original dá o erro
// declarado e o conserto certo roda (os errados dão erro ou mostram outra coisa); Duelo do Zeno = o código imprime
// um dos portais; Monta-blocos = os blocos na ordem certa rodam, mostram algo, e embaralhados não ficam iguais.
function checkTurbo(known, sealsAt) {
  const { items } = JSON.parse(readFileSync("content/turbo.json", "utf8"));
  const ids = new Set();
  const count = { bug: 0, zeno: 0, blocks: 0 };
  for (const it of items) {
    const id = `turbo ${it.id}`;
    if (ids.has(it.id)) bad(id, "id repetido");
    ids.add(it.id);
    if (!it.explain_pt) bad(id, "falta explain_pt");
    if (!it.concepts?.length) { bad(id, "falta concepts"); continue; }
    const unknown = it.concepts.filter((c) => !known.has(c) || !sealsAt[c]);
    if (unknown.length) { bad(id, `conceito(s) não ensinado(s) em nenhuma missão: ${unknown.join(", ")}`); continue; }
    const seals = [...new Set(it.concepts.flatMap((c) => sealsAt[c]))];
    const run = (code) => rt.run({ code, mode: "run", seals, inputs: [] });
    count[it.kind] = (count[it.kind] ?? 0) + 1;
    if (it.kind === "bug") {
      if (!it.lines?.length || it.fixes?.length !== 3 || !(it.bad >= 0 && it.bad < it.lines.length) || !(it.right >= 0 && it.right < 3)) { bad(id, "bug precisa de lines, bad, 3 fixes e right"); continue; }
      const orig = run(bugProgram(it, null));
      if (!orig.error) bad(id, "o código original não dá erro");
      else if (orig.error.type !== it.error) bad(id, `o código original dá ${orig.error.type}, não ${it.error}`);
      const good = run(bugProgram(it, it.right));
      if (good.error) { bad(id, `o conserto certo dá erro: ${good.error.pt}`); continue; }
      it.fixes.forEach((_, k) => {
        if (k === it.right) return;
        const r = run(bugProgram(it, k));
        if (!r.error && r.stdout === good.stdout) bad(id, `o conserto errado ${k} roda e mostra o mesmo que o certo`);
      });
    } else if (it.kind === "zeno") {
      const r = run(it.code + "\n");
      if (r.error) { bad(id, `o código dá erro: ${r.error.pt}`); continue; }
      const out = r.stdout.trim();
      if (!it.portals?.includes(out)) bad(id, `o código mostra ${JSON.stringify(out)}, que não é um dos portais ${it.portals}`);
      if (new Set(it.portals).size !== it.portals.length || it.portals.length < 3) bad(id, "precisa de 3 portais diferentes");
    } else if (it.kind === "blocks") {
      if (!it.tokens?.length || it.tokens.length < 3 || !it.task_pt) { bad(id, "blocks precisa de task_pt e 3+ tokens"); continue; }
      const r = run(blocksProgram(it, it.tokens));
      if (r.error) { bad(id, `os blocos na ordem certa dão erro: ${r.error.pt}  (${joinTokens(it.tokens)})`); continue; }
      if (!r.stdout.trim()) bad(id, "os blocos na ordem certa não mostram nada (use post com um print)");
      const rev = run(blocksProgram(it, [...it.tokens].reverse()));
      if (!rev.error && rev.stdout === r.stdout) bad(id, "os blocos de trás para frente dão o mesmo resultado (fácil demais)");
    } else bad(id, `kind desconhecido "${it.kind}"`);
  }
  for (const k of ["bug", "zeno", "blocks"]) if ((count[k] ?? 0) < 4) bad("turbo", `poucos itens do tipo ${k} (mínimo 4)`);
  console.log(`Ronda Turbo: ${items.length} item(ns) (${count.bug} bug, ${count.zeno} zeno, ${count.blocks} blocos) conferidos.`);
}

// 8. (F5) Banco do Exame de Licença: tamanho, blocos do PCEP, formato, conceitos já ensinados antes do exame,
// e as questões de prever/completar rodam no runner do jogo com as respostas conferidas.
const EXAM_RULES = EXAM;
const examOption = (r) => (r.error ? `Erro (${r.error.type})` : r.stdout.trimEnd() || "(nada)");
function checkExam(entries) {
  const exams = entries.filter(({ m }) => m.exam);
  if (!exams.length) return;
  const examMission = exams[0].m;
  const taught = new Set();
  const seals = new Set(["badge"]);
  for (const { m, dir } of entries) {
    if (dir === "dev") continue;
    if (m.id === examMission.id) break;
    for (const c of m.concepts ?? []) taught.add(c);
    for (const s of [...(m.seals_required ?? []), ...(m.unlocks_seals ?? [])]) seals.add(s);
  }
  const files = existsSync("content/exam") ? readdirSync("content/exam").filter((f) => f.endsWith(".json")) : [];
  const qs = files.flatMap((f) => JSON.parse(readFileSync(join("content/exam", f), "utf8")).questions);
  const total = Object.values(EXAM_RULES.perBlock).reduce((a, b) => a + b, 0);
  if (total !== EXAM_RULES.questions) bad("exame", `a soma por bloco (${total}) não dá ${EXAM_RULES.questions}`);
  if (qs.length < 150) bad("exame", `o banco tem ${qs.length} questões (mínimo 150)`);
  const ids = new Set();
  const count = {};
  let runs = 0;
  for (const q of qs) {
    const id = `exame ${q.id}`;
    if (ids.has(q.id)) bad(id, "id repetido");
    ids.add(q.id);
    count[q.bloco] = (count[q.bloco] ?? 0) + 1;
    if (!EXAM_RULES.perBlock[q.bloco]) bad(id, `bloco desconhecido "${q.bloco}"`);
    for (const k of ["enunciado", "opcoes", "explicacao_pt", "explicacao_en", "conceito", "tipo"]) if (!q[k]) bad(id, `falta "${k}"`);
    if (!taught.has(q.conceito)) bad(id, `conceito "${q.conceito}" ainda não foi ensinado antes do exame`);
    const opts = q.opcoes ?? [];
    if (opts.length < 3 || new Set(opts).size !== opts.length) bad(id, "precisa de 3+ alternativas diferentes");
    const answers = Array.isArray(q.resposta) ? q.resposta : [q.resposta];
    if (answers.some((a) => !Number.isInteger(a) || a < 0 || a >= opts.length)) { bad(id, "resposta fora das alternativas"); continue; }
    if ((q.tipo === "multi") !== Array.isArray(q.resposta) || (q.tipo === "multi" && answers.length < 2)) bad(id, "multi precisa de uma lista com 2+ respostas (e só multi usa lista)");
    const run = (code) => { runs++; return rt.run({ code, mode: "run", seals: [...seals], inputs: [] }); };
    if (q.tipo === "predict") {
      const got = examOption(run(q.codigo));
      if (got !== opts[q.resposta]) bad(id, `o código mostra ${JSON.stringify(got)}, mas a resposta marcada é ${JSON.stringify(opts[q.resposta])}`);
      for (const [i, o] of opts.entries()) if (i !== q.resposta && o === got) bad(id, "alternativa errada igual à saída");
    } else if (q.tipo === "complete") {
      if ((q.codigo ?? "").split("___").length !== 2) { bad(id, "o código precisa de exatamente uma lacuna ___"); continue; }
      const right = run(q.codigo.replace("___", opts[q.resposta]));
      if (right.error || right.stdout.trimEnd() !== q.saida) bad(id, `com a resposta certa o programa mostra ${JSON.stringify(examOption(right))}, não ${JSON.stringify(q.saida)}`);
      for (const [i, o] of opts.entries()) {
        if (i === q.resposta) continue;
        const r = run(q.codigo.replace("___", o));
        if (!r.error && r.stdout.trimEnd() === q.saida) bad(id, `a alternativa errada ${JSON.stringify(o)} também mostra a saída pedida`);
      }
    } else if (!["single", "multi"].includes(q.tipo)) bad(id, `tipo desconhecido "${q.tipo}"`);
  }
  for (const [b, need] of Object.entries(EXAM_RULES.perBlock)) if ((count[b] ?? 0) < need * 3) bad("exame", `bloco ${b}: ${count[b] ?? 0} questões (mínimo ${need * 3} para sortear com variedade)`);
  console.log(`Exame de Licença: ${qs.length} questões (${Object.entries(count).map(([b, n]) => `${b} ${n}`).join(", ")}), ${runs} execuções conferidas.`);
}

/** Registro único da API: toda missão citada em unlocked_by existe, e todo membro tem doc e exemplo. */
function checkRegistry(entries) {
  const reg = JSON.parse(readFileSync("content/api/registry.json", "utf8"));
  const ids = new Set(entries.map((e) => e.m.id));
  for (const o of reg.objects) {
    const at = `registry ${o.id}`;
    if (o.unlocked_by && !ids.has(o.unlocked_by)) bad(at, `unlocked_by "${o.unlocked_by}" não é uma missão`);
    const seen = new Set();
    for (const mb of o.members) {
      if (seen.has(mb.name)) bad(at, `membro repetido "${mb.name}"`);
      seen.add(mb.name);
      if (!ids.has(mb.unlocked_by)) bad(at, `${mb.name}: unlocked_by "${mb.unlocked_by}" não é uma missão`);
      if (!mb.doc_pt || !mb.example) bad(at, `${mb.name}: falta doc_pt ou example`);
      if (mb.kind === "method" && !mb.apply) bad(at, `${mb.name}: método sem "apply" (o texto do autocompletar)`);
      if (mb.live && !mb.type) bad(at, `${mb.name}: atributo ao vivo sem "type"`);
    }
  }
}

const entries = loadMissions();
// ordem do currículo: W0 antes de W1..., e dentro do mundo pela ordem do id
entries.sort((a, b) => (a.m.world - b.m.world) || String(a.m.order ?? a.m.id).localeCompare(String(b.m.order ?? b.m.id), "en", { numeric: true }));
// selos que o jogador já tem em cada ponto do currículo (para o script da Terra só usar o que foi ensinado)
const ownedAt = new Set(["badge"]);
const unlockedSoFar = new Set();
checkRegistry(entries);
for (const e of entries) {
  checked++;
  unlockedSoFar.add(e.m.id);
  UNLOCK.current = e.dir === "dev" ? null : [...unlockedSoFar]; // missões de teste do motor: tudo liberado
  for (const s of [...(e.m.seals_required ?? []), ...(e.m.unlocks_seals ?? [])]) ownedAt.add(s);
  if (e.m.terra) {
    const names = ["Thiago", "Ana Lu", "Zé"];
    const sealCode = e.m.terra.seal_script ?? e.m.terra.script;
    const outs = names.map((n) => rt.run({ code: sealCode, mode: "run", seals: [...ownedAt], inputs: [n] }));
    for (const r of outs) if (r.error) bad(e.m.id, `o script da Terra deu erro (ou usa selo que o jogador ainda não tem): ${r.error.pt}`);
    const codes = outs.map((r) => r.stdout.trim().split("\n").pop());
    if (new Set(codes).size < names.length) bad(e.m.id, `o script da Terra gera o mesmo código para nomes diferentes: ${codes.join(", ")}`);
    // Mundo 8: o script completo confere o PC. Aqui no jogo as conferências falham: ele não pode quebrar nem vazar o selo
    if (e.m.terra.seal_script) {
      if (!e.m.terra.script.includes(e.m.terra.seal_script.trim().split("\n").pop())) bad(e.m.id, "o script completo da Terra precisa terminar com o mesmo cálculo do seal_script");
      const full = rt.run({ code: e.m.terra.script, mode: "run", seals: [...ownedAt], inputs: [names[0]] });
      if (full.error && full.error.phase === "syntax") bad(e.m.id, `o script completo da Terra tem erro de sintaxe: ${full.error.pt}`);
      if (full.stdout.includes(codes[0])) bad(e.m.id, "o script completo mostrou o selo sem o PC passar nas conferências");
      if (!full.stdout.includes("❌")) bad(e.m.id, "o script completo deveria dizer (com ❌) o que faltou no PC");
    }
  }
  checkSchema(e);
  checkLogic(e);
  checkSolutions(e);
  checkExamples(e);
  checkSilence(e);
  checkExport(e);
  checkRoute(e);
}
UNLOCK.current = null; // Desafio do Dia e exame: tudo liberado
checkConcepts(entries);
checkSealOrder(entries);
checkManual(entries);
checkDaily(entries);
checkExam(entries);
coverageReport(entries);

console.log(`Validador: ${checked} missão(ões) verificada(s).`);
if (problems.length) {
  console.log(`\n❌ ${problems.length} problema(s):`);
  for (const p of problems) console.log("  - " + p);
  process.exit(1);
}
console.log("✅ 100% ok");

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

const MISSION_DIR = "content/missions";
const TEST_KINDS = new Set(["stdout", "call", "world", "variables", "no_print", "ast", "file", "steps"]);
const SEAL_ORDER = ["badge", "voice", "label", "choice", "persistence", "repetition", "box", "silence",
  "dictionary", "organization", "shield", "file", "mold", "autoroute"];

const rt = await createRuntime();
const problems = [];
let checked = 0;
const bad = (id, msg) => problems.push(`${id}: ${msg}`);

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
  for (const part of ["modify", "create"]) {
    const p = m[part];
    if (!p) continue;
    if (typeof p.starter_code !== "string") bad(id, `${part}.starter_code ausente`);
    if (!Array.isArray(p.tests) || !p.tests.length) bad(id, `${part}.tests vazio`);
    for (const t of p.tests ?? []) if (!TEST_KINDS.has(t.kind ?? "stdout")) bad(id, `${part}: tipo de teste "${t.kind}" desconhecido`);
    for (const t of p.tests ?? []) if (t.visible === false && !t.label_pt) bad(id, `${part}: teste escondido sem label_pt`);
  }
  if (m.create && typeof m.create.reference_solution !== "string") bad(id, "create.reference_solution ausente");
}

function runSolution(m, part, code) {
  const p = m[part];
  return rt.run({
    code, mode: "test", seals: m.seals_required ?? ["badge"],
    scene: m.scene ? loadScene(m.scene) : null, tests: p.tests, two_star: p.two_star ?? {},
  });
}

function checkSolutions({ m }) {
  const parts = [["create", m.create?.reference_solution], ["modify", m.modify?.reference_solution]];
  for (const [part, sol] of parts) {
    if (!sol) continue;
    const r = runSolution(m, part, sol);
    if (r.status === "error") { bad(m.id, `${part}: a solução de referência deu erro: ${r.error.pt}`); continue; }
    for (const t of r.tests.filter((t) => !t.passed)) bad(m.id, `${part}: a solução falha em "${t.label}": ${t.message}`);
    if (r.star_count !== 3) bad(m.id, `${part}: a solução tem ${r.star_count} estrela(s), precisa de 3 (${r.two_star_note})`);
  }
}

function checkExamples({ m }) {
  const seals = SEAL_ORDER; // exemplos podem mostrar erros de propósito; só conferimos a saída declarada
  for (const [i, card] of (m.lesson_cards ?? []).entries()) {
    if (!card.example || card.runnable === false) continue;
    const r = rt.run({ code: card.example, mode: "run", seals, inputs: card.example_inputs ?? [] });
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
    const r = rt.run({ code: q.code, mode: "run", seals, inputs: q.inputs ?? [] });
    const out = r.stdout.trimEnd();
    const isErrorAnswer = /^erro/i.test(q.answer);
    if (isErrorAnswer && !r.error) bad(m.id, `prever ${i + 1}: a resposta é "${q.answer}", mas o código não dá erro`);
    // só confere quando a resposta é uma saída literal (opções como "as duas linhas na ordem" ficam de fora)
    if (!isErrorAnswer && q.answer_is_output !== false && (q.choices ?? []).some((c) => c === out) && out !== q.answer) {
      bad(m.id, `prever ${i + 1}: o código mostra ${JSON.stringify(out)}, mas a resposta marcada é ${JSON.stringify(q.answer)}`);
    }
  }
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

const entries = loadMissions();
// ordem do currículo: W0 antes de W1..., e dentro do mundo pela ordem do id
entries.sort((a, b) => (a.m.world - b.m.world) || String(a.m.order ?? a.m.id).localeCompare(String(b.m.order ?? b.m.id), "en", { numeric: true }));
for (const e of entries) {
  checked++;
  checkSchema(e);
  checkSolutions(e);
  checkExamples(e);
}
checkConcepts(entries);
checkSealOrder(entries);

console.log(`Validador: ${checked} missão(ões) verificada(s).`);
if (problems.length) {
  console.log(`\n❌ ${problems.length} problema(s):`);
  for (const p of problems) console.log("  - " + p);
  process.exit(1);
}
console.log("✅ 100% ok");

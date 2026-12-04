// Testes automáticos do runtime Python (rodam o mesmo Pyodide do jogo, no Node).
// Uso: npm run test:py
import { createRuntime, loadScene } from "./lib/pyrun.mjs";
import { readFileSync } from "node:fs";

const rt = await createRuntime();
const scene = loadScene("agency_hall");
const ALL = ["badge", "voice", "label", "choice", "persistence", "repetition", "box", "silence",
  "dictionary", "organization", "shield", "file", "mold"];

let pass = 0, fail = 0;
function check(name, cond, info) {
  if (cond) { pass++; }
  else { fail++; console.log(`❌ ${name}`, info !== undefined ? JSON.stringify(info, null, 1).slice(0, 900) : ""); }
}
const run = (code, extra = {}) => rt.run({ code, mode: "run", seals: ALL, scene, ...extra });
const errOf = (code, extra) => run(code, extra).error;

// ---------- critérios de aceite da F1 ----------
let r = run("courier.walk(3)");
check("walk(3) gera 3 ações de andar", r.actions.filter((a) => a.type === "walk").length === 3, r.actions);
check("walk(3) termina em (3,0,2)", JSON.stringify(r.world.courier.pos) === "[3,0,2]", r.world);
check("ações têm a linha", r.actions.every((a) => a.line === 1));

const t0 = Date.now();
r = run("x = 0\nwhile True:\n    x = x + 1\n");
check("loop infinito vira Carrossel Infinito", r.error?.type === "InfiniteLoop" && r.error.monster.includes("Carrossel"), r.error);
check("loop infinito para rápido (< 5 s)", Date.now() - t0 < 5000, Date.now() - t0);
r = run("while True:\n    try:\n        pass\n    except Exception:\n        pass\n");
check("except Exception não engole o Carrossel", r.error?.type === "InfiniteLoop", r.error);

let e = errOf('print("Olá, Trama!)');
check("aspas sem fechar traduzidas", e?.rule === "syntax-unterminated" && e.line === 1 && e.pt.includes("aspas"), e);

// ---------- saída, input, passo a passo ----------
r = run('print("Pacote 1")\nprint("Pacote 2")');
check("print em ordem", r.stdout === "Pacote 1\nPacote 2\n", r.stdout);
r = run('nome = input("Seu nome: ")\nprint(f"Olá, {nome}!")');
check("input sem resposta pede input", r.status === "need_input" && r.prompt === "Seu nome: ", r);
r = run('nome = input("Seu nome: ")\nprint(f"Olá, {nome}!")', { inputs: ["Ana"] });
check("input com resposta", r.stdout === "Seu nome: Ana\nOlá, Ana!\n", r.stdout);
r = rt.run({ code: 'x = "A"\nx = "B"\nprint(x)', mode: "step", seals: ALL, scene });
check("passo a passo grava 3 linhas + fim", r.history.length === 4 && r.history.map((h) => h.line).join() === "1,2,3,", r.history);
check("painel de variáveis mostra x", JSON.stringify(r.history[1].vars.global) === JSON.stringify([["x", "str", "'A'"]]), r.history[1]);
check("saída gravada por passo", r.history[3].out === 2, r.history[3]);
r = rt.run({ code: "def dobro(n):\n    return n * 2\nprint(dobro(4))", mode: "step", seals: ALL, scene });
check("variáveis locais dentro de função", r.history.some((h) => h.vars.function === "dobro" && h.vars.local[0][0] === "n"), r.history);
check("funções aparecem como função", r.final_vars.global.some((v) => v[1] === "function"), r.final_vars);
check("courier não aparece nas variáveis", !r.final_vars.global.some((v) => v[0] === "courier"));

// ---------- selos ----------
const W0 = ["badge"];
e = errOf("for i in range(3):\n    print(i)", { seals: W0 });
check("for bloqueado sem selo", e?.type === "SealError" && e.pt.includes("Repetição") && e.line === 1, e);
e = errOf('nome = input("x")', { seals: W0 });
check("input bloqueado sem Voz", e?.type === "SealError" && e.pt.includes("Voz"), e);
check("input liberado com Voz", errOf('nome = input("x")', { seals: ["badge", "voice"], inputs: ["a"] }) === null);
e = errOf('"abc".upper()', { seals: ["badge", "voice"] });
check("método de string exige Etiqueta", e?.pt.includes("Etiqueta"), e);
check("courier.walk não exige Etiqueta", errOf("courier.walk(1)", { seals: W0 }) === null);
e = errOf("height = 1,78", { seals: W0 });
check("1,78 explica o ponto decimal", e?.type === "DecimalComma" && e.pt.includes("1.78"), e);
e = errOf("x = 1\nif x > 0:\n    print(x)", { seals: W0 });
check("if bloqueado sem Escolha", e?.pt.includes("Escolha") && e.line === 2, e);

// ---------- avisos ----------
r = run("courier.walk\ncourier.walk(1)");
check("courier.walk sem () gera aviso", r.warnings[0]?.pt.includes("Faltou o ()"), r.warnings);

// ---------- tradutor: lista mínima da seção 2.6 ----------
const cases = [
  ['print("oi"', "syntax-never-closed"],
  ["x = 1\nif x > 3\n    print(x)", "syntax-colon"],
  ["x = 1\nif x = 3:\n    print(x)", "syntax-eq"],
  ['courier name = "Thiago"', "syntax-name-space"],
  ["2nome = 3", "syntax-name-starts-digit"],
  ['print("Caixa "frágil"")', "syntax-same-quotes"],
  ['print("oi"))', "syntax-unmatched"],
  ["print “oi”", "syntax-invalid-char"],
  ["x = 1\n    y = 2", "indent-unexpected"],
  ["if True:\nprint(1)", "indent-expected"],
  ["print(nome)\nnome = 1", "name-before-assign"],
  ["name = 'a'\nprint(nme)", "name-typo"],
  ["has_cap = true", "name-bool-case"],
  ['Print("oi")', "name-case"],
  ["print(Olá)", "name-not-quoted"],
  ["print(xyz)", "name-undefined"],
  ['print("idade: " + 23)', "type-concat"],
  ['ano = "2000"\nprint(2026 - ano)', "type-operand"],
  ["def f(x):\n    return x\nf(1, 2)", "type-too-many-args"],
  ["def f(x):\n    return x\nf()", "type-missing-args"],
  ["def f():\n    pass\nf()()", "type-none-call"],
  ['int("abc")', "value-int"],
  ['int("2.5")', "value-int-decimal"],
  ['float("1,78")', "value-float-comma"],
  ["print(10 / 0)", "zero-division"],
  ['"abc"[5]', "index-string"],
  ["[1, 2][5]", "index-list"],
  ['{"a": 1}["b"]', "key-error"],
  ["[].push(1)", "attr-error"],
  ['open("nao_existe.txt")', "file-not-found"],
  ["def f():\n    return f()\nf()", "recursion"],
  ["x = 1\ndef f():\n    print(x)\n    x = 2\nf()", "unbound-local"],
];
for (const [code, rule] of cases) {
  const err = errOf(code);
  check(`tradutor ${rule}`, err?.rule === rule && typeof err.pt === "string" && !err.pt.includes("{"), { code, err });
  check(`linha do erro ${rule}`, err?.line >= 1, { code, line: err?.line });
}
e = errOf("[].push(1)");
check("push sugere append", e?.pt.includes("append"), e);
e = errOf("name = 'a'\nprint(nme)");
check("original em inglês com traceback", e?.original.includes("NameError") && e.original.includes('File "main.py", line 2'), e);
check("traceback sem frames internos", !e?.original.includes("runtime.py"), e);

// ---------- erros do mundo ----------
e = errOf("courier.walk(9)");
check("bater na parede para o mundo", e?.kind === "bump" && e.line === 1, e);
r = run("courier.walk(9)");
check("batida vira ação bump", r.actions.at(-1)?.type === "bump", r.actions.at(-1));
e = errOf('courier.turn("esquerda")');
check("turn em PT explica a API em inglês", e?.pt.includes('"left"'), e);
e = errOf('courier.walk("3")');
check('walk("3") explica as aspas', e?.pt.includes("Tire as aspas"), e);
e = errOf("courier.deliver()");
check("entregar sem pacote", e?.kind === "deliver", e);

// ---------- runner de testes ----------
const mission = JSON.parse(readFileSync("content/missions/dev/F1-SANDBOX.json", "utf8"));
const testReq = (code) => rt.run({ code, mode: "test", seals: ALL, scene, tests: mission.create.tests, two_star: mission.create.two_star });
r = testReq(mission.create.reference_solution);
check("solução de referência passa com 3 estrelas", r.star_count === 3 && r.tests.every((t) => t.passed), r);
r = testReq("courier.walk(3)");
check("solução incompleta falha", r.star_count === 0 && !r.tests[0].passed && r.tests[0].message.includes("0 de 1"), r);
r = rt.run({
  code: 'peso = float(input("Peso: "))\nprint(f"Frete: R$ {5 + peso * 2:.2f}")', mode: "test", seals: ["badge", "voice"],
  tests: [
    { kind: "stdout", inputs: ["2"], expect: "Frete: R$ 9.00", visible: true },
    { kind: "stdout", inputs: ["1.25"], expect: "Frete: R$ 7.50", visible: false, label_pt: "peso decimal" },
  ],
  two_star: { max_lines: 2 },
});
check("teste stdout ignora prompt do input", r.star_count === 3, r);
r = rt.run({
  code: 'peso = int(input("Peso: "))\nprint(f"Frete: R$ {5 + peso * 2:.2f}")', mode: "test", seals: ["badge", "voice"],
  tests: [
    { kind: "stdout", inputs: ["2"], expect: "Frete: R$ 9.00", visible: true },
    { kind: "stdout", inputs: ["1.25"], expect: "Frete: R$ 7.50", visible: false, label_pt: "peso decimal" },
  ],
});
check("escondido falha sem revelar a resposta", r.star_count === 2 && !r.tests[1].passed && !r.tests[1].message.includes("7.50"), r.tests[1]);
r = rt.run({
  code: "pacotes = 47\ncapacidade = 6\nprint(pacotes // capacidade)", mode: "test", seals: W0,
  tests: [{ kind: "stdout", expect: "8", inject: { pacotes: 48 }, visible: false, label_pt: "outros valores" }],
});
check("injeção de variáveis do topo", r.tests[0].passed, r);
r = rt.run({
  code: 'age = 23\nheight = 1.78', mode: "test", seals: W0,
  tests: [{ kind: "variables", var: "age", type: "int" }, { kind: "variables", var: "height", min: 1.2, max: 2.3 }],
});
check("teste de variáveis", r.tests.every((t) => t.passed), r);
r = rt.run({
  code: 'print("a")\nprint("b")', mode: "test", seals: W0,
  tests: [{ kind: "ast", rule: "max_calls", func: "print", max: 1 }],
});
check("teste ast max_calls", !r.tests[0].passed, r);
r = rt.run({ code: 'print("oi', mode: "test", seals: W0, tests: [{ kind: "stdout", expect: "oi" }] });
check("erro de sintaxe bloqueia os testes", r.status === "error" && r.error.rule === "syntax-unterminated", r);

// Mapa 5Qs em comentários (W0-07+)
const MAPA = "# ENTRADA: peso\n# FAZER: frete\n# Restrições: peso com casas decimais\n# RESULTADO: Frete: R$ X\n# PASSOS:\n# 1. ler\nprint(1)";
r = rt.run({ code: MAPA, mode: "test", seals: W0, tests: [{ kind: "stdout", expect: "1" }], ritual_keywords: [["decima"], ["zero"]] });
check("mapa 5Qs completo (acento e maiúsculas não importam)", r.ritual?.complete === true, r.ritual);
check("restrição revela só o grupo certo", JSON.stringify(r.ritual?.revealed) === "[0]", r.ritual);
r = rt.run({ code: "# ENTRADA: peso\n# FAZER:\nprint(1)", mode: "test", seals: W0, tests: [{ kind: "stdout", expect: "1" }], ritual_keywords: [] });
check("mapa incompleto lista o que falta", r.ritual?.complete === false && r.ritual.missing.join() === "FAZER,RESTRIÇÕES,RESULTADO,PASSOS", r.ritual);
r = rt.run({
  code: "print(1)", mode: "test", seals: W0, ritual_keywords: [["zero"]],
  tests: [{ kind: "stdout", expect: "1" }, { kind: "stdout", expect: "1", visible: false, revealed_by: 0, label_pt: "x" }],
});
check("sem mapa, o teste escondido continua escondido", r.tests[1].revealed === false, r.tests[1]);
r = rt.run({
  code: 'n = "Ana"\nw = "Terra"\nprint(n)\nprint(w)', mode: "test", seals: W0,
  tests: [{ kind: "stdout", expect_var_lines: ["n", "w"] }, { kind: "ast", rule: "has_comment" }],
});
check("expect_var_lines confere os valores das variáveis", r.tests[0].passed, r.tests[0]);
check("has_comment reprova código sem comentário", !r.tests[1].passed, r.tests[1]);

// ---------- F3: injeção só na primeira atribuição; "in" é do Selo da Etiqueta ----------
r = rt.run({ code: "c1 = 5\nc1 = abs(c1)\nprint(c1)", mode: "test", seals: ALL,
  tests: [{ kind: "stdout", expect: "30", inject: { c1: -30 }, visible: true }] });
check("inject troca só a primeira atribuição (c1 = abs(c1) continua)", r.star_count >= 1, r.tests);
r = rt.run({ code: 'print("Sora" in "Ana,Sora")', mode: "run", seals: ["badge", "voice", "label"] });
check("in / not in só precisa do Selo da Etiqueta", !r.error && r.stdout === "True\n", r.error ?? r.stdout);
r = rt.run({ code: "print(3 < 5)", mode: "run", seals: ["badge", "voice", "label"] });
check("comparação < ainda precisa do Selo da Escolha", r.error?.phase === "seal", r.error);
r = rt.run({ code: 'x = input()\nprint(x * 2)', mode: "test", seals: ALL,
  tests: [{ kind: "same_as", solution: 'x = input()\nprint(x + x)', inputs: ["ab"] }] });
check("same_as compara com a saída da solução", r.star_count >= 1, r.tests);
r = rt.run({ code: 'print("x")', mode: "test", seals: ALL, tests: [{ kind: "same_as", solution: 'print("y")' }] });
check("same_as falha quando a saída é diferente", r.star_count === 0 && r.tests[0].message.includes("y"), r.tests);

// ---------- F4: Miral (robô R-07, sensores em sequência, cofre, grade) e selos novos ----------
const MIRAL = { id: "t3", map: [".F.", "F.."], robot: { at: [0, 0, 0] }, readings: ["leaf", "fruit"], secret: 37, fruit_weights: { "1,0": 0.4 }, objects: [], start: { at: [0, 0], facing: "east" } };
r = rt.run({ code: "while robot.y < 3.75:\n    robot.move(0, 0.5, 0)\nprint(robot.y)", mode: "run", seals: ALL, scene: MIRAL });
check("robot.move com float para no primeiro >= alvo", r.stdout === "4.0\n" && r.actions.filter((a) => a.type === "robot_move").length === 8, r.stdout);
r = rt.run({ code: "print(world.read_next())\nprint(world.read_next())\nprint(world.read_next())", mode: "run", seals: ALL, scene: MIRAL });
check("world.read_next devolve as leituras e depois None", r.stdout === "leaf\nfruit\nNone\n", r.stdout);
r = rt.run({ code: "g = world.grid()\nfor z in range(len(g)):\n    for x in range(len(g[z])):\n        robot.goto(x, z)\n        if g[z][x] == \"fruit\":\n            robot.mark()\n            robot.collect()",
  mode: "test", seals: ALL, scene: MIRAL, tests: [{ kind: "world", check: "marked_fruits" }, { kind: "world", check: "collected_weight", args: [0.7] }] });
check("grade: marcar e colher todos os frutos", r.tests.every((t) => t.passed), r.tests);
r = rt.run({ code: "lo = 1\nhi = 100\nwhile True:\n    m = (lo + hi) // 2\n    r = world.guess(m)\n    if r == \"correct\":\n        break\n    if r == \"higher\":\n        lo = m + 1\n    else:\n        hi = m - 1",
  mode: "test", seals: ALL, scene: MIRAL, tests: [{ kind: "world", check: "guessed" }, { kind: "world", check: "max_guesses", args: [7] }] });
check("cofre: busca binária abre em até 7 chutes", r.tests.every((t) => t.passed), r.tests);
r = rt.run({ code: "robot.goto(5, 5)", mode: "run", seals: ALL, scene: MIRAL });
check("robot.goto fora da grade vira o Portal Um-a-Mais", r.error?.monster?.includes("Um-a-Mais"), r.error);
const W3 = ["badge", "voice", "label", "choice", "persistence", "repetition", "box"];
r = rt.run({ code: 'for i, f in enumerate(["a", "b"]):\n    print(i, f)', mode: "run", seals: W3 });
check("desempacotar no for só precisa do Selo da Repetição", !r.error && r.stdout === "0 a\n1 b\n", r.error ?? r.stdout);
r = rt.run({ code: "t = (1, 2)", mode: "run", seals: W3 });
check("tupla literal ainda precisa do Selo da Organização", r.error?.phase === "seal", r.error);

// ---------- F5: Nym (regra do silêncio, sondas), comparação de dicionários ----------
const W4 = [...W3, "silence"];
r = rt.run({ code: 'def f(x):\n    print(x)', mode: "run", seals: W4, silent: true });
check("Nym: print é bloqueado antes de rodar", r.error?.type === "SilenceError" && r.error.phase === "seal", r.error);
r = rt.run({ code: 'courier.say("oi")', mode: "run", seals: W4, silent: true });
check("Nym: courier.say também é bloqueado", r.error?.type === "SilenceError", r.error);
r = rt.run({ code: 'def dobro(x):\n    return x * 2', mode: "run", seals: W4, silent: true, probes: ["dobro(4)", "dobro('a')", "nada(1)"] });
check("sondas mostram o valor devolvido (repr) e erros", r.probes?.[0]?.value === "8" && r.probes[1].value === "'aa'" && r.probes[2].error, r.probes);
r = rt.run({ code: 'def f():\n    while True:\n        pass', mode: "run", seals: W4, probes: ["f()"] });
check("sonda com loop infinito vira Carrossel, sem travar", r.probes?.[0]?.error?.includes("Carrossel"), r.probes);
r = rt.run({ code: 'def f(x):\n    print(x)', mode: "test", seals: W4, silent: true, tests: [{ kind: "call", call: "f(1)", expect: null }] });
check("teste em modo silencioso bloqueia print", r.status === "error" && r.error.type === "SilenceError", r);
r = rt.run({ code: 'def conta(xs):\n    d = {}\n    for x in xs:\n        d[x] = d.get(x, 0) + 1\n    return d', mode: "test", seals: ALL,
  tests: [{ kind: "call", call: 'conta(["a", "b", "a"])', expect: { a: 2, b: 1 } }, { kind: "call", call: "(1, [2, 3])", expect: [1, [2, 3]] }] });
check("call compara dicionários e tuplas com listas", r.tests.every((t) => t.passed), r.tests);
r = rt.run({ code: 'def sq():\n    for i in range(4):\n        courier.walk(1)\n        courier.turn("right")', mode: "test", seals: ALL,
  scene: { id: "t4", map: ["...", "...", "..."], objects: [], start: { at: [0, 1], facing: "north" } },
  tests: [{ kind: "world", check: "min_walked", args: [4] }] });
check("min_walked reprova quem definiu a função mas não chamou", r.tests[0].passed === false, r.tests);

r = rt.run({ code: 'def v(x):\n    if not x:\n        raise ValueError("crachá vazio")\n    return True', mode: "test", seals: ALL,
  tests: [{ kind: "call", call: 'v("")', expect: null, expect_error: "ValueError", expect_message: "vazio" }, { kind: "call", call: 'v("a")', expect: null, expect_error: "ValueError" }] });
check("call com expect_error: aprova o raise certo e reprova quem não levanta", r.tests[0].passed && !r.tests[1].passed, r.tests);

// ---------- F6: pasta virtual da missão (Mundo 7), módulos do jogador, pandas ----------
const W7 = [...ALL, "file"];
const FILES = { "pergaminhos/alerta.txt": "linha 1\nALERTA: portal 7\nlinha 3\n", "dados.json": { portal: 7 } };
r = rt.run({ code: 'with open("pergaminhos/alerta.txt", encoding="utf-8") as f:\n    linhas = f.readlines()\nprint(len(linhas), [l.strip() for l in linhas if "ALERTA" in l])', mode: "run", seals: W7, files: FILES });
check("Orun: lê arquivo da pasta da missão", !r.error && r.stdout === "3 ['ALERTA: portal 7']\n", r.error ?? r.stdout);
r = rt.run({ code: 'import json\nwith open("dados.json") as f:\n    d = json.load(f)\nwith open("relatorio.txt", "w", encoding="utf-8") as f:\n    f.write(f"portal {d[\'portal\']}\\n")', mode: "run", seals: W7, files: FILES });
check("Orun: escreve relatorio.txt e o painel Arquivos mostra a pasta", !r.error && r.files?.["relatorio.txt"] === "portal 7\n" && "pergaminhos/alerta.txt" in r.files, r.error ?? r.files);
r = rt.run({ code: 'import os\nprint(os.path.exists("relatorio.txt"))', mode: "run", seals: W7, files: FILES });
check("Orun: cada execução começa com a pasta limpa (o relatório da anterior sumiu)", r.stdout === "False\n", r.error ?? r.stdout);
r = rt.run({ code: 'open("sumiu.txt")', mode: "run", seals: W7, files: {} });
check("Orun: arquivo que não existe vira FileNotFoundError traduzido", r.error?.type === "FileNotFoundError", r.error);
r = rt.run({ code: 'import os\nprint(os.getcwd().startswith("/tmp"))', mode: "run", seals: W7 });
check("sem files, o programa roda fora da pasta da missão (Mundos 0-6)", r.stdout === "False\n", r.error ?? r.stdout);
const MOD = 'import ferramentas\nprint(ferramentas.dobro(21))\n# ===== arquivo: ferramentas.py =====\ndef dobro(x):\n    return x * 2\n\nif __name__ == "__main__":\n    print("só quando roda direto")\n';
r = rt.run({ code: MOD, mode: "run", seals: W7, files: {} });
check("módulo próprio no mesmo editor (marcador # ===== arquivo: x.py =====) e __name__", !r.error && r.stdout === "42\n" && !("ferramentas.py" in (r.files ?? {})), r.error ?? r.stdout);
r = rt.run({ code: MOD, mode: "run", seals: W7 });
check("módulo próprio funciona também em missão sem pasta de arquivos (W7-10)", !r.error && r.stdout === "42\n", r.error ?? r.stdout);
r = rt.run({ code: MOD.replace("return x * 2", "return x * 3"), mode: "run", seals: W7, files: {} });
check("módulo editado é recarregado na próxima execução", r.stdout === "63\n", r.error ?? r.stdout);
r = rt.run({ code: 'import ferramentas\n# ===== arquivo: ferramentas.py =====\ndef f():\n    return 1 / 0\nf()\n', mode: "run", seals: W7, files: {} });
check("erro dentro do módulo aponta a linha certa do editor", r.error?.type === "ZeroDivisionError" && r.error.line === 4, r.error);
r = rt.run({ code: 'with open("log.txt", "w") as f:\n    f.write("ok")\ndef conta(nome):\n    with open(nome) as f:\n        return len(f.read().splitlines())', mode: "test", seals: W7, files: FILES,
  tests: [{ kind: "file", path: "log.txt", expect: "ok" }, { kind: "call", call: 'conta("pergaminhos/alerta.txt")', expect: 3 },
    { kind: "call", call: 'conta("pergaminhos/alerta.txt")', expect: 0, files: { "pergaminhos/alerta.txt": "" }, visible: false, label_pt: "arquivo vazio" },
    { kind: "file", path: "nada.txt", expect: "x" }] });
check("testes: kind file, call que abre arquivo e arquivos trocados por teste", r.tests[0].passed && r.tests[1].passed && r.tests[2].passed && !r.tests[3].passed, r.tests);
r = rt.run({ code: 'import json\nwith open("out.json", "w") as f:\n    json.dump({"b": [1, 2], "a": 1}, f)', mode: "test", seals: W7, files: {}, tests: [{ kind: "file", path: "out.json", expect_json: { a: 1, b: [1, 2] } }] });
check("teste de arquivo JSON compara o conteúdo (não a formatação)", r.tests[0].passed, r.tests);
r = rt.run({ code: 'import math', mode: "run", seals: ALL.filter((x) => x !== "file") });
check("import sem o Selo do Arquivo é bloqueado", r.error?.phase === "seal", r.error);
const rtp = await createRuntime({ packages: ["pandas"] });
r = rtp.run({ code: 'import pandas as pd\ndf = pd.read_csv("e.csv")\nprint(df.groupby("portal")["energia"].mean().round(1).to_dict())', mode: "run", seals: W7,
  files: { "e.csv": "portal,energia\nA,10\nA,20\nB,5\n" } });
check("pandas lê CSV da pasta e agrupa", !r.error && r.stdout.trim() === "{'A': 15.0, 'B': 5.0}", r.error ?? r.stdout);

// ---------- F7: classes, AST novas e asyncio de brinquedo (Mundos 9 e 10) ----------
const W9 = ALL;
const W10 = [...W9, "autoroute"];
r = rt.run({ code: 'class Bag:\n    def __init__(self, c):\n        self.c = c\n    @property\n    def free(self):\n        return self.c', mode: "test", seals: W9,
  tests: [{ kind: "ast", rule: "defines_class", name: "Bag" }, { kind: "ast", rule: "uses_name", name: "property" }, { kind: "ast", rule: "defines_class", name: "Courier" },
    { kind: "call", call: "[b := Bag(5), b.free][-1]", expect: 5 }] });
check("AST defines_class/uses_name e teste com walrus", r.tests[0].passed && r.tests[1].passed && !r.tests[2].passed && r.tests[3].passed, r.tests);
r = rt.run({ code: 'class A:\n    pass', mode: "run", seals: ALL.filter((x) => x !== "mold") });
check("class sem o Selo do Molde é bloqueada", r.error?.phase === "seal", r.error);
const ASYNC = 'import asyncio\n\nasync def portal(nome, t):\n    await asyncio.sleep(t)\n    log.append(nome)\n    return nome + " ok"\n\nasync def main():\n    tarefa = asyncio.create_task(portal("Tarsis", 3))\n    r = await asyncio.gather(portal("Vela", 2), portal("Nym", 1))\n    r.append(await tarefa)\n    return r, asyncio.get_running_loop().time()\n\nlog = []\nprint(asyncio.run(main()), log)';
r = rt.run({ code: ASYNC, mode: "run", seals: W10 });
check("asyncio: gather na ordem pedida, término na ordem dos tempos, relógio virtual", !r.error && r.stdout === "(['Vela ok', 'Nym ok', 'Tarsis ok'], 3.0) ['Nym', 'Vela', 'Tarsis']\n", r.error ?? r.stdout);
r = rt.run({ code: ASYNC, mode: "run", seals: W9 });
check("async sem o Selo AutoRota é bloqueado", r.error?.phase === "seal", r.error);
r = rt.run({ code: 'import asyncio\nasync def f():\n    raise ValueError("portal caiu")\nasync def main():\n    return await asyncio.gather(f(), asyncio.sleep(1, "ok"), return_exceptions=True)\nprint(asyncio.run(main()))', mode: "run", seals: W10 });
check("asyncio: return_exceptions guarda o erro na lista", !r.error && r.stdout.includes("ValueError('portal caiu')") && r.stdout.includes("'ok'"), r.error ?? r.stdout);
r = rt.run({ code: 'import asyncio\nasync def f(x):\n    await asyncio.sleep(0.5)\n    return x * 2', mode: "test", seals: W10, tests: [{ kind: "call", call: "asyncio.run(f(21))", expect: 42 }] });
check("teste de função chama asyncio.run (o shim também vale nos testes)", r.tests[0].passed, r.tests);

// ---------- F9: contratos (testes do jogador contra versões escondidas e explicação escrita) ----------
const DOBRO_OK = "def dobro(x):\n    return x * 2\n";
const DOBRO_BUG = "def dobro(x):\n    return x + 2\n";
const VS = (extra) => ({ kind: "tests_vs", func: "dobro", label_pt: "t", ...extra });
const playerCode = DOBRO_OK + "\ndef test_dois():\n    assert dobro(2) == 4\n\ndef test_tres():\n    assert dobro(3) == 6\n";
r = rt.run({ code: playerCode, mode: "test", seals: ALL, tests: [VS({ min_tests: 2 }), VS({ impl: DOBRO_OK }), VS({ impl: DOBRO_BUG, expect: "fail" }),
  VS({ impl: "def dobro(x):\n    return x + x\n", expect: "fail", visible: false })] });
check("tests_vs: passa na própria, passa na certa, pega o bug (+2 só erra no 3)", r.tests[0].passed && r.tests[1].passed && r.tests[2].passed && !r.tests[3].passed, r.tests);
r = rt.run({ code: DOBRO_OK + "\ndef test_dois():\n    assert dobro(2) == 4\n", mode: "test", seals: ALL, tests: [VS({ impl: DOBRO_BUG, expect: "fail", who_pt: "a versão da GERA-9" })] });
check("tests_vs: teste fraco deixa o bug passar e a mensagem pede um caso novo", !r.tests[0].passed && r.tests[0].message.startsWith("A versão da GERA-9 passou"), r.tests);
r = rt.run({ code: DOBRO_OK + "\ndef test_errado():\n    assert dobro(2) == 5\n", mode: "test", seals: ALL, tests: [VS({}), VS({ impl: DOBRO_OK, who_pt: "a solução certa" })] });
check("tests_vs: assert com valor esperado errado reprova a própria e a certa", !r.tests[0].passed && r.tests[1].message.includes("test_errado reprovou a solução certa"), r.tests);
r = rt.run({ code: DOBRO_OK, mode: "test", seals: ALL, tests: [VS({ min_tests: 1 })] });
check("tests_vs: sem nenhuma função test_ pede para criar", !r.tests[0].passed && r.tests[0].message.includes("def test_"), r.tests);
r = rt.run({ code: DOBRO_OK + "\ndef test_loop():\n    while True:\n        pass\n", mode: "test", seals: ALL, tests: [VS({ impl: DOBRO_BUG, expect: "fail" }), VS({})] });
check("tests_vs: teste com laço infinito não trava (conta como falha)", r.status === "tested" && !r.tests[1].passed, r.tests);
r = rt.run({ code: "def a(x):\n    return x\ndef b(x):\n    return x + 1\ndobro = a\ndef test_um():\n    assert dobro(1) == 2\n", mode: "test", seals: ALL,
  tests: [VS({ impl_name: "b" }), VS({ impl_name: "a", expect: "fail" })] });
check("tests_vs: impl_name testa outra função do próprio código (A × B)", r.tests[0].passed && r.tests[1].passed, r.tests);
const KW = { kind: "comment_keywords", label_pt: "explicação", min_words: 6, groups: [["divisão por zero", "zerodivision"], ["primeira"]], group_labels: ["a divisão por zero", "a primeira leitura"] };
r = rt.run({ code: "# O range pulava a PRIMEIRA leitura e havia Divisao por zero na lista vazia.\nx = 1\ns = '# primeira'\n", mode: "test", seals: ALL, tests: [KW] });
check("comment_keywords: acha as palavras sem acento e sem maiúsculas", r.tests[0].passed, r.tests);
r = rt.run({ code: "x = 1\ns = '# primeira divisão por zero, em string não vale'\n# curta\n", mode: "test", seals: ALL, tests: [{ ...KW, min_words: 0 }] });
check("comment_keywords: texto dentro de string não conta como comentário", !r.tests[0].passed && r.tests[0].message.includes("a divisão por zero"), r.tests);
r = rt.run({ code: "# ENTRADA: primeira divisão por zero\n# ok\n", mode: "test", seals: ALL, tests: [{ ...KW, min_words: 0 }] });
check("comment_keywords: linhas do Mapa 5Qs não valem como explicação", !r.tests[0].passed, r.tests);

// ---------- Mundo Programável (registry.json + api.py) ----------
const ME = { player_ident: "thiago", api: ["courier"] };
r = run("thiago.walk(2)\nprint(thiago.position)\nprint(courier.position)", ME);
check("MP: thiago e courier são o mesmo entregador", r.stdout === "(2, 0, 2)\n(2, 0, 2)\n", r);
r = run('thiago.uniform_color = "Purple"\nthiago.has_cap = False\npardal.color = "red"', ME);
check("MP: atributos ao vivo viram ações 'set' com combustível 0", r.actions.filter((a) => a.type === "set").length === 3 && r.actions.every((a) => a.fuel === 0), r.actions);
check("MP: estado final volta em entities (cor normalizada)", r.entities.player.uniform_color === "purple" && r.entities.player.has_cap === false && r.entities.pardal.color === "red", r.entities);
r = run("print(thiago.uniform_color)", { ...ME, entities: { player: { uniform_color: "gold" } } });
check("MP: o estado salvo entra no Python", r.stdout === "gold\n", r);
r = run("thiago.jump()", { ...ME, unlocked: ["W0-05"] });
check("MP: método ainda não ensinado dá 🔒 dizendo a missão", r.error?.kind === "locked" && r.error.pt.includes("W2-08"), r.error);
r = run("print(pardal.color)", { ...ME, unlocked: ["W0-05"] });
check("MP: a nave antes da W0-05b também avisa 🔒", r.error?.kind === "locked" && r.error.pt.includes("W0-05b"), r.error);
r = run("thiago.wlak(2)", ME);
check("MP: nome errado sugere o certo", r.error?.type === "AttributeError" && r.error.pt.includes("walk"), r.error);
r = run('thiago.has_cap = "False"', ME);
check("MP: valor do tipo errado explica (True/False sem aspas)", r.error?.pt.includes("sem aspas"), r.error);
r = run('thiago.facing = "north"', ME);
check("MP: atributo só de leitura não muda", r.error?.pt.includes("só de leitura"), r.error);
r = run("print(dir(thiago))", { ...ME, unlocked: ["W0-05"] });
check("MP: dir() só mostra o que já foi ensinado", r.stdout.includes("walk") && !r.stdout.includes("jump") && !r.stdout.includes("uniform_color"), r.stdout);
r = run("help(thiago)", { ...ME, unlocked: ["W0-05", "W0-05b"] });
check("MP: help() em português com métodos, atributos e cadeado", r.stdout.includes("Métodos") && r.stdout.includes("ao vivo") && r.stdout.includes("🔒"), r.stdout);
r = run("thiago.walk(1)", { ...ME, seals: ["badge"] });
check("MP: método do personagem não pede o Selo da Etiqueta", !r.error, r.error);
r = run("x = 1\nthiago.walk(1)", ME);
check("MP: objetos da API não aparecem no painel de variáveis", JSON.stringify(r.final_vars.global.map((v) => v[0])) === '["x"]', r.final_vars);
r = rt.run({ code: 'pardal.name = "Bem-te-vi"', mode: "test", seals: ALL, ...ME, tests: [{ kind: "state", obj: "pardal", attr: "name", equals: "Bem-te-vi", changed: true }, { kind: "state", obj: "pardal", attr: "color", changed: true }] });
check("MP: teste 'state' confere o valor e se o código mudou", r.tests[0].passed && !r.tests[1].passed, r.tests);
console.log(`\n${pass} ok, ${fail} falharam`);
process.exit(fail ? 1 : 0);

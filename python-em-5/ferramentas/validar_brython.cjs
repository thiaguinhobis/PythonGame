// Segundo validador: roda TODO o conteúdo no Brython, o mesmo Python que o app usa
// no navegador, e confere se dá o mesmo resultado que o validar.py viu no CPython.
// Pega as diferenças entre os dois (mensagens, módulos que faltam, arredondamento).
//
// Uso (precisa de Node e Playwright; é uma ferramenta de quem constrói o app):
//   python validar.py
//   python -m http.server 8765        (em outro terminal, dentro de python-em-5)
//   node ferramentas/validar_brython.cjs
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'degraus.json'), 'utf8'));
const norm = t => t.replace(/^\n+|\n+$/g, '').split('\n').map(l => l.trimEnd()).join('\n');
const saida = r => r.partes.filter(p => p[0] === 'o').map(p => p[1]).join('');

// Cada trabalho: um código para rodar e uma função que diz o que deu errado (ou nada).
const jobs = [];
const job = (onde, codigo, entradas, arquivos, conferir) => jobs.push({ onde, codigo, entradas: entradas || [], arquivos: JSON.stringify(arquivos || {}), conferir });

function pergunta(onde, q) {
  if (!q.confere) return;
  job(onde, q.codigo, q.entradas, q.arquivos, r => {
    if (q.erro) return r.erro && r.erro.tipo === q.erro ? null : `esperava ${q.erro}, veio ${r.erro ? r.erro.tipo : 'nenhum erro'}`;
    if (r.erro) return `erro inesperado: ${r.erro.texto}`;
    const certas = q.opcoes.map((o, i) => norm(o) === norm(saida(r)) ? i : -1).filter(i => i >= 0);
    return certas.length === 1 && certas[0] === q.certa ? null : `saída ${JSON.stringify(saida(r))} não bate só com a opção certa`;
  });
}
function exercicio(onde, ex) {
  ex.casos.forEach((c, i) => job(`${onde} caso ${i + 1}`, ex.solucao, c.entradas, ex.arquivos, r =>
    r.erro ? `a solução deu ${r.erro.texto}` : norm(saida(r)) === norm(c.esperado) ? null : `a solução mostrou ${JSON.stringify(saida(r))}`));
}

const falhasIA = {};
for (const d of D.degraus) {
  const onde = `degrau ${d.id}`;
  job(onde + ' exemplo', d.exemplo, d.exemplo_entradas, d.exemplo_arquivos, r => r.erro && !d.exemplo_erro ? `exemplo deu ${r.erro.texto}` : null);
  pergunta(onde + ' prever', d.prever);
  pergunta(onde + ' investigar', d.investigar);
  exercicio(onde + ' exercício', d.exercicio);
  exercicio(onde + ' desafio', d.desafio);
  if (d.revisar) {
    // a correção (ou o próprio código, quando está certo) passa; com erro, o código da IA falha em algum caso
    exercicio(onde + ' revisar', d.revisar);
    if (d.revisar.linhas.length) d.revisar.casos.forEach((c, i) => job(`${onde} revisar código da IA caso ${i + 1}`, d.revisar.codigo, c.entradas, d.revisar.arquivos,
      r => { falhasIA[d.id] = (falhasIA[d.id] || 0) + (r.erro || norm(saida(r)) !== norm(c.esperado) ? 1 : 0); return null; }));
  }
}
for (const [b, qs] of Object.entries(D.testes)) qs.forEach((q, i) => pergunta(`teste ${b} q${i + 1}`, q));
for (const m of D.mini) exercicio(`mini ${m.id}`, m);
// contratos: a entrega certa passa; o rascunho da IA do escritório falha em algum caso
for (const c of D.contratos) for (const f of c.fases) {
  exercicio(`contrato ${f.id}`, f);
  if (f.ia) f.casos.forEach((cs, i) => job(`contrato ${f.id} rascunho da IA caso ${i + 1}`, f.inicial, cs.entradas, f.arquivos,
    r => { falhasIA[f.id] = (falhasIA[f.id] || 0) + (r.erro || norm(saida(r)) !== norm(cs.esperado) ? 1 : 0); return null; }));
}
for (const p of D.projetos) p.casos.forEach((c, i) => job(`projeto ${p.id} caso ${i + 1}`, p.solucao, c.entradas, p.arquivos, r => {
  if (r.erro) return `a solução deu ${r.erro.texto}`;
  const linhas = saida(r).split('\n').map(l => l.trimEnd());
  const faltam = c.esperado.filter(e => !linhas.some(l => l.endsWith(e)));
  return faltam.length ? `faltam as linhas ${JSON.stringify(faltam)}` : null;
}));

(async () => {
  const browser = await chromium.launch(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY, bypass: 'localhost,127.0.0.1' } } : {});
  const page = await browser.newPage();
  await page.goto('http://localhost:8765/');
  const resultados = await page.evaluate(async ({ harness, jobs }) => {
    const B = 'https://cdnjs.cloudflare.com/ajax/libs/brython/3.14.3/';
    const src = `importScripts("${B}brython.min.js", "${B}brython_stdlib.min.js");
self.onmessage = async (e) => { const m = e.data;
  if (m.t === "init") { __BRYTHON__.runPythonSource(m.harness + "\\nfrom browser import self as _w\\n_w.pyRun = _run\\n", {name: "harness"}); self.postMessage({t: "ready"}); }
  else { let r; try { if (m.codigo.includes("sqlite3") && !self.SQL) { importScripts("https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.13.0/sql-asm.min.js"); self.SQL = await initSqlJs(); } r = self.pyRun(m.codigo, m.entradas, m.arquivos); } catch (err) { r = JSON.stringify({partes: [], erro: {tipo: "ErroInterno", texto: String(err)}}); } self.postMessage({t: "res", id: m.id, r}); } };`;
    const w = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
    const pend = new Map();
    let ok;
    const pronto = new Promise(r => { ok = r; });
    w.onmessage = e => { if (e.data.t === 'ready') ok(); else pend.get(e.data.id)(JSON.parse(e.data.r)); };
    w.postMessage({ t: 'init', harness });
    await pronto;
    const out = [];
    for (let i = 0; i < jobs.length; i++) {
      const j = jobs[i];
      out.push(await new Promise(res => { pend.set(i, res); w.postMessage({ t: 'run', id: i, codigo: j.codigo, entradas: j.entradas, arquivos: j.arquivos }); }));
    }
    return out;
  }, { harness: D.harness, jobs: jobs.map(({ conferir, ...j }) => j) });
  await browser.close();
  const erros = jobs.map((j, i) => [j.onde, j.conferir(resultados[i])]).filter(([, e]) => e);
  D.degraus.filter(d => d.revisar && d.revisar.linhas.length && !falhasIA[d.id])
    .forEach(d => erros.push([`degrau ${d.id} revisar`, 'o código da IA passa em todos os casos no Brython']));
  D.contratos.flatMap(c => c.fases).filter(f => f.ia && !falhasIA[f.id])
    .forEach(f => erros.push([`contrato ${f.id}`, 'o rascunho da IA passa em todos os casos no Brython']));
  if (erros.length) {
    console.log(`[FALHOU NO BRYTHON] ${erros.length} problema(s):`);
    erros.forEach(([onde, e]) => console.log(` - ${onde}: ${e}`));
    process.exit(1);
  }
  console.log(`[OK NO BRYTHON] ${jobs.length} execuções conferidas.`);
})();

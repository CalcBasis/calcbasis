// How much would check-calculators.mjs notice? This changes one number or one operator in the copy of a calculator,
// runs the engine cases on it, and counts the changes that no case notices. Not part of the build; about 15 seconds.
// Run in site/ after `npm run data`: node scripts/mutate-calculators.mjs [--list]
import { cpSync, mkdtempSync, readFileSync, readdirSync, rmSync, unlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const SHARED = ['index', 'limits', 'types', 'units', 'view'];
const OPERATORS = { '+': '-', '-': '+', '*': '/', '/': '*', '<=': '<', '>=': '>', '<': '<=', '>': '>=' };
const read = (p) => JSON.parse(readFileSync(join(HERE, p), 'utf8'));

/** Every change to one file: whole numbers go up by 1, other numbers by 0.1 %, and operators swap. */
function mutants(file, source) {
  const blank = (m) => ' '.repeat(m.length);
  const code = source.replace(/\/\/.*|\/\*[\s\S]*?\*\/|'(?:\\.|[^'\\\n])*'/g, blank).replace(/`[^`]*`/g, blank);
  const found = [];
  const add = (at, old, to, kind) => {
    const line = source.slice(source.lastIndexOf('\n', at) + 1, source.indexOf('\n', at));
    if (!/version:|digits:|\bstart:|import /.test(line)) found.push({ file, at, old, to, kind, line: line.trim() });
  };
  for (const { 1: old, index } of code.matchAll(/(?<![\w.$])(\d+\.?\d*(?:e[+-]?\d+)?)(?!\w)/g)) {
    const value = Number(old);
    add(index, old, String(Number.isInteger(value) && !old.includes('e') ? value + 1 : Number((value * 1.001).toPrecision(12))), 'number');
  }
  for (const { 1: old, index } of code.matchAll(/ (\+|-|\*|\/|<=|>=|<|>) /g)) add(index + 1, old, OPERATORS[old], /[<>]/.test(old) ? 'limit' : 'operator');
  return found;
}

if (isMainThread) {
  const folder = mkdtempSync(join(tmpdir(), 'mutants-'));
  cpSync(join(HERE, '../src/calculators'), folder, { recursive: true });
  const files = readdirSync(folder).map((f) => f.replace('.ts', '')).filter((f) => !SHARED.includes(f));
  const all = files.flatMap((f) => mutants(f, readFileSync(join(folder, `${f}.ts`), 'utf8')));
  let next = 0, open = 0;
  const work = () => {
    const worker = new Worker(new URL(import.meta.url), { workerData: folder, execArgv: ['--no-warnings'] });
    let current, timer;
    open += 1;
    const end = () => { worker.terminate(); open -= 1; if (!open) report(); };
    const give = () => {
      clearTimeout(timer);
      if (next === all.length) return end();
      current = all[next++];
      timer = setTimeout(() => { current.caught = 'endless loop'; work(); end(); }, 8000);
      worker.postMessage({ ...current, name: next });
    };
    worker.on('message', (m) => { if (m !== 'ready') current.caught = m.caught; give(); });
    worker.on('error', (e) => { throw e; });
  };
  const report = () => {
    rmSync(folder, { recursive: true });
    for (const kind of ['number', 'operator', 'limit']) {
      const some = all.filter((m) => m.kind === kind);
      console.log(`${kind}: ${some.length} changes, ${some.filter((m) => !m.caught).length} not noticed`);
    }
    const missed = all.filter((m) => !m.caught);
    console.log(`all: ${all.length} changes, ${missed.length} not noticed`);
    if (process.argv.includes('--list')) for (const m of missed) console.log(`${m.file}: ${m.old} -> ${m.to} in ${m.line.slice(0, 140)}`);
  };
  for (let i = 0; i < 4; i += 1) work();
} else {
  const folder = workerData;
  const { InputError, calculate } = await import(join(folder, 'types.ts'));
  const { limitsOf } = await import(join(folder, 'limits.ts'));
  const { checks } = read('../src/data/calculators.json');
  const catalog = Object.fromEntries(read('../../catalog.json').calculations.map((c) => [c.id, c]));
  const close = (a, b) => Number.isFinite(a) && Number.isFinite(b) && Math.abs(a - b) <= Math.max(1e-9 * Math.max(Math.abs(a), Math.abs(b)), 1e-13);

  const difference = (calculator) => {
    const limits = limitsOf(calculator, catalog[calculator.id].inputs);
    for (const c of checks[calculator.id].cases) {
      let out;
      try { out = calculate(calculator, limits, c.inputs); } catch (e) {
        if (!(e instanceof InputError)) return 'crash';
        if (e.code !== c.error) return 'refusal';
        continue;
      }
      if (c.error) return 'refusal';
      if (Object.keys(out.results).some((k) => !(k in c.results)) || Object.entries(c.results).some(([k, v]) => !close(out.results[k], v))) return 'result';
      if (out.warnings.map((w) => w.code).sort().join() !== [...c.warnings].sort().join()) return 'warning';
    }
    return null;
  };
  parentPort.on('message', async ({ file, at, old, to, name }) => {
    const source = readFileSync(join(folder, `${file}.ts`), 'utf8');
    const path = join(folder, `${file}.${name}.ts`);
    writeFileSync(path, source.slice(0, at) + to + source.slice(at + old.length));
    let caught = null;
    try {
      for (const x of Object.values(await import(path))) if (x?.id && x.run) caught ??= difference(x);
    } catch { caught = 'crash'; }
    unlinkSync(path);
    parentPort.postMessage({ caught });
  });
  parentPort.postMessage('ready');
}

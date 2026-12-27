// Compares every on-page calculator with the engine, on the cases that export_calculators.py ran. A difference in a
// result, a warning, a refusal or a unit conversion fails the build. Run after `npm run data`.
import { readFileSync } from 'node:fs';
import { CALCULATORS } from '../src/calculators/index.ts';
import { InputError, calculate } from '../src/calculators/types.ts';
import { limitsOf } from '../src/calculators/limits.ts';
import { toEngine, fromEngine } from '../src/calculators/units.ts';

const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
const { checks, units } = read('../src/data/calculators.json');
const catalog = read('../../catalog.json');
const problems = [];
// Entropy is zero at the triple point by definition; there only the absolute difference means anything.
// Infinity is not close to anything: without the first test it would be within a billionth of itself.
const close = (a, b) => Number.isFinite(a) && Number.isFinite(b) && Math.abs(a - b) <= Math.max(1e-9 * Math.max(Math.abs(a), Math.abs(b)), 1e-13);

for (const { quantity, unit, value, engine } of units) {
  if (!close(toEngine(value, quantity, unit), engine)) problems.push(`units: ${value} ${unit} is ${toEngine(value, quantity, unit)}, the engine says ${engine}`);
  if (!close(fromEngine(engine, quantity, unit), value)) problems.push(`units: ${engine} back to ${unit} is ${fromEngine(engine, quantity, unit)}, not ${value}`);
}

let compared = 0;
for (const calculator of CALCULATORS) {
  const { id } = calculator;
  const calc = catalog.calculations.find((c) => c.id === id);
  if (!checks[id]) { problems.push(`${id}: no engine cases; add it to export_calculators.py`); continue; }
  if (calc.version !== calculator.version) problems.push(`${id}: the calculator copies version ${calculator.version}, the engine has ${calc.version}; update src/calculators`);
  const known = new Set(calc.inputs.map((p) => p.name));
  for (const f of calculator.fields) if (!known.has(f.name)) problems.push(`${id}: the engine has no input ${f.name}`);
  for (const p of calc.inputs) if (!calculator.fields.some((f) => f.name === p.name)) problems.push(`${id}: no field for the input ${p.name}`);
  // A field without a unit list is sent as it is, so the engine's input must be a plain number or a choice.
  for (const f of calculator.fields) if (!f.quantity && !f.choices && (calc.inputs.find((p) => p.name === f.name)?.unit ?? '1') !== '1') problems.push(`${id}: ${f.name} needs a unit list`);
  const limits = limitsOf(calculator, calc.inputs);
  const outcomes = { ok: 0, refused: 0 };
  for (const c of checks[id].cases) {
    compared += 1;
    const at = `${id} ${JSON.stringify(c.inputs)}`;
    let out;
    try { out = calculate(calculator, limits, c.inputs); } catch (e) {
      if (!(e instanceof InputError)) throw e;
      outcomes.refused += 1;
      if (e.code !== c.error) problems.push(`${at}: refused with ${e.code}, the engine ${c.error ? `says ${c.error}` : 'gives a result'}`);
      continue;
    }
    outcomes.ok += 1;
    if (c.error) { problems.push(`${at}: gives a result, the engine refuses with ${c.error}`); continue; }
    for (const [k, v] of Object.entries(c.results)) if (!(k in out.results) || !close(out.results[k], v)) problems.push(`${at}: ${k} is ${out.results[k]}, the engine says ${v}`);
    for (const k of Object.keys(out.results)) {
      if (!(k in c.results)) problems.push(`${at}: the engine does not return ${k}`);
      if (!calculator.results.some((r) => r.name === k)) problems.push(`${id}: the result ${k} is not shown`);
    }
    const codes = out.warnings.map((w) => w.code).sort().join();
    if (codes !== [...c.warnings].sort().join()) problems.push(`${at}: warns ${codes || 'nothing'}, the engine ${c.warnings.join() || 'nothing'}`);
  }
  if (!outcomes.ok || !outcomes.refused) problems.push(`${id}: the cases need both results and refusals`);
  console.log(`check-calculators: ${id}, ${outcomes.ok} results and ${outcomes.refused} refusals compared`);
}
if (problems.length) { console.error(`check-calculators: ${problems.length} problem(s)\n${[...new Set(problems)].slice(0, 40).join('\n')}`); process.exit(1); }
console.log(`check-calculators: ${CALCULATORS.length} calculators agree with the engine on ${compared} cases and ${units.length} unit conversions`);

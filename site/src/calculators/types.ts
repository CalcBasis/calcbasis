// The calculators on calculation pages run in the browser. Each one is a small copy of an open-source calculation of
// the engine; scripts/check-calculators.mjs compares it with the engine on every build and fails on a difference.
import type { Quantity } from './units.ts';

export type Values = Record<string, number | string | null>;
export interface Outcome { results: Record<string, number>; warnings: { code: string; message: string }[] }

/** An input that the engine refuses too; code is the engine's error code. */
export class InputError extends Error {
  code: string;
  constructor(code: string, message: string) { super(message); this.code = code; }
}

/** One input. name is the engine's input name; its limits come from the catalog. */
export interface Field {
  name: string; label: string; help?: string;
  /** What is entered, for the unit list; the first unit is selected at the start. Left out: a plain number. */
  quantity?: Quantity; units?: string[];
  /** Value at the start, in the first unit. For choices, the one selected; without it the first. */
  start?: string;
  choices?: [value: string, label: string][];
  /** May be negative or need an exponent, so phones show the full keyboard. */
  sign?: boolean;
  /** May be left empty. */
  optional?: boolean;
  /** Asked for only while the choice of this name has one of these values. */
  when?: [name: string, ...values: string[]];
  /** Shown under "More inputs". */
  more?: boolean;
}
/** One result, with its unit in the metric and the US view. */
export interface Result {
  name: string; label: string; quantity?: Quantity; metric?: string; us?: string; main?: boolean;
  /** Smaller values than this are shown as 0. */
  floor?: number;
  /** Text for a result that is a code. */
  names?: Record<number, string>;
}
export interface Calculator {
  id: string;
  /** Version of the engine's calculation this code was copied from. */
  version: string;
  title: string;
  /** Ways to describe the case; each asks for some of the fields. Fields that no mode names are always shown. */
  modes?: { key: string; label: string; fields: string[] }[];
  /** Label of the choice between the modes; "What you know" when left out. */
  modesLabel?: string;
  fields: Field[];
  results: Result[];
  digits: number;
  run(values: Values): Outcome;
}

/** Whether the calculator asks for this input, given the mode and the choices made so far. */
export function asked(calculator: Calculator, f: Field, mode: string | undefined, choice: (name: string) => string): boolean {
  const byMode = calculator.modes?.filter((m) => m.fields.includes(f.name)) ?? [];
  if (byMode.length && !byMode.some((m) => m.key === mode)) return false;
  return !f.when || f.when.slice(1).includes(choice(f.when[0]));
}

export interface Limits { name: string; label: string; unit: string; hard_min?: number; hard_min_exclusive?: boolean; hard_max?: number; soft_min?: number; soft_max?: number; reason?: string; required?: boolean; default?: number | string }

const n = (x: number) => String(Number(x.toPrecision(6)));

/** The engine's general rules: defaults, required inputs and the allowed and usual range of each input. */
export function prepare(limits: Limits[], given: Values): { values: Values; warnings: Outcome['warnings'] } {
  const values: Values = {};
  const warnings: Outcome['warnings'] = [];
  for (const p of limits) {
    const value = given[p.name] ?? p.default ?? null;
    values[p.name] = value;
    if (value === null && p.required) throw new InputError('missing_input', `Enter a value for ${p.label}.`);
  }
  for (const p of limits) {
    const value = values[p.name];
    if (typeof value !== 'number') continue;
    const u = p.unit && p.unit !== '1' ? ` ${p.unit}` : '';
    if (p.hard_min !== undefined && (p.hard_min_exclusive ? value <= p.hard_min : value < p.hard_min)) throw new InputError('out_of_scope', `${p.label} has to be ${p.hard_min_exclusive ? 'more than' : 'at least'} ${n(p.hard_min)}${u}.`);
    if (p.hard_max !== undefined && value > p.hard_max) throw new InputError('out_of_scope', `${p.label} has to be at most ${n(p.hard_max)}${u}.`);
    const low = p.soft_min !== undefined && value < p.soft_min;
    const high = p.soft_max !== undefined && value > p.soft_max;
    if (low || high) warnings.push({ code: 'outside_recommended_range', message: `${p.label} is ${low ? `below ${n(p.soft_min!)}` : `above ${n(p.soft_max!)}`}${u}, outside the usual range${p.reason ? `: ${p.reason}` : '.'}` });
  }
  return { values, warnings };
}

export function calculate(calculator: Calculator, limits: Limits[], given: Values): Outcome {
  const { values, warnings } = prepare(limits, given);
  const out = calculator.run(values);
  return { results: out.results, warnings: [...warnings, ...out.warnings] };
}

/** The one name of these inputs that was given; each of them fixes the others. */
export function oneOf(v: Values, names: string[], message: string, code = 'invalid_value'): string {
  const given = names.filter((x) => v[x] !== null);
  if (given.length !== 1) throw new InputError(given.length ? code : 'missing_input', message);
  return given[0];
}

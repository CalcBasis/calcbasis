// Darcy friction factor: a copy of mechanical/P-303
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p303_friction_factor.py).
import type { Calculator, Outcome } from './types.ts';

export const RE_LAMINAR = 2000;
export const RE_TURBULENT = 4000;

export function colebrook(re: number, rr: number): number {
  let x = -1.8 * Math.log10((rr / 3.7) ** 1.11 + 6.9 / re); // Haaland start
  for (let i = 0; i < 50; i++) {
    const arg = rr / 3.7 + (2.51 * x) / re;
    const step = (x + 2 * Math.log10(arg)) / (1 + (2 * 2.51) / (re * arg * Math.log(10)));
    x -= step;
    if (Math.abs(step) < 1e-14 * Math.abs(x)) break;
  }
  return 1 / (x * x);
}
const FORMULAS: Record<string, (re: number, rr: number) => number> = {
  colebrook,
  churchill(re, rr) {
    const a = (2.457 * Math.log(1 / ((7 / re) ** 0.9 + 0.27 * rr))) ** 16;
    const b = (37530 / re) ** 16;
    return 8 * ((8 / re) ** 12 + (a + b) ** -1.5) ** (1 / 12);
  },
  swamee_jain: (re, rr) => 0.25 / Math.log10(rr / 3.7 + 5.74 / re ** 0.9) ** 2,
  haaland: (re, rr) => (-1.8 * Math.log10((rr / 3.7) ** 1.11 + 6.9 / re)) ** -2,
  serghides(re, rr) {
    const a = -2 * Math.log10(rr / 3.7 + 12 / re);
    const b = -2 * Math.log10(rr / 3.7 + (2.51 * a) / re);
    const c = -2 * Math.log10(rr / 3.7 + (2.51 * b) / re);
    return (a - (b - a) ** 2 / (c - 2 * b + a)) ** -2;
  },
};

/** The factor by the chosen formula, 64/Re in laminar flow, with the engine's warnings. */
export function frictionFactor(re: number, rr: number, method: string, warnings: Outcome['warnings']): number {
  if (re >= RE_LAMINAR && re <= RE_TURBULENT) {
    warnings.push({ code: 'critical_zone', message: `Re is in the critical zone between 2000 and 4000, where the flow may be laminar or turbulent and the friction factor is not well defined. ${method === 'churchill' ? "Churchill's formula interpolates through this zone." : 'The turbulent value is shown, which is the higher one.'}` });
  }
  if (method === 'swamee_jain' && re > RE_TURBULENT && !(re >= 5000 && re <= 1e8 && rr >= 1e-6 && rr <= 1e-2)) {
    warnings.push({ code: 'outside_correlation_range', message: 'The Swamee-Jain formula was stated for Re from 5000 to 1e8 and ε/d from 1e-6 to 1e-2. Use Colebrook or Serghides here.' });
  }
  return re < RE_LAMINAR && method !== 'churchill' ? 64 / re : FORMULAS[method](re, rr);
}

/** Choices of the input `method`. */
export const METHODS: [string, string][] = [['colebrook', 'Colebrook (Moody chart)'], ['churchill', 'Churchill'], ['swamee_jain', 'Swamee-Jain'], ['haaland', 'Haaland'], ['serghides', 'Serghides']];

export const friction: Calculator = {
  id: 'mechanical/P-303',
  version: '1.0.0',
  title: 'Friction factor calculator',
  digits: 4,
  fields: [
    { name: 'reynolds_number', label: 'Reynolds number Re', start: '100000', help: 'Velocity × inside diameter ÷ kinematic viscosity. 1e5 is read as 100,000.' },
    { name: 'relative_roughness', label: 'Relative roughness ε/d', start: '0.0001', help: 'Wall roughness ÷ inside diameter, in the same unit. 0 for a smooth pipe.' },
    { name: 'method', label: 'Formula for turbulent flow', choices: METHODS },
  ],
  results: [
    { name: 'darcy_friction_factor', label: 'Darcy friction factor f', main: true },
    { name: 'fanning_friction_factor', label: 'Fanning friction factor f/4' },
    { name: 'colebrook_friction_factor', label: 'Colebrook value, for comparison' },
    { name: 'laminar_friction_factor', label: 'Laminar law 64/Re, for comparison' },
  ],
  run(v): Outcome {
    const re = v.reynolds_number as number, rr = v.relative_roughness as number, method = v.method as string;
    const warnings: Outcome['warnings'] = [];
    const laminar = 64 / re;
    const f = frictionFactor(re, rr, method, warnings);
    return {
      results: { darcy_friction_factor: f, fanning_friction_factor: f / 4, laminar_friction_factor: laminar, colebrook_friction_factor: re >= RE_LAMINAR ? colebrook(re, rr) : laminar },
      warnings,
    };
  },
};

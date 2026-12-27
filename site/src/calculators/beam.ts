// Moment, shear and deflection of a single-span beam: a copy of mechanical/G-3601
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/steel/g3601_single_span_beam_formulas.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

const UNIFORM = ['simple_uniform', 'cantilever_uniform', 'fixed_uniform', 'propped_uniform'];
const POINT = ['simple_point_midspan', 'simple_point_anywhere', 'cantilever_point_end', 'fixed_point_midspan', 'propped_point_midspan'];
const kNm = { quantity: 'moment', metric: 'kN*m', us: 'kip*ft' } as const;

/** Moment in the span and at the support, largest shear, and deflection × E·I, in N and mm. */
function beamCase(name: string, L: number, w: number, p: number, a: number): [span: number, support: number, shear: number, deflection: number] {
  switch (name) {
    case 'simple_uniform': return [(w * L ** 2) / 8, 0, (w * L) / 2, (5 * w * L ** 4) / 384];
    case 'simple_point_midspan': return [(p * L) / 4, 0, p / 2, (p * L ** 3) / 48];
    case 'simple_point_anywhere': {
      const b = L - a, m = Math.min(a, b);
      return [(p * a * b) / L, 0, (p * Math.max(a, b)) / L, (p * m * (L ** 2 - m ** 2) ** 1.5) / (9 * Math.sqrt(3) * L)];
    }
    case 'cantilever_uniform': return [0, (w * L ** 2) / 2, w * L, (w * L ** 4) / 8];
    case 'cantilever_point_end': return [0, p * L, p, (p * L ** 3) / 3];
    case 'fixed_uniform': return [(w * L ** 2) / 24, (w * L ** 2) / 12, (w * L) / 2, (w * L ** 4) / 384];
    case 'fixed_point_midspan': return [(p * L) / 8, (p * L) / 8, p / 2, (p * L ** 3) / 192];
    case 'propped_uniform': {
      const x = (L * (1 + Math.sqrt(33))) / 16;
      return [(9 * w * L ** 2) / 128, (w * L ** 2) / 8, (5 * w * L) / 8, (w * x * (L ** 3 - 3 * L * x ** 2 + 2 * x ** 3)) / 48];
    }
    default: return [(5 * p * L) / 32, (3 * p * L) / 16, (11 * p) / 16, (p * L ** 3) / (48 * Math.sqrt(5))];
  }
}

export const beam: Calculator = {
  id: 'mechanical/G-3601',
  version: '1.0.0',
  title: 'Beam calculator',
  digits: 5,
  fields: [
    { name: 'case', label: 'Supports and load', choices: [
      ['simple_uniform', 'Simply supported, uniform load'], ['simple_point_midspan', 'Simply supported, point load at midspan'], ['simple_point_anywhere', 'Simply supported, point load anywhere'],
      ['cantilever_uniform', 'Cantilever, uniform load'], ['cantilever_point_end', 'Cantilever, point load at the end'],
      ['fixed_uniform', 'Fixed at both ends, uniform load'], ['fixed_point_midspan', 'Fixed at both ends, point load at midspan'],
      ['propped_uniform', 'Fixed at one end and supported at the other, uniform load'], ['propped_point_midspan', 'Fixed at one end and supported at the other, point load at midspan'],
    ] },
    { name: 'span', label: 'Span L', quantity: 'distance', units: ['m', 'ft'], start: '6', help: 'For a cantilever, its length.' },
    { name: 'uniform_load', label: 'Uniform load w', quantity: 'line_load', units: ['kN/m', 'lbf/ft', 'kip/ft'], start: '10', when: ['case', ...UNIFORM], help: 'Include the weight of the beam if it matters.' },
    { name: 'point_load', label: 'Point load P', quantity: 'load', units: ['kN', 'lbf', 'kip'], start: '20', when: ['case', ...POINT] },
    { name: 'load_position', label: 'Distance a of the load from the left support', quantity: 'distance', units: ['m', 'ft'], start: '2', when: ['case', 'simple_point_anywhere'] },
    { name: 'elastic_modulus', label: 'Modulus of elasticity E', quantity: 'stress', units: ['GPa', 'MPa', 'ksi', 'psi'], start: '210', optional: true, help: 'For the deflection. Steel: 200 to 210 GPa (29,000 ksi), depending on the standard.' },
    { name: 'inertia', label: 'Moment of inertia I', quantity: 'second_moment', units: ['cm**4', 'mm**4', 'inch**4'], start: '8000', optional: true, help: 'For the deflection, about the axis of bending.' },
  ],
  results: [
    { name: 'max_moment', label: 'Largest bending moment', ...kNm, main: true },
    { name: 'max_shear', label: 'Largest shear force and reaction', quantity: 'load', metric: 'kN', us: 'kip', main: true },
    { name: 'max_deflection', label: 'Largest deflection δ', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'span_to_deflection', label: 'Span ÷ deflection L/δ' },
    { name: 'span_moment', label: 'Moment in the span (sagging)', ...kNm },
    { name: 'support_moment', label: 'Moment at the fixed support (hogging)', ...kNm },
  ],
  run(v): Outcome {
    const name = v.case as string, L = (v.span as number) * 1000;
    let w = 0, p = 0, a = 0;
    if (UNIFORM.includes(name)) {
      if (v.uniform_load === null) throw new InputError('missing_input', 'Enter the uniform load.');
      w = v.uniform_load as number;
    } else {
      if (v.point_load === null) throw new InputError('missing_input', 'Enter the point load.');
      p = (v.point_load as number) * 1000;
      if (name === 'simple_point_anywhere') {
        if (v.load_position === null) throw new InputError('missing_input', 'Enter the distance of the load from the left support.');
        a = (v.load_position as number) * 1000;
        if (a >= L) throw new InputError('out_of_scope', 'The distance of the load from the left support has to be less than the span.');
      }
    }
    const [span, support, shear, deflection] = beamCase(name, L, w, p, a);
    const results: Record<string, number> = { max_moment: Math.max(span, support) / 1e6, max_shear: shear / 1000, span_moment: span / 1e6, support_moment: support / 1e6 };
    const e = v.elastic_modulus as number | null, inertia = v.inertia as number | null;
    if ((e === null) !== (inertia === null)) throw new InputError('missing_input', 'Enter both E and I to get the deflection, or leave both empty.');
    if (e !== null && inertia !== null) {
      results.max_deflection = deflection / (e * inertia);
      if (results.max_deflection > 0) results.span_to_deflection = L / results.max_deflection;
    }
    return { results, warnings: [] };
  },
};

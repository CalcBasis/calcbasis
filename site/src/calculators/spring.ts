// Rate and stress of a compression spring: a copy of mechanical/M-5101
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/machine/m5101_compression_spring.py and _spring.py).
import { InputError, oneOf, type Calculator, type Outcome } from './types.ts';

const mm = { quantity: 'length', units: ['mm', 'inch'] } as { quantity: 'length'; units: string[] };
const newton = { quantity: 'force', units: ['N', 'lbf'] } as { quantity: 'force'; units: string[] };
const strength = { quantity: 'stress', units: ['MPa', 'ksi', 'psi'], optional: true, more: true } as { quantity: 'stress'; units: string[]; optional: true; more: true };
const length = { quantity: 'length', metric: 'mm', us: 'inch' } as const;
const force = { quantity: 'force', metric: 'N', us: 'lbf' } as const;
const stress = { quantity: 'stress', metric: 'MPa', us: 'psi' } as const;
const percent = { quantity: 'percentage', metric: 'percent', us: 'percent' } as const;
const n = (x: number) => String(Number(x.toPrecision(4)));

export const spring: Calculator = {
  id: 'mechanical/M-5101',
  version: '1.0.0',
  title: 'Compression spring calculator',
  digits: 5,
  modes: [
    { key: 'force', label: 'Force (find the deflection)', fields: ['force'] },
    { key: 'deflection', label: 'Deflection (find the force)', fields: ['deflection'] },
  ],
  fields: [
    { name: 'wire_diameter', label: 'Wire diameter d', ...mm, start: '2' },
    { name: 'coil_diameter', label: 'Mean coil diameter D', ...mm, start: '16', help: 'Outside diameter minus one wire diameter.' },
    { name: 'active_coils', label: 'Active coils n', start: '8', help: 'Without the coils at the ends that cannot move.' },
    { name: 'force', label: 'Force F', ...newton, start: '80' },
    { name: 'deflection', label: 'Deflection s', ...mm, start: '15' },
    { name: 'shear_modulus', label: 'Shear modulus G', quantity: 'stress', units: ['MPa', 'GPa', 'ksi', 'psi'], start: '81500', help: '81,500 MPa for cold drawn spring steel wire. See the table below.' },
    { name: 'free_length', label: 'Free length L₀', ...mm, optional: true, more: true, help: 'With the solid length: gives the loaded length and the stress when the coils touch.' },
    { name: 'solid_length', label: 'Solid length L_c', ...mm, optional: true, more: true },
    { name: 'preload_force', label: 'Lowest force F₁', ...newton, optional: true, more: true, help: 'For a spring that moves between two loads.' },
    { name: 'allowable_stress', label: 'Allowable shear stress', ...strength },
    { name: 'tensile_strength', label: 'Tensile strength of the wire', ...strength, help: 'Used with the free and the solid length.' },
  ],
  results: [
    { name: 'spring_rate', label: 'Spring rate R', quantity: 'spring_rate', metric: 'N/mm', us: 'lbf/inch', main: true },
    { name: 'spring_deflection', label: 'Deflection s', ...length, main: true },
    { name: 'spring_force', label: 'Force F', ...force, main: true },
    { name: 'shear_stress', label: 'Shear stress, without correction', ...stress },
    { name: 'corrected_stress', label: 'Highest shear stress, corrected', ...stress },
    { name: 'spring_index', label: 'Spring index D/d' },
    { name: 'correction_factor', label: 'Correction factor k (Wahl)' },
    { name: 'energy', label: 'Stored energy', quantity: 'energy', metric: 'J', us: 'lbf*inch' },
    { name: 'spring_length', label: 'Length under load', ...length },
    { name: 'solid_force', label: 'Force when the coils touch', ...force },
    { name: 'solid_stress', label: 'Shear stress when the coils touch', ...stress },
    { name: 'stroke', label: 'Stroke between the two loads', ...length },
    { name: 'stress_range', label: 'Stress range, corrected', ...stress },
    { name: 'utilization', label: 'Stress ÷ allowable stress', ...percent },
    { name: 'solid_utilization', label: 'Solid stress ÷ (0.56 × tensile strength)', ...percent },
  ],
  run(v): Outcome {
    const [d, D, coils, G] = [v.wire_diameter, v.coil_diameter, v.active_coils, v.shear_modulus] as number[];
    const given = oneOf(v, ['force', 'deflection'], 'Give the force or the deflection, not both.', 'conflicting_inputs');
    const warnings: Outcome['warnings'] = [];
    const w = D / d;
    if (w <= 1) throw new InputError('invalid_value', 'The mean coil diameter has to be larger than the wire diameter. Most springs have 4 to 20 times.');
    if (w < 4 * (1 - 1e-9) || w > 20 * (1 + 1e-9)) warnings.push({ code: 'spring_index', message: `The spring index D/d is ${n(w)}. The standards cover 4 to 20. Outside that, springs are hard to wind, or tangle and bend sideways.` });
    const k = (4 * w - 1) / (4 * w - 4) + 0.615 / w;
    const rate = (G * d ** 4) / (8 * D ** 3 * coils);
    const shear = (f: number) => (8 * D * f) / (Math.PI * d ** 3);
    const load = given === 'force' ? (v.force as number) : (v.deflection as number) * rate;
    const travel = load / rate, tau = shear(load);
    const results: Record<string, number> = {
      spring_rate: rate, spring_index: w, spring_force: load, spring_deflection: travel, shear_stress: tau, correction_factor: k, corrected_stress: k * tau, energy: (load * travel) / 2000,
    };
    const low = v.preload_force as number | null;
    if (low !== null) {
      if (low > load) throw new InputError('conflicting_inputs', 'The lowest force is larger than the force on the spring.');
      results.stroke = (load - low) / rate;
      results.stress_range = k * (tau - shear(low));
    }
    const free = v.free_length as number | null, solid = v.solid_length as number | null, strong = v.tensile_strength as number | null;
    if ((free === null) !== (solid === null)) throw new InputError('missing_input', 'Enter both the free length and the solid length, or leave both empty.');
    if (free !== null && solid !== null) {
      if (solid >= free) throw new InputError('invalid_value', 'The solid length has to be shorter than the free length.');
      results.solid_force = (free - solid) * rate;
      results.solid_stress = shear(results.solid_force);
      results.spring_length = free - travel;
      if (travel > (free - solid) * (1 + 1e-9)) throw new InputError('out_of_scope', `The coils touch after ${n(free - solid)} mm, but ${n(travel)} mm are asked for. Use more coils, a longer spring or a smaller force.`);
      if (strong !== null) {
        results.solid_utilization = (100 * results.solid_stress) / (0.56 * strong);
        if (results.solid_utilization > 100 * (1 + 1e-9)) warnings.push({ code: 'solid_stress', message: `Pressed solid, the wire reaches ${n(results.solid_stress)} MPa, more than 0.56 times its strength. A cold coiled spring then sets and gets shorter.` });
      }
    } else if (strong !== null) warnings.push({ code: 'strength_not_used', message: 'The tensile strength is only used together with the free length and the solid length.' });
    const allowable = v.allowable_stress as number | null;
    if (allowable !== null) {
      results.utilization = (100 * tau) / allowable;
      if (tau > allowable * (1 + 1e-9)) warnings.push({ code: 'stress_too_high', message: `The shear stress of ${n(tau)} MPa is above the allowable ${n(allowable)} MPa.` });
    }
    return { results, warnings };
  },
};

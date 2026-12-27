// Dimensions of an external spur or helical gear: a copy of mechanical/M-4003
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/machine/m4003_cylindrical_gear.py and _gear.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

const rad = (x: number) => (x * Math.PI) / 180;
const deg = (x: number) => (x * 180) / Math.PI;
const involute = (a: number) => Math.tan(a) - a;
const mm = { quantity: 'length', metric: 'mm', us: 'inch' } as const;
const degrees = { quantity: 'angle', metric: 'deg', us: 'deg' } as const;

export const gear: Calculator = {
  id: 'mechanical/M-4003',
  version: '1.0.0',
  title: 'Gear calculator',
  digits: 6,
  fields: [
    { name: 'module', label: 'Normal module m', quantity: 'length', units: ['mm', 'inch'], start: '2', help: 'For a gear given by its diametral pitch P (teeth per inch), the module is 25.4/P mm.' },
    { name: 'teeth', label: 'Number of teeth z', start: '20' },
    { name: 'helix_angle', label: 'Helix angle β', quantity: 'angle', units: ['deg'], start: '0', help: '0 for a spur gear.' },
    { name: 'pressure_angle', label: 'Normal pressure angle α', quantity: 'angle', units: ['deg'], start: '20' },
    { name: 'profile_shift', label: 'Profile shift coefficient x', start: '0', sign: true },
    { name: 'addendum_coefficient', label: 'Addendum ÷ module', start: '1', more: true },
    { name: 'dedendum_coefficient', label: 'Dedendum ÷ module', start: '1.25', more: true },
    { name: 'tip_shortening', label: 'Tip shortening ÷ module', start: '0', more: true },
    { name: 'straight_dedendum_coefficient', label: 'Straight part of the dedendum ÷ module', start: '1', more: true, help: 'Used for the undercut check.' },
  ],
  results: [
    { name: 'reference_diameter', label: 'Pitch (reference) diameter d', ...mm, main: true },
    { name: 'tip_diameter', label: 'Outside (tip) diameter d_a', ...mm, main: true },
    { name: 'root_diameter', label: 'Root diameter d_f', ...mm, main: true },
    { name: 'base_diameter', label: 'Base circle diameter d_b', ...mm },
    { name: 'tooth_depth', label: 'Tooth depth h', ...mm },
    { name: 'transverse_pitch', label: 'Circular pitch p_t', ...mm },
    { name: 'tooth_thickness', label: 'Tooth thickness on the pitch circle s_n', ...mm },
    { name: 'tip_thickness', label: 'Tooth thickness at the tip s_an', ...mm },
    { name: 'least_profile_shift', label: 'Least profile shift without undercut x_min' },
    { name: 'transverse_pressure_angle', label: 'Transverse pressure angle α_t', ...degrees },
    { name: 'base_helix_angle', label: 'Helix angle on the base cylinder β_b', ...degrees },
    { name: 'virtual_teeth', label: 'Virtual number of teeth z_v' },
  ],
  run(v): Outcome {
    const n = v as Record<string, number>;
    const z = n.teeth, m = n.module, x = n.profile_shift;
    if (!Number.isInteger(z) || z < 1) throw new InputError('invalid_value', 'The number of teeth has to be a whole number of at least 1.');
    const alpha = rad(n.pressure_angle), beta = rad(n.helix_angle);
    const alphaT = Math.atan(Math.tan(alpha) / Math.cos(beta));
    const betaB = Math.asin(Math.sin(beta) * Math.cos(alpha));
    const d = (z * m) / Math.cos(beta), db = d * Math.cos(alphaT);
    const st = (m / Math.cos(beta)) * (Math.PI / 2 + 2 * x * Math.tan(alpha)); // transverse, on the reference circle
    const tip = d + 2 * m * (n.addendum_coefficient + x - n.tip_shortening);
    const root = d - 2 * m * (n.dedendum_coefficient - x);
    if (root <= 0 || tip <= Math.max(root, db)) throw new InputError('invalid_value', 'These values do not make a gear: the root, base and tip circles do not fit together. Take more teeth or a larger profile shift.');
    const top = tip * (st / d + involute(alphaT) - involute(Math.acos(db / tip))) * Math.cos(Math.atan((Math.tan(beta) * tip) / d));
    if (top <= 0) throw new InputError('invalid_value', 'The flanks of the tooth meet below the tip circle. Take a smaller profile shift or shorten the tip.');
    const least = n.straight_dedendum_coefficient - (z * Math.sin(alphaT) ** 2) / (2 * Math.cos(beta));
    const warnings: Outcome['warnings'] = [];
    if (top < 0.2 * m * (1 - 1e-9)) warnings.push({ code: 'thin_tip', message: `The tooth is ${Number((top / m).toPrecision(3))} × module thick at the tip, less than 0.2 × module (IS 3756, 7.4).` });
    if (x < least - 1e-9) warnings.push({ code: 'undercut', message: `A rack-shaped cutter undercuts this gear. It needs a profile shift of at least ${Number(least.toPrecision(4))}.` });
    return {
      results: {
        reference_diameter: d, tip_diameter: tip, root_diameter: root, base_diameter: db, tooth_depth: (tip - root) / 2,
        transverse_pressure_angle: deg(alphaT), base_helix_angle: deg(betaB), transverse_pitch: (Math.PI * m) / Math.cos(beta),
        tooth_thickness: st * Math.cos(beta), tip_thickness: top, least_profile_shift: least, virtual_teeth: z / (Math.cos(betaB) ** 2 * Math.cos(beta)),
      },
      warnings,
    };
  },
};

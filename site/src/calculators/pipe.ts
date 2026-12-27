// Steel pipe dimensions: a copy of mechanical/P-101
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p101_steel_pipe_dimensions.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

const INCH = 25.4; // mm
const STEEL_DENSITY = 7850; // kg/m³

/** NPS, DN, outside diameter in inches. */
export const SIZES: [nps: string, dn: number, od: number][] = [
  ['1/8', 6, 0.405],
  ['1/4', 8, 0.54],
  ['3/8', 10, 0.675],
  ['1/2', 15, 0.84],
  ['3/4', 20, 1.05],
  ['1', 25, 1.315],
  ['1-1/4', 32, 1.66],
  ['1-1/2', 40, 1.9],
  ['2', 50, 2.375],
  ['2-1/2', 65, 2.875],
  ['3', 80, 3.5],
  ['3-1/2', 90, 4.0],
  ['4', 100, 4.5],
  ['5', 125, 5.563],
  ['6', 150, 6.625],
  ['8', 200, 8.625],
  ['10', 250, 10.75],
  ['12', 300, 12.75],
  ['14', 350, 14.0],
  ['16', 400, 16.0],
  ['18', 450, 18.0],
  ['20', 500, 20.0],
  ['24', 600, 24.0],
];
export const SCHEDULES = ['10', '20', '30', 'STD', '40', '60', 'XS', '80', '100', '120', '140', '160', 'XXS'];
/** Wall thickness in inches by NPS and schedule or weight class. */
const WALLS: Record<string, Record<string, number>> = {
  '1/8': { 10: 0.049, 40: 0.068, STD: 0.068, 80: 0.095, XS: 0.095 },
  '1/4': { 10: 0.065, 40: 0.088, STD: 0.088, 80: 0.119, XS: 0.119 },
  '3/8': { 10: 0.065, 40: 0.091, STD: 0.091, 80: 0.126, XS: 0.126 },
  '1/2': { 10: 0.083, 40: 0.109, STD: 0.109, 80: 0.147, XS: 0.147, 160: 0.188, XXS: 0.294 },
  '3/4': { 10: 0.083, 40: 0.113, STD: 0.113, 80: 0.154, XS: 0.154, 160: 0.219, XXS: 0.308 },
  '1': { 10: 0.109, 40: 0.133, STD: 0.133, 80: 0.179, XS: 0.179, 160: 0.25, XXS: 0.358 },
  '1-1/4': { 10: 0.109, 40: 0.14, STD: 0.14, 80: 0.191, XS: 0.191, 160: 0.25, XXS: 0.382 },
  '1-1/2': { 10: 0.109, 40: 0.145, STD: 0.145, 80: 0.2, XS: 0.2, 160: 0.281, XXS: 0.4 },
  '2': { 10: 0.109, 40: 0.154, STD: 0.154, 80: 0.218, XS: 0.218, 160: 0.344, XXS: 0.436 },
  '2-1/2': { 10: 0.12, 40: 0.203, STD: 0.203, 80: 0.276, XS: 0.276, 160: 0.375, XXS: 0.552 },
  '3': { 10: 0.12, 40: 0.216, STD: 0.216, 80: 0.3, XS: 0.3, 160: 0.438, XXS: 0.6 },
  '3-1/2': { 10: 0.12, 40: 0.226, STD: 0.226, 80: 0.318, XS: 0.318, XXS: 0.636 },
  '4': { 10: 0.12, 40: 0.237, STD: 0.237, 80: 0.337, XS: 0.337, 120: 0.438, 160: 0.531, XXS: 0.674 },
  '5': { 10: 0.134, 40: 0.258, STD: 0.258, 80: 0.375, XS: 0.375, 120: 0.5, 160: 0.625, XXS: 0.75 },
  '6': { 10: 0.134, 40: 0.28, STD: 0.28, 80: 0.432, XS: 0.432, 120: 0.562, 160: 0.719, XXS: 0.864 },
  '8': { 10: 0.148, 20: 0.25, 30: 0.277, 40: 0.322, STD: 0.322, 60: 0.406, 80: 0.5, XS: 0.5, 100: 0.594, 120: 0.719, 140: 0.812, 160: 0.906, XXS: 0.875 },
  '10': { 10: 0.165, 20: 0.25, 30: 0.307, 40: 0.365, STD: 0.365, 60: 0.5, XS: 0.5, 80: 0.594, 100: 0.719, 120: 0.844, 140: 1.0, XXS: 1.0, 160: 1.125 },
  '12': { 10: 0.18, 20: 0.25, 30: 0.33, STD: 0.375, 40: 0.406, XS: 0.5, 60: 0.562, 80: 0.688, 100: 0.844, 120: 1.0, XXS: 1.0, 140: 1.125, 160: 1.312 },
  '14': { 10: 0.25, 20: 0.312, 30: 0.375, STD: 0.375, 40: 0.438, XS: 0.5, 60: 0.594, 80: 0.75, 100: 0.938, 120: 1.094, 140: 1.25, 160: 1.406 },
  '16': { 10: 0.25, 20: 0.312, 30: 0.375, STD: 0.375, 40: 0.5, XS: 0.5, 60: 0.656, 80: 0.844, 100: 1.031, 120: 1.219, 140: 1.438, 160: 1.594 },
  '18': { 10: 0.25, 20: 0.312, STD: 0.375, 30: 0.438, XS: 0.5, 40: 0.562, 60: 0.75, 80: 0.938, 100: 1.156, 120: 1.375, 140: 1.562, 160: 1.781 },
  '20': { 10: 0.25, 20: 0.375, STD: 0.375, 30: 0.5, XS: 0.5, 40: 0.594, 60: 0.812, 80: 1.031, 100: 1.281, 120: 1.5, 140: 1.75, 160: 1.969 },
  '24': { 10: 0.25, 20: 0.375, STD: 0.375, XS: 0.5, 30: 0.562, 40: 0.688, 60: 0.969, 80: 1.219, 100: 1.531, 120: 1.812, 140: 2.062, 160: 2.344 },
};
const NAMES: Record<string, string> = { STD: 'STD (standard weight)', XS: 'XS (extra strong)', XXS: 'XXS (double extra strong)' };

export const pipe: Calculator = {
  id: 'mechanical/P-101',
  version: '1.1.0',
  title: 'Pipe size calculator',
  digits: 5,
  fields: [
    { name: 'nominal_size', label: 'Nominal pipe size', start: '4', choices: SIZES.map(([nps, dn]) => [nps, `NPS ${nps} (DN ${dn})`]) },
    { name: 'schedule', label: 'Schedule or weight class', start: '40', choices: SCHEDULES.map((s) => [s, NAMES[s] ?? `Schedule ${s}`]) },
  ],
  results: [
    { name: 'outside_diameter', label: 'Outside diameter D', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'wall_thickness', label: 'Wall thickness t', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'inside_diameter', label: 'Inside diameter d', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'mass_per_length', label: 'Weight, plain end', quantity: 'mass_per_length', metric: 'kg/m', us: 'lb/ft' },
    { name: 'flow_area', label: 'Flow area', quantity: 'area', metric: 'mm**2', us: 'inch**2' },
    { name: 'diameter_to_thickness_ratio', label: 'D/t' },
    { name: 'dn', label: 'Metric size DN' },
  ],
  run(v): Outcome {
    const [nps, dn, od] = SIZES.find(([label, d]) => label === v.nominal_size || `DN${d}` === v.nominal_size)!;
    const wall = WALLS[nps][v.schedule as string];
    if (wall === undefined) throw new InputError('out_of_scope', `The table has no schedule ${v.schedule} for NPS ${nps}. It has ${SCHEDULES.filter((s) => s in WALLS[nps]).join(', ')}.`);
    const D = od * INCH, t = wall * INCH, d = D - 2 * t;
    return {
      results: {
        outside_diameter: D, wall_thickness: t, inside_diameter: d, flow_area: (Math.PI / 4) * d ** 2,
        mass_per_length: Math.PI * (D - t) * t * STEEL_DENSITY * 1e-6, diameter_to_thickness_ratio: D / t, dn,
      },
      warnings: [{ code: 'nominal_wall', message: 'The wall thickness is nominal. Pipe specifications allow an under-tolerance (12.5 % for most seamless pipe), which pressure design must subtract.' }],
    };
  },
};

// Length, centre distance and arcs of contact of a belt on two pulleys: a copy of mechanical/M-6001
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/machine/m6001_belt_geometry.py and _drive.py).
import { InputError, oneOf, type Calculator, type Outcome } from './types.ts';

const deg = (x: number) => (x * 180) / Math.PI;
const n = (x: number) => String(Number(x.toPrecision(6)));
const mm = { quantity: 'length', metric: 'mm', us: 'inch' } as const;
const angle = { quantity: 'angle', metric: 'deg', us: 'deg' } as const;

function beltLength(d: number, D: number, centre: number, crossed: boolean): number {
  const span = crossed ? D + d : D - d;
  const gamma = Math.asin(span / (2 * centre));
  return 2 * centre * Math.cos(gamma) + (Math.PI / 2) * (D + d) + gamma * span;
}

/** Centre distance for a belt of the given length, by bisection. */
function centreFor(d: number, D: number, belt: number, crossed: boolean): number {
  let low = (D + d) / 2;
  const least = beltLength(d, D, low, crossed);
  if (belt <= least) throw new InputError('invalid_value', `The belt is too short: the pulleys would touch. It has to be longer than ${n(least)} mm (${n(least / 25.4)} in) for these diameters.`);
  let high = Math.max(belt, 2 * low);
  for (let i = 0; i < 200; i += 1) {
    const middle = 0.5 * (low + high);
    if (middle === low || middle === high) break;
    if (beltLength(d, D, middle, crossed) < belt) low = middle; else high = middle;
  }
  return 0.5 * (low + high);
}

export const belt: Calculator = {
  id: 'mechanical/M-6001',
  version: '1.0.0',
  title: 'Belt length calculator',
  digits: 6,
  modes: [
    { key: 'length', label: 'Centre distance (find the belt length)', fields: ['centre_distance'] },
    { key: 'centre', label: 'Belt length (find the centre distance)', fields: ['belt_length'] },
  ],
  fields: [
    { name: 'small_diameter', label: 'Diameter of the small pulley d', quantity: 'length', units: ['mm', 'inch'], start: '100', help: 'Pitch diameters, not outside diameters.' },
    { name: 'large_diameter', label: 'Diameter of the large pulley D', quantity: 'length', units: ['mm', 'inch'], start: '250' },
    { name: 'centre_distance', label: 'Centre distance C', quantity: 'length', units: ['mm', 'inch'], start: '500' },
    { name: 'belt_length', label: 'Belt length L', quantity: 'length', units: ['mm', 'inch'], start: '1600' },
    { name: 'arrangement', label: 'Belt', choices: [['open', 'Open (pulleys turn the same way)'], ['crossed', 'Crossed (pulleys turn opposite ways)']] },
  ],
  results: [
    { name: 'belt_length_result', label: 'Belt length L', ...mm, main: true },
    { name: 'centre_distance_result', label: 'Centre distance C', ...mm, main: true },
    { name: 'wrap_small', label: 'Arc of contact, small pulley', ...angle, main: true },
    { name: 'wrap_large', label: 'Arc of contact, large pulley', ...angle },
    { name: 'free_span', label: 'Free length between the pulleys', ...mm },
    { name: 'diameter_ratio', label: 'Speed ratio D/d, without slip' },
  ],
  run(v): Outcome {
    const d = v.small_diameter as number, D = v.large_diameter as number, crossed = v.arrangement === 'crossed';
    if (d > D) throw new InputError('invalid_value', 'The small pulley is larger than the large one. Swap the two diameters.');
    let centre = v.centre_distance as number;
    if (oneOf(v, ['centre_distance', 'belt_length'], 'Give the centre distance or the belt length, not both.', 'conflicting_inputs') === 'belt_length') centre = centreFor(d, D, v.belt_length as number, crossed);
    else if (centre <= (D + d) / 2) throw new InputError('invalid_value', `The pulleys overlap. The centre distance has to be more than ${n((D + d) / 2)} mm (${n((D + d) / 50.8)} in).`);
    const reach = crossed ? D + d : D - d;
    const turn = 2 * Math.asin(reach / (2 * centre));
    const small = crossed ? Math.PI + turn : Math.PI - turn, large = Math.PI + turn;
    const warnings: Outcome['warnings'] = [];
    if (small < ((120 * Math.PI) / 180) * (1 - 1e-12)) warnings.push({ code: 'small_wrap', message: `The arc of contact on the small pulley is only ${Number(deg(small).toPrecision(4))}°. The correction factors for V-belts in IS 2494 end at 120°. Move the pulleys apart or add an idler.` });
    return {
      results: {
        belt_length_result: beltLength(d, D, centre, crossed), centre_distance_result: centre, wrap_small: deg(small), wrap_large: deg(large),
        free_span: Math.sqrt(centre ** 2 - (reach / 2) ** 2), diameter_ratio: D / d,
      },
      warnings,
    };
  },
};

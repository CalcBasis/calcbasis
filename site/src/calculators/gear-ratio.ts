// Numbers of teeth for a wanted gear ratio: a copy of mechanical/M-4019
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/machine/m4019_gear_ratio_matching.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

type Pair = [ratio: number, pinion: number, gear: number];

const gcd = (a: number, b: number): number => (b ? gcd(b, a % b) : a);
const whole = (value: number, what: string, least: number): number => {
  if (!Number.isInteger(value) || value < least) throw new InputError('invalid_value', `${what} has to be a whole number of at least ${least}.`);
  return value;
};

/** Each different ratio of at least 1, with the smallest numbers of teeth, sorted by ratio. */
function pairsOf(low: number, high: number, total: number | null, coprime: boolean): Pair[] {
  const best = new Map<string, Pair>();
  for (let pinion = low; pinion <= high; pinion += 1) {
    const [from, to] = total === null ? [pinion, high] : [total - pinion, total - pinion];
    for (let gear = from; gear <= to; gear += 1) {
      if (gear < pinion || gear > high) continue;
      const common = gcd(gear, pinion);
      if (coprime && common > 1) continue;
      const key = `${gear / common}/${pinion / common}`;
      if (!best.has(key)) best.set(key, [gear / pinion, pinion, gear]);
    }
  }
  return [...best.values()].sort((a, b) => a[0] - b[0]);
}

/** Index of the first pair with at least this ratio. */
function firstAtLeast(pairs: Pair[], ratio: number): number {
  let low = 0, high = pairs.length;
  while (low < high) {
    const middle = (low + high) >> 1;
    if (pairs[middle][0] < ratio) low = middle + 1; else high = middle;
  }
  return low;
}

export const gearRatio: Calculator = {
  id: 'mechanical/M-4019',
  version: '1.0.0',
  title: 'Gear ratio calculator',
  digits: 6,
  fields: [
    { name: 'ratio', label: 'Wanted gear ratio i', start: '3.7', help: 'Speed of the driving gear ÷ speed of the driven gear, from 1 to 10,000. For a step-up drive enter the reciprocal and swap the gears.' },
    { name: 'stages', label: 'Gear stages', choices: [['one', 'One pair of gears'], ['two', 'Two pairs in series']] },
    { name: 'least_teeth', label: 'Least number of teeth', start: '17', help: '17 avoids undercut on standard spur gears in practice.' },
    { name: 'most_teeth', label: 'Largest number of teeth', start: '120' },
    { name: 'teeth_sum', label: 'Sum of teeth z₁ + z₂', optional: true, when: ['stages', 'one'], help: 'For a fixed centre distance: 2·a/m for spur gears.' },
    { name: 'hunting_tooth', label: 'Hunting tooth', more: true, choices: [['no', 'Not needed'], ['yes', 'No common divisor']], help: 'Without a common divisor every tooth meets every tooth of the other gear, which spreads the wear.' },
    { name: 'tolerance', label: 'Warn above a deviation of', quantity: 'percentage', units: ['percent'], start: '1', more: true },
  ],
  results: [
    { name: 'teeth_1', label: 'Driving gear, teeth z₁', main: true },
    { name: 'teeth_2', label: 'Driven gear, teeth z₂', main: true },
    { name: 'teeth_3', label: 'Second stage, driving gear z₃', main: true },
    { name: 'teeth_4', label: 'Second stage, driven gear z₄', main: true },
    { name: 'ratio_result', label: 'Ratio of these gears', main: true },
    { name: 'deviation', label: 'Deviation from the wanted ratio', quantity: 'percentage', metric: 'percent', us: 'percent', floor: 1e-9 },
    { name: 'ratio_first_stage', label: 'Ratio of the first stage' },
    { name: 'teeth_total', label: 'Sum of all teeth' },
  ],
  run(v): Outcome {
    const target = v.ratio as number, tolerance = v.tolerance as number, two = v.stages === 'two';
    const low = whole(v.least_teeth as number, 'The least number of teeth', 1);
    const high = whole(v.most_teeth as number, 'The largest number of teeth', low);
    let total = v.teeth_sum as number | null;
    if (total !== null) {
      if (two) throw new InputError('conflicting_inputs', 'A sum of teeth is only used for one pair of gears.');
      total = whole(total, 'The sum of teeth', 2 * low);
    }
    const pairs = pairsOf(low, high, total, v.hunting_tooth === 'yes');
    if (!pairs.length) throw new InputError('out_of_scope', 'No pair of gears meets the limits on the numbers of teeth. Widen them or change the sum of teeth.');
    let best: { error: number; sum: number; ratio: number; teeth: number[] } | null = null;
    const offer = (ratio: number, teeth: number[]) => {
      const error = Number((Math.abs(ratio - target) / target).toFixed(12));
      const sum = teeth.reduce((a, b) => a + b, 0);
      if (!best || error < best.error || (error === best.error && sum < best.sum)) best = { error, sum, ratio, teeth };
    };
    if (!two) for (const [ratio, ...teeth] of pairs) offer(ratio, teeth);
    else {
      for (const [ratio, z1, z2] of pairs) {
        const at = firstAtLeast(pairs, (target / ratio) * (1 - 1e-13));
        for (const [second, z3, z4] of pairs.slice(Math.max(at - 1, 0), at + 1)) if (second <= ratio) offer((z2 * z4) / (z1 * z3), [z1, z2, z3, z4]);
      }
    }
    const { ratio, teeth, sum } = best!;
    const deviation = 100 * (ratio / target - 1);
    const warnings: Outcome['warnings'] = [];
    if (Math.abs(deviation) > tolerance) warnings.push({ code: 'ratio_out_of_tolerance', message: `The closest ratio is ${Number(ratio.toPrecision(6))}, outside ±${tolerance} % of the wanted one. Allow more teeth or another stage.` });
    return {
      results: {
        ratio_result: ratio, deviation, teeth_1: teeth[0], teeth_2: teeth[1], teeth_total: sum,
        ...(two && { teeth_3: teeth[2], teeth_4: teeth[3], ratio_first_stage: teeth[1] / teeth[0] }),
      },
      warnings,
    };
  },
};

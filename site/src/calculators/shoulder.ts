// Stress concentration at a shaft shoulder fillet: a copy of mechanical/M-1201
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/machine/m1201_shoulder_fillet.py and _notch.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

const RADII = [0.01, 0.015, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5]; // r/d
const DEPTHS = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1]; // (D − d)/(2·d)
/** Finite element results: one row per r/d, one column per depth. */
const FACTORS = {
  tension: [
    [1.8087, 2.1311, 2.7359, 3.3542, 4.0756, 5.0434, 5.583, 5.8739],
    [1.6618, 1.9215, 2.4135, 2.9138, 3.5015, 4.276, 4.7046, 4.9427],
    [1.5722, 1.7994, 2.2235, 2.6466, 3.1539, 3.8143, 4.177, 4.3724],
    [1.4638, 1.6481, 1.9902, 2.3302, 2.7371, 3.2572, 3.5446, 3.6915],
    [1.3557, 1.5013, 1.7533, 2.0124, 2.3118, 2.6959, 2.8995, 3.0005],
    [1.2894, 1.4, 1.6102, 1.8163, 2.048, 2.334, 2.4809, 2.5521],
    [1.2484, 1.3453, 1.5192, 1.6935, 1.8823, 2.1174, 2.2312, 2.2857],
    [1.1998, 1.2802, 1.4177, 1.5474, 1.6938, 1.8597, 1.9361, 1.964],
    [1.1719, 1.2416, 1.355, 1.4654, 1.5768, 1.703, 1.7565, 1.7725],
    [1.1371, 1.1867, 1.2838, 1.3637, 1.445, 1.5265, 1.5456, 1.5543],
    [1.1025, 1.1399, 1.2074, 1.2613, 1.3109, 1.3491, 1.3504, 1.3437],
  ],
  bending: [
    [1.7943, 2.1004, 2.6475, 3.164, 3.6961, 4.2436, 4.4332, 4.4897],
    [1.6484, 1.8928, 2.3334, 2.745, 3.1685, 3.5969, 3.7439, 3.7861],
    [1.5595, 1.7726, 2.1494, 2.4928, 2.853, 3.2099, 3.3274, 3.3641],
    [1.4521, 1.6225, 1.9223, 2.1944, 2.4741, 2.7415, 2.8299, 2.8575],
    [1.3444, 1.4782, 1.6937, 1.8925, 2.09, 2.2753, 2.3294, 2.3452],
    [1.2787, 1.3779, 1.5544, 1.7086, 1.8531, 1.9798, 2.0119, 2.0215],
    [1.2381, 1.3241, 1.4671, 1.5939, 1.7064, 1.8004, 1.8241, 1.8333],
    [1.1896, 1.2603, 1.3697, 1.4578, 1.5393, 1.5975, 1.6069, 1.6104],
    [1.162, 1.2225, 1.3093, 1.382, 1.4395, 1.48, 1.4819, 1.4811],
    [1.1276, 1.1682, 1.2418, 1.2887, 1.3261, 1.3406, 1.3412, 1.3423],
    [1.0938, 1.1225, 1.1699, 1.1984, 1.2152, 1.2166, 1.2156, 1.2144],
  ],
  torsion: [
    [1.3958, 1.5507, 1.8336, 2.0969, 2.356, 2.589, 2.6561, 2.672],
    [1.3198, 1.4431, 1.6669, 1.8767, 2.087, 2.2786, 2.3345, 2.3477],
    [1.2749, 1.3801, 1.5676, 1.7445, 1.9223, 2.0872, 2.135, 2.1462],
    [1.2216, 1.3044, 1.4521, 1.588, 1.725, 1.8534, 1.8915, 1.9003],
    [1.1682, 1.2307, 1.3372, 1.4327, 1.5275, 1.6159, 1.6416, 1.6478],
    [1.1352, 1.1836, 1.2653, 1.3368, 1.405, 1.4666, 1.4848, 1.489],
    [1.1153, 1.1564, 1.2233, 1.2803, 1.3331, 1.3796, 1.393, 1.3959],
    [1.0935, 1.1234, 1.1739, 1.2148, 1.251, 1.2799, 1.2881, 1.2897],
    [1.0797, 1.104, 1.1452, 1.1767, 1.2034, 1.2233, 1.2284, 1.2297],
    [1.0626, 1.0821, 1.1107, 1.1322, 1.1501, 1.1607, 1.1633, 1.1635],
    [1.0439, 1.0589, 1.0785, 1.0903, 1.0984, 1.1028, 1.1039, 1.104],
  ],
};

/** Natural cubic spline through the points. */
function spline(x: number[], y: number[], at: number): number {
  const n = x.length;
  const h = x.slice(1).map((v, i) => v - x[i]);
  const slope = h.map((v, i) => (y[i + 1] - y[i]) / v);
  const upper = Array<number>(n).fill(0), right = Array<number>(n).fill(0), second = Array<number>(n).fill(0);
  for (let i = 1; i < n - 1; i += 1) {
    const pivot = 2 * (h[i - 1] + h[i]) - h[i - 1] * upper[i - 1];
    upper[i] = h[i] / pivot;
    right[i] = (6 * (slope[i] - slope[i - 1]) - h[i - 1] * right[i - 1]) / pivot;
  }
  for (let i = n - 2; i > 0; i -= 1) second[i] = right[i] - upper[i] * second[i + 1];
  let k = 0;
  while (k < n - 2 && at > x[k + 1]) k += 1;
  const a = x[k + 1] - at, b = at - x[k];
  return (second[k] * a ** 3 + second[k + 1] * b ** 3) / (6 * h[k]) + (y[k] / h[k] - (second[k] * h[k]) / 6) * a + (y[k + 1] / h[k] - (second[k + 1] * h[k]) / 6) * b;
}
function factor(load: keyof typeof FACTORS, radius: number, depth: number): number {
  const across = DEPTHS.map(Math.log);
  const column = FACTORS[load].map((row) => spline(across, row.map((k) => Math.log(k - 1)), Math.log(depth)));
  return 1 + Math.exp(spline(RADII.map(Math.log), column, Math.log(radius)));
}

const mm = { quantity: 'length', units: ['mm', 'inch'] } as { quantity: 'length'; units: string[] };
const moment = { quantity: 'torque', units: ['N*m', 'lbf*ft', 'lbf*inch'], optional: true } as { quantity: 'torque'; units: string[]; optional: true };
const stress = { quantity: 'stress', metric: 'MPa', us: 'psi' } as const;
const n = (x: number) => String(Number(x.toPrecision(4)));

export const shoulder: Calculator = {
  id: 'mechanical/M-1201',
  version: '1.0.0',
  title: 'Stress concentration factor calculator',
  digits: 4,
  fields: [
    { name: 'small_diameter', label: 'Small diameter d', ...mm, start: '50' },
    { name: 'large_diameter', label: 'Large diameter D', ...mm, start: '70' },
    { name: 'notch_radius', label: 'Fillet radius r', ...mm, start: '4' },
    { name: 'bending_moment', label: 'Bending moment M', ...moment, start: '400' },
    { name: 'torque', label: 'Torque T', ...moment, start: '600' },
    { name: 'axial_force', label: 'Axial force F', quantity: 'load', units: ['kN', 'lbf', 'kip'], optional: true, sign: true, help: 'Negative for a push.' },
    { name: 'yield_strength', label: 'Yield strength', quantity: 'stress', units: ['MPa', 'ksi', 'psi'], optional: true },
  ],
  results: [
    { name: 'bending_factor', label: 'Factor for bending K_b', main: true },
    { name: 'torsion_factor', label: 'Factor for torsion K_ts', main: true },
    { name: 'tension_factor', label: 'Factor for tension K_t', main: true },
    { name: 'bending_stress', label: 'Bending stress in the small diameter', ...stress },
    { name: 'bending_peak', label: 'Highest bending stress in the fillet', ...stress },
    { name: 'torsion_stress', label: 'Shear stress in the small diameter', ...stress },
    { name: 'torsion_peak', label: 'Highest shear stress in the fillet', ...stress },
    { name: 'tension_stress', label: 'Axial stress in the small diameter', ...stress },
    { name: 'tension_peak', label: 'Highest axial stress in the fillet', ...stress },
    { name: 'equivalent_peak', label: 'Highest equivalent stress (von Mises)', ...stress },
    { name: 'yield_safety', label: 'Yield strength ÷ highest stress' },
    { name: 'radius_ratio', label: 'r/d' },
    { name: 'diameter_ratio', label: 'D/d' },
  ],
  run(v): Outcome {
    const d = v.small_diameter as number, big = v.large_diameter as number, r = v.notch_radius as number;
    if (big <= d) throw new InputError('invalid_value', 'The large diameter has to be larger than the small one.');
    const slack = 1e-9, last = RADII[RADII.length - 1], deepest = DEPTHS[DEPTHS.length - 1];
    let radius = r / d, depth = (big - d) / (2 * d);
    if (radius < RADII[0] * (1 - slack) || radius > last * (1 + slack)) throw new InputError('out_of_scope', `r/d is ${n(radius)}. The results cover ${RADII[0]} to ${last}.`);
    if (depth < DEPTHS[0] * (1 - slack)) throw new InputError('out_of_scope', `D/d is ${n(big / d)}. The results start at ${1 + 2 * DEPTHS[0]}: a smaller step is like roughness.`);
    const warnings: Outcome['warnings'] = [];
    if (depth > deepest * (1 + slack)) warnings.push({ code: 'deep_notch', message: `D/d is ${n(big / d)}. The factors for D/d = 3 are used. They hardly change beyond that.` });
    radius = Math.min(Math.max(radius, RADII[0]), last);
    depth = Math.min(Math.max(depth, DEPTHS[0]), deepest);
    const [pull, bend, twist] = [factor('tension', radius, depth), factor('bending', radius, depth), factor('torsion', radius, depth)];
    const results: Record<string, number> = { tension_factor: pull, bending_factor: bend, torsion_factor: twist, radius_ratio: r / d, diameter_ratio: big / d };
    let direct = 0, shear = 0;
    if (v.axial_force !== null) {
      results.tension_stress = (4e3 * (v.axial_force as number)) / (Math.PI * d ** 2);
      results.tension_peak = pull * results.tension_stress;
      direct += Math.abs(results.tension_peak);
    }
    if (v.bending_moment !== null) {
      results.bending_stress = (32e3 * (v.bending_moment as number)) / (Math.PI * d ** 3);
      results.bending_peak = bend * results.bending_stress;
      direct += results.bending_peak;
    }
    if (v.torque !== null) {
      results.torsion_stress = (16e3 * (v.torque as number)) / (Math.PI * d ** 3);
      results.torsion_peak = twist * results.torsion_stress;
      shear = results.torsion_peak;
    }
    const peak = Math.sqrt(direct ** 2 + 3 * shear ** 2);
    if (peak > 0) {
      results.equivalent_peak = peak;
      if (v.yield_strength !== null) {
        results.yield_safety = (v.yield_strength as number) / peak;
        if (peak > (v.yield_strength as number)) warnings.push({ code: 'yields_at_notch', message: 'The highest stress is above the yield strength. Under steady load a tough material yields a little at the fillet and carries on. Under changing load, check the fatigue strength.' });
      }
    }
    return { results, warnings };
  },
};

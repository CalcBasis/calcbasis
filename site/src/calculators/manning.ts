// Gravity flow in a circular pipe: a copy of mechanical/P-308
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p308_manning.py).
import type { Calculator, Outcome } from './types.ts';

const MAX_FLOW_DEPTH = 0.938;
const flow = { quantity: 'volume_flow', metric: 'L/s', us: 'gal/min' } as const;

/** Flow in m³/s, velocity in m/s, area in m² and hydraulic radius in m; d in m. */
function manningFlow(d: number, ratio: number, n: number, slope: number) {
  const theta = 2 * Math.acos(1 - 2 * ratio);
  const area = (d ** 2 / 8) * (theta - Math.sin(theta)), radius = area / ((d * theta) / 2);
  const velocity = (radius ** (2 / 3) * Math.sqrt(slope)) / n;
  return { flow: velocity * area, velocity, area, radius };
}

export const manning: Calculator = {
  id: 'mechanical/P-308',
  version: '1.0.0',
  title: 'Manning equation calculator for pipes',
  digits: 4,
  fields: [
    { name: 'inside_diameter', label: 'Inside diameter d', quantity: 'length', units: ['mm', 'inch', 'm', 'ft'], start: '300' },
    { name: 'slope', label: 'Slope S', quantity: 'fraction', units: ['percent', '1'], start: '1', help: '1 % is a fall of 1 m in 100 m, about 1/8 inch per foot.' },
    { name: 'manning_n', label: 'Manning roughness n', start: '0.013', help: '0.013 is common for concrete pipe. See the table below.' },
    { name: 'depth_ratio', label: 'Depth of flow ÷ diameter y/d', quantity: 'fraction', units: ['percent', '1'], start: '100', help: '100 % for a full pipe, 50 % for a half-full one.' },
  ],
  results: [
    { name: 'volumetric_flow', label: 'Flow Q', ...flow, main: true },
    { name: 'velocity', label: 'Velocity v', quantity: 'velocity', metric: 'm/s', us: 'ft/s', main: true },
    { name: 'full_pipe_flow', label: 'Flow of the full pipe', ...flow },
    { name: 'flow_ratio', label: 'Flow ÷ flow of the full pipe' },
    { name: 'velocity_ratio', label: 'Velocity ÷ velocity in the full pipe' },
    { name: 'flow_area', label: 'Flow area A', quantity: 'flow_area', metric: 'm**2', us: 'ft**2' },
    { name: 'hydraulic_radius', label: 'Hydraulic radius R', quantity: 'length', metric: 'mm', us: 'inch' },
  ],
  run(v): Outcome {
    const { inside_diameter, slope, manning_n: n, depth_ratio: ratio } = v as Record<string, number>;
    const d = inside_diameter * 1e-3;
    const now = manningFlow(d, ratio, n, slope), full = manningFlow(d, 1, n, slope);
    const warnings: Outcome['warnings'] = [];
    if (ratio > MAX_FLOW_DEPTH && ratio < 1) warnings.push({ code: 'above_maximum_flow_depth', message: 'At this depth the formula gives more flow than the full pipe. Above about 94 % the flow is unstable and the pipe can jump to running full. Size the pipe on the full flow.' });
    if (now.velocity < 0.6) warnings.push({ code: 'low_velocity', message: `The velocity of ${now.velocity.toFixed(2)} m/s is below about 0.6 m/s (2 ft/s), the usual least value for drains that carry solids to clean themselves.` });
    return {
      results: {
        volumetric_flow: now.flow * 3600, velocity: now.velocity, flow_area: now.area, hydraulic_radius: now.radius * 1e3,
        full_pipe_flow: full.flow * 3600, flow_ratio: now.flow / full.flow, velocity_ratio: now.velocity / full.velocity,
      },
      warnings,
    };
  },
};

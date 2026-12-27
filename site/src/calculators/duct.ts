// Air duct size by equal friction: a copy of mechanical/Q-6105
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/rotating/q6105_duct_equal_friction.py).
import { colebrook } from './friction.ts';
import { InputError, type Calculator, type Outcome } from './types.ts';
import { format } from './units.ts';

export const duct: Calculator = {
  id: 'mechanical/Q-6105',
  version: '1.0.0',
  title: 'Duct size calculator',
  digits: 4,
  modesLabel: 'Shape of the duct',
  modes: [
    { key: 'round', label: 'Round', fields: [] },
    { key: 'rectangular', label: 'Rectangular, height given', fields: ['height'] },
  ],
  fields: [
    { name: 'flow', label: 'Air flow', quantity: 'volume_flow', units: ['m**3/h', 'ft**3/min', 'L/s', 'm**3/s'], start: '1000' },
    { name: 'height', label: 'Height of the duct', quantity: 'length', units: ['mm', 'inch'], start: '200' },
    { name: 'friction_rate', label: 'Friction rate', quantity: 'pressure_gradient', units: ['Pa/m', 'inH2O/hft'], start: '1', help: 'Friction loss per length that you design for.' },
    { name: 'roughness', label: 'Wall roughness', quantity: 'length', units: ['mm', 'inch'], start: '0.09', help: 'The ASHRAE friction chart is drawn for 0.0003 ft, about 0.09 mm, for galvanized steel.' },
    { name: 'largest_velocity', label: 'Highest velocity', quantity: 'velocity', units: ['m/s', 'ft/min'], optional: true, help: 'The duct is made larger if the friction rate alone would give a higher velocity.' },
    { name: 'length', label: 'Length of the duct', quantity: 'distance', units: ['m', 'ft'], optional: true, more: true, help: 'For the friction loss over the length.' },
    { name: 'density', label: 'Density of the air', quantity: 'density', units: ['kg/m**3', 'lb/ft**3'], start: '1.2', more: true },
    { name: 'viscosity', label: 'Dynamic viscosity of the air', quantity: 'dynamic_viscosity', units: ['mPa*s', 'Pa*s', 'lb/(ft*s)'], start: '0.0181', more: true },
  ],
  results: [
    { name: 'diameter', label: 'Diameter', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'width', label: 'Width', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'velocity', label: 'Velocity', quantity: 'velocity', metric: 'm/s', us: 'ft/min', main: true },
    { name: 'friction_result', label: 'Friction rate of this size', quantity: 'pressure_gradient', metric: 'Pa/m', us: 'inH2O/hft' },
    { name: 'loss', label: 'Friction loss over the length', quantity: 'pressure_loss', metric: 'Pa', us: 'inH2O' },
    { name: 'velocity_pressure', label: 'Velocity pressure', quantity: 'pressure_loss', metric: 'Pa', us: 'inH2O' },
    { name: 'hydraulic_diameter', label: 'Hydraulic diameter', quantity: 'length', metric: 'mm', us: 'inch' },
    { name: 'reynolds', label: 'Reynolds number' },
    { name: 'friction_factor', label: 'Darcy friction factor' },
  ],
  run(v): Outcome {
    const q = (v.flow as number) / 3600, rho = v.density as number, mu = (v.viscosity as number) / 1000;
    const rough = (v.roughness as number) / 1000, rate = v.friction_rate as number;
    const height = v.height === null ? null : (v.height as number) / 1000;
    const state = (size: number) => {
      const area = height === null ? (Math.PI / 4) * size ** 2 : size * height;
      const hydraulic = height === null ? size : (2 * size * height) / (size + height);
      const u = q / area;
      const re = (rho * u * hydraulic) / mu;
      const f = re < 2300 ? 64 / re : colebrook(re, Math.min(rough / hydraulic, 0.05));
      return { u, hydraulic, re, f, loss: (f / hydraulic) * 0.5 * rho * u * u };
    };
    let low = 1e-3, high = 100;
    if (state(high).loss > rate || state(low).loss < rate) throw new InputError('out_of_scope', 'No size between 1 mm and 100 m gives this friction loss. Check the flow, the friction rate and the height.');
    for (let i = 0; i < 200; i++) {
      const middle = Math.sqrt(low * high);
      if (state(middle).loss > rate) low = middle; else high = middle;
      if (high / low - 1 < 1e-13) break;
    }
    const warnings: Outcome['warnings'] = [];
    const limit = v.largest_velocity as number | null;
    let size = high;
    if (limit !== null && state(size).u > limit) {
      size = height === null ? Math.sqrt((4 * q) / (Math.PI * limit)) : q / (limit * height);
      warnings.push({ code: 'velocity_decides', message: `The friction rate alone would give ${format(state(high).u, 3)} m/s (${format(state(high).u / 0.00508, 3)} ft/min), so the highest velocity decides the size.` });
    }
    const { u, hydraulic, re, f, loss } = state(size);
    if (rough / hydraulic > 0.05) throw new InputError('out_of_scope', 'The wall is rougher than 5 % of the duct. Check the roughness.');
    if (re < 4000) warnings.push({ code: 'not_turbulent', message: 'The flow is laminar or in between, where the friction is uncertain.' });
    const results: Record<string, number> = { velocity: u, friction_result: loss, velocity_pressure: 0.5 * rho * u * u, hydraulic_diameter: 1000 * hydraulic, reynolds: re, friction_factor: f };
    if (height === null) results.diameter = 1000 * size;
    else {
      results.width = 1000 * size;
      if (Math.max(size / height, height / size) > 4) warnings.push({ code: 'flat_duct', message: 'The sides differ by more than four times: more sheet, more noise and more friction.' });
    }
    if (v.length !== null) results.loss = loss * (v.length as number);
    return { results, warnings };
  },
};

// Reynolds number in a pipe: a copy of mechanical/P-301
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p301_reynolds_number.py).
import { InputError, type Calculator, type Outcome } from './types.ts';
import { RE_LAMINAR, RE_TURBULENT } from './friction.ts';

export const reynolds: Calculator = {
  id: 'mechanical/P-301',
  version: '1.0.0',
  title: 'Reynolds number calculator',
  digits: 5,
  modes: [
    { key: 'dynamic', label: 'Density and dynamic viscosity', fields: ['density', 'dynamic_viscosity'] },
    { key: 'kinematic', label: 'Kinematic viscosity', fields: ['kinematic_viscosity'] },
  ],
  fields: [
    { name: 'velocity', label: 'Mean velocity v', quantity: 'velocity', units: ['m/s', 'ft/s'], start: '2' },
    { name: 'inside_diameter', label: 'Inside diameter d', quantity: 'length', units: ['mm', 'inch', 'm', 'ft'], start: '100' },
    { name: 'density', label: 'Density ρ', quantity: 'density', units: ['kg/m**3', 'lb/ft**3'], start: '998.2', help: 'The start values are for water at 20 °C.' },
    { name: 'dynamic_viscosity', label: 'Dynamic viscosity μ', quantity: 'dynamic_viscosity', units: ['mPa*s', 'Pa*s', 'lb/(ft*s)'], start: '1.002' },
    { name: 'kinematic_viscosity', label: 'Kinematic viscosity ν', quantity: 'kinematic_viscosity', units: ['mm**2/s', 'm**2/s', 'ft**2/s'], start: '1.004', help: 'The start value is for water at 20 °C.' },
  ],
  results: [
    { name: 'reynolds_number', label: 'Reynolds number Re', main: true },
    { name: 'regime', label: 'Flow regime', names: { 1: 'Laminar', 2: 'Critical zone', 3: 'Turbulent' }, main: true },
    { name: 'kinematic_viscosity_used', label: 'Kinematic viscosity used', quantity: 'kinematic_viscosity', metric: 'mm**2/s', us: 'ft**2/s' },
  ],
  run(v): Outcome {
    const [velocity, d, rho, mu, given] = [v.velocity, v.inside_diameter, v.density, v.dynamic_viscosity, v.kinematic_viscosity] as (number | null)[];
    if (given !== null && mu !== null) throw new InputError('invalid_value', 'Give the dynamic viscosity with the density, or the kinematic viscosity, not both.');
    if (given === null && (mu === null || rho === null)) throw new InputError('missing_input', 'Enter the density and the dynamic viscosity, or the kinematic viscosity.');
    const nu = given === null ? (mu! * 1e-3) / rho! : given * 1e-6; // m²/s
    const re = (velocity! * d! * 1e-3) / nu;
    const regime = re < RE_LAMINAR ? 1 : re <= RE_TURBULENT ? 2 : 3;
    return {
      results: { reynolds_number: re, regime, kinematic_viscosity_used: nu * 1e6 },
      warnings: regime === 2 ? [{ code: 'critical_zone', message: 'Between 2000 and 4000 the flow may be laminar or turbulent, and friction losses cannot be predicted reliably.' }] : [],
    };
  },
};

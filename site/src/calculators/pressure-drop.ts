// Friction pressure drop in a straight pipe: a copy of mechanical/P-304
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p304_darcy_weisbach.py).
import { frictionFactor, METHODS } from './friction.ts';
import type { Calculator, Outcome } from './types.ts';

const G = 9.80665;

export const pressureDrop: Calculator = {
  id: 'mechanical/P-304',
  version: '1.0.0',
  title: 'Pipe pressure drop calculator',
  digits: 5,
  fields: [
    { name: 'volumetric_flow', label: 'Flow Q', quantity: 'volume_flow', units: ['m**3/h', 'L/s', 'gal/min', 'ft**3/s'], start: '50' },
    { name: 'inside_diameter', label: 'Inside diameter d', quantity: 'length', units: ['mm', 'inch'], start: '102.26', help: 'The start value is NPS 4 (DN 100) schedule 40.' },
    { name: 'length', label: 'Pipe length L', quantity: 'distance', units: ['m', 'ft'], start: '100' },
    { name: 'density', label: 'Density ρ', quantity: 'density', units: ['kg/m**3', 'lb/ft**3'], start: '998.2', help: 'The start values are for water at 20 °C.' },
    { name: 'dynamic_viscosity', label: 'Dynamic viscosity μ', quantity: 'dynamic_viscosity', units: ['mPa*s', 'Pa*s', 'lb/(ft*s)'], start: '1.002' },
    { name: 'roughness', label: 'Wall roughness ε', quantity: 'length', units: ['mm', 'inch'], start: '0.046', help: '0.046 mm (0.0018 in) for new commercial steel, 0 for a smooth pipe.' },
    { name: 'method', label: 'Formula for turbulent flow', choices: METHODS, more: true },
  ],
  results: [
    { name: 'pressure_drop', label: 'Pressure drop Δp', quantity: 'pressure', metric: 'kPa', us: 'psi', main: true },
    { name: 'head_loss', label: 'Head loss h_f', quantity: 'distance', metric: 'm', us: 'ft', main: true },
    { name: 'velocity', label: 'Velocity v', quantity: 'velocity', metric: 'm/s', us: 'ft/s', main: true },
    { name: 'pressure_gradient', label: 'Pressure drop per length', quantity: 'pressure_gradient', metric: 'Pa/m', us: 'psi/hft' },
    { name: 'reynolds_number', label: 'Reynolds number Re' },
    { name: 'friction_factor', label: 'Darcy friction factor f' },
    { name: 'relative_roughness', label: 'Relative roughness ε/d' },
    { name: 'dynamic_pressure', label: 'Dynamic pressure ρ·v²/2', quantity: 'pressure_loss', metric: 'Pa', us: 'psi' },
  ],
  run(v): Outcome {
    const n = v as Record<string, number>;
    const warnings: Outcome['warnings'] = [];
    const d = n.inside_diameter * 1e-3, rho = n.density;
    const velocity = n.volumetric_flow / 3600 / ((Math.PI / 4) * d ** 2);
    const re = (rho * velocity * d) / (n.dynamic_viscosity * 1e-3), rr = n.roughness / n.inside_diameter;
    const f = frictionFactor(re, rr, v.method as string, warnings);
    if (rr > 0.05) warnings.push({ code: 'beyond_moody_chart', message: `The relative roughness ε/d is ${Number(rr.toPrecision(3))}, above 0.05, where the Moody chart ends. The friction factor is an extrapolation.` });
    const dynamic = 0.5 * rho * velocity ** 2;
    const drop = ((f * n.length) / d) * dynamic;
    return {
      results: {
        pressure_drop: drop * 1e-3, head_loss: drop / (rho * G), velocity, pressure_gradient: drop / n.length,
        reynolds_number: re, friction_factor: f, relative_roughness: rr, dynamic_pressure: dynamic,
      },
      warnings,
    };
  },
};

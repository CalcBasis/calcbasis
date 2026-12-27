// Thermal expansion of a pipe run: a copy of mechanical/P-601
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p601_thermal_expansion.py).
import type { Calculator, Outcome } from './types.ts';

export const expansion: Calculator = {
  id: 'mechanical/P-601',
  version: '1.0.0',
  title: 'Pipe thermal expansion calculator',
  digits: 4,
  fields: [
    { name: 'length', label: 'Pipe length L', quantity: 'distance', units: ['m', 'ft'], start: '30' },
    { name: 'mean_expansion_coefficient', label: 'Mean expansion coefficient α', quantity: 'expansion_coefficient', units: ['um/(m*K)', 'uinch/(inch*delta_degF)', '1/K'], start: '12', help: 'About 12 × 10⁻⁶/K for carbon steel and 17 × 10⁻⁶/K for stainless steel. See the table below.' },
    { name: 'operating_temperature', label: 'Operating temperature', quantity: 'temperature', units: ['degC', 'degF'], start: '120', sign: true },
    { name: 'installation_temperature', label: 'Installation temperature', quantity: 'temperature', units: ['degC', 'degF'], start: '20', sign: true },
  ],
  results: [
    { name: 'expansion', label: 'Change of length ΔL', quantity: 'length', metric: 'mm', us: 'inch', main: true },
    { name: 'unit_expansion', label: 'Change per length', quantity: 'unit_expansion', metric: 'mm/m', us: 'inch/hft', main: true },
    { name: 'temperature_change', label: 'Temperature change ΔT', quantity: 'temperature_change', metric: 'delta_degC', us: 'delta_degF' },
  ],
  run(v): Outcome {
    const n = v as Record<string, number>;
    const change = n.operating_temperature - n.installation_temperature;
    const strain = n.mean_expansion_coefficient * change;
    return { results: { expansion: strain * n.length * 1e3, unit_expansion: strain * 1e3, temperature_change: change }, warnings: [] };
  },
};

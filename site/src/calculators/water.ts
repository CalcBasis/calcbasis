// Properties of liquid water from 0 to 150 °C: a copy of mechanical/P-122
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p122_water_properties.py).
import type { Calculator, Outcome } from './types.ts';

const MU_20 = 1.002; // mPa·s
const ATM = 101.325; // kPa
// IAPWS-IF97 region 4, coefficients n1..n10
const IF97 = [0.11670521452767e4, -0.72421316703206e6, -0.17073846940092e2, 0.1202082470247e5, -0.32325550322333e7, 0.1491510861353e2, -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849, 0.65017534844798e3];

/** Kell (1975), kg/m³ at 1 atm; t in °C. */
const density = (t: number) => (999.83952 + t * (16.945176 + t * (-7.9870401e-3 + t * (-46.170461e-6 + t * (105.56302e-9 + t * -280.54253e-12))))) / (1 + 16.87985e-3 * t);
/** Kestin, Sokolov and Wakeham (1978), mPa·s; t in °C. */
const viscosity = (t: number) => {
  const x = 20 - t;
  return MU_20 * 10 ** ((x / (t + 96)) * (1.2378 + x * (-1.303e-3 + x * (3.06e-6 + x * 2.55e-8))));
};
/** IAPWS-IF97 saturation pressure, kPa; t in °C. */
const vapourPressure = (t: number) => {
  const n = IF97, kelvin = t + 273.15;
  const theta = kelvin + n[8] / (kelvin - n[9]);
  const a = theta ** 2 + n[0] * theta + n[1], b = n[2] * theta ** 2 + n[3] * theta + n[4], c = n[5] * theta ** 2 + n[6] * theta + n[7];
  return ((2 * c) / (-b + Math.sqrt(b ** 2 - 4 * a * c))) ** 4 * 1000;
};

export const water: Calculator = {
  id: 'mechanical/P-122',
  version: '1.0.0',
  title: 'Water viscosity and density calculator',
  digits: 5,
  fields: [{ name: 'temperature', label: 'Water temperature t', quantity: 'temperature', units: ['degC', 'degF', 'K'], start: '20', help: 'From 0 to 150 °C (32 to 302 °F).' }],
  results: [
    { name: 'dynamic_viscosity', label: 'Dynamic viscosity μ', quantity: 'dynamic_viscosity', metric: 'mPa*s', us: 'lbf*s/ft**2', main: true },
    { name: 'kinematic_viscosity', label: 'Kinematic viscosity ν', quantity: 'kinematic_viscosity', metric: 'mm**2/s', us: 'ft**2/s', main: true },
    { name: 'density', label: 'Density ρ', quantity: 'density', metric: 'kg/m**3', us: 'lb/ft**3', main: true },
    { name: 'specific_weight', label: 'Specific weight γ', quantity: 'specific_weight', metric: 'N/m**3', us: 'lbf/ft**3' },
    { name: 'vapour_pressure', label: 'Vapour pressure p_v, absolute', quantity: 'pressure', metric: 'kPa', us: 'psi' },
  ],
  run(v): Outcome {
    const t = v.temperature as number;
    const rho = density(t), mu = viscosity(t), pv = vapourPressure(t);
    const warnings: Outcome['warnings'] = [];
    if (pv > ATM) warnings.push({ code: 'above_boiling_point', message: `The vapour pressure is ${pv.toFixed(1)} kPa, above atmospheric pressure. The water is liquid only if the pressure in the line is higher than that.` });
    return { results: { density: rho, dynamic_viscosity: mu, kinematic_viscosity: (mu / rho) * 1000, vapour_pressure: pv, specific_weight: rho * 9.80665 }, warnings };
  },
};

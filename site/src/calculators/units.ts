// Units of the on-page calculators, by the engine's own unit names. The first unit of a quantity is the engine's unit
// for it. check-calculators.mjs compares every conversion with the engine.
type Scale = { label: string; factor: number; offset?: number };

const LB = 0.45359237; // kg
const INCH = 25.4; // mm
const PSI = (LB * 9.80665) / 0.0254 ** 2 / 1000; // kPa
const BTU = 1.055056; // kJ
const LBF = LB * 9.80665; // N
const GALLON = 3.785411784; // L
const INH2O = 249.08891; // Pa

/** value in the engine's unit = value · factor + offset */
export const UNITS = {
  pressure: { kPa: { label: 'kPa', factor: 1 }, bar: { label: 'bar', factor: 100 }, MPa: { label: 'MPa', factor: 1000 }, psi: { label: 'psi', factor: PSI }, atm: { label: 'atm', factor: 101.325 } },
  temperature: { degC: { label: '°C', factor: 1 }, degF: { label: '°F', factor: 5 / 9, offset: -160 / 9 }, K: { label: 'K', factor: 1, offset: -273.15 } },
  temperature_difference: { K: { label: 'K', factor: 1 }, delta_degF: { label: '°F', factor: 5 / 9 } },
  specific_volume: { 'm**3/kg': { label: 'm³/kg', factor: 1 }, 'ft**3/lb': { label: 'ft³/lb', factor: 0.3048 ** 3 / LB } },
  density: { 'kg/m**3': { label: 'kg/m³', factor: 1 }, 'lb/ft**3': { label: 'lb/ft³', factor: LB / 0.3048 ** 3 } },
  enthalpy: { 'kJ/kg': { label: 'kJ/kg', factor: 1 }, 'Btu/lb': { label: 'Btu/lb', factor: BTU / LB } },
  entropy: { 'kJ/(kg*K)': { label: 'kJ/(kg·K)', factor: 1 }, 'Btu/(lb*delta_degF)': { label: 'Btu/(lb·°F)', factor: (BTU / LB) * 1.8 } },
  velocity: { 'm/s': { label: 'm/s', factor: 1 }, 'ft/s': { label: 'ft/s', factor: 0.3048 }, 'ft/min': { label: 'ft/min', factor: 0.3048 / 60 } },
  length: { mm: { label: 'mm', factor: 1 }, inch: { label: 'in', factor: INCH }, m: { label: 'm', factor: 1000 }, ft: { label: 'ft', factor: 304.8 } },
  dynamic_viscosity: { 'mPa*s': { label: 'mPa·s (cP)', factor: 1 }, 'Pa*s': { label: 'Pa·s', factor: 1000 }, 'lb/(ft*s)': { label: 'lb/(ft·s)', factor: (LB / 0.3048) * 1000 }, 'lbf*s/ft**2': { label: 'lbf·s/ft²', factor: (LBF / 0.3048 ** 2) * 1000 } },
  kinematic_viscosity: { 'mm**2/s': { label: 'mm²/s (cSt)', factor: 1 }, 'm**2/s': { label: 'm²/s', factor: 1e6 }, 'ft**2/s': { label: 'ft²/s', factor: 304.8 ** 2 } },
  distance: { m: { label: 'm', factor: 1 }, ft: { label: 'ft', factor: 0.3048 } },
  area: { 'mm**2': { label: 'mm²', factor: 1 }, 'inch**2': { label: 'in²', factor: INCH ** 2 } },
  mass_per_length: { 'kg/m': { label: 'kg/m', factor: 1 }, 'lb/ft': { label: 'lb/ft', factor: LB / 0.3048 } },
  volume_flow: { 'm**3/h': { label: 'm³/h', factor: 1 }, 'ft**3/min': { label: 'cfm', factor: 0.3048 ** 3 * 60 }, 'L/s': { label: 'L/s', factor: 3.6 }, 'm**3/s': { label: 'm³/s', factor: 3600 }, 'gal/min': { label: 'gpm', factor: GALLON * 0.06 }, 'ft**3/s': { label: 'cfs', factor: 0.3048 ** 3 * 3600 } },
  pressure_loss: { Pa: { label: 'Pa', factor: 1 }, inH2O: { label: 'in. w.g.', factor: INH2O }, psi: { label: 'psi', factor: PSI * 1000 } },
  pressure_gradient: { 'Pa/m': { label: 'Pa/m', factor: 1 }, 'inH2O/hft': { label: 'in. w.g./100 ft', factor: INH2O / 30.48 }, 'psi/hft': { label: 'psi/100 ft', factor: (PSI * 1000) / 30.48 } },
  cutting_speed: { 'm/min': { label: 'm/min', factor: 1 }, 'ft/min': { label: 'ft/min (SFM)', factor: 0.3048 } },
  rotation: { rpm: { label: 'rpm', factor: 1 } },
  time: { s: { label: 's', factor: 1 } },
  torque: { 'N*m': { label: 'N·m', factor: 1 }, 'lbf*ft': { label: 'lbf·ft', factor: LBF * 0.3048 }, 'lbf*inch': { label: 'lbf·in', factor: LBF * 0.0254 } },
  force: { N: { label: 'N', factor: 1 }, kN: { label: 'kN', factor: 1000 }, lbf: { label: 'lbf', factor: LBF } },
  fraction: { '1': { label: '(as a fraction)', factor: 1 }, percent: { label: '%', factor: 0.01 } },
  humidity_ratio: { '1': { label: 'kg/kg', factor: 1 }, 'g/kg': { label: 'g/kg', factor: 0.001 }, 'grain/lb': { label: 'gr/lb', factor: 1 / 7000 } },
  percentage: { percent: { label: '%', factor: 1 } },
  specific_weight: { 'N/m**3': { label: 'N/m³', factor: 1 }, 'lbf/ft**3': { label: 'lbf/ft³', factor: LBF / 0.3048 ** 3 } },
  load: { kN: { label: 'kN', factor: 1 }, lbf: { label: 'lbf', factor: LBF / 1000 }, kip: { label: 'kip', factor: LBF } },
  line_load: { 'kN/m': { label: 'kN/m', factor: 1 }, 'lbf/ft': { label: 'lbf/ft', factor: LBF / 304.8 }, 'kip/ft': { label: 'kip/ft', factor: LBF / 0.3048 } },
  moment: { 'kN*m': { label: 'kN·m', factor: 1 }, 'kip*ft': { label: 'kip·ft', factor: LBF * 0.3048 } },
  stress: { MPa: { label: 'MPa', factor: 1 }, GPa: { label: 'GPa', factor: 1000 }, psi: { label: 'psi', factor: PSI / 1000 }, ksi: { label: 'ksi', factor: PSI } },
  section_modulus: { 'mm**3': { label: 'mm³', factor: 1 }, 'cm**3': { label: 'cm³', factor: 1e3 }, 'inch**3': { label: 'in³', factor: INCH ** 3 } },
  second_moment: { 'mm**4': { label: 'mm⁴', factor: 1 }, 'cm**4': { label: 'cm⁴', factor: 1e4 }, 'inch**4': { label: 'in⁴', factor: INCH ** 4 } },
  warping_constant: { 'mm**6': { label: 'mm⁶', factor: 1 }, 'cm**6': { label: 'cm⁶', factor: 1e6 }, 'inch**6': { label: 'in⁶', factor: INCH ** 6 } },
  flow_area: { 'm**2': { label: 'm²', factor: 1 }, 'ft**2': { label: 'ft²', factor: 0.3048 ** 2 } },
  power: { kW: { label: 'kW', factor: 1 }, hp: { label: 'hp', factor: (LBF * 0.3048 * 550) / 1000 } },
  spring_rate: { 'N/mm': { label: 'N/mm', factor: 1 }, 'lbf/inch': { label: 'lbf/in', factor: LBF / INCH } },
  energy: { J: { label: 'J', factor: 1 }, 'lbf*inch': { label: 'lbf·in', factor: LBF * 0.0254 } },
  temperature_change: { delta_degC: { label: '°C', factor: 1 }, delta_degF: { label: '°F', factor: 5 / 9 } },
  expansion_coefficient: { '1/K': { label: '1/K', factor: 1 }, 'um/(m*K)': { label: '10⁻⁶/K', factor: 1e-6 }, 'uinch/(inch*delta_degF)': { label: '10⁻⁶/°F', factor: 1.8e-6 } },
  unit_expansion: { 'mm/m': { label: 'mm/m', factor: 1 }, 'inch/hft': { label: 'in/100 ft', factor: INCH / 30.48 } },
  angle: { deg: { label: '°', factor: 1 } },
} satisfies Record<string, Record<string, Scale>>;

export type Quantity = keyof typeof UNITS;

const scale = (quantity: Quantity, unit: string): Scale => {
  const s = (UNITS[quantity] as Record<string, Scale>)[unit];
  if (!s) throw new Error(`no unit ${unit} for ${quantity}`);
  return s;
};
export const toEngine = (value: number, quantity: Quantity, unit: string): number => value * scale(quantity, unit).factor + (scale(quantity, unit).offset ?? 0);
export const fromEngine = (value: number, quantity: Quantity, unit: string): number => (value - (scale(quantity, unit).offset ?? 0)) / scale(quantity, unit).factor;
export const unitLabel = (quantity: Quantity, unit: string): string => scale(quantity, unit).label;

/** A number rounded to a count of significant digits, without zeros at the end; thousands separators from 10,000 up. */
export function format(value: number, digits: number): string {
  if (value === 0) return '0';
  const rounded = Number(value.toPrecision(digits));
  const size = Math.abs(rounded);
  if (size >= 1e10 || size < 1e-4) {
    const [digit, power] = rounded.toExponential().split('e');
    return `${digit.replace('-', '−')} × 10${[...String(Number(power))].map((c) => (c === '-' ? '⁻' : '⁰¹²³⁴⁵⁶⁷⁸⁹'[Number(c)])).join('')}`;
  }
  const decimals = Math.max(0, digits - 1 - Math.floor(Math.log10(size)));
  const text = String(Number(rounded.toFixed(Math.min(decimals, 12))));
  return (size >= 1e4 ? Number(text).toLocaleString('en-US', { maximumFractionDigits: decimals }) : text).replace('-', '−');
}

/** Reads what a person typed: 1200, 1,200, 1.2e3. Returns null for an empty field and NaN for anything else. */
export function readNumber(text: string): number | null {
  const t = text.trim().replace('−', '-');
  if (!t) return null;
  if (/^[-+]?\d{1,3}(,\d{3})+(\.\d*)?$/.test(t)) return Number(t.replace(/,/g, ''));
  return /^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(t) ? Number(t) : NaN;
}

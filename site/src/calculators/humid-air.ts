// State of humid air: a copy of mechanical/D-1001
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/unitops/d1001_humid_air_state.py and _common.py).
import { InputError, oneOf, type Calculator, type Outcome } from './types.ts';
import { format } from './units.ts';

export const ATMOSPHERE = 101.325; // kPa
const R_DRY_AIR = 0.287042; // kJ/(kg·K)
const MOLAR_RATIO = 0.621945; // water over dry air
const T_LOW = -100, T_HIGH = 200;

/** Saturation pressure of water in kPa over ice (up to 0.01 °C) or liquid; t in °C. */
export function vaporPressure(t: number): number {
  const k = t + 273.15;
  const ln = t <= 0.01
    ? -5.6745359e3 / k + 6.3925247 - 9.677843e-3 * k + 6.2215701e-7 * k ** 2 + 2.0747825e-9 * k ** 3 - 9.484024e-13 * k ** 4 + 4.1635019 * Math.log(k)
    : -5.8002206e3 / k + 1.3914993 - 4.8640239e-2 * k + 4.1764768e-5 * k ** 2 - 1.4452093e-8 * k ** 3 + 6.5459673 * Math.log(k);
  return Math.exp(ln) / 1000;
}
/** kg of water per kg of dry air at a partial pressure p of the vapour. */
export const humidityOf = (p: number, pressure: number): number => (p < pressure ? (MOLAR_RATIO * p) / (pressure - p) : Infinity);
export const saturatedHumidity = (t: number, pressure: number): number => humidityOf(vaporPressure(t), pressure);
export const specificVolume = (t: number, w: number, pressure: number): number => (R_DRY_AIR * (t + 273.15) * (1 + 1.607858 * w)) / pressure;

export function humidityAtWetBulb(t: number, wet: number, pressure: number, ice = wet < 0): number {
  const ws = saturatedHumidity(wet, pressure);
  if (ws === Infinity) return ws;
  return ice
    ? ((2830 - 0.24 * wet) * ws - 1.006 * (t - wet)) / (2830 + 1.86 * t - 2.1 * wet)
    : ((2501 - 2.326 * wet) * ws - 1.006 * (t - wet)) / (2501 + 1.86 * t - 4.186 * wet);
}
/** Root of an increasing function between two limits. */
function bisect(f: (x: number) => number, low: number, high: number): number {
  for (let i = 0; i < 200; i++) {
    const middle = 0.5 * (low + high);
    if (middle === low || middle === high) break;
    if (f(middle) < 0) low = middle; else high = middle;
  }
  return 0.5 * (low + high);
}
const wetBulb = (t: number, w: number, pressure: number): number =>
  t > 0 && w >= humidityAtWetBulb(t, 0, pressure, false)
    ? bisect((x) => humidityAtWetBulb(t, x, pressure, false) - w, 0, t)
    : bisect((x) => humidityAtWetBulb(t, x, pressure, true) - w, T_LOW, Math.min(t, 0));

const outside = (message: string) => new InputError('out_of_scope', message);

export const humidAir: Calculator = {
  id: 'mechanical/D-1001',
  version: '1.0.0',
  title: 'Psychrometric calculator',
  digits: 4,
  modes: [
    { key: 'rh', label: 'Temperature and relative humidity', fields: ['relative_humidity'] },
    { key: 'wb', label: 'Temperature and wet bulb', fields: ['wet_bulb'] },
    { key: 'dp', label: 'Temperature and dew point', fields: ['dew_point'] },
    { key: 'w', label: 'Temperature and humidity ratio', fields: ['humidity_ratio'] },
  ],
  fields: [
    { name: 'temperature', label: 'Air temperature (dry bulb)', quantity: 'temperature', units: ['degC', 'degF'], start: '25', sign: true },
    { name: 'relative_humidity', label: 'Relative humidity', quantity: 'fraction', units: ['percent'], start: '50' },
    { name: 'wet_bulb', label: 'Wet bulb temperature', quantity: 'temperature', units: ['degC', 'degF'], start: '18', sign: true },
    { name: 'dew_point', label: 'Dew point', quantity: 'temperature', units: ['degC', 'degF'], start: '14', sign: true, help: 'Below 0 °C the frost point.' },
    { name: 'humidity_ratio', label: 'Humidity ratio W', quantity: 'humidity_ratio', units: ['g/kg', 'grain/lb', '1'], start: '10', help: 'Water per mass of dry air. 0.010 lb/lb is the same as 0.010 kg/kg.' },
    { name: 'absolute_pressure', label: 'Air pressure (absolute)', quantity: 'pressure', units: ['kPa', 'bar', 'psi'], optional: true, more: true, help: 'Left empty: 101.325 kPa, sea level.' },
    { name: 'altitude', label: 'Altitude', quantity: 'distance', units: ['m', 'ft'], optional: true, more: true, sign: true, help: 'Instead of the pressure.' },
  ],
  results: [
    { name: 'relative_humidity_result', label: 'Relative humidity', quantity: 'fraction', metric: 'percent', us: 'percent', main: true },
    { name: 'humidity', label: 'Humidity ratio W', quantity: 'humidity_ratio', metric: 'g/kg', us: 'grain/lb', main: true },
    { name: 'wet_bulb_result', label: 'Wet bulb temperature', quantity: 'temperature', metric: 'degC', us: 'degF', main: true },
    { name: 'dew_point_result', label: 'Dew point', quantity: 'temperature', metric: 'degC', us: 'degF', main: true },
    { name: 'enthalpy', label: 'Enthalpy, per mass of dry air', quantity: 'enthalpy', metric: 'kJ/kg', us: 'kJ/kg' },
    { name: 'specific_volume', label: 'Specific volume, per mass of dry air', quantity: 'specific_volume', metric: 'm**3/kg', us: 'ft**3/lb' },
    { name: 'density', label: 'Density of the humid air', quantity: 'density', metric: 'kg/m**3', us: 'lb/ft**3' },
    { name: 'vapor_pressure', label: 'Vapour pressure', quantity: 'pressure', metric: 'kPa', us: 'psi' },
    { name: 'saturation_humidity', label: 'Humidity ratio of saturated air', quantity: 'humidity_ratio', metric: 'g/kg', us: 'grain/lb' },
    { name: 'humid_heat', label: 'Heat capacity, per mass of dry air', quantity: 'entropy', metric: 'kJ/(kg*K)', us: 'Btu/(lb*delta_degF)' },
    { name: 'total_pressure', label: 'Air pressure used', quantity: 'pressure', metric: 'kPa', us: 'psi' },
  ],
  run(v): Outcome {
    if (v.absolute_pressure !== null && v.altitude !== null) throw new InputError('invalid_value', 'Give the pressure or the altitude, not both.');
    const pressure = v.altitude !== null ? ATMOSPHERE * (1 - 2.25577e-5 * (v.altitude as number)) ** 5.2559 : ((v.absolute_pressure as number | null) ?? ATMOSPHERE);
    const t = v.temperature as number;
    const known = oneOf(v, ['relative_humidity', 'wet_bulb', 'dew_point', 'humidity_ratio'], 'Give exactly one of relative humidity, wet bulb, dew point and humidity ratio.');
    const x = v[known] as number;
    if ((known === 'wet_bulb' || known === 'dew_point') && x > t) throw outside(`The ${known === 'wet_bulb' ? 'wet bulb temperature' : 'dew point'} cannot lie above the air temperature. The two may be swapped.`);
    let w = x;
    if (known === 'wet_bulb') {
      w = humidityAtWetBulb(t, x, pressure);
      if (w < 0) throw outside('Even dry air has a higher wet bulb temperature than this. Check both temperatures.');
    } else if (known !== 'humidity_ratio') w = humidityOf(known === 'dew_point' ? vaporPressure(x) : x * vaporPressure(t), pressure);
    if (!Number.isFinite(w)) throw outside('Water boils at this temperature and pressure, so the air cannot have this humidity. Above the boiling point give the humidity ratio or the wet bulb temperature.');
    const top = saturatedHumidity(t, pressure);
    if (w < -1e-12 || w > top * (1 + 1e-9)) throw outside(`Air of this temperature and pressure holds at most ${format(1000 * top, 4)} g/kg (${format(7000 * top, 4)} gr/lb) of water.`);
    const p = (pressure * w) / (MOLAR_RATIO + w);
    const volume = specificVolume(t, w, pressure);
    const results: Record<string, number> = {
      humidity: w, relative_humidity_result: p / vaporPressure(t), wet_bulb_result: wetBulb(t, w, pressure),
      enthalpy: 1.006 * t + w * (2501 + 1.86 * t), specific_volume: volume, density: (1 + w) / volume,
      vapor_pressure: p, humid_heat: 1.006 + 1.86 * w, total_pressure: pressure,
    };
    if (p >= vaporPressure(T_LOW)) results.dew_point_result = bisect((d) => vaporPressure(d) - p, T_LOW, T_HIGH);
    if (Number.isFinite(top)) results.saturation_humidity = top;
    return { results, warnings: [] };
  },
};

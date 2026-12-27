// Water and steam by IAPWS-IF97, regions 1, 2 and 4: a copy of mechanical/P-123
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p123_steam_properties.py).
import { InputError, type Calculator } from './types.ts';

/** IAPWS-IF97 region 1: exponents I, J and coefficients n (Table 2 of the release). */
const REGION1 = [
  [0, -2, 0.14632971213167],
  [0, -1, -0.84548187169114],
  [0, 0, -3.756360367204],
  [0, 1, 3.3855169168385],
  [0, 2, -0.95791963387872],
  [0, 3, 0.15772038513228],
  [0, 4, -0.016616417199501],
  [0, 5, 0.00081214629983568],
  [1, -9, 0.00028319080123804],
  [1, -7, -0.00060706301565874],
  [1, -1, -0.018990068218419],
  [1, 0, -0.032529748770505],
  [1, 1, -0.021841717175414],
  [1, 3, -5.283835796993e-05],
  [2, -3, -0.00047184321073267],
  [2, 0, -0.00030001780793026],
  [2, 1, 4.7661393906987e-05],
  [2, 3, -4.4141845330846e-06],
  [2, 17, -7.2694996297594e-16],
  [3, -4, -3.1679644845054e-05],
  [3, 0, -2.8270797985312e-06],
  [3, 6, -8.5205128120103e-10],
  [4, -5, -2.2425281908e-06],
  [4, -2, -6.5171222895601e-07],
  [4, 10, -1.4341729937924e-13],
  [5, -8, -4.0516996860117e-07],
  [8, -11, -1.2734301741641e-09],
  [8, -6, -1.7424871230634e-10],
  [21, -29, -6.8762131295531e-19],
  [23, -31, 1.4478307828521e-20],
  [29, -38, 2.6335781662795e-23],
  [30, -39, -1.1947622640071e-23],
  [31, -40, 1.8228094581404e-24],
  [32, -41, -9.3537087292458e-26],
];
/** Region 2, ideal-gas part: exponents J and coefficients n (Table 10). */
const REGION2_IDEAL = [
  [0, -9.6927686500217],
  [1, 10.086655968018],
  [-5, -0.005608791128302],
  [-4, 0.071452738081455],
  [-3, -0.40710498223928],
  [-2, 1.4240819171444],
  [-1, -4.383951131945],
  [2, -0.28408632460772],
  [3, 0.021268463753307],
];
/** Region 2, residual part: exponents I, J and coefficients n (Table 11). */
const REGION2_RESIDUAL = [
  [1, 0, -0.0017731742473213],
  [1, 1, -0.017834862292358],
  [1, 2, -0.045996013696365],
  [1, 3, -0.057581259083432],
  [1, 6, -0.05032527872793],
  [2, 1, -3.3032641670203e-05],
  [2, 2, -0.00018948987516315],
  [2, 4, -0.0039392777243355],
  [2, 7, -0.043797295650573],
  [2, 36, -2.6674547914087e-05],
  [3, 0, 2.0481737692309e-08],
  [3, 1, 4.3870667284435e-07],
  [3, 3, -3.227767723857e-05],
  [3, 6, -0.0015033924542148],
  [3, 35, -0.040668253562649],
  [4, 1, -7.8847309559367e-10],
  [4, 2, 1.2790717852285e-08],
  [4, 3, 4.8225372718507e-07],
  [5, 7, 2.2922076337661e-06],
  [6, 3, -1.6714766451061e-11],
  [6, 16, -0.0021171472321355],
  [6, 35, -23.895741934104],
  [7, 0, -5.905956432427e-18],
  [7, 11, -1.2621808899101e-06],
  [7, 25, -0.038946842435739],
  [8, 8, 1.1256211360459e-11],
  [8, 36, -8.2311340897998],
  [9, 13, 1.9809712802088e-08],
  [10, 4, 1.0406965210174e-19],
  [10, 10, -1.0234747095929e-13],
  [10, 14, -1.0018179379511e-09],
  [16, 29, -8.0882908646985e-11],
  [16, 50, 0.10693031879409],
  [18, 57, -0.33662250574171],
  [20, 20, 8.9185845355421e-25],
  [20, 35, 3.0629316876232e-13],
  [20, 48, -4.2002467698208e-06],
  [21, 21, -5.9056029685639e-26],
  [22, 53, 3.7826947613457e-06],
  [23, 39, -1.2768608934681e-15],
  [24, 26, 7.3087610595061e-29],
  [24, 40, 5.5414715350778e-17],
  [24, 58, -9.436970724121e-07],
];
/** Region 4, the saturation line. */
const N = [1167.0521452767, -724213.16703206, -17.073846940092, 12020.82470247, -3232555.0322333, 14.91510861353, -4823.2657361591, 405113.40542057, -0.23855557567849, 650.17534844798];

const R = 0.461526; // kJ/(kg·K)
const T0 = 273.15;
const T_TRIPLE = 273.16; // K
const T_23 = 623.15; // K, upper temperature of region 1 and of the saturation range handled here
const T_MAX = 1073.15; // K
const P_MAX = 100; // MPa
const B23 = [0.34805185628969e3, -0.11671859879975e1, 0.10192970039326e-2];

interface State { v: number; h: number; s: number; cp: number }

/** Properties from the Gibbs energy g and its derivatives; temperature in K, pressure in MPa. */
const state = (temp: number, p: number, pi: number, tau: number, g: number, gp: number, gt: number, gtt: number): State => ({
  v: (pi * gp * R * temp) / p / 1000,
  h: tau * gt * R * temp,
  s: R * (tau * gt - g),
  cp: -R * tau ** 2 * gtt,
});

function liquid(temp: number, p: number): State {
  const pi = p / 16.53, tau = 1386 / temp;
  const a = 7.1 - pi, b = tau - 1.222;
  let g = 0, gp = 0, gt = 0, gtt = 0;
  for (const [i, j, n] of REGION1) {
    g += n * a ** i * b ** j;
    gp -= n * i * a ** (i - 1) * b ** j;
    gt += n * a ** i * j * b ** (j - 1);
    gtt += n * a ** i * j * (j - 1) * b ** (j - 2);
  }
  return state(temp, p, pi, tau, g, gp, gt, gtt);
}

function vapour(temp: number, p: number): State {
  const pi = p, tau = 540 / temp;
  let g = Math.log(pi), gp = 1 / pi, gt = 0, gtt = 0;
  for (const [j, n] of REGION2_IDEAL) {
    g += n * tau ** j;
    gt += n * j * tau ** (j - 1);
    gtt += n * j * (j - 1) * tau ** (j - 2);
  }
  const b = tau - 0.5;
  for (const [i, j, n] of REGION2_RESIDUAL) {
    g += n * pi ** i * b ** j;
    gp += n * i * pi ** (i - 1) * b ** j;
    gt += n * pi ** i * j * b ** (j - 1);
    gtt += n * pi ** i * j * (j - 1) * b ** (j - 2);
  }
  return state(temp, p, pi, tau, g, gp, gt, gtt);
}

/** Saturation temperature in K from the pressure in MPa. */
function saturationTemperature(p: number): number {
  const beta = p ** 0.25;
  const e = beta ** 2 + N[2] * beta + N[5];
  const f = N[0] * beta ** 2 + N[3] * beta + N[6];
  const g = N[1] * beta ** 2 + N[4] * beta + N[7];
  const d = (2 * g) / (-f - Math.sqrt(f ** 2 - 4 * e * g));
  return (N[9] + d - Math.sqrt((N[9] + d) ** 2 - 4 * (N[8] + N[9] * d))) / 2;
}

/** Saturation pressure in MPa from the temperature in K. */
function saturationPressure(temp: number): number {
  const theta = temp + N[8] / (temp - N[9]);
  const a = theta ** 2 + N[0] * theta + N[1];
  const b = N[2] * theta ** 2 + N[3] * theta + N[4];
  const c = N[5] * theta ** 2 + N[6] * theta + N[7];
  return ((2 * c) / (-b + Math.sqrt(b ** 2 - 4 * a * c))) ** 4;
}

const P_SAT_MIN = saturationPressure(T_TRIPLE);
const P_SAT_MAX = saturationPressure(T_23);
const RANGE = 'This calculator covers water up to 350 °C and 100 MPa, steam up to 800 °C, and saturation from 0.01 °C to 350 °C (0.6117 kPa to 16.53 MPa). The region near the critical point is not included.';
const outside = (what: string) => new InputError('out_of_scope', `${what} ${RANGE}`);

function run(v: Record<string, number | string | null>) {
  const [pKpa, tC, x] = [v.pressure, v.temperature, v.quality] as (number | null)[];
  if (pKpa === null && tC === null) throw new InputError('missing_input', 'Enter a pressure, a temperature, or both.');
  if (pKpa !== null && tC !== null) {
    if (x !== null) throw new InputError('invalid_value', 'The dryness fraction applies to saturated steam: give the pressure or the temperature with it, not both.');
    const temp = tC + T0, p = pKpa / 1000;
    if (temp < T_TRIPLE - 1e-6 || temp > T_MAX || p > P_MAX) throw outside('This state is out of range.');
    let s: State;
    let steam = true;
    if (temp <= T_23) {
      const pSat = saturationPressure(temp);
      if (Math.abs(p - pSat) <= 1e-9 * pSat) throw new InputError('invalid_value', 'This pressure and temperature lie on the saturation line, where they do not define the state. Give only one of them.');
      steam = p <= pSat;
      s = steam ? vapour(temp, p) : liquid(temp, p);
    } else {
      if (p > B23[0] + B23[1] * temp + B23[2] * temp ** 2) throw outside('This state is too close to the critical point.');
      s = vapour(temp, p);
    }
    const results: Record<string, number> = { phase_is_vapour: steam ? 1 : 0 };
    if (P_SAT_MIN <= p && p <= P_SAT_MAX) {
      const tSat = saturationTemperature(p);
      results.saturation_temperature = tSat - T0;
      results.superheat = temp - tSat;
    }
    return { results: { ...results, specific_volume: s.v, density: 1 / s.v, enthalpy: s.h, entropy: s.s, isobaric_heat_capacity: s.cp }, warnings: [] };
  }
  let temp: number, p: number;
  if (pKpa !== null) {
    p = pKpa / 1000;
    if (p < P_SAT_MIN || p > P_SAT_MAX) throw outside('This pressure is outside the saturation range.');
    temp = saturationTemperature(p);
  } else {
    temp = tC! + T0;
    if (temp < T_TRIPLE - 1e-6 || temp > T_23) throw outside('This temperature is outside the saturation range.');
    p = saturationPressure(temp);
  }
  const f = liquid(temp, p), g = vapour(temp, p);
  const results: Record<string, number> = {
    saturation_temperature: temp - T0, saturation_pressure: p * 1000,
    liquid_enthalpy: f.h, vapour_enthalpy: g.h, evaporation_enthalpy: g.h - f.h,
    liquid_specific_volume: f.v, vapour_specific_volume: g.v, liquid_entropy: f.s, vapour_entropy: g.s,
  };
  if (x !== null) {
    const volume = f.v + x * (g.v - f.v);
    Object.assign(results, { specific_volume: volume, density: 1 / volume, enthalpy: f.h + x * (g.h - f.h), entropy: f.s + x * (g.s - f.s) });
  }
  return { results, warnings: [] };
}

const V = { quantity: 'specific_volume', metric: 'm**3/kg', us: 'ft**3/lb' } as const;
const H = { quantity: 'enthalpy', metric: 'kJ/kg', us: 'Btu/lb' } as const;
const S = { quantity: 'entropy', metric: 'kJ/(kg*K)', us: 'Btu/(lb*delta_degF)', floor: 1e-6 } as const;

export const steam: Calculator = {
  id: 'mechanical/P-123',
  version: '1.1.0',
  title: 'Steam table calculator',
  digits: 5,
  modes: [
    { key: 'p', label: 'Saturated, from pressure', fields: ['pressure'] },
    { key: 't', label: 'Saturated, from temperature', fields: ['temperature'] },
    { key: 'pt', label: 'Superheated steam or water, from pressure and temperature', fields: ['pressure', 'temperature'] },
    { key: 'px', label: 'Wet steam, from pressure and dryness', fields: ['pressure', 'quality'] },
  ],
  fields: [
    { name: 'pressure', label: 'Absolute pressure', quantity: 'pressure', units: ['kPa', 'bar', 'MPa', 'psi', 'atm'], start: '1000', help: 'Absolute, not gauge: add the atmospheric pressure to a gauge reading.' },
    { name: 'temperature', label: 'Temperature', quantity: 'temperature', units: ['degC', 'degF', 'K'], start: '300' },
    { name: 'quality', label: 'Dryness fraction x', start: '0.9', help: 'Mass of vapour over total mass, from 0 to 1.' },
  ],
  results: [
    { name: 'phase_is_vapour', label: 'Phase', names: { 0: 'Liquid water', 1: 'Steam' }, main: true },
    { name: 'enthalpy', label: 'Enthalpy h', ...H, main: true },
    { name: 'specific_volume', label: 'Specific volume v', ...V },
    { name: 'density', label: 'Density ρ', quantity: 'density', metric: 'kg/m**3', us: 'lb/ft**3' },
    { name: 'entropy', label: 'Entropy s', ...S },
    { name: 'isobaric_heat_capacity', label: 'Heat capacity c_p', ...S },
    { name: 'superheat', label: 'Above saturation', quantity: 'temperature_difference', metric: 'K', us: 'delta_degF' },
    { name: 'saturation_temperature', label: 'Saturation temperature', quantity: 'temperature', metric: 'degC', us: 'degF', main: true },
    { name: 'saturation_pressure', label: 'Saturation pressure (absolute)', quantity: 'pressure', metric: 'kPa', us: 'psi' },
    { name: 'liquid_enthalpy', label: 'Enthalpy of the liquid h_f', ...H },
    { name: 'evaporation_enthalpy', label: 'Latent heat h_fg', ...H },
    { name: 'vapour_enthalpy', label: 'Enthalpy of the vapour h_g', ...H },
    { name: 'liquid_specific_volume', label: 'Specific volume of the liquid v_f', ...V },
    { name: 'vapour_specific_volume', label: 'Specific volume of the vapour v_g', ...V },
    { name: 'liquid_entropy', label: 'Entropy of the liquid s_f', ...S },
    { name: 'vapour_entropy', label: 'Entropy of the vapour s_g', ...S },
  ],
  run,
};

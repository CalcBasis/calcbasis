// Engine results shown as tables on the pages with a calculator (written by scripts/export_calculators.py).
export { format } from '../calculators/units.ts';
import json from '../data/calculators.json';

type Row = Record<string, number>;
export const tables = (json as unknown as {
  tables: {
    steam: { by_temperature: Row[]; by_pressure: Row[]; by_psi: Row[]; superheated: { pressure: number; saturated: Row; rows: Row[] }[] };
    roughness: { material: string; low: number; high: number }[];
    water: Row[];
    gears: Row[];
    pipes: { nps: string; schedule: string; metric: Row; us: Row }[];
    ducts: Record<'us' | 'metric', { flow: number; diameter: number; velocity: number; widths: number[] }[]>;
    speeds: Record<'us' | 'metric', { speeds: number[]; rows: { diameter: number; rpm: number[] }[] }>;
    bolts: { inch: ({ size: number; threads_per_inch: number; stress_area: number } & Record<'grade_2' | 'grade_5' | 'grade_8', Row>)[]; metric: ({ size: number; pitch: number } & Record<'8.8' | '10.9' | '12.9', Row>)[] };
    waters: Record<'metric' | 'us', Row[]>;
    ratios: Record<'one' | 'two', Row[]>;
    wraps: Row[];
    drops: Record<'us' | 'metric', { sizes: string[]; rows: { flow: number; cells: (number | null)[] }[] }>;
    sewers: { slopes: number[]; us: { size: number; flows: number[] }[]; metric: { size: number; flows: number[] }[]; depths: Row[] };
    expansions: Record<'us' | 'metric', { t: number; cells: (Row | null)[] }[]>;
    shoulders: { steps: number[]; rows: { r: number; cells: Row[] }[] };
    pump_speeds: Row[];
    spring_factors: Row[];
  };
}).tables;
/** Fixed count of decimals, with a real minus sign and no "-0". */
export const fixed = (x: number, decimals: number): string => { const t = x.toFixed(decimals); return (Number(t) === 0 ? (0).toFixed(decimals) : t).replace('-', '−'); };
/** Fixed count of significant digits, without an exponent. */
export const digits = (x: number, n: number): string => { const v = Number(x.toPrecision(n)); return v.toFixed(Math.max(0, n - 1 - Math.floor(Math.log10(Math.abs(v))))); };
/** Inches as a fraction, for the sizes that workshops name that way: 1.125 is "1 1/8". */
export const inches = (x: number): string => {
  const whole = Math.floor(x);
  let [top, bottom] = [(x - whole) * 16, 16];
  if (!Number.isInteger(top)) throw new Error(`${x} in is not a multiple of 1/16 in`);
  while (top && top % 2 === 0) [top, bottom] = [top / 2, bottom / 2];
  return [whole || '', top ? `${top}/${bottom}` : ''].filter(Boolean).join(' ');
};

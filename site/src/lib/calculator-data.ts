// Engine results shown as tables on the pages with a calculator (written by scripts/export_calculators.py).
import json from '../data/calculators.json';

type Row = Record<string, number>;
export const tables = (json as unknown as {
  tables: {
    steam: { by_temperature: Row[]; by_pressure: Row[]; by_psi: Row[]; superheated: { pressure: number; saturated: Row; rows: Row[] }[] };
    roughness: { material: string; low: number; high: number }[];
    water: Row[];
    gears: Row[];
  };
}).tables;
/** Fixed count of decimals, with a real minus sign and no "-0". */
export const fixed = (x: number, decimals: number): string => { const t = x.toFixed(decimals); return (Number(t) === 0 ? (0).toFixed(decimals) : t).replace('-', '−'); };
/** Fixed count of significant digits, without an exponent. */
export const digits = (x: number, n: number): string => { const v = Number(x.toPrecision(n)); return v.toFixed(Math.max(0, n - 1 - Math.floor(Math.log10(Math.abs(v))))); };

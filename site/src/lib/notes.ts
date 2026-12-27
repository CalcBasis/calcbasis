import { getCollection, type CollectionEntry } from 'astro:content';
import generatedJson from '../data/generated.json';
import { byId, num, unit } from './catalog';

export type Note = CollectionEntry<'notes'>;
export const AUTHOR = { name: 'Richard', path: '/about/' };

/** Published notes, newest first. Every calculation a note names must exist. */
export async function notes(): Promise<Note[]> {
  const all = (await getCollection('notes')).filter((n) => !n.data.draft);
  for (const n of all) for (const id of n.data.calcs) if (!byId(id)) throw new Error(`note ${n.id}: unknown calculation ${id}`);
  return all.sort((a, b) => b.data.pubDate.getTime() - a.data.pubDate.getTime());
}
export const noteUrl = (n: Note) => `/notes/${n.id}/`;
export const iso = (d: Date) => d.toISOString().replace('.000Z', '+00:00');
export const longDate = (d: Date) => d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });

interface Quantity { value: number | string; unit?: string }
interface Run { calculation: string; version?: string; inputs: Record<string, Quantity>; results: Record<string, Quantity>; intermediates: Record<string, Quantity> }
type Runs = Record<string, Record<string, Run>>;
const { notes: noteData = {}, comparisons: comparisonData = {} } = generatedJson as unknown as { notes?: Runs; comparisons?: Runs };

/**
 * The engine results a note quotes. `n('run.output')` is the number, `q('run.output')` the number with its unit.
 * A name that does not exist stops the build, so a note cannot show a number the engine did not compute.
 */
export const noteRuns = (slug: string) => articleRuns(`note ${slug}`, noteData[slug]);
/** The same for a page of /compare/ (src/content/compare/<slug>.runs.json), with forces in kN. */
export const compareRuns = (slug: string) => articleRuns(`comparison ${slug}`, comparisonData[slug], true);

function articleRuns(article: string, mine: Record<string, Run> | undefined, kilonewtons = false) {
  if (!mine) throw new Error(`${article}: no runs (expected a .runs.json file beside it)`);
  const find = (key: string): Quantity => {
    if (key.includes('/')) {  // 'run.a/run.b' with a dimensionless b: a load over its utilization is the capacity
      const [a, b] = key.split('/').map(find);
      if (b.unit && b.unit !== '1') throw new Error(`${article}: ${key} divides by a value in ${b.unit}`);
      return { value: (a.value as number) / (b.value as number), unit: a.unit };
    }
    const [name, field] = key.split('.');
    const run = mine[name];
    const v = run?.results[field] ?? run?.intermediates[field] ?? run?.inputs[field];
    if (!v || typeof v.value !== 'number') throw new Error(`${article}: no numeric value ${key}`);
    if (kilonewtons && v.unit === 'N') return { value: v.value / 1000, unit: 'kN' };
    return v;
  };
  /** The number. Give `unit` to state the unit the note assumes; the build stops if the engine returned another. */
  const n = (key: string, expect?: string) => {
    const v = find(key);
    if (expect !== undefined && v.unit !== expect) throw new Error(`${article}: ${key} is in ${v.unit}, the text assumes ${expect}`);
    return v.value as number;
  };
  /** Round to `digits` significant digits and print with a thin-space thousands separator. */
  const f = (x: number, digits = 3) => num(Number(x.toPrecision(digits)));
  const q = (key: string, digits = 3) => { const v = find(key); const u = unit(v.unit); return `${f(v.value as number, digits)}${u && u !== '–' ? ' ' + u : ''}`; };
  /** The number with a fixed count of decimals and its unit, so that the cells of a table row line up. */
  const fixed = (key: string, decimals: number) => `${n(key).toFixed(decimals)} ${unit(find(key).unit)}`;
  return { n, f, q, fixed };
}

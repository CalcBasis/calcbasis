// The pages of /compare/: one design task worked to several codes, from src/content/compare/.
import { getCollection, type CollectionEntry } from 'astro:content';
import { byId, oldEdition } from './catalog';
import { compareRuns } from './notes';

export type Comparison = CollectionEntry<'compare'>;
type Row = Comparison['data']['rows'][number];

/** Published comparisons, newest first. A calculation to a replaced edition of a standard may not be used. */
export async function comparisons(): Promise<Comparison[]> {
  const all = (await getCollection('compare')).filter((c) => !c.data.draft);
  for (const c of all) for (const id of c.data.calcs) {
    const calc = byId(id);
    if (!calc) throw new Error(`comparison ${c.id}: unknown calculation ${id}`);
    if (oldEdition(calc)) throw new Error(`comparison ${c.id}: ${id} follows an old edition of a standard`);
  }
  return all.sort((a, b) => b.data.pubDate.getTime() - a.data.pubDate.getTime());
}
export const compareUrl = (c: Comparison) => `/compare/${c.id}/`;

const percent = (x: number, sign = false) => `${sign && x > 0 ? '+' : ''}${x.toFixed(0)} %`;
function cells(c: Comparison, row: Row): string[] {
  const r = compareRuns(c.id);
  if ('text' in row) return row.text;
  if ('percent' in row) return row.percent.map((k, i) => percent((r.n(k) / r.n(row.by[i])) * 100));
  if ('aboveLowest' in row) {
    const v = row.aboveLowest.map((k) => r.n(k));
    const low = Math.min(...v);
    return v.map((x) => (x === low ? 'lowest' : percent((x / low - 1) * 100, true)));
  }
  return row.values.map((k) => r.fixed(k, row.decimals));
}

export interface Table { head: string[]; rows: string[][] }
/** The main table: a row label, then one cell per code. */
export function mainTable(c: Comparison): Table {
  const rows = c.data.rows.map((row) => [row.label, ...cells(c, row)]);
  for (const r of rows) if (r.length !== c.data.columns.length + 1) throw new Error(`comparison ${c.id}: row "${r[0]}" does not have one cell per code`);
  return { head: ['', ...c.data.columns], rows };
}
/** The inputs every code is given. */
export const given = (c: Comparison) => c.data.given.map((g) => ({ label: g.label, value: compareRuns(c.id).q(g.value, g.digits), note: g.note }));

export const markdown = (t: Table) => [t.head, t.head.map(() => '---'), ...t.rows].map((r) => `| ${r.map((x) => x.replace(/\|/g, '\\|')).join(' | ')} |`).join('\n');
const csvCell = (x: string) => (/[",\n]/.test(x) ? `"${x.replace(/"/g, '""')}"` : x);
export const csv = (t: Table) => [t.head, ...t.rows].map((r) => r.map(csvCell).join(',')).join('\r\n') + '\r\n';

/** The bars of the share image: the row named in `shareRow`. */
export function shareBars(c: Comparison) {
  const row = c.data.rows.find((r) => r.label === c.data.shareRow);
  if (!row || !('values' in row)) throw new Error(`comparison ${c.id}: shareRow "${c.data.shareRow}" is not a row of values`);
  const r = compareRuns(c.id);
  return row.values.map((k, i) => ({ label: c.data.columns[i], value: r.n(k), text: r.fixed(k, row.decimals) }));
}

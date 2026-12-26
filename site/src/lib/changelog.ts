// The changelog in pages: every day with a change has a page with all its entries. /changelog/ shows the newest days and
// each month page all days of the month in short, so that no page grows past what a crawler reads (2 MB for Googlebot).
// First releases are listed per group in one line, so a batch of new calculations does not fill the page;
// corrections, changes, verification cases and engine changes keep a row each.
import { allChanges, engineChanges, groups, domainOf, type Calculation, type Change } from './catalog';

/** How many days with changes /changelog/ shows; older ones are on the month pages. */
export const RECENT_DAYS = 7;

export interface AddedGroup { key: string; name: string; calcs: Calculation[]; refs: NonNullable<Change['references']> }
export interface Row { calc?: Calculation; change: Change }
export interface Day { date: string; added: AddedGroup[]; rows: Row[]; count: number }

const groupName = (c: Calculation) => (groups as Record<string, { name: string }>)[c.group]?.name ?? c.group;

function dedupe(refs: NonNullable<Change['references']>) {
  const seen = new Map<string, NonNullable<Change['references']>[number]>();
  for (const r of refs) seen.set(r.url, r);
  return [...seen.values()].sort((a, b) => a.number - b.number);
}

/** A plain first release; one with more to say keeps a row of its own. */
const plainRelease = (c: Change) => c.kind === 'added' && c.summary === 'First release.' && !c.reason && !c.effect_on_results;

/** Every date with a change, newest first. */
export const changeDates: string[] = [...new Set([...allChanges.map((x) => x.change.date), ...engineChanges.map((c) => c.date)])].sort().reverse();

export function day(date: string): Day {
  const entries = allChanges.filter((x) => x.change.date === date);
  const added = new Map<string, AddedGroup>();
  const rows: Row[] = [];
  for (const { calc, change } of entries) {
    if (!plainRelease(change)) { rows.push({ calc, change }); continue; }
    const key = `${domainOf(calc)}/${calc.group}`;
    const g = added.get(key) ?? { key, name: groupName(calc), calcs: [], refs: [] };
    g.calcs.push(calc);
    g.refs.push(...(change.references ?? []));
    added.set(key, g);
  }
  for (const change of engineChanges.filter((c) => c.date === date)) rows.push({ change });
  const addedGroups = [...added.values()].map((g) => ({ ...g, refs: dedupe(g.refs) }));
  return { date, added: addedGroups, rows, count: entries.length + engineChanges.filter((c) => c.date === date).length };
}

export const recentDays = (): Day[] => changeDates.slice(0, RECENT_DAYS).map(day);

/** "2026-12" for every month with a change, newest first. */
export const months: string[] = [...new Set(changeDates.map((d) => d.slice(0, 7)))];
export const dayUrl = (d: string) => `/changelog/${d}/`;
export const monthUrl = (m: string) => `/changelog/${m}/`;
export const monthName = (m: string) =>
  new Date(`${m}-01T00:00:00Z`).toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });
export const monthDays = (m: string): Day[] => changeDates.filter((d) => d.startsWith(m)).map(day);
export const monthCount = (m: string) => monthDays(m).reduce((n, d) => n + d.count, 0);

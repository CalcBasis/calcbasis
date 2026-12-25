/**
 * The search itself, in a Web Worker: building the index of several thousand calculations takes seconds
 * and would freeze the page. calc-search.ts sends a query, this answers with what to show.
 */
import MiniSearch, { type Query as Combination, type SearchResult } from 'minisearch';
import { CJK, QueryReader, type Reading, type Terms } from './search-query';

export interface Doc { id: string; c: string; n: string; s: string; g: string; k: string; z: string; o: string; r: string; u: string | null; t: 'open' | 'cloud'; old?: string; rel: string[] }
export interface Query { q: string; area: string; openOnly: boolean }
export interface Hit { doc: Doc; terms: string[]; fields: string[] }
/** `corrections` lists what was read differently from how it was typed. `counts` holds the matches per area, all of them under ''. `related` belongs to the first hit. */
export interface Answer { query: Query; total: number; counts: Record<string, number>; top: Hit[]; related: Doc[]; corrections: Reading['corrections'] }
export type Reply = Answer | { failed: true };

// A CJK run, or a word of letters and digits that may hold "." "-" "/" inside ("B31.3", "1993-1-8", "B-02").
const WORD = /[㐀-鿿豈-﫿]+|(?:(?![㐀-鿿豈-﫿])[\p{L}\p{N}])+(?:[.\-/](?:(?![㐀-鿿豈-﫿])[\p{L}\p{N}])+)*/gu;
const STOP = new Set(['a', 'an', 'and', 'by', 'for', 'from', 'in', 'of', 'on', 'or', 'the', 'to', 'with', 'per', 'at', 'is', 'calculation', 'calculate', 'calculator', '的', '计算']);

/** Words and their parts; CJK runs become overlapping two-character pieces, since Chinese has no spaces. */
function tokenize(text: string): string[] {
  const out: string[] = [];
  for (const [w] of text.toLowerCase().matchAll(WORD)) {
    if (CJK.test(w)) {
      if (w.length === 1) out.push(w);
      for (let i = 0; i + 1 < w.length; i++) out.push(w.slice(i, i + 2));
      continue;
    }
    out.push(w);
    if (/[.\-/]/.test(w)) out.push(w.replace(/[.\-/]/g, ''), ...w.split(/[.\-/]/).filter((p) => p.length > 1));
  }
  return out;
}

const processTerm = (t: string) => (STOP.has(t) ? null : t);
const fuzzy = (t: string) => (CJK.test(t) || /\d/.test(t) ? false : t.length >= 8 ? 0.25 : t.length >= 4 ? 1 : false);
const prefix = (t: string) => !CJK.test(t) && t.length >= 2;
const boost = { c: 6, n: 3, z: 3, k: 3, o: 1.2, r: 1.5, g: 1, s: 0.6 };
/** A synonym counts less than the word that was typed. */
const synonymBoost = Object.fromEntries(Object.entries(boost).map(([field, weight]) => [field, weight * 0.6]));
const FEW = 5;

const areaOf = (d: Doc) => d.c[0];


const get = async (path: string) => {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
};
const load = async () => {
  const [docs, terms]: [Doc[], Terms] = await Promise.all([get('/search-index.json'), get('/search-terms.json')]);
  const mini = new MiniSearch<Doc>({
    fields: ['c', 'n', 'z', 'k', 'o', 'r', 'g', 's'],
    tokenize,
    processTerm,
    searchOptions: { boost, fuzzy, prefix },
  });
  mini.addAll(docs);
  const reader = new QueryReader(terms, docs.map((d) => `${d.n} ${d.z} ${d.k} ${d.g}`));
  return { mini, reader, byId: new Map(docs.map((d) => [d.id, d])) };
};
const ready = load();
ready.catch(() => postMessage({ failed: true } satisfies Reply));

function search(mini: MiniSearch<Doc>, { text, parts }: Reading): SearchResult[] {
  // Every word must match. When that leaves only a few results (or for Chinese, where the
  // two-character pieces across word boundaries rarely all match), others follow: first those that
  // match with synonyms, if there are few, then partial matches.
  const found = mini.search(text, { combineWith: 'AND' });
  if (found.length >= FEW && !CJK.test(text)) return found;
  const seen = new Set(found.map((r) => r.id));
  const follow = (query: Combination, options = {}) => {
    for (const r of mini.search(query, options)) if (!seen.has(r.id)) { seen.add(r.id); found.push(r); }
  };
  if (found.length < FEW) {
    follow({
      combineWith: 'AND',
      queries: parts.map(({ options }) => ({
        combineWith: 'OR',
        queries: options.map((phrase, i) => ({
          combineWith: 'AND',
          queries: [phrase],
          ...(i > 0 && { fuzzy: false, prefix: false, boost: synonymBoost }),
        })),
      })),
    });
  }
  follow(text, { combineWith: 'OR' });
  return found;
}

/** The newest query. Those typed while the index was being built, or during a search, are skipped. */
let latest: Query | null = null;

addEventListener('message', async (e: MessageEvent<Query>) => {
  const query = latest = e.data;
  const { mini, reader, byId } = await ready;
  if (query !== latest) return;
  const reading = reader.read(query.q);
  const inScope = search(mini, reading).filter((r) => !query.openOnly || byId.get(r.id)!.t === 'open');
  const counts: Record<string, number> = { '': inScope.length };
  for (const r of inScope) {
    const a = areaOf(byId.get(r.id)!);
    counts[a] = (counts[a] ?? 0) + 1;
  }
  const shown = query.area ? inScope.filter((r) => areaOf(byId.get(r.id)!) === query.area) : inScope;
  const top = shown.slice(0, 40).map((r) => ({ doc: byId.get(r.id)!, terms: r.terms, fields: [...new Set(Object.values(r.match).flat())] }));
  const related = (top[0]?.doc.rel ?? []).map((id) => byId.get(id)).filter((d): d is Doc => !!d && (!query.openOnly || d.t === 'open'));
  postMessage({ query, total: shown.length, counts, top, related, corrections: reading.corrections } satisfies Reply);
});

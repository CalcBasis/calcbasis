/**
 * Search box on /calculations/. Fuzzy and prefix matching over IDs, names, keywords (English and
 * Chinese), outputs and symbols, standards and summaries. The documents come from /search-index.json;
 * the index is built in the browser on load. Without JavaScript the full list below stays usable.
 */
import MiniSearch, { type SearchResult } from 'minisearch';

interface Doc { id: string; c: string; n: string; s: string; g: string; k: string; z: string; o: string; r: string; u: string | null; t: 'open' | 'cloud'; old?: string; rel: string[] }

const CJK = /[㐀-鿿豈-﫿]/;
// A CJK run, or a word of letters and digits that may hold "." "-" "/" inside ("B31.3", "1993-1-8", "B-02").
const WORD = /[㐀-鿿豈-﫿]+|(?:(?![㐀-鿿豈-﫿])[\p{L}\p{N}])+(?:[.\-/](?:(?![㐀-鿿豈-﫿])[\p{L}\p{N}])+)*/gu;
const STOP = new Set(['a', 'an', 'and', 'by', 'for', 'from', 'in', 'of', 'on', 'or', 'the', 'to', 'with', 'per', 'at', 'is', 'calculation', 'calculate', 'calculator', '的', '计算']);

/** Words and their parts; CJK runs become overlapping two-character pieces, since Chinese has no spaces. */
export function tokenize(text: string): string[] {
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

const areaOf = (d: Doc) => d.c[0];

const root = document.querySelector<HTMLElement>('[data-search]');
if (root) {
  // The documents (about 100 kB compressed) load on first use, not with the page.
  const box = root.querySelector<HTMLInputElement>('input[type=search]')!;
  let started = false;
  const start = () => { if (!started) { started = true; init(root); } };
  if (new URL(location.href).searchParams.get('q') || location.hash === '#search') start();
  for (const ev of ['focusin', 'pointerenter', 'input']) root.addEventListener(ev, start, { once: true });
  root.querySelector<HTMLElement>('.search-filters')!.hidden = false;
  addEventListener('hashchange', () => { if (location.hash === '#search') { box.focus(); start(); } });
  if (location.hash === '#search') box.focus();
  root.querySelector('form')!.addEventListener('submit', (e) => {
    e.preventDefault();
    const first = root.querySelector<HTMLAnchorElement>('[data-results] a[href]');
    if (first) location.href = first.href;
  });
  document.addEventListener('keydown', (e) => {
    const t = e.target as HTMLElement;
    if (e.key === '/' && !e.metaKey && !e.ctrlKey && !/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) && !t.isContentEditable) {
      e.preventDefault();
      box.focus();
    }
  });
}

async function init(root: HTMLElement) {
  const input = root.querySelector<HTMLInputElement>('input[type=search]')!;
  const status = root.querySelector<HTMLElement>('[data-status]')!;
  const list = root.querySelector<HTMLOListElement>('[data-results]')!;
  const chips = root.querySelector<HTMLElement>('[data-areas]')!;
  const openOnly = root.querySelector<HTMLInputElement>('[data-open-only]')!;
  const catalog = document.querySelector<HTMLElement>('[data-catalog]');

  const url = new URL(location.href);
  if (!input.value) input.value = url.searchParams.get('q') ?? '';
  let area = url.searchParams.get('area') ?? '';
  openOnly.checked = url.searchParams.get('open') === '1';

  const docs: Doc[] = await fetch('/search-index.json').then((r) => r.json());
  const byId = new Map(docs.map((d) => [d.id, d]));
  const mini = new MiniSearch<Doc>({
    fields: ['c', 'n', 'z', 'k', 'o', 'r', 'g', 's'],
    tokenize,
    processTerm,
    searchOptions: { boost, fuzzy, prefix },
  });
  mini.addAll(docs);

  chips.addEventListener('click', (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-area]');
    if (!b) return;
    area = b.dataset.area ?? '';
    render();
  });
  openOnly.addEventListener('change', render);

  let timer = 0;
  input.addEventListener('input', () => { clearTimeout(timer); timer = window.setTimeout(render, 60); });

  function search(q: string): SearchResult[] {
    // Every word must match; when that leaves only a few results (or a Chinese query, where the
    // two-character pieces across word boundaries rarely all match), partial matches follow.
    const and = mini.search(q, { combineWith: 'AND' });
    if (and.length >= 5 && !CJK.test(q)) return and;
    const seen = new Set(and.map((r) => r.id));
    return [...and, ...mini.search(q, { combineWith: 'OR' }).filter((r) => !seen.has(r.id))];
  }

  function render() {
    const q = input.value.trim();
    const all = q ? search(q) : [];
    const pass = (d: Doc) => (!openOnly.checked || d.t === 'open');
    const inScope = all.filter((r) => pass(byId.get(r.id)!));
    const shown = inScope.filter((r) => !area || areaOf(byId.get(r.id)!) === area);

    for (const b of chips.querySelectorAll<HTMLButtonElement>('[data-area]')) {
      const a = b.dataset.area ?? '';
      b.setAttribute('aria-pressed', String(a === area));
      const n = inScope.filter((r) => !a || areaOf(byId.get(r.id)!) === a).length;
      b.querySelector('[data-count]')!.textContent = q ? ` ${n}` : '';
    }

    const next = new URL(location.href);
    for (const [k, v] of [['q', q], ['area', area], ['open', openOnly.checked ? '1' : '']]) v ? next.searchParams.set(k, v) : next.searchParams.delete(k);
    history.replaceState(history.state, '', next);

    if (catalog) catalog.hidden = !!q;
    list.hidden = !q;
    if (!q) { status.textContent = ''; list.innerHTML = ''; return; }

    const top = shown.slice(0, 40);
    status.textContent = top.length
      ? `${shown.length} ${shown.length === 1 ? 'calculation' : 'calculations'}${shown.length > top.length ? `, best ${top.length} shown` : ''}`
      : `No calculation matches “${q}”. Try fewer words, an ID such as B-02, or a standard such as B31.3.`;
    list.innerHTML = top.map((r, i) => item(byId.get(r.id)!, r, i === 0)).join('');
  }

  function item(d: Doc, r: SearchResult, first: boolean) {
    const name = mark(d.n, r.terms);
    const title = d.u ? `<a href="${d.u}">${name}</a>` : `<span>${name}</span>`;
    const why = matchedIn(r);
    const related = first
      ? d.rel.map((id) => byId.get(id)).filter((x): x is Doc => !!x && (!openOnly.checked || x.t === 'open'))
      : [];
    return `<li>
      <div class="sr-head"><span class="mono small">${esc(d.c)}</span>${title}${d.old ? `<span class="badge old">${d.old}</span>` : ''}<span class="badge${d.t === 'open' ? ' solid' : ''}">${d.t === 'open' ? 'Open' : 'Cloud'}</span></div>
      <p class="sr-sum">${esc(clip(d.s, 180))}</p>
      <p class="sr-meta small">${esc(d.g)}${why ? ` · matched in ${why}` : ''}${d.u ? '' : ' · no page yet'}</p>
      ${related.length ? `<p class="sr-related small">Related: ${related.map((x) => (x.u ? `<a href="${x.u}">${esc(x.c)} ${esc(x.n)}</a>` : `${esc(x.c)} ${esc(x.n)}`)).join(' · ')}</p>` : ''}
    </li>`;
  }

  render();
}

const FIELD: Record<string, string> = { c: 'ID', n: 'name', z: 'Chinese name', k: 'keywords', o: 'inputs and outputs', r: 'sources', g: 'group', s: 'summary' };
function matchedIn(r: SearchResult) {
  const fields = new Set(Object.values(r.match).flat());
  fields.delete('n');
  fields.delete('c');
  return [...fields].sort((a, b) => (boost[b as keyof typeof boost] ?? 0) - (boost[a as keyof typeof boost] ?? 0)).slice(0, 2).map((f) => FIELD[f] ?? f).join(', ');
}

function esc(s: string) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function clip(s: string, max: number) {
  if (s.length <= max) return s;
  const cut = s.slice(0, max);
  return cut.slice(0, cut.lastIndexOf(' ')) + '…';
}
/** Wraps the matched words of the name in <mark>. */
function mark(name: string, terms: string[]) {
  const words = terms.filter((t) => !CJK.test(t) && t.length > 1).sort((a, b) => b.length - a.length);
  if (!words.length) return esc(name);
  const re = new RegExp(`(${words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'gi');
  return name.split(re).map((part, i) => (i % 2 ? `<mark>${esc(part)}</mark>` : esc(part))).join('');
}

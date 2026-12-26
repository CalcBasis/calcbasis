/**
 * Search box on /calculations/. Fuzzy, prefix and synonym matching over IDs, names, keywords (English and
 * Chinese), outputs and symbols, standards and summaries. The documents come from /search-index.json;
 * the index is built and searched in a Web Worker (calc-search.worker.ts), so that the page never waits
 * for it. Without JavaScript the areas and groups below stay usable.
 */
import type { Answer, Doc, Hit, Query, Reply } from './calc-search.worker';

const CJK = /[㐀-鿿豈-﫿]/;
const FIELD_ORDER = ['k', 'z', 'r', 'o', 'g', 's'];

const root = document.querySelector<HTMLElement>('[data-search]');
if (root) {
  // The documents (more than 1 MB compressed) load on first use, not with the page.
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

function init(root: HTMLElement) {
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

  const worker = new Worker(new URL('./calc-search.worker.ts', import.meta.url), { type: 'module' });
  let broken = false;
  const fail = () => {
    broken = true;
    if (input.value.trim()) render();
  };
  worker.addEventListener('error', fail);
  worker.addEventListener('message', (e: MessageEvent<Reply>) => {
    if ('failed' in e.data) return fail();
    // An answer to an older query is dropped: the next one is on its way.
    const { q, area: a, openOnly: o } = e.data.query;
    if (q === input.value.trim() && a === area && o === openOnly.checked) show(e.data);
  });

  chips.addEventListener('click', (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-area]');
    if (!b) return;
    area = b.dataset.area ?? '';
    render();
  });
  openOnly.addEventListener('change', render);

  let timer = 0;
  input.addEventListener('input', () => { clearTimeout(timer); timer = window.setTimeout(render, 60); });

  function render() {
    const q = input.value.trim();
    for (const b of chips.querySelectorAll<HTMLButtonElement>('[data-area]')) {
      b.setAttribute('aria-pressed', String((b.dataset.area ?? '') === area));
      if (!q) b.querySelector('[data-count]')!.textContent = '';
    }

    const next = new URL(location.href);
    for (const [k, v] of [['q', q], ['area', area], ['open', openOnly.checked ? '1' : '']]) v ? next.searchParams.set(k, v) : next.searchParams.delete(k);
    history.replaceState(history.state, '', next);

    if (!q || broken) {
      if (catalog) catalog.hidden = false;
      list.hidden = true;
      list.innerHTML = '';
      status.textContent = q ? 'The search could not be loaded. Reload the page, or pick a group below.' : '';
      return;
    }
    if (list.hidden) status.textContent = 'Searching…';
    worker.postMessage({ q, area, openOnly: openOnly.checked } satisfies Query);
  }

  function show({ query: { q }, total, counts, top, related, corrections }: Answer) {
    for (const b of chips.querySelectorAll<HTMLButtonElement>('[data-area]')) {
      b.querySelector('[data-count]')!.textContent = ` ${counts[b.dataset.area ?? ''] ?? 0}`;
    }
    if (catalog) catalog.hidden = true;
    list.hidden = false;
    const read = corrections.map(([from, to]) => ` Read “${from}” as “${to}”.`).join('');
    status.textContent = (top.length
      ? `${total} ${total === 1 ? 'calculation' : 'calculations'}${total > top.length ? `, best ${top.length} shown` : ''}`
      : `No calculation matches “${q}”. Try fewer words, an ID such as B-02, or a standard such as B31.3.`) + (read && top.length ? `.${read}` : read);
    list.innerHTML = top.map((hit, i) => item(hit, i === 0 ? related : [])).join('');
  }

  function item({ doc: d, terms, fields }: Hit, related: Doc[]) {
    const name = mark(d.n, terms);
    const title = d.u ? `<a href="${d.u}">${name}</a>` : `<span>${name}</span>`;
    const why = matchedIn(fields);
    return `<li>
      <div class="sr-head"><span class="mono small">${esc(d.c)}</span>${title}${d.old ? `<span class="badge old">${d.old}</span>` : ''}<span class="badge${d.t === 'open' ? ' solid' : ''}">${d.t === 'open' ? 'Open' : 'Cloud'}</span></div>
      <p class="sr-sum">${esc(clip(d.s, 180))}</p>
      <p class="sr-meta small">${esc(d.g)}${why ? ` · matched in ${why}` : ''}${d.u ? '' : ' · no page yet'}</p>
      ${related.length ? `<p class="sr-related small">Related: ${related.map((x) => (x.u ? `<a href="${x.u}">${esc(x.c)} ${esc(x.n)}</a>` : `${esc(x.c)} ${esc(x.n)}`)).join(' · ')}</p>` : ''}
    </li>`;
  }

  render();
}

const FIELD: Record<string, string> = { z: 'Chinese name', k: 'keywords', o: 'inputs and outputs', r: 'sources', g: 'group', s: 'summary' };
function matchedIn(fields: string[]) {
  return FIELD_ORDER.filter((f) => fields.includes(f)).slice(0, 2).map((f) => FIELD[f]).join(', ');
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

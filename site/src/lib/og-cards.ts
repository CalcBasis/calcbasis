// What the share image of each page says. Keyed by the page path ("/", "/calculations/", ...).
// Everything comes from the catalog, the engine results in generated.json and the notes' front matter,
// so a new calculation or note gets its image without touching this file.
import {
  calculations, date, groups, DOMAINS, domainOf, shortId, isOpen, hasPage, calcUrl, generatedFor, groupUrl, groupsOf, inGroup, domains,
  plainSymbol, quantity, num, unit, type Calculation, type Param, type Value,
} from './catalog';
import { months, monthUrl, monthName, monthCount, changeDates, dayUrl, day } from './changelog';
import { notes, noteUrl, noteRuns, longDate } from './notes';
import { cardVersion, type Card, type CardRow } from './og';
import { t, defaultLocale } from '../i18n';

/** Characters a GIVEN / RESULT line has room for (IBM Plex Mono 26 px in 920 px). */
const ROW_CHARS = 56;
const LETTER: Record<string, string> = { delta: 'δ', epsilon: 'ε', eta: 'η', phi: 'φ', psi: 'ψ', Psi: 'Ψ', Sigma: 'Σ', Gamma: 'Γ', lambda: 'λ', omega: 'ω' };
/** The symbol as plain text with an underscore before the subscript ("F_w,Rd"); the parameter name in words when it has none. */
const symbolOf = (p: Param | undefined, name: string) =>
  (plainSymbol(p?.symbol_latex) || p?.symbol || '').replace(/\^\*/g, '*').replace(/\b[A-Za-z]+\b/g, (w) => LETTER[w] ?? w) || name.replace(/_/g, ' ');
/** A value in words: choices such as "flare_bevel" are printed without the underscore, which the card would read as a subscript. */
const valueOf = (v: Value) => (typeof v.value === 'string' ? v.value.replace(/_/g, ' ') : quantity(v));
const isQuantity = (v: unknown): v is Value => !!v && typeof v === 'object' && !Array.isArray(v) && 'value' in (v as object) && !Array.isArray((v as Value).value);

/** "a = 5 mm", for as many inputs as fit on one line, in catalog order. Tables and rows of members are left out. */
function given(c: Calculation, inputs: Record<string, unknown>): string[] {
  const parts: string[] = [];
  let used = 0;
  for (const p of c.inputs ?? []) {
    const v = inputs[p.name];
    if (!isQuantity(v)) continue;
    const text = `${symbolOf(p, p.name)} = ${valueOf(v)}`;
    if (text.length > 26) continue;
    if (used + text.length + (parts.length ? 5 : 0) > ROW_CHARS) break;
    used += text.length + (parts.length ? 5 : 0);
    parts.push(text);
  }
  return parts;
}

function openCalc(c: Calculation): Card {
  const f = generatedFor(c)?.featured;
  if (!f) throw new Error(`share image ${c.id}: no featured verification case`);
  // The first numeric output that is not just an input handed back (a thread count, a nominal size).
  const echoes = (o: Param) => (c.inputs ?? []).some((i) => symbolOf(i, i.name) === symbolOf(o, o.name) && isQuantity(f.inputs[i.name]) && f.inputs[i.name].value === f.results[o.name].value);
  const numeric = (c.outputs ?? []).filter((o) => typeof f.results[o.name]?.value === 'number');
  const out = numeric.find((o) => !echoes(o)) ?? numeric[0];
  if (!out) throw new Error(`share image ${c.id}: the featured case has no numeric result`);
  const result = `${symbolOf(out, out.name)} = ${quantity(f.results[out.name])}`;
  const rows: CardRow[] = [];
  const g = given(c, f.inputs);
  if (g.length) rows.push({ label: 'GIVEN', parts: g });
  rows.push({ label: 'RESULT', parts: [result], strong: true });
  const cases = c.verification?.cases;
  return {
    kicker: `CALCULATION · ${shortId(c)}`, title: c.name, rows,
    footer: [groups[c.group].name, 'Open source', cases ? `${cases} verification cases` : ''].filter(Boolean).join(' · '),
    alt: `${c.name}. Verification case ${f.id}: ${result}.`,
  };
}

function closedCalc(c: Calculation): Card {
  const fc = c.featured_cases?.[0];
  const rows: CardRow[] = [];
  let reference = '';
  if (fc) {
    const g = given(c, fc.inputs);
    if (g.length) rows.push({ label: 'GIVEN', parts: g });
    const hit = Object.entries(fc.expect.results ?? {}).find(([, r]) => typeof r.value === 'number');
    if (hit) {
      const [name, r] = hit;
      const u = unit(r.unit);
      reference = `${symbolOf((c.outputs ?? []).find((o) => o.name === name), name)} = ${num(r.value)}${u && u !== '–' ? ' ' + u : ''}`;
      rows.push({ label: 'REFERENCE', parts: [reference], strong: true });
    }
  }
  return {
    kicker: `CALCULATION · ${shortId(c)}`, title: c.name, rows,
    footer: `${groups[c.group].name} · Hosted calculation`,
    alt: `${c.name}. Hosted calculation${reference ? `; published reference case: ${reference}` : ''}.`,
  };
}

const count = (items: Calculation[]) => {
  const open = items.filter(isOpen).length;
  const hosted = items.length - open;
  return `${open} open-source${hosted ? ` and ${hosted} hosted` : ''} calculations`;
};
/** As many names as fit on the footer line. */
const fit = (names: string[], max = 76, more = '') => {
  const out: string[] = [];
  for (const n of names) { if ([...out, n].join(' · ').length > max) break; out.push(n); }
  return out.join(' · ') + (out.length < names.length ? more : '');
};

let cache: Promise<Map<string, Card>> | undefined;
async function build(): Promise<Map<string, Card>> {
  const cards = new Map<string, Card>();
  const s = t(defaultLocale);
  const open = calculations.filter(isOpen);
  const groupNames = domains().flatMap((d) => groupsOf(d).map((g) => groups[g].name));

  cards.set('/', {
    kicker: 'OPEN SOURCE · MCP', title: s.hero.title,
    strap: `${open.length} open calculations with sources, limits and test cases`,
    footer: fit(groupNames),
    alt: `CalcBasis. ${s.hero.title}`,
  });
  cards.set('/calculations/', {
    kicker: 'CATALOGUE', title: 'Engineering calculations: formulas, limits and sources',
    strap: count(calculations), footer: fit(groupNames),
    alt: `CalcBasis catalogue: ${count(calculations)}.`,
  });
  for (const d of domains()) {
    const items = calculations.filter((c) => domainOf(c) === d);
    cards.set(`/calculations/${d}/`, {
      kicker: 'DOMAIN', title: DOMAINS[d].title,
      strap: count(items), footer: fit(groupsOf(d).map((g) => groups[g].name)),
      alt: `${DOMAINS[d].title} on CalcBasis: ${count(items)}.`,
    });
    for (const g of groupsOf(d)) {
      const members = inGroup(d, g);
      cards.set(groupUrl(d, g), {
        kicker: 'GROUP', title: groups[g].name, strap: count(members),
        rows: [{ label: 'INCLUDES', parts: [fit(members.map(shortId), 50, ' · …').replace(/ · /g, '  ')] }],
        footer: DOMAINS[d].name,
        alt: `${groups[g].name}: ${count(members)} on CalcBasis.`,
      });
    }
  }
  for (const c of calculations.filter(hasPage)) cards.set(calcUrl(c)!, isOpen(c) ? openCalc(c) : closedCalc(c));

  const all = await notes();
  for (const n of all) {
    const bars = n.data.shareBars?.length
      ? (() => { const r = noteRuns(n.id); return n.data.shareBars!.map((b) => (b.per
          ? { label: b.label, value: r.n(b.value) / r.n(b.per), text: `${r.f(r.n(b.value) / r.n(b.per))} ${b.unit}` }
          : { label: b.label, value: r.n(b.value), text: r.q(b.value) })); })()
      : undefined;
    cards.set(noteUrl(n), {
      kicker: 'ENGINEERING NOTE', title: n.data.title, bars,
      footer: `By ${n.data.author} · ${longDate(n.data.pubDate)}`,
      alt: `${n.data.title}. An engineering note by ${n.data.author}${bars ? `: ${bars.map((b) => `${b.label} ${b.text}`).join(', ')}` : ''}.`,
    });
  }
  cards.set('/notes/', {
    kicker: 'NOTES', title: 'Engineering notes', strap: 'Worked comparisons and how calculations are verified',
    footer: `${all.length} ${all.length === 1 ? 'note' : 'notes'}`, alt: 'CalcBasis engineering notes.',
  });
  cards.set('/about/', { kicker: 'ABOUT', title: 'About CalcBasis', strap: 'Who builds it and how calculations are checked', alt: 'About CalcBasis.' });
  cards.set('/privacy/', { kicker: 'PRIVACY', title: 'Privacy policy', strap: 'What the website and the MCP server record', alt: 'CalcBasis privacy policy.' });
  cards.set('/agents/', { kicker: 'MCP', title: 'Connect an AI agent to CalcBasis', strap: 'One address for Claude, Cursor, VS Code and other MCP clients', alt: 'Connect an AI agent to CalcBasis over MCP.' });
  cards.set('/errata/', { kicker: 'ERRATA', title: 'Errata: confirmed errors and fixes', strap: 'Affected versions, the fix and the effect on results', alt: 'CalcBasis errata: confirmed errors and fixes.' });
  cards.set('/changelog/', { kicker: 'CHANGELOG', title: 'Changelog: every change to the calculations', strap: 'What changed, why, and whether results changed', alt: 'CalcBasis changelog: every change to the calculations.' });
  for (const m of months) cards.set(monthUrl(m), {
    kicker: 'CHANGELOG', title: `Changelog, ${monthName(m)}`, strap: 'What changed, why, and whether results changed',
    footer: `${monthCount(m)} entries`, alt: `CalcBasis changelog for ${monthName(m)}.`,
  });
  for (const d of changeDates) cards.set(dayUrl(d), {
    kicker: 'CHANGELOG', title: `Changelog, ${date(d)}`, strap: 'What changed, why, and whether results changed',
    footer: `${day(d).count} ${day(d).count === 1 ? 'entry' : 'entries'}`, alt: `CalcBasis changelog for ${date(d)}.`,
  });
  return cards;
}
export const ogCards = () => (cache ??= build());

/** "/calculations/mechanical/w-10-x/" is served as "/og/calculations/mechanical/w-10-x.png"; the home page as "/og/home.png". */
export const ogFile = (path: string) => (path === '/' ? 'home' : path.replace(/^\/|\/$/g, ''));
/** Address and text alternative of a page's share image; undefined when the page has no card of its own. */
export async function ogFor(path: string): Promise<{ url: string; alt: string } | undefined> {
  const card = (await ogCards()).get(path);
  return card && { url: `/og/${ogFile(path)}.png?v=${cardVersion(card)}`, alt: card.alt };
}

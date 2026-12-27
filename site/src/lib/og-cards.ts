// What the share image of each page says. Keyed by the page path ("/", "/calculations/", ...).
// Everything comes from the catalog, the engine results in generated.json and the notes' front matter,
// so a new calculation or note gets its image without touching this file.
import {
  calculations, date, groups, DOMAINS, domainOf, shortId, isOpen, hasPage, calcUrl, generatedFor, groupUrl, groupsOf, inGroup, domains,
  errata, byId, oldEdition, plainSymbol, quantity, num, unit, type Calculation, type Param, type Value,
} from './catalog';
import { months, monthUrl, monthName, monthCount, changeDates, dayUrl, day } from './changelog';
import { notes, noteUrl, noteRuns, longDate } from './notes';
import { comparisons, compareUrl, shareBars } from './compare';
import { all as benchmark, models as benchmarkModels, numericTasks, percent } from './benchmark';
import { cardVersion, PAIR_GAP, type Card, type CardRow } from './og';
import { t, defaultLocale } from '../i18n';
import { figureSvg } from './og-figure';
import { FIGURES } from './figures';
import { SEO } from './seo';
import { calculatorFor } from '../calculators/index.ts';
import { MCP_ENDPOINT } from '../site.config';

/** Characters a GIVEN / RESULT line has room for (IBM Plex Mono 26 px in 920 px). */
const ROW_CHARS = 56;
const LETTER: Record<string, string> = { delta: 'δ', epsilon: 'ε', eta: 'η', phi: 'φ', psi: 'ψ', Psi: 'Ψ', Sigma: 'Σ', Gamma: 'Γ', lambda: 'λ', omega: 'ω' };
/** The symbol as plain text with an underscore before the subscript ("F_w,Rd"); the parameter name in words when it has none. */
const symbolOf = (p: Param | undefined, name: string) =>
  (plainSymbol(p?.symbol_latex) || p?.symbol || '').replace(/\^\*/g, '*').replace(/\b[A-Za-z]+\b/g, (w) => LETTER[w] ?? w) || name.replace(/_/g, ' ');
/** A value in words: choices such as "flare_bevel" are printed without the underscore, which the card would read as a subscript. */
const valueOf = (v: Value) => (typeof v.value === 'string' ? v.value.replace(/_/g, ' ') : quantity(v));
const isQuantity = (v: unknown): v is Value => !!v && typeof v === 'object' && !Array.isArray(v) && 'value' in (v as object) && !Array.isArray((v as Value).value);

/** The same line beside a drawing: a narrower column, up to two lines. */
const NARROW_CHARS = 36;
/** What the page is headed with: the hand-written heading where there is one. */
const headingOf = (c: Calculation) => SEO[c.id]?.heading ?? c.name;
/** A calculation to a replaced edition of a standard says so on its card too, as it does wherever it is listed. */
const kickerOf = (c: Calculation) => {
  const old = oldEdition(c);
  const kind = old ? `${old.toUpperCase()}${old === 'Old edition' ? ', REFERENCE ONLY' : ''}` : isOpen(c) && calculatorFor(c.id) ? 'CALCULATOR' : 'CALCULATION';
  return `${kind} · ${shortId(c)}`;
};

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

/** Characters the footer has room for beside "calcbasis.com". */
const FOOTER_CHARS = 72;
/** The parts of a footer in order of importance; the last ones are left out when the line is full. */
const footerLine = (...parts: string[]) => fit(parts.filter(Boolean), FOOTER_CHARS);

/** The inputs of a card with a drawing: pairs that fit one line, at most two lines. */
function givenLines(parts: string[]): string[] {
  const lines: string[] = [];
  for (const p of parts) {
    const last = lines.at(-1);
    if (last && last.length + p.length + 3 <= NARROW_CHARS) lines[lines.length - 1] = `${last}${PAIR_GAP}${p}`;
    else if (lines.length < 2) lines.push(p);
    else break;
  }
  return lines;
}

function openCalc(c: Calculation, figure?: string): Card {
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
  if (g.length) rows.push({ label: 'GIVEN', parts: figure ? givenLines(g) : g });
  rows.push({ label: 'RESULT', parts: [result], strong: true });
  const cases = c.verification?.cases;
  return {
    kicker: kickerOf(c), title: headingOf(c), rows, figures: figure ? [figure] : undefined,
    footer: footerLine(groups[c.group].name, 'Open source', cases ? `${cases} verification cases` : ''),
    alt: `${headingOf(c)}. Verification case ${f.id}: ${result}.`,
  };
}

function closedCalc(c: Calculation, figure?: string): Card {
  const fc = c.featured_cases?.[0];
  const rows: CardRow[] = [];
  let reference = '';
  if (fc) {
    const g = given(c, fc.inputs);
    if (g.length) rows.push({ label: 'GIVEN', parts: figure ? givenLines(g) : g });
    const hit = Object.entries(fc.expect.results ?? {}).find(([, r]) => typeof r.value === 'number');
    if (hit) {
      const [name, r] = hit;
      const u = unit(r.unit);
      reference = `${symbolOf((c.outputs ?? []).find((o) => o.name === name), name)} = ${num(r.value)}${u && u !== '–' ? ' ' + u : ''}`;
      rows.push({ label: 'REFERENCE', parts: [reference], strong: true });
    }
  }
  return {
    kicker: kickerOf(c), title: headingOf(c), rows, figures: figure ? [figure] : undefined,
    footer: footerLine(groups[c.group].name, 'Hosted calculation'),
    alt: `${headingOf(c)}. Hosted calculation${reference ? `; published reference case: ${reference}` : ''}.`,
  };
}

const count = (items: Calculation[]) => {
  const open = items.filter(isOpen).length;
  const hosted = items.length - open;
  const n = (x: number) => x.toLocaleString('en-US');
  return `${n(open)} open-source${hosted ? ` and ${n(hosted)} hosted` : ''} calculations`;
};
/** As many names as fit on the footer line. */
const fit = (names: string[], max = FOOTER_CHARS, more = '') => {
  const out: string[] = [];
  for (const n of names) { if ([...out, n].join(' · ').length > max) break; out.push(n); }
  return out.join(' · ') + (out.length < names.length ? more : '');
};

/** The drawings of the first four calculations that have one, each drawing once; one drawing when there are fewer than four. */
async function groupFigures(members: Calculation[]): Promise<string[] | undefined> {
  const seen = new Set<string>();
  const ids = members.filter((c) => { const f = FIGURES[c.id]?.figure; if (!f || seen.has(f)) return false; seen.add(f); return true; }).map((c) => c.id);
  if (!ids.length) return undefined;
  return Promise.all(ids.slice(0, ids.length < 4 ? 1 : 4).map(async (id) => (await figureSvg(id))!));
}
/** The drawings on the cards of the home page and the catalogue: four fields of engineering that look different at a glance. */
const COVER = ['mechanical/B-02-long', 'mechanical/M-4003', 'mechanical/P-303', 'mechanical/G-1201'];
const cover = () => Promise.all(COVER.map(async (id) => {
  const svg = byId(id) && await figureSvg(id);
  if (!svg) throw new Error(`share image: ${id} on the cover has no drawing`);
  return svg;
}));

let cache: Promise<Map<string, Card>> | undefined;
async function build(): Promise<Map<string, Card>> {
  const cards = new Map<string, Card>();
  const s = t(defaultLocale);
  const open = calculations.filter(isOpen);
  // One area of each section in turn, so that the line shows how wide the field is.
  const sections = s.scope.sections.map((x) => x.items.map((i) => i.title));
  const areas = Array.from({ length: Math.max(...sections.map((x) => x.length)) }, (_, i) => sections.flatMap((x) => x.slice(i, i + 1))).flat();
  const thousands = (n: number) => n.toLocaleString('en-US');
  const figures = await cover();

  cards.set('/', {
    kicker: 'OPEN SOURCE · MCP', title: s.hero.title,
    strap: `${thousands(open.length)} open calculations with sources, limits and test cases`,
    footer: fit(areas), figures,
    alt: `CalcBasis. ${s.hero.title}`,
  });
  cards.set('/calculations/', {
    kicker: 'CATALOGUE', title: 'Engineering calculations: formulas, limits and sources',
    strap: count(calculations), footer: fit(areas), figures,
    alt: `CalcBasis catalogue: ${count(calculations)}.`,
  });
  for (const d of domains()) {
    const items = calculations.filter((c) => domainOf(c) === d);
    cards.set(`/calculations/${d}/`, {
      kicker: 'DOMAIN', title: DOMAINS[d].title,
      strap: count(items), footer: fit(areas), figures,
      alt: `${DOMAINS[d].title} on CalcBasis: ${count(items)}.`,
    });
    for (const g of groupsOf(d)) {
      const members = inGroup(d, g);
      cards.set(groupUrl(d, g), {
        kicker: 'GROUP', title: groups[g].name, strap: count(members),
        figures: await groupFigures(members),
        footer: DOMAINS[d].name,
        alt: `${groups[g].name}: ${count(members)} on CalcBasis.`,
      });
    }
  }
  for (const c of calculations.filter(hasPage)) cards.set(calcUrl(c)!, isOpen(c) ? openCalc(c, await figureSvg(c.id)) : closedCalc(c, await figureSvg(c.id)));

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
  const compared = await comparisons();
  for (const c of compared) {
    const bars = shareBars(c);
    cards.set(compareUrl(c), {
      kicker: 'CODE COMPARISON', title: c.data.title, bars, footer: c.data.shareRow,
      alt: `${c.data.title}. ${c.data.shareRow}: ${bars.map((b) => `${b.label} ${b.text}`).join(', ')}.`,
    });
  }
  cards.set('/compare/', {
    kicker: 'CODE COMPARISONS', title: 'Design codes compared', strap: 'The same task worked to several codes, side by side',
    footer: fit([...new Set(compared.map((c) => c.data.area))]), alt: 'CalcBasis: design codes compared side by side.',
  });
  const { alone, tools } = benchmark.correct;
  const right = [{ label: 'Alone', value: percent(alone), text: `${percent(alone).toFixed(1)} %` }, { label: 'With CalcBasis', value: percent(tools), text: `${percent(tools).toFixed(1)} %` }];
  cards.set('/benchmarks/', {
    kicker: 'BENCHMARK', title: 'Can language models do engineering calculations?', bars: right,
    footer: `Correct numbers, ${benchmarkModels.length} small models, ${numericTasks.length} questions. Written by CalcBasis.`,
    alt: `CalcBasis benchmark, correct numbers over ${benchmarkModels.length} small models: ${right.map((b) => `${b.label.toLowerCase().replace('calcbasis', 'CalcBasis')} ${b.text}`).join(', ')}.`,
  });
  cards.set('/about/', { kicker: 'ABOUT', title: 'About CalcBasis', rows: [
    { label: 'SOURCES', parts: ['Every calculation names its standard or method'] },
    { label: 'TESTS', parts: ['Worked cases run on every change to the code'] },
    { label: 'ERRORS', parts: ['Confirmed errors are published with the fix'] },
  ], footer: 'Open source · built with AI, directed by Richard', alt: 'About CalcBasis: who builds it and how calculations are checked.' });
  cards.set('/privacy/', { kicker: 'PRIVACY', title: 'Privacy policy', strap: 'What the website and the MCP server record', alt: 'CalcBasis privacy policy.' });
  cards.set('/agents/', { kicker: 'MCP', title: 'Connect an AI agent to CalcBasis', rows: [
    // Verification case B-02S-V1, the example on the home page.
    { label: 'ASK', parts: ['Torque for 40 kN preload in an M12 bolt, K = 0.2?'] },
    { label: 'ANSWER', parts: ['T = 96 N·m, with the source and a validity check'], strong: true },
    { label: 'ADDRESS', parts: [MCP_ENDPOINT.replace('https://', '')] },
  ], footer: 'Claude, Cursor, VS Code and other MCP clients · free public beta', alt: 'Connect an AI agent to CalcBasis over MCP.' });
  cards.set('/errata/', { kicker: 'ERRATA', title: 'Errata: confirmed errors and fixes', strap: 'Affected versions, the fix and the effect on results',
    footer: `${errata.length} confirmed ${errata.length === 1 ? 'error' : 'errors'} so far, each kept on record`, alt: 'CalcBasis errata: confirmed errors and fixes.' });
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

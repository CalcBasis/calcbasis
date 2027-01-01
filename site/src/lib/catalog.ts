import katex from 'katex';
import catalogJson from '../../../catalog.json';
import generatedJson from '../data/generated.json';
// Public description of the closed-source calculations, exported by the private repository's own tooling.
// The site never reads the private repository; it only reads this file.
import closedJson from '../data/closed-catalog.json';
import { SEO } from './seo';

export interface Range {
  hard_min?: number; hard_min_exclusive?: boolean; hard_max?: number; hard_max_exclusive?: boolean;
  soft_min?: number; soft_max?: number; unit?: string; reason?: string;
}
export interface Param {
  name: string; description: string; kind?: 'quantity' | 'choice' | 'table'; required?: boolean;
  symbol?: string; symbol_latex?: string; unit?: string; range?: Range; default?: unknown;
  choices?: string[]; choices_total?: number; also_accepts?: string; row_fields?: Param[]; min_rows?: number; max_rows?: number;
}
export interface Source { title: string; publisher?: string; year?: number; url?: string; license_status: string; note?: string }
export interface Check { id: string; severity: 'hard' | 'soft'; description: string; hint?: string }
export interface Calculation {
  id: string; name: string; tier: 'open' | 'cloud' | 'enterprise'; availability: 'available' | 'hosted' | 'planned';
  summary: string; related: string[]; group: string; slug: string; guidance: string; updated: string;
  version?: string; available_versions?: string[]; review_status?: string;
  inputs?: Param[]; outputs?: Param[]; intermediates?: Param[];
  formulas?: { text: string; latex: string }[];
  assumptions?: string[]; limitations?: string[]; applicability_checks?: Check[]; sources?: Source[];
  verification?: { cases: number; by_kind: Record<string, number>; file: string };
  featured_case?: string; methods?: string[]; note?: string; keywords?: string[];
  featured_cases?: PublishedCase[];
  changes?: Change[];
}
/** One entry of a calculation's public change history (newest first in the catalog). */
export interface Change {
  version?: string; date: string; kind?: 'added' | 'correction' | 'change' | 'verification' | 'maintenance';
  summary: string; reason?: string; effect_on_results?: string; erratum?: string; reported_by?: string;
  references?: { type: 'issue' | 'pull_request'; number: number; url: string }[];
}
/** A verification case of a closed-source calculation that is published in full. */
export interface PublishedCase {
  id: string; title: string; kind: string; source: string; inputs: Record<string, unknown>;
  expect: { results?: Record<string, { value: number | string; unit?: string; rel_tol?: number; abs_tol?: number }>; warnings?: string[]; no_warnings?: boolean };
}
export interface Value { value: number | string | unknown[]; unit?: string; units?: Record<string, string>; description?: string; symbol?: string; default?: boolean }
export interface Featured {
  id: string; title: string; kind: string; source: string;
  inputs: Record<string, Value>; defaults_used: { param: string; reason: string }[];
  results: Record<string, Value>; intermediates: Record<string, Value>;
  warnings: { code: string; message: string }[];
}
export interface Generated {
  cases: { id: string; title: string; kind: string }[];
  featured: Featured;
}
export interface Erratum { id: string; date: string; calculation: string; affected: string; fixed_in: string; description: string; effect: string; reported_by: string }

const catalog = catalogJson as unknown as {
  engine_version: string;
  engine_changes?: Change[];
  groups: Record<string, { name: string; description: string }>;
  calculations: Calculation[];
};
/** The engine's notice on a calculation that follows an old edition of a standard (calcbasis/editions.py). */
export interface EditionNotice {
  status: 'superseded' | 'partly_superseded' | 'transition';
  message: string;
  editions: { cited: string; current: string | null; status: 'superseded' | 'transition'; source: string; checked: string }[];
}
const generated = generatedJson as unknown as { calculations: Record<string, Generated>; editions: Record<string, EditionNotice>; errata: Erratum[] };

const closed = Object.fromEntries((closedJson as unknown as { calculations: Calculation[] }).calculations.map((c) => [c.id, c]));
/** Catalog entries; a closed-source calculation is completed with its exported public description where there is one. */
export const calculations: Calculation[] = catalog.calculations.map((c) => (c.availability !== 'available' && closed[c.id] ? { ...c, ...closed[c.id], updated: c.updated } : c));
export const groups = catalog.groups;
export const engineChanges: Change[] = catalog.engine_changes ?? [];
export const CHANGE_KIND: Record<string, string> = {
  added: 'Added', correction: 'Correction', change: 'Change', verification: 'Verification', maintenance: 'Maintenance',
};
/** Every change of every calculation, newest first; entries of one day keep the catalog order. */
export const allChanges: { calc: Calculation; change: Change }[] = calculations
  .flatMap((calc) => (calc.changes ?? []).map((change) => ({ calc, change })))
  .map((x, i) => ({ x, i }))
  .sort((a, b) => b.x.change.date.localeCompare(a.x.change.date) || a.i - b.i)
  .map(({ x }) => x);
/**
 * The errata log: every correction in the change history, completed with the affected versions from ERRATA.md.
 * A row of ERRATA.md without a matching correction is still listed, so nothing confirmed can go missing.
 */
export interface LoggedErratum extends Erratum { references: NonNullable<Change['references']>; fix?: string; reason?: string }
export const errata: LoggedErratum[] = (() => {
  const rows = new Map(generated.errata.map((e) => [e.id, e]));
  const fromChanges = allChanges
    .filter(({ change }) => change.kind === 'correction')
    .map(({ calc, change }) => {
      const row = change.erratum ? rows.get(change.erratum) : undefined;
      if (change.erratum) rows.delete(change.erratum);
      return {
        id: change.erratum ?? '–', date: change.date, calculation: calc.id, affected: row?.affected ?? '–',
        fixed_in: change.version ?? row?.fixed_in ?? '–', description: row?.description ?? change.reason ?? change.summary,
        effect: change.effect_on_results ?? row?.effect ?? '–', reported_by: change.reported_by ?? row?.reported_by ?? '–',
        references: change.references ?? [], fix: change.summary, reason: change.reason,
      };
    });
  return [...fromChanges, ...[...rows.values()].map((e) => ({ ...e, references: [] }))]
    .sort((a, b) => b.date.localeCompare(a.date) || b.id.localeCompare(a.id));
})();
export const engineVersion = catalog.engine_version;

export const DOMAINS: Record<string, { name: string; title: string; intro: string; scope: string[]; notCovered: string[] }> = {
  mechanical: {
    name: 'Mechanical',
    title: 'Mechanical, structural and process engineering calculations',
    intro:
      'Calculations for machines, piping, pressure vessels, process and thermal equipment, and structures, each with its formulas, limits, sources and verification cases.',
    scope: [
      'Machines and manufacturing: bolts, welds, gears, bearings, hydraulics, machining, cranes and conveyors.',
      'Piping, pressure vessels, heat exchangers, storage tanks, pumps, fans and compressors.',
      'Process and thermal: separators, distillation, reactors, drying, heat transfer and air conditioning.',
      'Structures: loads, steel, aluminium, concrete, foundations, masonry and timber.',
      'Rules of American, European, Chinese and other codes, where a calculation says so.',
    ],
    notCovered: [
      'Finite-element analysis, or any check that needs the full geometry of a part.',
      'Certification or sign-off. Results are for reference and must be reviewed by a qualified engineer.',
    ],
  },
};

export const domainOf = (c: Calculation) => c.id.split('/')[0];
export const shortId = (c: Calculation) => c.id.split('/')[1];
export const isOpen = (c: Calculation) => c.availability === 'available';
export const byId = (id: string) => calculations.find((c) => c.id === id);
export const generatedFor = (c: Calculation) => generated.calculations[c.id];
export const editionNotice = (c: Calculation): EditionNotice | undefined => generated.editions[c.id];
/** Label of a calculation that follows a replaced or withdrawn edition, shown wherever it is listed. */
export const oldEdition = (c: Calculation): string | undefined => ({ superseded: 'Old edition', partly_superseded: 'Partly old edition', transition: undefined })[editionNotice(c)?.status ?? 'transition'];
export const groupUrl = (domain: string, group: string) => `/calculations/${domain}/${group}/`;
/** Open calculations have a page; closed ones have a read-only page once their public description is exported. */
export const hasPage = (c: Calculation) => isOpen(c) || !!closed[c.id];
export const calcUrl = (c: Calculation) => (hasPage(c) ? `/calculations/${domainOf(c)}/${c.slug}/` : undefined);
export const inGroup = (domain: string, group: string) => calculations.filter((c) => domainOf(c) === domain && c.group === group);
export const domains = () => [...new Set(calculations.map(domainOf))];
export const groupsOf = (domain: string) => [...new Set(calculations.filter((c) => domainOf(c) === domain).map((c) => c.group))];

export function tex(latex: string, display = false) {
  return katex.renderToString(latex, { displayMode: display, throwOnError: true, strict: 'error' });
}

const UNIT: Record<string, string> = { '1': '–', percent: '%', deg: '°', degC: '°C' };
export function unit(u?: string) {
  if (u === undefined || u === null || u === '') return '';
  if (UNIT[u]) return UNIT[u];
  return u.replace(/\*\*2/g, '²').replace(/\*\*3/g, '³').replace(/\*\*4/g, '⁴').replace(/\*/g, '·').replace(/deg/g, '°');
}
export function num(v: unknown): string {
  if (typeof v !== 'number') return String(v);
  if (!Number.isFinite(v)) return String(v);
  if (v === 0) return '0';
  const r = Number(v.toPrecision(5));
  const a = Math.abs(r);
  if (a >= 1e7 || a < 1e-4) return r.toExponential(3).replace('e', ' × 10^').replace('+', '');
  const s = String(r);
  const [i, f] = s.split('.');
  const grouped = a >= 10000 ? i.replace(/\B(?=(\d{3})+(?!\d))/g, ' ') : i;
  return f ? `${grouped}.${f}` : grouped;
}
export function quantity(v: Value): string {
  if (Array.isArray(v.value)) return `${v.value.length} row${v.value.length === 1 ? '' : 's'}`;
  const u = unit(v.unit);
  if (typeof v.value !== 'number') return String(v.value);
  return u && u !== '–' ? `${num(v.value)}${u === '%' || u === '°' ? '' : ' '}${u}` : num(v.value);
}
export function rangeText(r?: Range): string {
  if (!r) return '';
  const parts: string[] = [];
  const u = unit(r.unit);
  const w = (n: number) => `${num(n)}${u && u !== '–' ? ' ' + u : ''}`;
  if (r.hard_min !== undefined && r.hard_max !== undefined) {
    parts.push(`${r.hard_min_exclusive ? 'above' : 'from'} ${num(r.hard_min)} ${r.hard_max_exclusive ? 'to below' : 'to'} ${w(r.hard_max)}`);
  } else if (r.hard_min !== undefined) parts.push(`${r.hard_min_exclusive ? '>' : '≥'} ${w(r.hard_min)}`);
  else if (r.hard_max !== undefined) parts.push(`${r.hard_max_exclusive ? '<' : '≤'} ${w(r.hard_max)}`);
  if (r.soft_min !== undefined && r.soft_max !== undefined) parts.push(`usual ${num(r.soft_min)} to ${w(r.soft_max)}`);
  else if (r.soft_min !== undefined) parts.push(`usually ≥ ${w(r.soft_min)}`);
  else if (r.soft_max !== undefined) parts.push(`usually ≤ ${w(r.soft_max)}`);
  return parts.join('; ');
}
export const KIND: Record<string, string> = {
  hand_calculation: 'Hand calculation', published: 'Published value', cross_check: 'Cross-check', boundary: 'Boundary', reject: 'Must reject',
};
export const LICENSE: Record<string, string> = {
  method_cited: 'Method cited', own_derivation: 'Own derivation', public_domain: 'Public domain',
};
export function date(iso: string) {
  return new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
}
/** Turn "mechanical/B-05" mentions in catalog prose into links (or plain short ids for closed ones). */
export function linkIds(text: string, domain = 'mechanical'): string {
  const esc = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  // "mechanical/B-05" and a bare "B-05" both link to that calculation's page, where it has one.
  return esc.replace(/(?<![\w/-])(?:([a-z]+)\/)?([A-Z]-\d+(?:-[a-z]+)?)(?![\w-])/g, (m, d, id) => {
    const c = byId(`${d ?? domain}/${id}`);
    if (!c) return m;
    const url = calcUrl(c);
    return url ? `<a href="${url}">${shortId(c)}</a>` : shortId(c);
  });
}
export function firstSentence(s: string) {
  const m = s.match(/^.*?[.!?](?=\s|$)/);
  return m ? m[0] : s;
}

const GREEK: Record<string, string> = { mu: 'μ', theta: 'θ', Delta: 'Δ', delta: 'δ', alpha: 'α', beta: 'β', gamma: 'γ', sigma: 'σ', tau: 'τ', rho: 'ρ', nu: 'ν', eta: 'η', Phi: 'Φ', Theta: 'Θ', Sigma: 'Σ', xi: 'ξ', pi: 'π', zeta: 'ζ', epsilon: 'ε', varepsilon: 'ε', varphi: 'φ', phi: 'φ', psi: 'ψ', omega: 'ω', Omega: 'Ω', kappa: 'κ', chi: 'χ', lambda: 'λ', ell: 'ℓ', perp: '⊥', parallel: '∥' };
/** A catalog symbol in LaTeX as plain text, e.g. "\\mu_{\\mathrm{th}}" becomes "μ_th". Used to match figure labels. */
export function plainSymbol(latex?: string): string {
  if (!latex) return '';
  return latex
    .replace(/\\bar\{x\}/g, 'x̄').replace(/\\bar\{y\}/g, 'ȳ')
    .replace(/\\mathrm\{([^}]*)\}/g, '$1').replace(/\\operatorname\{([^}]*)\}/g, '$1')
    .replace(/\\([A-Za-z]+)/g, (_, n) => GREEK[n] ?? n)
    .replace(/[{}]/g, '');
}

const BRAND = ' | CalcBasis';
/**
 * "Name | CalcBasis" when the whole title stays within 65 characters, otherwise the name alone.
 * The name is never shortened to make room for the site name.
 */
export function brandTitle(name: string): string {
  return name.length + BRAND.length <= 65 ? `${name}${BRAND}` : name;
}
/** Title for the browser tab and the search result: the hand-written one where there is one, else the name with the site name. */
export function metaTitle(c: Calculation): string {
  return SEO[c.id]?.title ?? brandTitle(c.name);
}
const SENTENCES = /(?<=[.!?])\s+(?=[A-Z])/;
/** Whole sentences up to max characters; the whole first sentence when it alone is longer. */
export function clip(text: string, max = 160): string {
  let out = '';
  for (const s of text.split(SENTENCES)) {
    if ((out ? out.length + 1 : 0) + s.length > max) break;
    out = out ? `${out} ${s}` : s;
  }
  return out || text.split(SENTENCES)[0];
}
const ID = /(?<![\w/-])(?:[a-z]+\/)?([A-Z]-\d+(?:-[a-z]+)?)(?![\w-])/g;
/** Ids of other calculations of the catalog that a text names, in order of appearance. */
export function idsIn(text: string, domain = 'mechanical'): string[] {
  return [...text.matchAll(ID)].map((m) => `${domain}/${m[1]}`).filter((id, i, all) => byId(id) && all.indexOf(id) === i);
}
const namesCalc = (text: string) => idsIn(text).length > 0;
/**
 * Meta description, from the summary at the top of the page.
 * The first sentence; a second one is added when the first is shorter than 110 characters and both fit in 155,
 * or when the first is shorter than 60 characters.
 * A first sentence longer than 160 characters is ended where its list of results starts (the colon) or
 * at the start of a clause, never inside a list or a bracket, and closed with a full stop; where there is
 * no such place, or fewer than 80 characters would be left, the whole sentence is used (a search engine
 * shortens a long description itself). Nothing is cut inside a clause and no ellipsis is added.
 * Calculation ids mean nothing in a search result: a bracket or a closing clause that names one is left out.
 * A hand-written description in seo.ts replaces all of this.
 */
export function metaDescription(c: Calculation, max = 160): string {
  const own = SEO[c.id]?.description;
  if (own) return own;
  const balanced = (h: string) => (h.match(/\(/g)?.length ?? 0) === (h.match(/\)/g)?.length ?? 0);
  const sentences = c.summary.split(SENTENCES).map((x) => x.trim());
  // Brackets that only point at another calculation, e.g. "(G-3301)" or "(mechanical/W-15)".
  let first = sentences[0].replace(/\s*\(([^()]*)\)/g, (m, inner) => (namesCalc(inner) ? '' : m));
  // A closing clause that names another calculation, e.g. ", using the heat balance of P-802".
  while (namesCalc(first)) {
    const at = [...first.matchAll(ID)].find((m) => byId(`mechanical/${m[1]}`))!.index!;
    const comma = first.lastIndexOf(', ', at);
    if (comma < 40 || !balanced(first.slice(0, comma))) break;
    first = `${first.slice(0, comma).replace(/,?\s+(?:and|or)$/, '')}.`;
  }
  if (first.length > max) {
    // Too little is left when the cut comes early: then the whole sentence says more than a stub does.
    const colon = first.indexOf(': ');
    let cut = colon >= 80 && colon < max ? colon : -1;
    if (cut < 0 && colon < 0) for (const m of first.matchAll(/, (?=(?:with|for|from|by|in|including|using|which|where|when|plus|to|as|so|on)\b)/g)) if (m.index! >= 80 && m.index! < max && balanced(first.slice(0, m.index!))) cut = m.index!;
    if (cut > 0) first = `${first.slice(0, cut).replace(/,?\s+(?:and|or)$/, '')}.`;
  }
  const second = sentences[1];
  // A first sentence under 60 characters says too little alone: the second one follows whatever its length.
  if (second && !namesCalc(second) && (first.length < 60 || (first.length < 110 && first.length + 1 + second.length <= 155))) return `${first} ${second}`;
  return first;
}
/**
 * Up to max calculations to read next: the ones the catalog names as related, then the ones the page's
 * own text refers to. Only calculations that have a page. The rest of the group is one link away (pager and group page).
 */
export function relatedTo(c: Calculation, max = 6): Calculation[] {
  const text = [c.summary, c.guidance, ...(c.assumptions ?? []), ...(c.limitations ?? []), ...(c.inputs ?? []).map((p) => p.description)].join(' ');
  const ids = [...c.related, ...idsIn(text, domainOf(c))].filter((id, i, all) => id !== c.id && all.indexOf(id) === i);
  return ids.map(byId).filter((x): x is Calculation => !!x && hasPage(x)).slice(0, max);
}

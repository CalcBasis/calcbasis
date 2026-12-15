import katex from 'katex';
import catalogJson from '../../../catalog.json';
import generatedJson from '../data/generated.json';
// Public description of the closed-source calculations, exported by the private repository's own tooling.
// The site never reads the private repository; it only reads this file.
import closedJson from '../data/closed-catalog.json';

export interface Range {
  hard_min?: number; hard_min_exclusive?: boolean; hard_max?: number; hard_max_exclusive?: boolean;
  soft_min?: number; soft_max?: number; unit?: string; reason?: string;
}
export interface Param {
  name: string; description: string; kind?: 'quantity' | 'choice' | 'table'; required?: boolean;
  symbol?: string; symbol_latex?: string; unit?: string; range?: Range; default?: unknown;
  choices?: string[]; row_fields?: Param[]; min_rows?: number; max_rows?: number;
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
  featured_case?: string; methods?: string[]; note?: string;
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
const generated = generatedJson as unknown as { calculations: Record<string, Generated>; errata: Erratum[] };

const closed = Object.fromEntries((closedJson as unknown as { calculations: Calculation[] }).calculations.map((c) => [c.id, c]));
/** Catalog entries; a closed-source calculation is completed with its exported public description where there is one. */
export const calculations: Calculation[] = catalog.calculations.map((c) => (c.availability !== 'available' && closed[c.id] ? { ...c, ...closed[c.id] } : c));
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
export const errata: (Erratum & { references: NonNullable<Change['references']> })[] = (() => {
  const rows = new Map(generated.errata.map((e) => [e.id, e]));
  const fromChanges = allChanges
    .filter(({ change }) => change.kind === 'correction')
    .map(({ calc, change }) => {
      const row = change.erratum ? rows.get(change.erratum) : undefined;
      if (change.erratum) rows.delete(change.erratum);
      return {
        id: change.erratum ?? '–', date: change.date, calculation: calc.id, affected: row?.affected ?? '–',
        fixed_in: change.version ?? row?.fixed_in ?? '–', description: change.summary,
        effect: change.effect_on_results ?? row?.effect ?? '–', reported_by: change.reported_by ?? row?.reported_by ?? '–',
        references: change.references ?? [],
      };
    });
  return [...fromChanges, ...[...rows.values()].map((e) => ({ ...e, references: [] }))].sort((a, b) => b.date.localeCompare(a.date));
})();
export const engineVersion = catalog.engine_version;

export const DOMAINS: Record<string, { name: string; intro: string; scope: string[]; notCovered: string[] }> = {
  mechanical: {
    name: 'Mechanical',
    intro:
      'Calculations for mechanical design and manufacturing: threads, bolted joints and welded joints, each with its formulas, limits, sources and verification cases.',
    scope: [
      'ISO metric and unified inch threads, tightening torque and preload, bolt stress and strength.',
      'Fillet and butt welds, weld groups, and welding procedure quantities such as preheat and heat input.',
      'Design resistances to EN 1993-1-8 and weld strength to AISC 360 where a calculation says so.',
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

const GREEK: Record<string, string> = { mu: 'μ', theta: 'θ', Delta: 'Δ', delta: 'δ', alpha: 'α', beta: 'β', gamma: 'γ', sigma: 'σ', tau: 'τ', rho: 'ρ', nu: 'ν', Phi: 'Φ', Sigma: 'Σ', perp: '⊥', parallel: '∥' };
/** A catalog symbol in LaTeX as plain text, e.g. "\\mu_{\\mathrm{th}}" becomes "μ_th". Used to match figure labels. */
export function plainSymbol(latex?: string): string {
  if (!latex) return '';
  return latex
    .replace(/\\bar\{x\}/g, 'x̄').replace(/\\bar\{y\}/g, 'ȳ')
    .replace(/\\mathrm\{([^}]*)\}/g, '$1')
    .replace(/\\([A-Za-z]+)/g, (_, n) => GREEK[n] ?? n)
    .replace(/[{}]/g, '');
}

/**
 * Title for the browser tab and the search result: the calculation name, then the site name once.
 * Google sets no length limit and shortens long title links itself, so the name is never cut here.
 */
/** "Name | CalcBasis", or the name alone when the suffix would push the title past about 60 characters (search results cut it there). */
export function brandTitle(name: string): string {
  return `${name} | CalcBasis`.length <= 60 ? `${name} | CalcBasis` : name;
}
export function metaTitle(c: Calculation): string {
  return brandTitle(c.name);
}
/** Whole sentences up to max characters; the first sentence cut at a word when it alone is longer. */
export function clip(text: string, max = 160): string {
  let out = '';
  for (const s of text.split(/(?<=[.!?])\s+(?=[A-Z])/)) {
    if ((out ? out.length + 1 : 0) + s.length > max) break;
    out = out ? `${out} ${s}` : s;
  }
  return out || `${text.slice(0, text.lastIndexOf(' ', max - 2)).replace(/[,;:\s]+$/, '')}…`;
}
/**
 * Meta description: what the calculation is, then what it returns, in at most about 160 characters.
 * Whole sentences of the summary are used while they fit. A first sentence that is too long is cut
 * where its list of results starts (the colon) or at the start of a clause, never inside a list or
 * a bracket; if no such place exists it is cut at a word and marked with an ellipsis. A short
 * result is completed with the names of the outputs.
 */
export function metaDescription(c: Calculation, max = 160): string {
  const text = c.summary.replace(/\b[a-z]+\/([A-Z]-\d+(?:-[a-z]+)?)\b/g, '$1');
  const sentences = text.split(/(?<=[.!?])\s+(?=[A-Z])/).map((x) => x.trim());
  let out = '';
  for (const sentence of sentences) {
    if ((out ? out.length + 1 : 0) + sentence.length > max) break;
    out = out ? `${out} ${sentence}` : sentence;
  }
  if (!out) {
    const first = sentences[0];
    const balanced = (h: string) => (h.match(/\(/g)?.length ?? 0) === (h.match(/\)/g)?.length ?? 0);
    const colon = first.indexOf(':');
    let cut = colon >= 40 && colon < max ? colon : -1;
    if (cut < 0) for (const m of first.matchAll(/, (?=(?:with|for|from|by|in|including|using|which|where|when|plus|to|as|so|on)\b)/g)) if (m.index! >= 60 && m.index! < max && balanced(first.slice(0, m.index!))) cut = m.index!;
    if (cut > 0) out = `${first.slice(0, cut).replace(/,?\s+(?:and|or)$/, '')}.`;
    else {
      let head = first.slice(0, first.lastIndexOf(' ', max - 2));
      while (!balanced(head)) head = head.slice(0, head.lastIndexOf('(')).trimEnd();
      out = `${head.replace(/[,;:\s]+$/, '')}…`;
    }
  }
  // Short: say what comes back, using the output names.
  const names = (c.outputs ?? []).map((o) => o.name.replace(/_/g, ' '));
  if (out.length < 105 && names.length && !out.endsWith('…')) {
    let list = '';
    for (const [i, name] of names.entries()) {
      const next = list ? `${list}, ${name}` : name;
      if (out.length + ' Returns '.length + next.length + 1 > max) break;
      list = next;
      if (i === 5) break;
    }
    if (list) out = `${out} Returns ${list}.`;
  }
  return out;
}

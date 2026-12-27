import causesJson from '../data/errata-causes.json';
import { errata, type LoggedErratum } from './catalog';

/**
 * What the errata page, /errata.json and the feed count. The root cause of each erratum is recorded by hand in
 * data/errata-causes.json, after reading the entry; check-site.mjs fails when a new erratum has none. Who found an
 * error is read from the "Reported by" text of the entry itself.
 */
export const CAUSES = {
  formula: { label: 'Formula', meaning: 'An equation, or the way its parts are combined, was wrong or too simple.' },
  value: { label: 'Coefficient or table value', meaning: 'A number did not match the source, or was applied to the wrong material, curve or class.' },
  case: { label: 'Case not covered', meaning: 'The method was right, but one load direction, position, shape, material or zero value was not handled.' },
  input_check: { label: 'Missing input check', meaning: 'An input that should be refused, such as a fraction for a count, was accepted.' },
  unit: { label: 'Unit conversion', meaning: 'A value was left in another unit than the one stated or needed.' },
  edition: { label: 'Outdated source', meaning: 'The values came from a withdrawn edition of the standard.' },
  description: { label: 'Description', meaning: 'The coefficients were right, but the text said to use one where another applies.' },
} as const;
export type Cause = keyof typeof CAUSES | 'not_recorded';

export const FINDERS = {
  own_review: 'Found in our own review',
  ai_agent: 'Found by an AI agent test',
  other: 'Reported by others',
  not_recorded: 'Finder not recorded',
} as const;
export type Finder = keyof typeof FINDERS;

const recorded = causesJson as Record<string, string>;
export const causeOf = (e: LoggedErratum): Cause => (Object.hasOwn(CAUSES, recorded[e.id] ?? '') ? (recorded[e.id] as Cause) : 'not_recorded');
export const causeLabel = (c: Cause) => (c === 'not_recorded' ? 'Not recorded' : CAUSES[c].label);
export function finderOf(e: LoggedErratum): Finder {
  if (!e.reported_by || e.reported_by === '–') return 'not_recorded';
  if (/\bAI agent\b/i.test(e.reported_by)) return 'ai_agent';
  if (/\bour own review\b/i.test(e.reported_by)) return 'own_review';
  return 'other';
}

const count = <K extends string>(keys: K[], of: (e: LoggedErratum) => K) =>
  keys.map((key) => ({ key, count: errata.filter((e) => of(e) === key).length })).filter((x) => x.count > 0);
/** Largest group first; causes that no erratum has are left out. */
export const byCause = count([...Object.keys(CAUSES), 'not_recorded'] as Cause[], causeOf).sort((a, b) => b.count - a.count);
export const byFinder = count(Object.keys(FINDERS) as Finder[], finderOf);

/** Address of one entry on the errata page. */
export const erratumUrl = (e: LoggedErratum) => `/errata/#${e.id}`;

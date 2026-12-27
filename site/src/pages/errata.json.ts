import type { APIRoute } from 'astro';
import { errata, byId, calcUrl } from '../lib/catalog';
import { CAUSES, FINDERS, byCause, byFinder, causeLabel, causeOf, erratumUrl, finderOf } from '../lib/errata';

/** The errata log for programs: the same entries and the same counts as /errata/. */
export const GET: APIRoute = ({ site }) => {
  const abs = (path: string) => new URL(path, site).href;
  const orNull = (s?: string) => (s && s !== '–' ? s : null);
  const body = {
    title: 'CalcBasis errata',
    description: 'Confirmed errors in released CalcBasis calculations. Entries are permanent.',
    url: abs('/errata/'),
    feed: abs('/errata/rss.xml'),
    updated: errata[0]?.date ?? null,
    count: errata.length,
    by_cause: byCause.map((c) => ({ cause: c.key, label: causeLabel(c.key), meaning: c.key === 'not_recorded' ? null : CAUSES[c.key].meaning, count: c.count })),
    by_finder: byFinder.map((f) => ({ found_by: f.key, label: FINDERS[f.key], count: f.count })),
    errata: errata.map((e) => {
      const c = byId(e.calculation);
      const page = c && calcUrl(c);
      return {
        id: e.id,
        url: abs(erratumUrl(e)),
        date: e.date,
        calculation: e.calculation,
        calculation_name: c?.name ?? null,
        calculation_url: page ? abs(page) : null,
        affected_versions: orNull(e.affected),
        fixed_in: orNull(e.fixed_in),
        cause: causeOf(e),
        description: e.description,
        fix: e.fix ?? null,
        effect_on_results: orNull(e.effect),
        found_by: finderOf(e),
        reported_by: orNull(e.reported_by),
        references: e.references,
      };
    }),
  };
  return new Response(`${JSON.stringify(body, null, 2)}\n`, { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};

import rss from '@astrojs/rss';
import { errata, byId } from '../../lib/catalog';
import { erratumUrl } from '../../lib/errata';

export function GET(context) {
  return rss({
    title: 'CalcBasis errata',
    description: 'Confirmed errors in released CalcBasis calculations, with the affected versions, the fix and the effect on results.',
    site: context.site,
    trailingSlash: false,
    items: errata.map((e) => ({
      title: `${e.id}: ${e.calculation.split('/')[1]} ${byId(e.calculation)?.name ?? ''}`.trim(),
      description: `${e.description} Effect on results: ${e.effect} Affected: ${e.affected}. Fixed in: ${e.fixed_in}.`,
      pubDate: new Date(`${e.date}T00:00:00Z`),
      link: erratumUrl(e),
    })),
    customData: '<language>en</language>',
  });
}

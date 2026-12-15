import rss from '@astrojs/rss';
import { notes, noteUrl } from '../../lib/notes';

export async function GET(context) {
  const all = await notes();
  return rss({
    title: 'CalcBasis engineering notes',
    description: 'Worked comparisons, how calculations are verified, and what we find when the numbers do not agree.',
    site: context.site,
    items: all.map((n) => ({ title: n.data.title, description: n.data.description, pubDate: n.data.pubDate, link: noteUrl(n), author: n.data.author })),
    customData: '<language>en</language>',
  });
}

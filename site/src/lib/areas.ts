// The engineering areas of the site, filled from the catalog: texts from src/i18n, counts and groups by id prefix.
// The home page, /calculations/ and /calculations/mechanical/ show the same areas.
import { t, type Locale } from '../i18n';
import { calculations, groups, groupUrl } from './catalog';

/** An area lists the catalog's calculations with its id prefix, by group. Areas without calculations are left out. */
export function areaSections(locale: Locale) {
  return t(locale).scope.sections.map(({ title, items }) => ({
    title,
    items: items.map((item) => {
      const calcs = calculations.filter((c) => c.id.startsWith(`mechanical/${item.idPrefix}`));
      const byGroup = [...new Set(calcs.map((c) => c.group))].map((g) => ({
        href: groupUrl('mechanical', g), name: groups[g].name, description: groups[g].description, n: calcs.filter((c) => c.group === g).length,
      }));
      return { ...item, growing: 'inProgress' in item && item.inProgress, n: calcs.length, groups: byGroup };
    }).filter((item) => item.n > 0),
  }));
}

// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import mdx from '@astrojs/mdx';
import { readFileSync, readdirSync } from 'node:fs';

// lastmod for calculation pages comes from the catalog (date of the newest recorded change of each calculation).
const catalog = JSON.parse(readFileSync(new URL('../catalog.json', import.meta.url), 'utf8'));
const updated = new Map(catalog.calculations.map((c) => [`/calculations/${c.id.split('/')[0]}/${c.slug}/`, c.updated]));
const latest = (path, date) => { if (date && !(updated.get(path) >= date)) updated.set(path, date); };
// A group page has the newest date of its own calculations; pages that count or list all of them have the newest of all.
for (const c of catalog.calculations) {
  latest(`/calculations/${c.id.split('/')[0]}/${c.group}/`, c.updated);
  for (const page of ['/', '/calculations/', `/calculations/${c.id.split('/')[0]}/`]) latest(page, c.updated);
}
// Changes to a calculation page itself (a calculator, new tables) that are no change to the calculation.
const pageUpdates = JSON.parse(readFileSync(new URL('./src/data/page-updates.json', import.meta.url), 'utf8'));
for (const [path, date] of Object.entries(pageUpdates)) latest(path, date);

// lastmod for notes comes from their front matter (updatedDate, else pubDate).
const notesDir = new URL('./src/content/notes/', import.meta.url);
for (const f of readdirSync(notesDir).filter((n) => n.endsWith('.mdx'))) {
  const fm = readFileSync(new URL(f, notesDir), 'utf8').split('---')[1] ?? '';
  const d = /^updatedDate:\s*(\S+)/m.exec(fm)?.[1] ?? /^pubDate:\s*(\S+)/m.exec(fm)?.[1];
  if (d) updated.set(`/notes/${f.replace(/\.mdx$/, '')}/`, new Date(d).toISOString());
}
// lastmod for the changelog: its newest change; for a month or a day page, the newest of that month or day.
const changes = catalog.calculations.flatMap((c) => c.changes ?? []);
for (const { date } of [...changes, ...(catalog.engine_changes ?? [])]) {
  for (const page of ['/changelog/', `/changelog/${date.slice(0, 7)}/`, `/changelog/${date}/`]) latest(page, date);
}
for (const c of changes) if (c.kind === 'correction') latest('/errata/', c.date);
const newestNote = [...updated].filter(([k]) => k.startsWith('/notes/')).map(([, v]) => v).sort().at(-1);

// Locales live in src/i18n/. English is served at the root; add a locale
// here and in src/i18n/index.ts to publish it under /<locale>/.
export default defineConfig({
  site: 'https://calcbasis.com',
  trailingSlash: 'always',
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
    routing: { prefixDefaultLocale: false },
  },
  integrations: [
    mdx(),
    sitemap({
      i18n: { defaultLocale: 'en', locales: { en: 'en' } },
      filter: (page) => !page.endsWith('/404/'),
      serialize(item) {
        const path = new URL(item.url).pathname;
        const lastmod = (path === '/notes/' ? newestNote : undefined) ?? updated.get(path);
        return lastmod ? { ...item, lastmod } : item;
      },
    }),
  ],
});
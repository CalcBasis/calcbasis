// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import mdx from '@astrojs/mdx';
import { readFileSync, readdirSync } from 'node:fs';

// lastmod for calculation pages comes from the catalog (git commit time of each calculation).
const catalog = JSON.parse(readFileSync(new URL('../catalog.json', import.meta.url), 'utf8'));
const updated = new Map(catalog.calculations.map((c) => [`/calculations/${c.id.split('/')[0]}/${c.slug}/`, c.updated]));
const newest = catalog.calculations.map((c) => c.updated).sort().at(-1);

// lastmod for notes comes from their front matter (updatedDate, else pubDate).
const notesDir = new URL('./src/content/notes/', import.meta.url);
for (const f of readdirSync(notesDir).filter((n) => n.endsWith('.mdx'))) {
  const fm = readFileSync(new URL(f, notesDir), 'utf8').split('---')[1] ?? '';
  const d = /^updatedDate:\s*(\S+)/m.exec(fm)?.[1] ?? /^pubDate:\s*(\S+)/m.exec(fm)?.[1];
  if (d) updated.set(`/notes/${f.replace(/\.mdx$/, '')}/`, new Date(d).toISOString());
}
// lastmod for the changelog month pages: the newest change of that month.
for (const d of catalog.calculations.flatMap((c) => (c.changes ?? []).map((ch) => ch.date)).concat((catalog.engine_changes ?? []).map((c) => c.date))) {
  const key = `/changelog/${d.slice(0, 7)}/`;
  if (!updated.has(key) || updated.get(key) < d) updated.set(key, d);
}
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
        const lastmod = (path === '/notes/' ? newestNote : undefined) ?? updated.get(path) ?? (path.startsWith('/calculations/') || ['/', '/changelog/', '/errata/'].includes(path) ? newest : undefined);
        return lastmod ? { ...item, lastmod } : item;
      },
    }),
  ],
});
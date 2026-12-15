// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { readFileSync } from 'node:fs';

// lastmod for calculation pages comes from the catalog (git commit time of each calculation).
const catalog = JSON.parse(readFileSync(new URL('../catalog.json', import.meta.url), 'utf8'));
const updated = new Map(catalog.calculations.map((c) => [`/calculations/${c.id.split('/')[0]}/${c.slug}/`, c.updated]));
const newest = catalog.calculations.map((c) => c.updated).sort().at(-1);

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
    sitemap({
      i18n: { defaultLocale: 'en', locales: { en: 'en' } },
      filter: (page) => !page.endsWith('/404/'),
      serialize(item) {
        const path = new URL(item.url).pathname;
        const lastmod = updated.get(path) ?? (path.startsWith('/calculations/') || path === '/changelog/' ? newest : undefined);
        return lastmod ? { ...item, lastmod } : item;
      },
    }),
  ],
});
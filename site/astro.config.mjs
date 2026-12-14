// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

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
    }),
  ],
});
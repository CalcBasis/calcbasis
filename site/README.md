# calcbasis.com

The CalcBasis website: a static [Astro](https://astro.build) site served from Cloudflare Workers static assets.

People read this site; agents use CalcBasis through MCP. A few calculation pages have a calculator (see below).

## Develop

```sh
cd site
npm ci
npm run dev      # local dev server
npm run build    # writes dist/
```

## Layout

- `src/i18n/` holds all copy. `en.ts` is the source; `index.ts` explains how to add a language.
- `src/styles/global.css` holds the design tokens (colors, type) at the top.
- `src/layouts/Base.astro` holds the `<head>`: title, description, canonical, hreflang, Open Graph and JSON-LD.
- `public/` holds `robots.txt`, `llms.txt`, icons and the share image.

## Deploy

`.github/workflows/site.yml` builds on every pull request that touches `site/`, and deploys on pushes to `main`. The deploy needs two repository secrets: `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. Without them the deploy step is skipped.

The site is live at calcbasis.com. `cloudflare.config.ts` names the Worker and attaches the domain; `www` redirects to the apex through a Cloudflare redirect rule. `LAUNCHED` in `src/site.config.ts` controls `noindex`.

Each calculation page also answers at its short id, for example `/calculations/mechanical/w-900/`. Cloudflare allows 2000 static rules in `_redirects`, so the first 1900 have a rule. All have a small redirect page written by `scripts/short-id-pages.mjs`, which serves the rest and the addresses without the final slash.

`public/_headers` sets long-lived caching for hashed assets and the security headers, including the Content-Security-Policy. `scripts/check-site.mjs` fails the build when a page holds something the policy would block, and prints the new hash after an edit of the inline script in `Base.astro`. `www` only redirects, through a rule on the zone, so its headers are set in the Cloudflare dashboard.

After a deploy, `scripts/indexnow.mjs` sends the added, updated and removed pages to [IndexNow](https://www.indexnow.org), which passes them to Bing, Yandex and other engines, but not Google. It compares the sitemap from before the deploy with the new one. `public/<key>.txt` proves that the site is ours; the key is public by design. To change it, rename the file, edit its content and `KEY` in the script. A failure shows a warning on the run and does not fail the deploy.

## Calculators on calculation pages

`src/calculators/` holds small TypeScript copies of a few open calculations. They run in the browser, so they need no server and no exception in the Content-Security-Policy. `scripts/export_calculators.py` runs the engine on a grid of inputs and on the verification cases, and `scripts/check-calculators.mjs` compares the copy with it: results, warnings, refusals, limits and unit conversions. A difference, or a new version of the calculation, fails the build.

To add one: write `src/calculators/<name>.ts` and list it in `index.ts`, add its cases to `CASES` in `export_calculators.py`, its text to `calculators` in `src/i18n/en.ts`, its page to `src/data/page-updates.json`, its title and description to `src/lib/seo.ts`, and its tables or charts, if any, to `extra` in `src/components/calc/CalcPage.astro`. `page-updates.json` holds the dates of changes to a page that are no change to the calculation; they count for `lastmod`.

## Page size and dates

Googlebot reads only the first 2 MB of an HTML page. `/calculations/` and `/calculations/mechanical/` therefore list areas and groups, the group pages list the calculations, and the changelog has a page per day. `scripts/check-site.mjs` fails the build when a page is over 1.5 MB.

`lastmod` in the sitemap comes from the change history in `catalog.json`: a calculation page has the date of its newest entry (or of `src/data/page-updates.json`), a group page the newest date in the group.

## Content rules

- Say what exists today. Mark anything planned as planned, and mark example output as illustrative.
- No FAQ structured data (Google retired FAQ rich results in 2026) and no pages made only to match query variations.

# calcbasis.com

The CalcBasis website: a static [Astro](https://astro.build) site served from Cloudflare Workers static assets.

People read this site; agents use CalcBasis through MCP. There is no calculator UI here.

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

## Content rules

- Say what exists today. Mark anything planned as planned, and mark example output as illustrative.
- No FAQ structured data (Google retired FAQ rich results in 2026) and no pages made only to match query variations.

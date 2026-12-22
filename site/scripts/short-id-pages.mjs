// Writes a redirect page for each short id that has no rule in _redirects, for example
// /calculations/mechanical/w-900/ -> /calculations/mechanical/w-900-nozzle-weld-strength-paths/.
// Runs after check-site.mjs, because these pages are not content: they are not in the sitemap and have no share image.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const { short_id_pages: pages } = JSON.parse(readFileSync(new URL('src/data/generated.json', root), 'utf8'));

for (const [from, to] of pages) {
  const dir = new URL(`dist${from}`, root);
  if (existsSync(dir)) throw new Error(`${from} is already a page`);
  if (!existsSync(new URL(`dist${to}index.html`, root))) throw new Error(`${from} leads to ${to}, which was not built`);
  mkdirSync(dir, { recursive: true });
  writeFileSync(
    new URL('index.html', dir),
    `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Moved to ${to}</title>
<link rel="canonical" href="https://calcbasis.com${to}">
<meta http-equiv="refresh" content="0; url=${to}">
<p>This page is at <a href="${to}">${to}</a>.</p>
</html>
`,
  );
}
console.log(`short-id pages: ${pages.length} written`);

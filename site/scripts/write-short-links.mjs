// Writes a forwarding page at every short-id address, for example
// /calculations/mechanical/b-01/ -> /calculations/mechanical/b-01-thread-geometry/.
// Runs after check-site.mjs, so the checks see only the real pages.
//
// These used to be 301 rules in public/_redirects. Cloudflare static assets accept at most
// 2000 static redirect rules, and the catalog grew past that (deploy error 100324).
// A meta refresh of 0 seconds with a canonical link is read by search engines as a permanent move.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const links = JSON.parse(readFileSync(new URL('src/data/short-links.json', root), 'utf8'));
const esc = (s) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const problems = [];
let written = 0;
for (const { from, to } of links) {
  if (!existsSync(new URL(`dist${to}index.html`, root))) { problems.push(`${from}: target ${to} was not built`); continue; }
  const file = new URL(`dist${from}index.html`, root);
  if (existsSync(file)) { problems.push(`${from}: a page already exists at this address`); continue; }
  const url = `https://calcbasis.com${to}`;
  mkdirSync(new URL(`dist${from}`, root), { recursive: true });
  writeFileSync(file, `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="${esc(url)}">
<meta http-equiv="refresh" content="0; url=${esc(to)}">
<script>location.replace(${JSON.stringify(to)} + location.search + location.hash)</script>
</head>
<body><p>This calculation is at <a href="${esc(to)}">${esc(url)}</a>.</p></body>
</html>
`);
  written += 1;
}
if (problems.length) {
  console.error(problems.join('\n'));
  process.exit(1);
}
console.log(`short links: ${written} forwarding pages`);

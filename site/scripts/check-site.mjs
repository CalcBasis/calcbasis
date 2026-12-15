// Checks the built site against the catalog. Run after `astro build`; a failure fails the build.
// Content rules for a calculation page (a page must be worth reading on its own):
// summary, guidance, at least one formula, one source, assumptions, limits and a worked example.
import { readFileSync, existsSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const read = (p) => readFileSync(new URL(p, root), 'utf8');
const catalog = JSON.parse(read('../catalog.json'));
const generated = JSON.parse(read('src/data/generated.json'));
const problems = [];
const open = catalog.calculations.filter((c) => c.availability === 'available');

for (const c of open) {
  const need = { summary: c.summary, guidance: c.guidance, formulas: c.formulas?.length, sources: c.sources?.length, assumptions: c.assumptions?.length, limitations: c.limitations?.length, example: generated.calculations[c.id]?.featured };
  for (const [k, v] of Object.entries(need)) if (!v) problems.push(`${c.id}: missing ${k}`);
  const file = `dist/calculations/${c.id.split('/')[0]}/${c.slug}/index.html`;
  if (!existsSync(new URL(file, root))) { problems.push(`${c.id}: no page at ${file}`); continue; }
  const html = read(file);
  const text = html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<annotation[\s\S]*?<\/annotation>/g, '').replace(/<[^>]+>/g, ' ');
  for (const bad of ['undefined', 'NaN', '[object Object]', 'katex-error']) if (text.includes(bad) || (bad === 'katex-error' && html.includes(bad))) problems.push(`${c.id}: page contains "${bad}"`);
  if ((html.match(/<h1[\s>]/g) ?? []).length !== 1) problems.push(`${c.id}: page must have exactly one h1`);
  if (!html.includes('/issues/new/choose')) problems.push(`${c.id}: no link to report a problem`);
}
// Closed-source calculations: a read-only page built from the exported public description.
// Only entries the public catalog lists as hosted count: a calculation that has since become open source
// is built from the public catalog, whatever an older copy of the export says.
const closed = JSON.parse(read('src/data/closed-catalog.json')).calculations.filter((c) => catalog.calculations.some((x) => x.id === c.id && x.availability !== 'available'));
for (const c of closed) {
  for (const k of ['summary', 'guidance']) if (!c[k]) problems.push(`${c.id}: missing ${k}`);
  for (const k of ['formulas', 'sources', 'assumptions', 'limitations', 'featured_cases']) if (!c[k]?.length) problems.push(`${c.id}: missing ${k}`);
  const file = `dist/calculations/${c.id.split('/')[0]}/${c.slug}/index.html`;
  if (!existsSync(new URL(file, root))) { problems.push(`${c.id}: no page at ${file}`); continue; }
  const html = read(file);
  const text = html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<annotation[\s\S]*?<\/annotation>/g, '').replace(/<[^>]+>/g, ' ');
  for (const bad of ['undefined', 'NaN', '[object Object]']) if (text.includes(bad)) problems.push(`${c.id}: page contains "${bad}"`);
  if (!html.includes('closed source')) problems.push(`${c.id}: page does not say it is closed source`);
  if (html.includes('AGPL-3.0</dd>')) problems.push(`${c.id}: closed page claims the AGPL licence`);
}
const sitemap = read('dist/sitemap-0.xml');
for (const c of open) if (!sitemap.includes(`/${c.slug}/</loc><lastmod>`)) problems.push(`${c.id}: not in the sitemap with a lastmod`);

// Change history: every recorded change must be on the calculation's page and in the changelog, with its references.
const changelog = existsSync(new URL('dist/changelog/index.html', root)) ? read('dist/changelog/index.html') : '';
if (!changelog) problems.push('no page at dist/changelog/index.html');
for (const c of catalog.calculations) {
  const file = `dist/calculations/${c.id.split('/')[0]}/${c.slug}/index.html`;
  const html = existsSync(new URL(file, root)) ? read(file) : '';
  for (const ch of c.changes ?? []) for (const r of ch.references ?? []) {
    if (html && !html.includes(`href="${r.url}"`)) problems.push(`${c.id}: change history does not link ${r.url}`);
    if (!changelog.includes(`href="${r.url}"`)) problems.push(`${c.id}: changelog does not link ${r.url}`);
  }
  if (html && (c.changes ?? []).length && !html.includes('Change history')) problems.push(`${c.id}: page has no change history`);
  for (const ch of c.changes ?? []) if (ch.kind === 'correction' && ch.erratum && !read('dist/errata/index.html').includes(ch.erratum)) problems.push(`${c.id}: ${ch.erratum} is not on the errata page`);
}

// Errata: only real entries. Each one names a calculation of the catalog and a real date.
for (const e of generated.errata) {
  if (!catalog.calculations.some((c) => c.id === e.calculation)) problems.push(`errata: ${e.id} names ${e.calculation}, which is not in the catalog`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(e.date)) problems.push(`errata: ${e.id} has no valid date`);
}
if (/YYYY-MM-DD|B-00/.test(read('dist/errata/index.html'))) problems.push('errata: the page shows the template row of ERRATA.md');

// Every hosted calculation in the catalog should have its public description; say so when one is missing.
for (const c of catalog.calculations) if (c.availability !== 'available' && !closed.some((x) => x.id === c.id)) console.warn(`check-site: note: ${c.id} is hosted but has no entry in closed-catalog.json; it is listed without a page`);

if (problems.length) { console.error(`check-site: ${problems.length} problem(s)\n` + problems.join('\n')); process.exit(1); }
console.log(`check-site: ${open.length} open and ${closed.length} closed calculation pages pass`);

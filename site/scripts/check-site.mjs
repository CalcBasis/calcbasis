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
  if (!html.includes('Pending engineering review') && c.review_status === 'pending_engineering_review') problems.push(`${c.id}: review status is not shown`);
}
// Closed-source calculations: a read-only page built from the exported public description.
const closed = JSON.parse(read('src/data/closed-catalog.json')).calculations.filter((c) => catalog.calculations.some((x) => x.id === c.id));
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

if (problems.length) { console.error(`check-site: ${problems.length} problem(s)\n` + problems.join('\n')); process.exit(1); }
console.log(`check-site: ${open.length} open and ${closed.length} closed calculation pages pass`);

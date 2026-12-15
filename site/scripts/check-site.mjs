// Checks the built site against the catalog. Run after `astro build`; a failure fails the build.
// Content rules for a calculation page (a page must be worth reading on its own):
// summary, guidance, at least one formula, one source, assumptions, limits and a worked example.
import { readFileSync, existsSync, readdirSync } from 'node:fs';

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
  // The export is a copy. When the public catalog records a newer version of a hosted calculation, the copy is stale.
  const semver = (v) => String(v).split('.').map(Number);
  const newer = (x, y) => { const [p, q] = [semver(x), semver(y)]; for (let i = 0; i < 3; i++) if ((p[i] ?? 0) !== (q[i] ?? 0)) return (p[i] ?? 0) > (q[i] ?? 0); return false; };
  const latest = (catalog.calculations.find((x) => x.id === c.id).changes ?? []).map((h) => h.version).filter(Boolean).reduce((m, v) => (m && !newer(v, m) ? m : v), '');
  if (latest && c.version !== latest) problems.push(`${c.id}: closed-catalog.json has version ${c.version}, the public catalog records ${latest}; copy the current export to site/src/data/closed-catalog.json`);
}
const sitemap = read('dist/sitemap-0.xml');
for (const c of open) if (!sitemap.includes(`/${c.slug}/</loc><lastmod>`)) problems.push(`${c.id}: not in the sitemap with a lastmod`);

// Change history: every recorded change must be on the calculation's page and in the changelog, with its references.
// The newest days are on /changelog/, every day is on its month page; together they must hold every reference.
if (!existsSync(new URL('dist/changelog/index.html', root))) problems.push('no page at dist/changelog/index.html');
const changelogMonths = readdirSync(new URL('dist/changelog/', root)).filter((d) => /^\d{4}-\d{2}$/.test(d));
const changelog = changelogMonths.map((m) => read(`dist/changelog/${m}/index.html`)).join('\n');
for (const c of catalog.calculations) for (const ch of c.changes ?? []) {
  if (!changelogMonths.includes(ch.date.slice(0, 7))) problems.push(`${c.id}: no changelog page for ${ch.date.slice(0, 7)}`);
}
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

// Notes: each note has a page with one h1, no broken numbers, a byline, and links to the calculations it names;
// each of those calculation pages links back; the feed lists the note.
const notesDir = new URL('src/content/notes/', root);
const feed = existsSync(new URL('dist/notes/rss.xml', root)) ? read('dist/notes/rss.xml') : '';
if (!feed) problems.push('notes: no feed at dist/notes/rss.xml');
for (const f of readdirSync(notesDir).filter((n) => n.endsWith('.mdx'))) {
  const slug = f.replace(/\.mdx$/, '');
  const fm = read(`src/content/notes/${f}`).split('---')[1] ?? '';
  if (/^draft:\s*true/m.test(fm)) continue;
  const file = `dist/notes/${slug}/index.html`;
  if (!existsSync(new URL(file, root))) { problems.push(`note ${slug}: no page at ${file}`); continue; }
  const html = read(file);
  const text = html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<annotation[\s\S]*?<\/annotation>/g, '').replace(/<[^>]+>/g, ' ');
  for (const bad of ['undefined', 'NaN', '[object Object]', 'Infinity']) if (text.includes(bad)) problems.push(`note ${slug}: page contains "${bad}"`);
  if (html.includes('katex-error')) problems.push(`note ${slug}: formula error`);
  if ((html.match(/<h1[\s>]/g) ?? []).length !== 1) problems.push(`note ${slug}: page must have exactly one h1`);
  if (!html.includes('rel="author"')) problems.push(`note ${slug}: no byline`);
  if (!html.includes('"BlogPosting"')) problems.push(`note ${slug}: no BlogPosting data`);
  if (!feed.includes(`/notes/${slug}/`)) problems.push(`note ${slug}: not in the feed`);
  if (!sitemap.includes(`/notes/${slug}/</loc><lastmod>`)) problems.push(`note ${slug}: not in the sitemap with a lastmod`);
  const ids = (/^calcs:\s*\[(.*)\]/m.exec(fm)?.[1] ?? '').split(',').map((x) => x.trim()).filter(Boolean);
  for (const id of ids) {
    const c = catalog.calculations.find((x) => x.id === id);
    if (!c) { problems.push(`note ${slug}: unknown calculation ${id}`); continue; }
    const page = `/calculations/${id.split('/')[0]}/${c.slug}/`;
    if (!html.includes(`href="${page}"`)) problems.push(`note ${slug}: does not link ${page}`);
    const back = `dist${page}index.html`;
    if (existsSync(new URL(back, root)) && !read(back).includes(`href="/notes/${slug}/"`)) problems.push(`${id}: page does not link back to note ${slug}`);
  }
}

// Share images: every page names its own 1200 x 630 PNG of at most 300 KB, with its own text alternative.
// The 404 page has no card of its own and shows the home page's. A note's BlogPosting data names the same image as its og:image.
{
  const pages = [];
  (function walk(dir) {
    for (const e of readdirSync(new URL(dir, root), { withFileTypes: true })) {
      if (e.isDirectory()) walk(`${dir}${e.name}/`);
      else if (e.name.endsWith('.html')) pages.push(`${dir}${e.name}`);
    }
  })('dist/');
  const meta = (html, prop) => new RegExp(`<meta (?:property|name)="${prop}" content="([^"]*)"`).exec(html)?.[1];
  const seen = new Map();
  let images = 0;
  for (const page of pages) {
    const html = read(page);
    const image = meta(html, 'og:image');
    if (!image) { problems.push(`${page}: no og:image`); continue; }
    if (meta(html, 'twitter:image') !== image) problems.push(`${page}: twitter:image differs from og:image`);
    const alt = meta(html, 'og:image:alt');
    if (!alt) problems.push(`${page}: no og:image:alt`);
    const path = new URL(image.replace(/&amp;/g, '&')).pathname;
    if (path === '/og.png') { problems.push(`${page}: uses the general share image`); continue; }
    if (page === 'dist/404.html') continue;
    if (!/[?&]v=[0-9a-f]{10}/.test(image)) problems.push(`${page}: share image address has no content fingerprint`);
    if (seen.has(path)) problems.push(`${page}: shares its image with ${seen.get(path)}`);
    seen.set(path, page);
    if (!existsSync(new URL(`dist${path}`, root))) { problems.push(`${page}: share image ${path} was not built`); continue; }
    const png = readFileSync(new URL(`dist${path}`, root));
    const isPng = png.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
    if (!isPng || png.readUInt32BE(16) !== 1200 || png.readUInt32BE(20) !== 630) problems.push(`${path}: not a 1200 x 630 PNG`);
    if (png.length > 300 * 1024) problems.push(`${path}: ${Math.round(png.length / 1024)} KB, over the 300 KB limit`);
    if (html.includes('"BlogPosting"') && !html.includes(JSON.stringify(image.replace(/&amp;/g, '&')))) problems.push(`${page}: BlogPosting image differs from og:image`);
    images += 1;
  }
  const alts = pages.map((p) => meta(read(p), 'og:image:alt')).filter(Boolean);
  if (new Set(alts).size < alts.length - 1) problems.push('share images: two pages have the same text alternative');
  if (!images) problems.push('share images: none were built');
}

// Every hosted calculation in the catalog should have its public description; say so when one is missing.
for (const c of catalog.calculations) if (c.availability !== 'available' && !closed.some((x) => x.id === c.id)) console.warn(`check-site: note: ${c.id} is hosted but has no entry in closed-catalog.json; it is listed without a page`);

if (problems.length) { console.error(`check-site: ${problems.length} problem(s)\n` + problems.join('\n')); process.exit(1); }
console.log(`check-site: ${open.length} open and ${closed.length} closed calculation pages pass`);

// Checks the built site against the catalog. Run after `astro build`; a failure fails the build.
// Content rules for a calculation page (a page must be worth reading on its own):
// summary, guidance, at least one formula, one source, assumptions, limits and a worked example.
import { createHash } from 'node:crypto';
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';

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
// Home page: every calculation belongs to one of its areas, and an area's text stays one short sentence.
{
  const en = read('src/i18n/en.ts');
  const areas = [...en.matchAll(/title: '([^']+)', text: '([^']+)', idPrefix: '([A-Z]+-)'/g)];
  if (!areas.length) problems.push('home: no areas found in src/i18n/en.ts');
  for (const [, title, text] of areas) if (text.length > 130) problems.push(`home: the text of "${title}" has ${text.length} characters, at most 130; what is covered belongs in the catalog`);
  for (const p of new Set(catalog.calculations.map((c) => /\/([A-Z]+-)/.exec(c.id)[1]))) if (areas.filter((a) => a[3] === p).length !== 1) problems.push(`home: calculations ${p} need exactly one area in src/i18n/en.ts`);
}
const sitemap = read('dist/sitemap-0.xml');
for (const c of open) if (!sitemap.includes(`/${c.slug}/</loc><lastmod>`)) problems.push(`${c.id}: not in the sitemap with a lastmod`);

// Sitemap completeness: every calculation with a page, and every calculation page linked from /calculations/, is in the sitemap, and nothing else is.
{
  const withPage = [...open, ...closed.map((c) => catalog.calculations.find((x) => x.id === c.id))];
  const expected = new Set(withPage.map((c) => `/calculations/${c.id.split('/')[0]}/${c.slug}/`));
  const groupPaths = new Set(catalog.calculations.map((c) => `/calculations/${c.id.split('/')[0]}/${c.group}/`));
  const inSitemap = new Set([...sitemap.matchAll(/<loc>https?:\/\/[^/]+(\/calculations\/[^/]+\/[^/<]+\/)<\/loc>/g)].map((m) => m[1]).filter((u) => !groupPaths.has(u)));
  for (const u of expected) if (!inSitemap.has(u)) problems.push(`sitemap: ${u} is missing`);
  for (const u of inSitemap) if (!expected.has(u)) problems.push(`sitemap: ${u} is not a calculation page of the catalog`);
  if (inSitemap.size !== expected.size) problems.push(`sitemap: ${inSitemap.size} calculation pages, the catalog has ${expected.size} with a page`);
  const index = read('dist/calculations/index.html') + read('dist/calculations/mechanical/index.html') + [...groupPaths].map((g) => read(`dist${g}index.html`)).join('');
  for (const u of new Set([...index.matchAll(/href="(\/calculations\/[^/"]+\/[^/"]+\/)"/g)].map((m) => m[1]))) if (!groupPaths.has(u) && !inSitemap.has(u)) problems.push(`sitemap: ${u} is linked from the calculation lists but missing`);
  // llms.txt states the number of calculations.
  const stated = /There are (\d+) calculations/.exec(read('dist/llms.txt'))?.[1];
  if (Number(stated) !== catalog.calculations.length) problems.push(`llms.txt: says ${stated} calculations, the catalog has ${catalog.calculations.length}`);
}

// Every calculation can be reached from the lists: /calculations/ and the domain page link its group, the group page links it.
// These two pages list groups only, so that they stay short however many calculations there are.
{
  const lists = ['dist/calculations/index.html', ...new Set(catalog.calculations.map((c) => `dist/calculations/${c.id.split('/')[0]}/index.html`))].map((p) => [p, read(p)]);
  const members = new Map();
  for (const c of [...open, ...closed]) {
    const domain = `/calculations/${c.id.split('/')[0]}`;
    const group = `${domain}/${catalog.calculations.find((x) => x.id === c.id).group}/`;
    if (!members.has(group)) members.set(group, read(`dist${group}index.html`));
    if (!members.get(group).includes(`href="${domain}/${c.slug}/"`)) problems.push(`${c.id}: not linked from ${group}`);
  }
  for (const group of members.keys()) for (const [page, html] of lists) if (!html.includes(`href="${group}"`)) problems.push(`${page}: does not link ${group}`);
}

// Page size: Googlebot reads only the first 2 MB (uncompressed) of an HTML page, so links and text after that are lost.
// https://developers.google.com/search/docs/crawling-indexing/googlebot
{
  const LIMIT = 1.5 * 1024 * 1024;
  let largest = [0, ''];
  for (const f of readdirSync(new URL('dist/', root), { recursive: true }).filter((n) => n.endsWith('.html'))) {
    const { size } = statSync(new URL(`dist/${f}`, root));
    if (size > largest[0]) largest = [size, f];
    if (size > LIMIT) problems.push(`dist/${f}: ${(size / 1024 / 1024).toFixed(2)} MB of HTML, at most 1.5 MB; split the page`);
  }
  console.log(`check-site: largest page ${largest[1]}, ${Math.round(largest[0] / 1024)} KB`);
}

// Search titles, descriptions and structured data of every calculation page.
{
  const unescape = (t) => t.replace(/&#39;|&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  const ids = new Set(catalog.calculations.map((c) => c.id.split('/')[1]));
  const meta = (html, prop) => unescape(new RegExp(`<meta (?:property|name)="${prop}" content="([^"]*)"`).exec(html)?.[1] ?? '');
  const seen = new Map();
  for (const c of [...open, ...closed]) {
    const file = `dist/calculations/${c.id.split('/')[0]}/${c.slug}/index.html`;
    if (!existsSync(new URL(file, root))) continue;
    const html = read(file);
    const title = unescape(/<title>([^<]*)<\/title>/.exec(html)?.[1] ?? '');
    const d = meta(html, 'description');
    if (!title) problems.push(`${c.id}: no title`);
    if (seen.has(title)) problems.push(`${c.id}: same title as ${seen.get(title)}`);
    seen.set(title, c.id);
    if (d.length < 50) problems.push(`${c.id}: meta description is missing or too short`);
    if (d.endsWith('…') || d.endsWith('...')) problems.push(`${c.id}: meta description is cut off`);
    const firstOutput = (c.outputs ?? [])[0]?.name.replace(/_/g, ' ');
    if (firstOutput && d.includes(`Returns ${firstOutput},`)) problems.push(`${c.id}: meta description lists output names`);
    for (const m of d.matchAll(/(?<![\w/-])(?:[a-z]+\/)?([A-Z]-\d+(?:-[a-z]+)?)(?![\w-])/g)) if (ids.has(m[1])) problems.push(`${c.id}: meta description names ${m[1]}; write one in src/lib/seo.ts`);
    for (const prop of ['og:description', 'twitter:description']) if (meta(html, prop) !== d) problems.push(`${c.id}: ${prop} differs from the meta description`);
    if (!html.includes('id="glance-h"')) problems.push(`${c.id}: no "At a glance" block`);
    if (html.includes('not open to the public yet') && html.includes('public beta')) problems.push(`${c.id}: page says both that the hosted service is closed and in public beta`);
    let graph = [];
    for (const m of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
      try { graph = graph.concat(JSON.parse(m[1])['@graph'] ?? []); } catch { problems.push(`${c.id}: structured data does not parse`); }
    }
    const article = graph.find((g) => g['@type'] === 'TechArticle');
    const crumbs = graph.find((g) => g['@type'] === 'BreadcrumbList');
    if (!article) problems.push(`${c.id}: no TechArticle data`);
    else {
      if (article.description !== d) problems.push(`${c.id}: TechArticle description differs from the meta description`);
      if (!article.datePublished || !article.dateModified) problems.push(`${c.id}: TechArticle has no datePublished or dateModified`);
      if (!article.citation?.length) problems.push(`${c.id}: TechArticle has no citation`);
      if (article.license && !open.includes(c)) problems.push(`${c.id}: closed page claims a licence in its structured data`);
    }
    if (!crumbs || crumbs.itemListElement.at(-1).name !== c.name) problems.push(`${c.id}: last breadcrumb is not the calculation name`);
  }
  // Every other page: structured data parses and does not carry the old status line.
  const all = [];
  (function walk(dir) { for (const e of readdirSync(new URL(dir, root), { withFileTypes: true })) { if (e.isDirectory()) walk(`${dir}${e.name}/`); else if (e.name.endsWith('.html')) all.push(`${dir}${e.name}`); } })('dist/');
  for (const page of all) {
    const html = read(page);
    if (html.includes('Early development.')) problems.push(`${page}: still says "Early development."`);
    for (const m of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) { try { JSON.parse(m[1]); } catch { problems.push(`${page}: structured data does not parse`); } }
  }
}

// Change history: every recorded change must be on the calculation's page and in the changelog, with its references.
// Every day has a page with all its entries; together they must hold every reference. The month pages list the days.
if (!existsSync(new URL('dist/changelog/index.html', root))) problems.push('no page at dist/changelog/index.html');
const changelogMonths = readdirSync(new URL('dist/changelog/', root)).filter((d) => /^\d{4}-\d{2}$/.test(d));
const changelogDays = readdirSync(new URL('dist/changelog/', root)).filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d));
const changelog = changelogDays.map((d) => read(`dist/changelog/${d}/index.html`)).join('\n');
for (const c of catalog.calculations) for (const ch of c.changes ?? []) {
  if (!changelogMonths.includes(ch.date.slice(0, 7))) problems.push(`${c.id}: no changelog page for ${ch.date.slice(0, 7)}`);
  if (!changelogDays.includes(ch.date)) problems.push(`${c.id}: no changelog page for ${ch.date}`);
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
// /errata.json and the feed hold every entry of the page; each entry has a root cause, and the counts add up.
const errataJson = JSON.parse(read('dist/errata.json'));
const errataFeed = read('dist/errata/rss.xml');
const errataPage = read('dist/errata/index.html');
for (const { id } of generated.errata) if (!errataJson.errata.some((e) => e.id === id)) problems.push(`errata: ${id} is not in errata.json`);
for (const e of errataJson.errata) {
  if (e.cause === 'not_recorded') problems.push(`errata: ${e.id} has no root cause. Add it to site/src/data/errata-causes.json (the causes are in site/src/lib/errata.ts)`);
  if (!errataPage.includes(`id="${e.id}"`)) problems.push(`errata: the page has no row with the anchor ${e.id}`);
  if (!errataFeed.includes(`/errata/#${e.id}<`)) problems.push(`errata: ${e.id} is not in the feed`);
}
for (const key of ['by_cause', 'by_finder']) {
  if (errataJson[key].reduce((s, x) => s + x.count, 0) !== errataJson.errata.length) problems.push(`errata: ${key} in errata.json does not add up`);
}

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

// Comparisons: like the notes, and the CSV file holds the numbers of the table on the page.
{
  const dir = new URL('src/content/compare/', root);
  const hub = read('dist/compare/index.html');
  if (!sitemap.includes('/compare/</loc><lastmod>')) problems.push('compare: the index is not in the sitemap with a lastmod');
  for (const f of readdirSync(dir).filter((n) => n.endsWith('.mdx'))) {
    const slug = f.replace(/\.mdx$/, '');
    const fm = read(`src/content/compare/${f}`).split('---')[1] ?? '';
    if (/^draft:\s*true/m.test(fm)) continue;
    const file = `dist/compare/${slug}/index.html`;
    if (!existsSync(new URL(file, root))) { problems.push(`compare ${slug}: no page at ${file}`); continue; }
    const html = read(file);
    const text = html.replace(/<script[\s\S]*?<\/script>|<annotation[\s\S]*?<\/annotation>/g, '').replace(/<[^>]+>/g, ' ');
    for (const bad of ['undefined', 'NaN', '[object Object]', 'Infinity']) if (text.includes(bad)) problems.push(`compare ${slug}: page contains "${bad}"`);
    if (html.includes('katex-error')) problems.push(`compare ${slug}: formula error`);
    if ((html.match(/<h1[\s>]/g) ?? []).length !== 1) problems.push(`compare ${slug}: page must have exactly one h1`);
    if (!html.includes('"TechArticle"')) problems.push(`compare ${slug}: no TechArticle data`);
    if (!hub.includes(`href="/compare/${slug}/"`)) problems.push(`compare ${slug}: not linked from /compare/`);
    if (!sitemap.includes(`/compare/${slug}/</loc><lastmod>`)) problems.push(`compare ${slug}: not in the sitemap with a lastmod`);
    const csv = `dist/compare/${slug}.csv`;
    if (!existsSync(new URL(csv, root)) || !html.includes(`href="/compare/${slug}.csv"`)) problems.push(`compare ${slug}: no CSV file, or no link to it`);
    for (const id of (/^calcs:\s*\[(.*)\]/m.exec(fm)?.[1] ?? '').split(',').map((x) => x.trim()).filter(Boolean)) {
      const c = catalog.calculations.find((x) => x.id === id);
      if (!c) { problems.push(`compare ${slug}: unknown calculation ${id}`); continue; }
      const page = `/calculations/${id.split('/')[0]}/${c.slug}/`;
      if (!html.includes(`href="${page}"`)) problems.push(`compare ${slug}: does not link ${page}`);
      const back = `dist${page}index.html`;
      if (existsSync(new URL(back, root)) && !read(back).includes(`href="/compare/${slug}/"`)) problems.push(`${id}: page does not link back to comparison ${slug}`);
    }
  }
  // Every internal link of these pages leads to a page or file of the site.
  for (const page of ['dist/compare/index.html', ...readdirSync(new URL('dist/compare/', root), { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => `dist/compare/${e.name}/index.html`)]) {
    for (const [, href] of read(page).matchAll(/href="(\/[^"#?]*)/g)) if (!existsSync(new URL(`dist${href}${href.endsWith('/') ? 'index.html' : ''}`, root))) problems.push(`${page}: broken link ${href}`);
  }
}

// Benchmark: the scores on the page are the counts in results.json, every question is listed, and the page says who wrote it.
{
  const dir = '../benchmarks/llm-engineering-calculations/';
  const results = JSON.parse(read(`${dir}results.json`));
  const html = read('dist/benchmarks/index.html');
  const text = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<[^>]+>/g, ' ');
  for (const bad of ['undefined', 'NaN', '[object Object]', 'Infinity']) if (text.includes(bad)) problems.push(`benchmark: page contains "${bad}"`);
  for (const t of JSON.parse(read(`${dir}tasks.json`)).tasks) if (!html.includes(`id="${t.id}"`)) problems.push(`benchmark: question ${t.id} is not on the page`);
  for (const e of results.entries.filter((x) => x.access === 'openrouter')) {
    if (!html.includes(e.model)) problems.push(`benchmark: ${e.model} is not on the page`);
    const { rate, tasks } = e.summary.numeric_pass;
    const of = tasks * Math.max(...e.replies.map((r) => r.attempt));
    if (!text.includes(`${Math.round(rate * of)} of ${of}`)) problems.push(`benchmark: the score of ${e.model}, ${e.mode}, is not on the page`);
  }
  if (!text.includes('We wrote this benchmark')) problems.push('benchmark: the page does not say who wrote it');
  if (!sitemap.includes('/benchmarks/</loc><lastmod>')) problems.push('benchmark: not in the sitemap with a lastmod');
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

// Cloudflare refuses a deploy with more than 2000 static rules in _redirects; the dry run does not notice it.
// Every calculation page has a redirect page at its short id (short-id-pages.mjs), and a rule must not lead elsewhere.
{
  const rules = read('dist/_redirects').split('\n').filter(Boolean);
  if (rules.length > 2000) problems.push(`_redirects: ${rules.length} rules, Cloudflare allows 2000`);
  const short = new Map(generated.short_id_pages);
  for (const [from, to] of rules.map((r) => r.split(' '))) if (short.get(from) !== to) problems.push(`_redirects: ${from} leads to ${to}`);
  for (const c of [...open, ...closed]) {
    const [domain, id] = c.id.toLowerCase().split('/');
    if (c.slug !== id && short.get(`/calculations/${domain}/${id}/`) !== `/calculations/${domain}/${c.slug}/`) problems.push(`${c.id}: the short address does not lead to its page`);
  }
}

// Share row: every calculation page has one, and it shares the page's own canonical address.
for (const c of [...open, ...closed]) {
  const file = `dist/calculations/${c.id.split('/')[0]}/${c.slug}/index.html`;
  if (!existsSync(new URL(file, root))) continue;
  const html = read(file);
  const canonical = /<link rel="canonical" href="([^"]+)"/.exec(html)?.[1];
  const shared = /<div class="share"[^>]* data-url="([^"]+)"/.exec(html)?.[1];
  if (!shared) problems.push(`${c.id}: no share row`);
  else {
    if (canonical && shared !== canonical) problems.push(`${c.id}: shares ${shared}, not its canonical address`);
    for (const to of ['https://x.com/intent/tweet?', 'https://www.linkedin.com/sharing/share-offsite/?']) if (!html.split(`href="${to}`)[1]?.split('"')[0].includes(`url=${encodeURIComponent(shared)}`)) problems.push(`${c.id}: the link to ${new URL(to).host} does not carry the address of the page`);
  }
}

// Content-Security-Policy (public/_headers): whatever the policy would block on a page fails the build instead.
{
  const policy = /^\s+Content-Security-Policy: (.+)$/m.exec(read('dist/_headers'))?.[1] ?? '';
  if (!policy) problems.push('_headers: no Content-Security-Policy');
  if (policy.length > 1900) problems.push(`_headers: the policy has ${policy.length} characters, Cloudflare allows 2000 a line`);
  const scripts = /(?:^|; )script-src ([^;]+)/.exec(policy)?.[1].split(' ') ?? [];
  if (scripts.includes("'unsafe-inline'") || scripts.includes("'unsafe-eval'")) problems.push('_headers: script-src must not allow unsafe-inline or unsafe-eval');
  const blocked = new Map(); // what -> first page that has it
  const note = (what, page) => { if (!blocked.has(what)) blocked.set(what, page); };
  const own = (address) => address.startsWith('/') && !address.startsWith('//');
  for (const f of readdirSync(new URL('dist/', root), { recursive: true }).filter((n) => n.endsWith('.html'))) {
    const page = `dist/${f}`;
    const html = read(page);
    for (const [, attrs, code] of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)) {
      if (/type="application\/ld\+json"/.test(attrs)) continue; // data, not run
      const src = /\bsrc="([^"]*)"/.exec(attrs)?.[1];
      if (src !== undefined) { if (!own(src)) note(`script from ${src}`, page); continue; }
      const hash = `'sha256-${createHash('sha256').update(code).digest('base64')}'`;
      if (!scripts.includes(hash)) note(`inline script; if it is meant to be there, put ${hash} in script-src`, page);
    }
    // Attributes only: page text may hold these words too.
    const tags = html.replace(/<script\b[\s\S]*?<\/script>/g, '').match(/<[a-z][^>]*>/gi) ?? [];
    for (const tag of tags) {
      const name = /^<([a-z0-9-]+)/i.exec(tag)[1].toLowerCase();
      if (name === 'style') note('<style> element; use a style sheet', page);
      if (['iframe', 'object', 'embed', 'base', 'video', 'audio'].includes(name)) note(`<${name}> element`, page);
      if (/\son[a-z]+="/i.test(tag)) note(`event handler attribute in <${name}>`, page);
      if (/\shref="javascript:/i.test(tag)) note('javascript: link', page);
      const loads = name === 'img' ? /\ssrc="([^"]*)"/.exec(tag) : name === 'link' && /rel="(?:stylesheet|preload|modulepreload|icon|apple-touch-icon)"/.test(tag) ? /\shref="([^"]*)"/.exec(tag) : name === 'form' ? /\saction="([^"]*)"/.exec(tag) : null;
      if (loads && !own(loads[1])) note(`<${name}> with ${loads[1]}`, page);
    }
  }
  for (const [what, page] of blocked) problems.push(`Content-Security-Policy blocks: ${what} (${page})`);
}

// Every hosted calculation in the catalog should have its public description; say so when one is missing.
for (const c of catalog.calculations) if (c.availability !== 'available' && !closed.some((x) => x.id === c.id)) console.warn(`check-site: note: ${c.id} is hosted but has no entry in closed-catalog.json; it is listed without a page`);

if (problems.length) { console.error(`check-site: ${problems.length} problem(s)\n` + problems.join('\n')); process.exit(1); }
console.log(`check-site: ${open.length} open and ${closed.length} closed calculation pages pass`);

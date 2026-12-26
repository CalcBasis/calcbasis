// Tells search engines (Bing, Yandex, Naver, Seznam, Yep and others; not Google) which pages a deploy changed, through
// IndexNow: https://www.indexnow.org/documentation. site.yml runs it around the deploy:
//   node scripts/indexnow.mjs snapshot <file>   before: keep the sitemap that is live now
//   node scripts/indexnow.mjs submit <file>     after: send the pages that differ in the sitemap just deployed
// Add --dry-run to submit to print the pages without sending them.
// Only differences are sent, as the IndexNow FAQ asks. The sitemap still covers everything, so a missed run does no harm.
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const SITE = 'https://calcbasis.com';
const ENDPOINT = 'https://api.indexnow.org/indexnow';
// Not a secret: IndexNow proves ownership by finding the same key at SITE/<key>.txt (site/public/).
export const KEY = 'd5bcaaeee65ce6eebff69f9acb6f9d53';
const MAX_URLS = 10_000; // per request, set by IndexNow

/** The pages of one sitemap file, as { url: lastmod }. */
export function parseSitemap(xml) {
  const pages = {};
  for (const [, entry] of xml.matchAll(/<url>([\s\S]*?)<\/url>/g)) {
    const url = /<loc>([^<]+)<\/loc>/.exec(entry)?.[1];
    if (url) pages[url] = /<lastmod>([^<]+)<\/lastmod>/.exec(entry)?.[1] ?? '';
  }
  return pages;
}

// Pages with content of their own: calculations and notes. The home page, the lists and the changelog take the newest
// date of what they list, so they look changed at almost every deploy.
const hasOwnDate = (url) => /^\/(calculations\/[^/]+|notes)\/[^/]+\/$/.test(new URL(url).pathname);

/** The pages to send: added, removed, or with a newer date of their own. An earlier date is a corrected date, not a change. */
export function changedPages(before, after) {
  const added = Object.keys(after).filter((u) => !(u in before));
  const removed = Object.keys(before).filter((u) => !(u in after));
  const updated = Object.keys(after).filter((u) => u in before && hasOwnDate(u) && !(Date.parse(after[u]) <= Date.parse(before[u])));
  return { added, updated, removed };
}

const samePages = (a, b) => Object.keys(a).length === Object.keys(b).length && Object.keys(a).every((u) => a[u] === b[u]);
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function get(path) {
  const response = await fetch(new URL(path, SITE), { signal: AbortSignal.timeout(30_000), cache: 'no-store' });
  if (!response.ok) throw new Error(`${path} answered ${response.status}`);
  return response.text();
}

/** All pages listed by a sitemap index; load(path) returns a file of the site. */
async function sitemapPages(load) {
  const index = await load('/sitemap-index.xml');
  const files = [...index.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => new URL(m[1]).pathname);
  const pages = Object.assign({}, ...(await Promise.all(files.map(load))).map(parseSitemap));
  if (!Object.keys(pages).length) throw new Error('the sitemap lists no pages');
  return pages;
}

/** Waits until the new sitemap and the key file are live, so that no engine is sent to an old page. */
async function waitForDeploy(expected) {
  for (let attempt = 1; ; attempt++) {
    let problem;
    try {
      if (!samePages(await sitemapPages(get), expected)) problem = 'the live sitemap is not the one in dist/';
      else if ((await get(`/${KEY}.txt`)).trim() !== KEY) problem = 'the live key file does not hold the key';
      else return;
    } catch (error) {
      problem = error.message;
    }
    if (attempt === 10) throw new Error(`nothing sent, ${problem}`);
    await sleep(10_000);
  }
}

async function send(urlList) {
  for (let attempt = 1; ; attempt++) {
    const response = await fetch(ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json; charset=utf-8' },
      body: JSON.stringify({ host: new URL(SITE).host, key: KEY, keyLocation: `${SITE}/${KEY}.txt`, urlList }),
      signal: AbortSignal.timeout(60_000),
    });
    // 200: accepted. 202: accepted, the key is checked later.
    if (response.ok) return response.status;
    // Only a server error is worth a quick retry. After a 429 the engines ask for at least 10 minutes of silence.
    if (response.status < 500 || attempt === 3) throw new Error(`IndexNow answered ${response.status}: ${(await response.text()).slice(0, 300)}`);
    await sleep(attempt * 10_000);
  }
}

async function main([command, file, flag]) {
  if (command === 'snapshot' && file) {
    const pages = await sitemapPages(get);
    writeFileSync(file, JSON.stringify(pages));
    console.log(`IndexNow: ${Object.keys(pages).length} pages live before the deploy`);
  } else if (command === 'submit' && file) {
    const before = JSON.parse(readFileSync(file, 'utf8'));
    const after = await sitemapPages(async (path) => readFileSync(new URL(`../dist${path}`, import.meta.url), 'utf8'));
    const { added, updated, removed } = changedPages(before, after);
    const urls = [...added, ...updated, ...removed];
    console.log(`IndexNow: ${added.length} added, ${updated.length} updated, ${removed.length} removed`);
    if (flag === '--dry-run') return console.log(urls.join('\n'));
    if (!urls.length) return;
    await waitForDeploy(after);
    for (let i = 0; i < urls.length; i += MAX_URLS) {
      const batch = urls.slice(i, i + MAX_URLS);
      console.log(`IndexNow: sent ${batch.length} pages, answer ${await send(batch)}`);
    }
  } else {
    throw new Error('usage: indexnow.mjs snapshot <file> | submit <file> [--dry-run]');
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2)).catch((error) => {
    // ::warning:: shows on the run's page in GitHub Actions.
    console.log(`::warning::IndexNow: ${error.message}`);
    process.exitCode = 1;
  });
}

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { KEY, changedPages, parseSitemap } from './indexnow.mjs';

const site = 'https://calcbasis.com';
const calc = `${site}/calculations/mechanical/b-01-thread-stress-area/`;

test('the key file is published and holds the key', () => {
  assert.match(KEY, /^[a-zA-Z0-9-]{8,128}$/);
  assert.equal(readFileSync(new URL(`../public/${KEY}.txt`, import.meta.url), 'utf8').trim(), KEY);
});

test('reads pages and dates from a sitemap', () => {
  const xml = `<urlset><url><loc>${calc}</loc><lastmod>2026-12-01T00:00:00.000Z</lastmod></url><url><loc>${site}/about/</loc></url></urlset>`;
  assert.deepEqual(parseSitemap(xml), { [calc]: '2026-12-01T00:00:00.000Z', [`${site}/about/`]: '' });
});

test('sends added, removed and updated pages only', () => {
  const day1 = '2026-12-01T00:00:00.000Z';
  const day2 = '2026-12-02T00:00:00.000Z';
  const note = `${site}/notes/one/`;
  const before = { [calc]: day1, [note]: day1, [`${site}/calculations/mechanical/old/`]: day1 };
  const after = { [calc]: day2, [note]: day1, [`${site}/calculations/mechanical/new/`]: day2 };
  assert.deepEqual(changedPages(before, after), {
    added: [`${site}/calculations/mechanical/new/`],
    updated: [calc],
    removed: [`${site}/calculations/mechanical/old/`],
  });
});

test('leaves out pages whose date was corrected to an earlier one', () => {
  assert.deepEqual(changedPages({ [calc]: '2026-12-23T21:44:32.000Z' }, { [calc]: '2026-12-15T00:00:00.000Z' }), { added: [], updated: [], removed: [] });
});

test('leaves out pages that only carry the newest date of what they list', () => {
  const pages = ['/', '/calculations/', '/calculations/mechanical/', '/changelog/', '/changelog/2026-12/', '/errata/', '/notes/'];
  const at = (date) => Object.fromEntries(pages.map((p) => [site + p, date]));
  assert.deepEqual(changedPages(at('2026-12-01T00:00:00Z'), at('2026-12-02T00:00:00Z')), { added: [], updated: [], removed: [] });
});

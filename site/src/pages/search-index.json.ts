import type { APIRoute } from 'astro';
import generatedJson from '../data/generated.json';
import { calculations, groups, shortId, calcUrl, isOpen, oldEdition, plainSymbol } from '../lib/catalog';

/**
 * The documents behind the search box on /calculations/. A Web Worker of the browser builds the index from them
 * on first use (scripts/calc-search.worker.ts), so nothing here depends on the search library.
 * Short keys keep the file small; calc-search.worker.ts names them.
 */
const keywords = (generatedJson as unknown as { keywords?: Record<string, string[]> }).keywords ?? {};

// Once the catalog carries keywords and a Chinese name per calculation, those are used;
// until then the engine's keywords exported with the site data.
type WithZh = { keywords?: string[]; name_zh?: string };

export const GET: APIRoute = () => {
  const docs = calculations.map((c) => ({
    id: c.id,
    c: shortId(c),
    n: c.name,
    s: c.summary,
    g: groups[c.group]?.name ?? c.group,
    k: ((c as WithZh).keywords ?? keywords[c.id] ?? []).join(' · '),
    z: [(c as WithZh).name_zh, (groups[c.group] as WithZh | undefined)?.name_zh].filter(Boolean).join(' · '),
    // Outputs are what people look for ("preload", "friction factor"); symbols catch "Re", "σ", "K_A".
    o: [...new Set([...(c.outputs ?? []), ...(c.inputs ?? [])]
      .flatMap((p) => [p.name.replace(/_/g, ' '), plainSymbol(p.symbol_latex) || p.symbol || '']))]
      .filter(Boolean)
      .join(' · '),
    // The standard or author is at the start of each title ("ASME B31.3 …", "Colebrook …").
    r: [...new Set((c.sources ?? []).map((s) => s.title.split(/[,:(]| — /)[0].trim().slice(0, 80)))].join(' · '),
    u: calcUrl(c) ?? null,
    t: isOpen(c) ? 'open' : 'cloud',
    old: oldEdition(c),
    rel: c.related,
  }));
  return new Response(JSON.stringify(docs), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};

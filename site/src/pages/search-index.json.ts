import type { APIRoute } from 'astro';
import generatedJson from '../data/generated.json';
import { calculations, groups, shortId, calcUrl, isOpen, plainSymbol } from '../lib/catalog';

/**
 * The documents behind the search box on /calculations/. The browser builds the index from them
 * on first use (about 300 documents, a few milliseconds), so nothing here depends on the search library.
 * Short keys keep the file small; search.ts names them.
 */
const keywords = (generatedJson as unknown as { keywords?: Record<string, string[]> }).keywords ?? {};

export const GET: APIRoute = () => {
  const docs = calculations.map((c) => ({
    id: c.id,
    c: shortId(c),
    n: c.name,
    s: c.summary,
    g: groups[c.group]?.name ?? c.group,
    k: (keywords[c.id] ?? []).join(' · '),
    // Outputs are what people look for ("preload", "friction factor"); symbols catch "Re", "σ", "K_A".
    o: [...new Set([...(c.outputs ?? []), ...(c.inputs ?? [])]
      .flatMap((p) => [p.name.replace(/_/g, ' '), plainSymbol(p.symbol_latex) || p.symbol || '']))]
      .filter(Boolean)
      .join(' · '),
    // The standard or author is at the start of each title ("ASME B31.3 …", "Colebrook …").
    r: [...new Set((c.sources ?? []).map((s) => s.title.split(/[,:(]| — /)[0].trim().slice(0, 80)))].join(' · '),
    u: calcUrl(c) ?? null,
    t: isOpen(c) ? 'open' : 'cloud',
    rel: c.related,
  }));
  return new Response(JSON.stringify(docs), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};

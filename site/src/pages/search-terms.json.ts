import type { APIRoute } from 'astro';
import generatedJson from '../data/generated.json';

/** Synonyms and the sounds of Chinese characters, the lists of the engine's own search (search-query.ts reads them). */
export const GET: APIRoute = () =>
  new Response(JSON.stringify((generatedJson as unknown as { search_terms: unknown }).search_terms), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });

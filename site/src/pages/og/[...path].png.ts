// One share image per page, written to /og/<page path>.png when the site is built.
import type { APIRoute, GetStaticPaths } from 'astro';
import { ogCards, ogFile } from '../../lib/og-cards';
import { renderOg, type Card } from '../../lib/og';

export const getStaticPaths: GetStaticPaths = async () =>
  [...(await ogCards())].map(([path, card]) => ({ params: { path: ogFile(path) }, props: { card } }));

export const GET: APIRoute = async ({ props }) =>
  new Response(new Uint8Array(await renderOg(props.card as Card)), { headers: { 'Content-Type': 'image/png' } });

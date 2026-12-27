import type { APIRoute, GetStaticPaths } from 'astro';
import { comparisons, csv, mainTable, type Comparison } from '../../lib/compare';

export const getStaticPaths: GetStaticPaths = async () => (await comparisons()).map((c) => ({ params: { id: c.id }, props: { c } }));
// The byte order mark lets Excel read "°" and "≤" as UTF-8.
export const GET: APIRoute = ({ props }) => new Response('\ufeff' + csv(mainTable(props.c as Comparison)), { headers: { 'content-type': 'text/csv; charset=utf-8' } });

import { psychroSvg } from '../../lib/psychro';

export const GET = () => new Response(psychroSvg('us'), { headers: { 'content-type': 'image/svg+xml; charset=utf-8' } });

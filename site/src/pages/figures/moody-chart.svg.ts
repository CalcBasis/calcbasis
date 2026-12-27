import { moodySvg } from '../../lib/moody';

export const GET = () => new Response(moodySvg(), { headers: { 'content-type': 'image/svg+xml; charset=utf-8' } });

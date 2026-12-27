// The Moody chart as a stand-alone SVG image (/figures/moody-chart.svg), drawn from the Colebrook equation.
import { colebrook, RE_LAMINAR, RE_TURBULENT } from '../calculators/friction.ts';

export const SIZE = { width: 960, height: 700 };
const [LEFT, RIGHT, TOP, BOTTOM] = [78, 872, 40, 612];
const [RE_MIN, RE_MAX, F_MIN, F_MAX] = [600, 1e8, 0.0055, 0.1];
const log = Math.log10;
const X = (re: number) => LEFT + ((log(re) - log(RE_MIN)) / (log(RE_MAX) - log(RE_MIN))) * (RIGHT - LEFT);
const Y = (f: number) => BOTTOM - ((log(f) - log(F_MIN)) / (log(F_MAX) - log(F_MIN))) * (BOTTOM - TOP);

/** Where a point lies on the image, in percent of its width and height; null when it is off the chart. */
export const place = (re: number, f: number): { left: number; top: number } | null =>
  re >= RE_MIN && re <= RE_MAX && f >= F_MIN && f <= F_MAX ? { left: (100 * X(re)) / SIZE.width, top: (100 * Y(f)) / SIZE.height } : null;

const ROUGHNESS = [0.05, 0.04, 0.03, 0.02, 0.015, 0.01, 0.008, 0.006, 0.004, 0.002, 0.001, 0.0006, 0.0004, 0.0002, 0.0001, 0.00005, 0.00001, 0.000005, 0.000001, 0];
const plain = (x: number) => x.toFixed(7).replace(/0+$/, '').replace(/\.$/, '');

export function moodySvg(): string {
  const p = (n: number) => n.toFixed(1);
  const line = (x1: number, y1: number, x2: number, y2: number, extra = '') => `<line x1="${p(x1)}" y1="${p(y1)}" x2="${p(x2)}" y2="${p(y2)}"${extra}/>`;
  const text = (x: number, y: number, body: string, extra = '') => `<text x="${p(x)}" y="${p(y)}"${extra}>${body}</text>`;
  const fine: string[] = [], bold: string[] = [], labels: string[] = [];
  for (let e = 2; e < 8; e++) for (let k = 1; k < 10; k++) {
    const re = k * 10 ** e;
    if (re < RE_MIN) continue;
    (k === 1 ? bold : fine).push(line(X(re), TOP, X(re), BOTTOM));
  }
  for (let e = 3; e <= 8; e++) labels.push(text(X(10 ** e), BOTTOM + 20, `10<tspan dy="-6" font-size="10">${e}</tspan>`, ' text-anchor="middle"'));
  const marks = [0.006, 0.007, 0.008, 0.009, 0.01, 0.015, 0.02, 0.025, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1];
  for (const f of marks) {
    ([0.01, 0.1].includes(f) ? bold : fine).push(line(LEFT, Y(f), RIGHT, Y(f)));
    labels.push(text(LEFT - 8, Y(f) + 4, plain(f), ' text-anchor="end"'));
  }
  const curves = ROUGHNESS.map((rr) => {
    const steps = 90;
    const d = Array.from({ length: steps + 1 }, (_, i) => RE_TURBULENT * (RE_MAX / RE_TURBULENT) ** (i / steps)).map((re, i) => `${i ? 'L' : 'M'}${p(X(re))} ${p(Y(colebrook(re, rr)))}`).join('');
    labels.push(text(RIGHT + 8, Y(colebrook(RE_MAX, rr)) + 4, rr ? plain(rr) : 'smooth'));
    return `<path d="${d}"/>`;
  });
  const [zone, end] = [X(RE_LAMINAR), X(RE_TURBULENT)];
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${SIZE.width} ${SIZE.height}" width="${SIZE.width}" height="${SIZE.height}" font-family="'IBM Plex Sans', Arial, Helvetica, sans-serif" font-size="12" fill="#14232b">
<title>Moody chart: Darcy friction factor against Reynolds number for relative roughness from 0 to 0.05</title>
<rect width="${SIZE.width}" height="${SIZE.height}" fill="#fff"/>
<rect x="${p(zone)}" y="${TOP}" width="${p(end - zone)}" height="${BOTTOM - TOP}" fill="#e9eeec"/>
<g stroke="#dce3e1">${fine.join('')}</g><g stroke="#9aa7ac">${bold.join('')}</g>
<g fill="none" stroke="#14232b" stroke-width="1.4">${curves.join('')}</g>
<g stroke="#b93a0a" stroke-width="2.2">${line(X(640), Y(0.1), zone, Y(64 / RE_LAMINAR))}</g>
<rect x="${LEFT}" y="${TOP}" width="${RIGHT - LEFT}" height="${BOTTOM - TOP}" fill="none" stroke="#14232b" stroke-width="1.5"/>
<g>${labels.join('')}</g>
<g font-size="13" font-weight="600">${text((LEFT + RIGHT) / 2, BOTTOM + 48, 'Reynolds number Re = v·d/ν', ' text-anchor="middle"')}${text(20, (TOP + BOTTOM) / 2, 'Darcy friction factor f', ` text-anchor="middle" transform="rotate(-90 20 ${(TOP + BOTTOM) / 2})"`)}${text(SIZE.width - 8, TOP - 14, 'Relative roughness ε/d', ' text-anchor="end"')}</g>
<g fill="#b93a0a">${text(X(700), Y(0.041), 'Laminar')}${text(X(700), Y(0.041) + 16, 'f = 64/Re')}</g>
<g fill="#56666e">${text((zone + end) / 2, BOTTOM - 26, 'Critical', ' text-anchor="middle"')}${text((zone + end) / 2, BOTTOM - 11, 'zone', ' text-anchor="middle"')}${text(LEFT, SIZE.height - 8, 'calcbasis.com · drawn from the Colebrook equation, f = 64/Re in laminar flow', ' font-size="11"')}</g>
</svg>
`;
}

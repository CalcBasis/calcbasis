/** Involute gear outlines for the figures. Angles in radians, 0 points to the right, the y axis points down. */
const A = (20 * Math.PI) / 180;
const inv = (a: number) => Math.tan(a) - a;

export interface Gear { r: number; ra: number; rb: number; rf: number; half: (radius: number) => number }

export function gear(z: number, m: number, x = 0): Gear {
  const r = (z * m) / 2, rb = r * Math.cos(A);
  const half = (radius: number) => {
    const a = radius > rb ? Math.acos(rb / radius) : 0;
    return (Math.PI / 2 + 2 * x * Math.tan(A)) / z + inv(A) - inv(a);
  };
  return { r, ra: r + m * (1 + x), rb, rf: r - m * (1.25 - x), half };
}

export const point = (cx: number, cy: number, radius: number, angle: number): [number, number] => [
  cx + radius * Math.cos(angle),
  cy + radius * Math.sin(angle),
];

const at = (cx: number, cy: number, radius: number, angle: number) => point(cx, cy, radius, angle).map((v) => v.toFixed(1)).join(' ');

/** Outline of the teeth `from` to `to` (numbers of teeth, tooth 0 centred on `turn`); a full ring closes itself. */
export function outline(cx: number, cy: number, z: number, m: number, x = 0, turn = 0, from = 0, to = z - 1): string {
  const g = gear(z, m, x), step = (2 * Math.PI) / z, foot = Math.max(g.rb, g.rf), n = 7;
  const radii = Array.from({ length: n + 1 }, (_, i) => foot + ((g.ra - foot) * i) / n);
  const parts: string[] = [];
  for (let k = from; k <= to; k += 1) {
    const c = turn + k * step, h = g.half(foot);
    parts.push(`${k === from ? 'M' : 'A' + [g.rf, g.rf].map((v) => v.toFixed(1)).join(' ') + ' 0 0 1 '}${at(cx, cy, g.rf, c - h)}`);
    radii.forEach((q) => parts.push(`L${at(cx, cy, q, c - g.half(q))}`));
    parts.push(`A${g.ra.toFixed(1)} ${g.ra.toFixed(1)} 0 0 1 ${at(cx, cy, g.ra, c + g.half(g.ra))}`);
    [...radii].reverse().forEach((q) => parts.push(`L${at(cx, cy, q, c + g.half(q))}`));
    parts.push(`L${at(cx, cy, g.rf, c + h)}`);
  }
  return parts.join(' ') + (to - from === z - 1 ? ' z' : '');
}

/** Outline of a disc cam with a roller follower for the figures, from a 3-4-5 rise and return. Lengths in px, angles in degrees. */
export interface CamShape { cx: number; cy: number; base: number; roller: number; lift: number; offset?: number; rise?: number; dwell?: number; fall?: number }
const rad = Math.PI / 180;
const law = (x: number) => [x ** 3 * (10 - 15 * x + 6 * x * x), 30 * x * x * (1 - x) ** 2];

/** Lift and its derivative by the angle in radians. */
export function lift(c: CamShape, phi: number): [number, number] {
  const rise = c.rise ?? 110, dwell = c.dwell ?? 50, fall = c.fall ?? 110, p = ((phi % 360) + 360) % 360;
  if (p < rise) { const [f, v] = law(p / rise); return [c.lift * f, c.lift * v / (rise * rad)]; }
  if (p < rise + dwell) return [c.lift, 0];
  if (p < rise + dwell + fall) { const [f, v] = law((p - rise - dwell) / fall); return [c.lift * (1 - f), -c.lift * v / (fall * rad)]; }
  return [0, 0];
}

/** Closed SVG path of the cam (or of the roller centre), turned so that the follower stands at the cam angle `turn`. */
export function camPath(c: CamShape, turn: number, centre = false): string {
  const e = c.offset ?? 0, y0 = Math.sqrt((c.base + c.roller) ** 2 - e * e), pts: string[] = [];
  for (let phi = 0; phi < 360; phi += 3) {
    const [s, v] = lift(c, phi), y = y0 + s, L = Math.hypot(y, v - e), r = centre ? 0 : c.roller;
    const px = e + r * (v - e) / L, py = y - r * y / L, a = (turn - phi) * rad;
    pts.push(`${(c.cx + px * Math.cos(a) - py * Math.sin(a)).toFixed(1)} ${(c.cy - px * Math.sin(a) - py * Math.cos(a)).toFixed(1)}`);
  }
  return `M${pts.join(' L')} z`;
}

/** Roller centre, contact point and pressure angle (radians) at the cam angle `turn`. */
export function follower(c: CamShape, turn: number) {
  const e = c.offset ?? 0, [s, v] = lift(c, turn), y = Math.sqrt((c.base + c.roller) ** 2 - e * e) + s, L = Math.hypot(y, v - e);
  return { x: c.cx + e, y: c.cy - y, kx: c.cx + e + c.roller * (v - e) / L, ky: c.cy - y + c.roller * y / L, alpha: Math.atan2(v - e, y), lift: s };
}

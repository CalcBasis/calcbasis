/** Side view of a coil spring as straight pieces of wire: the near half turns and the far half turns. */
export type Piece = [number, number, number, number];
/** Centre line of the coil at u = 0 … 1: position and direction of the axis (angle in radians, 0 = to the right). */
export type Axis = (u: number) => { x: number; y: number; angle: number };

export function coil(turns: number, radius: number, axis: Axis, first = 1): { near: Piece[]; far: Piece[] } {
  const near: Piece[] = [], far: Piece[] = [], half = Math.round(turns * 2);
  const at = (i: number) => {
    const { x, y, angle } = axis(i / half), side = (i % 2 ? -1 : 1) * first * radius;
    return [x - Math.sin(angle) * side, y + Math.cos(angle) * side];
  };
  for (let i = 0; i < half; i += 1) {
    const [x1, y1] = at(i), [x2, y2] = at(i + 1);
    (i % 2 ? far : near).push([x1, y1, x2, y2]);
  }
  return { near, far };
}
/** Axis from one point straight to another. */
export const straight = (x1: number, y1: number, x2: number, y2: number): Axis => (u) => ({ x: x1 + (x2 - x1) * u, y: y1 + (y2 - y1) * u, angle: Math.atan2(y2 - y1, x2 - x1) });

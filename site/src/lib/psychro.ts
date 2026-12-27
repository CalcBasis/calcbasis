// The psychrometric chart as stand-alone SVG images (/figures/psychrometric-chart.svg in °C and
// /figures/psychrometric-chart-us.svg in °F), drawn from the relations of mechanical/D-1001 at sea level.
import { ATMOSPHERE, humidityAtWetBulb, humidityOf, saturatedHumidity, specificVolume, vaporPressure } from '../calculators/humid-air.ts';
import { fromEngine, toEngine } from '../calculators/units.ts';
import type { System } from '../calculators/view.ts';

export const SIZE = { width: 960, height: 700 };
const [LEFT, RIGHT, TOP, BOTTOM] = [40, 880, 44, 612];
const AXES = {
  metric: { t: 'degC', w: 'g/kg', v: 'm**3/kg', low: -10, high: 50, top: 30, tStep: 5, tFine: 1, wStep: 5, wFine: 1, wet: [-5, 0, 5, 10, 15, 20, 25, 30], volumes: [0.76, 0.78, 0.8, 0.82, 0.84, 0.86, 0.88, 0.9, 0.92, 0.94], tLabel: 'Dry bulb temperature, °C', wLabel: 'Humidity ratio, g of water per kg of dry air', vUnit: 'm³/kg' },
  us: { t: 'degF', w: 'grain/lb', v: 'ft**3/lb', low: 20, high: 120, top: 210, tStep: 10, tFine: 2, wStep: 20, wFine: 5, wet: [20, 30, 40, 50, 60, 70, 80], volumes: [12.5, 13, 13.5, 14, 14.5, 15], tLabel: 'Dry bulb temperature, °F', wLabel: 'Humidity ratio, grains of water per lb of dry air', vUnit: 'ft³/lb' },
} as const;

const scales = (system: System) => {
  const a = AXES[system];
  return {
    a,
    X: (t: number) => LEFT + ((fromEngine(t, 'temperature', a.t) - a.low) / (a.high - a.low)) * (RIGHT - LEFT),
    Y: (w: number) => BOTTOM - (fromEngine(w, 'humidity_ratio', a.w) / a.top) * (BOTTOM - TOP),
    low: toEngine(a.low, 'temperature', a.t), high: toEngine(a.high, 'temperature', a.t), top: toEngine(a.top, 'humidity_ratio', a.w),
  };
};

/** Where air of t °C and w kg/kg lies on the image, in percent of its width and height; null when it is off the chart. */
export function place(t: number, w: number, system: System): { left: number; top: number } | null {
  const { X, Y, low, high, top } = scales(system);
  return t >= low && t <= high && w >= 0 && w <= top ? { left: (100 * X(t)) / SIZE.width, top: (100 * Y(w)) / SIZE.height } : null;
}

export function psychroSvg(system: System): string {
  const { a, X, Y, low, high, top } = scales(system);
  const p = (n: number) => n.toFixed(1);
  const line = (x1: number, y1: number, x2: number, y2: number) => `<line x1="${p(x1)}" y1="${p(y1)}" x2="${p(x2)}" y2="${p(y2)}"/>`;
  const text = (x: number, y: number, body: string | number, extra = '') => `<text x="${p(x)}" y="${p(y)}"${extra}>${String(body).replace('-', '−')}</text>`;
  const path = (points: [t: number, w: number][]) => `<path d="${points.map(([t, w], i) => `${i ? 'L' : 'M'}${p(X(t))} ${p(Y(w))}`).join('')}"/>`;
  const range = (from: number, to: number, count: number) => Array.from({ length: count + 1 }, (_, i) => from + ((to - from) * i) / count);
  const humidity = (t: number, share: number) => humidityOf(share * vaporPressure(t), ATMOSPHERE);
  /** Temperature at which a rising function of t reaches a value. */
  const solve = (f: (t: number) => number, value: number, from: number, to: number) => {
    for (let i = 0; i < 60; i++) { const middle = (from + to) / 2; if (f(middle) < value) from = middle; else to = middle; }
    return (from + to) / 2;
  };
  const grid: string[] = [], strong: string[] = [], labels: string[] = [];
  for (let i = 0; a.low + i * a.tFine <= a.high; i++) {
    const shown = a.low + i * a.tFine, t = toEngine(shown, 'temperature', a.t), major = shown % a.tStep === 0;
    (major ? strong : grid).push(line(X(t), BOTTOM, X(t), Y(Math.min(top, saturatedHumidity(t, ATMOSPHERE)))));
    if (major) labels.push(text(X(t), BOTTOM + 20, shown, ' text-anchor="middle"'));
  }
  for (let shown = 0; shown <= a.top; shown += a.wFine) {
    const w = toEngine(shown, 'humidity_ratio', a.w), major = shown % a.wStep === 0;
    const from = w > saturatedHumidity(low, ATMOSPHERE) ? solve((t) => saturatedHumidity(t, ATMOSPHERE), w, low, high) : low;
    (major ? strong : grid).push(line(X(from), Y(w), RIGHT, Y(w)));
    if (major) labels.push(text(RIGHT + 8, Y(w) + 4, shown));
  }
  const curves = [10, 20, 30, 40, 50, 60, 70, 80, 90].map((percent) => {
    const f = (t: number) => humidity(t, percent / 100);
    const end = f(high) > top ? solve(f, top, low, high) : high;
    const at = f(high) > top ? solve(f, top * 0.94, low, high) : high - (high - low) * 0.05;
    labels.push(text(X(at), Y(f(at)) + 4, `${percent}%`, ' class="on" text-anchor="middle"'));
    return path(range(low, end, 70).map((t) => [t, f(t)]));
  });
  const end = solve((t) => saturatedHumidity(t, ATMOSPHERE), top, low, high);
  const saturation = path(range(low, end, 90).map((t) => [t, saturatedHumidity(t, ATMOSPHERE)]));
  const wet = a.wet.map((shown) => {
    const tw = toEngine(shown, 'temperature', a.t), start = saturatedHumidity(tw, ATMOSPHERE);
    const dry = -solve((x) => humidityAtWetBulb(-x, tw, ATMOSPHERE), 0, -high - 60, -tw); // W falls as t rises
    labels.push(text(X(tw) - 7, Y(start) - 5, shown, ' text-anchor="end" fill="#0b6170"'));
    return path(range(tw, Math.min(dry, high), 12).map((t) => [t, Math.max(0, humidityAtWetBulb(t, tw, ATMOSPHERE))]));
  });
  const volumes = a.volumes.map((shown) => {
    const v = toEngine(shown, 'specific_volume', a.v);
    const at = (w: number) => solve((t) => specificVolume(t, w, ATMOSPHERE), v, -60, 90);
    let [from, to] = [0, top]; // up to the saturation line
    for (let i = 0; i < 50; i++) { const w = (from + to) / 2; if (w < saturatedHumidity(at(w), ATMOSPHERE)) from = w; else to = w; }
    const points = range(0, from, 80).map((w): [number, number] => [at(w), w]).filter(([t]) => t >= low && t <= high);
    if (points.length < 2) return '';
    const [t, w] = points[0];
    if (w === 0) labels.push(text(X(t) - 4, Y(0) - 6, shown, ' class="on" fill="#8a4b08" text-anchor="end" font-size="11"'));
    return path(points);
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${SIZE.width} ${SIZE.height}" width="${SIZE.width}" height="${SIZE.height}" font-family="'IBM Plex Sans', Arial, Helvetica, sans-serif" font-size="12" fill="#14232b">
<title>Psychrometric chart at sea level: humidity ratio against dry bulb temperature, with lines of relative humidity, wet bulb temperature and specific volume</title>
<style>.on{paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}</style>
<rect width="${SIZE.width}" height="${SIZE.height}" fill="#fff"/>
<g stroke="#e6ebe9">${grid.join('')}</g><g stroke="#b9c4c4">${strong.join('')}</g>
<g fill="none" stroke="#c58a4a" stroke-dasharray="6 4">${volumes.join('')}</g>
<g fill="none" stroke="#2f8796">${wet.join('')}</g>
<g fill="none" stroke="#14232b" stroke-width="1.3">${curves.join('')}</g>
<g fill="none" stroke="#b93a0a" stroke-width="2.4">${saturation}</g>
<path d="M${LEFT} ${BOTTOM}H${RIGHT}V${TOP}H${p(X(end))}" fill="none" stroke="#14232b" stroke-width="1.5"/>
<g>${labels.join('')}</g>
<g font-size="13" font-weight="600">${text((LEFT + RIGHT) / 2, BOTTOM + 46, a.tLabel, ' text-anchor="middle"')}${text(SIZE.width - 14, (TOP + BOTTOM) / 2, a.wLabel, ` text-anchor="middle" transform="rotate(-90 ${SIZE.width - 14} ${(TOP + BOTTOM) / 2})"`)}</g>
<g transform="translate(${LEFT + 14} ${TOP + 20})"><g fill="none" stroke-width="2"><path d="M0 0h34" stroke="#b93a0a" stroke-width="2.4"/><path d="M0 24h34" stroke="#14232b" stroke-width="1.3"/><path d="M0 48h34" stroke="#2f8796" stroke-width="1.3"/><path d="M0 72h34" stroke="#c58a4a" stroke-width="1.3" stroke-dasharray="6 4"/></g>
<text x="44" y="4">Saturated air, 100% relative humidity</text><text x="44" y="28">Relative humidity</text><text x="44" y="52">Wet bulb temperature, ${system === 'us' ? '°F' : '°C'}</text><text x="44" y="76">Specific volume, ${a.vUnit} of dry air</text></g>
${text(LEFT, SIZE.height - 8, 'calcbasis.com · air pressure 101.325 kPa (14.696 psi), sea level', ' font-size="11" fill="#56666e"')}
</svg>
`;
}

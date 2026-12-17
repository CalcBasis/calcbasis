// Share images (Open Graph), one per page, drawn when the site is built: satori lays the card out as SVG,
// resvg turns it into a 1200 x 630 PNG. Nothing here reaches the browser.
// What each page's card says is in og-cards.ts; this file is only the drawing.
import satori from 'satori';
import { Resvg } from '@resvg/resvg-js';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** One labelled line of the card, e.g. GIVEN / RESULT. `parts` are shown separated by a middle dot. */
export interface CardRow { label: string; parts: string[]; strong?: boolean }
export interface Card {
  /** Small capitals at the top right, e.g. "CALCULATION · W-10". */
  kicker: string;
  title: string;
  /** One line under the title. */
  strap?: string;
  rows?: CardRow[];
  /** Two to four values of one quantity, drawn as bars; the largest is in the accent colour. */
  bars?: { label: string; value: number; text: string }[];
  footer?: string;
  /** Text alternative of the image. */
  alt: string;
}

export const OG_WIDTH = 1200;
export const OG_HEIGHT = 630;
/** Change when the drawing changes, so that every image gets a new address. */
const TEMPLATE = 1;
const C = { paper: '#f3f5f4', line: '#dce3e1', ink: '#14232b', ink2: '#3a4a52', ink3: '#56666e', rule: '#9aa7ac', accent: '#b93a0a' };
const INNER = OG_WIDTH - 2 * (12 + 64);

type FontDef = { name: string; weight: 400 | 600 | 700; style: 'normal'; data: Buffer };
let fontCache: FontDef[] | undefined;
function fonts(): FontDef[] {
  // satori reads woff, not woff2. IBM Plex Mono has no Greek, so Greek letters come from IBM Plex Sans.
  const file = (family: string, name: string) => readFileSync(join(process.cwd(), 'node_modules/@fontsource', family, 'files', name));
  fontCache ??= [
    { name: 'Sans', weight: 400, style: 'normal', data: file('ibm-plex-sans', 'ibm-plex-sans-latin-400-normal.woff') },
    { name: 'Sans', weight: 700, style: 'normal', data: file('ibm-plex-sans', 'ibm-plex-sans-latin-700-normal.woff') },
    { name: 'Mono', weight: 400, style: 'normal', data: file('ibm-plex-mono', 'ibm-plex-mono-latin-400-normal.woff') },
    { name: 'Mono', weight: 600, style: 'normal', data: file('ibm-plex-mono', 'ibm-plex-mono-latin-600-normal.woff') },
    { name: 'Greek', weight: 400, style: 'normal', data: file('ibm-plex-sans', 'ibm-plex-sans-greek-400-normal.woff') },
    { name: 'Greek', weight: 600, style: 'normal', data: file('ibm-plex-sans', 'ibm-plex-sans-greek-600-normal.woff') },
    { name: 'Ext', weight: 400, style: 'normal', data: file('ibm-plex-sans', 'ibm-plex-sans-latin-ext-400-normal.woff') },
  ];
  return fontCache;
}
const MONO = 'Mono, Greek, Ext';
const SANS = 'Sans, Greek, Ext';

type Node = { type: string; props: Record<string, unknown> } | string;
const h = (type: string, style: Record<string, unknown>, ...children: Node[]): Node => ({ type, props: { style, children: children.length === 1 ? children[0] : children } });

const grid = `data:image/svg+xml;base64,${Buffer.from(
  `<svg xmlns="http://www.w3.org/2000/svg" width="${OG_WIDTH}" height="${OG_HEIGHT}"><defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="${C.line}" stroke-width="1"/></pattern></defs><rect width="100%" height="100%" fill="${C.paper}"/><rect width="100%" height="100%" fill="url(#g)"/></svg>`,
).toString('base64')}`;

/** Glyphs the fonts do not have, written out. Anything else that is missing stops the build (see render). */
export const ogText = (s: string) => s.replace(/⊥/g, 'perp').replace(/∥/g, 'par').replace(/[̄  ]/g, (m) => (m === '̄' ? '' : ' ')).replace(/x̄/g, 'x').replace(/→/g, 'to').replace(/⁴/g, '^4');

/** "F_w,Rd = 1 039 N/mm" with the part after the underscore set as a real subscript. */
function withSubscripts(text: string, size: number): Node[] {
  const out: Node[] = [];
  const re = /([^\s\u00a0_=]+)_([^\s\u00a0=]+)/g;
  let at = 0;
  for (const m of text.matchAll(re)) {
    if (m.index! > at) out.push(h('span', { whiteSpace: 'pre' }, text.slice(at, m.index)));
    out.push(h('span', {}, m[1]));
    out.push(h('span', { fontSize: Math.round(size * 0.68), position: 'relative', top: Math.round(size * 0.3) }, m[2].replace(/_/g, ',')));
    at = m.index! + m[0].length;
  }
  if (at < text.length) out.push(h('span', { whiteSpace: 'pre' }, text.slice(at)));
  return out;
}

/**
 * "symbol = value": the symbol with its subscript, then the rest in a span of its own. The split matters:
 * satori drops a space that follows a Greek letter inside one span, because the Greek font has no space glyph.
 */
function equation(text: string, size: number): Node[] {
  const at = text.indexOf(' = ');
  if (at < 0) return withSubscripts(text, size);
  return [...withSubscripts(text.slice(0, at), size), h('span', { whiteSpace: 'pre' }, `\u00a0=\u00a0${text.slice(at + 3)}`)];
}

/** Characters per line the title has room for at a font size (IBM Plex Sans Bold, measured average 0.55 em). */
const perLine = (size: number) => Math.floor(INNER / (size * 0.55));
const linesAt = (title: string, size: number) => {
  let lines = 1, used = 0;
  for (const word of title.split(/\s+/)) {
    if (used && used + 1 + word.length > perLine(size)) { lines += 1; used = word.length; } else used += (used ? 1 : 0) + word.length;
  }
  return lines;
};
/** The largest of four sizes at which the title fits the room the rest of the card leaves. */
export function titleSize(card: Card): number {
  const extra = (card.rows?.length ?? 0) * 50 + (card.bars?.length ?? 0) * 34 + (card.strap ? 60 : 0);
  const maxLines = (size: number) => Math.min(3, Math.floor((390 - extra) / (size * 1.14)));
  for (const size of [66, 58, 50, 44]) if (linesAt(card.title, size) <= maxLines(size)) return size;
  throw new Error(`share image: the title does not fit in three lines: "${card.title}"`);
}

function tree(card: Card): Node {
  const size = titleSize(card);
  const rowSize = 26;
  const maxBar = Math.max(...(card.bars ?? []).map((b) => b.value), 1);
  const body: Node[] = [h('div', { display: 'flex', fontSize: size, fontWeight: 700, lineHeight: 1.14, letterSpacing: '-0.015em' }, ogText(card.title))];
  if (card.strap) body.push(h('div', { display: 'flex', fontFamily: MONO, fontSize: 24, marginTop: 28, color: C.ink2, borderTop: `1px solid ${C.rule}`, borderBottom: `1px solid ${C.rule}`, padding: '12px 0' }, ogText(card.strap)));
  if (card.rows?.length) body.push(h('div', { display: 'flex', flexDirection: 'column', marginTop: 28, borderBottom: `1px solid ${C.rule}` },
    ...card.rows.map((r) => h('div', { display: 'flex', fontFamily: MONO, fontSize: rowSize, borderTop: `1px solid ${C.rule}`, padding: '9px 0' },
      h('span', { width: 150, color: C.ink3, fontSize: 20, letterSpacing: '0.06em', paddingTop: 5 }, r.label),
      h('div', { display: 'flex', fontWeight: r.strong ? 600 : 400 },
        ...r.parts.flatMap((p, i) => [...(i ? [h('span', { whiteSpace: 'pre', color: C.rule }, '  ·  ')] : []), ...equation(ogText(p), rowSize)]))))));
  if (card.bars?.length) body.push(h('div', { display: 'flex', flexDirection: 'column', marginTop: 24 },
    ...card.bars.map((b) => h('div', { display: 'flex', alignItems: 'center', fontFamily: MONO, fontSize: 22, marginTop: 8 },
      h('span', { width: 200, color: C.ink2 }, ogText(b.label)),
      h('div', { display: 'flex', width: Math.max(4, Math.round((b.value / maxBar) * 540)), height: 24, backgroundColor: b.value === maxBar ? C.accent : C.ink }, ''),
      h('span', { marginLeft: 14 }, ogText(b.text))))));
  return h('div', { display: 'flex', width: OG_WIDTH, height: OG_HEIGHT, position: 'relative', fontFamily: SANS, color: C.ink },
    { type: 'img', props: { src: grid, width: OG_WIDTH, height: OG_HEIGHT, style: { position: 'absolute', left: 0, top: 0 } } },
    h('div', { display: 'flex', flexDirection: 'column', position: 'absolute', left: 0, top: 0, width: OG_WIDTH, height: OG_HEIGHT, boxSizing: 'border-box', border: `12px solid ${C.ink}`, padding: '40px 64px 36px' },
      h('div', { display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `2px solid ${C.ink}`, paddingBottom: 22 },
        h('div', { display: 'flex', alignItems: 'baseline', fontSize: 40, letterSpacing: '-0.01em' },
          h('span', { fontWeight: 400 }, 'Calc'),
          h('span', { fontWeight: 700, borderBottom: `5px solid ${C.accent}`, lineHeight: 1.1 }, 'Basis')),
        h('div', { display: 'flex', fontFamily: MONO, fontSize: 22, letterSpacing: '0.06em', color: C.ink2 }, ogText(card.kicker))),
      h('div', { display: 'flex', flexDirection: 'column', flexGrow: 1, justifyContent: 'center' }, ...body),
      h('div', { display: 'flex', justifyContent: 'space-between', fontSize: 24, color: C.ink3 },
        h('span', {}, ogText(card.footer ?? '')),
        h('span', { fontFamily: MONO, fontSize: 22 }, 'calcbasis.com'))));
}

/** Draw a card. A character none of the fonts has stops the build instead of showing an empty box. */
export async function renderOg(card: Card): Promise<Buffer> {
  const svg = await satori(tree(card) as never, {
    width: OG_WIDTH, height: OG_HEIGHT, fonts: fonts(),
    loadAdditionalAsset: async (_code: string, segment: string) => {
      throw new Error(`share image "${card.title}": no glyph for "${segment}"`);
    },
  });
  return new Resvg(svg, { fitTo: { mode: 'width', value: OG_WIDTH } }).render().asPng();
}

/** Short fingerprint of what a card shows; part of the image address, so a changed image is fetched again. */
export const cardVersion = (card: Card) => createHash('sha256').update(JSON.stringify([TEMPLATE, card])).digest('hex').slice(0, 10);

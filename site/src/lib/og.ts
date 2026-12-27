// Share images (Open Graph), one per page, drawn when the site is built: satori lays the card out as SVG,
// resvg turns it into a 1200 x 630 PNG. Nothing here reaches the browser.
// What each page's card says is in og-cards.ts; this file is only the drawing.
import satori from 'satori';
import { Resvg } from '@resvg/resvg-js';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';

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
  /** One drawing, or four, as SVG strings: shown on a white sheet to the right of the text. */
  figures?: string[];
  footer?: string;
  /** Text alternative of the image. */
  alt: string;
}

export const OG_WIDTH = 1200;
export const OG_HEIGHT = 630;
/** Change when the drawing changes, so that every image gets a new address. */
const TEMPLATE = 2;
const C = { paper: '#f3f5f4', line: '#dce3e1', ink: '#14232b', ink2: '#3a4a52', ink3: '#56666e', rule: '#9aa7ac', accent: '#b93a0a' };
const INNER = OG_WIDTH - 2 * (12 + 64);
/** The sheet the drawings stand on, and the width that leaves for the text beside it. */
const SHEET = { x: 612, y: 156, width: 512, height: 376 };
const BESIDE = SHEET.x - 36 - 76;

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
const perLine = (size: number, width: number) => Math.floor(width / (size * 0.55));
const linesAt = (title: string, size: number, width = INNER) => {
  let lines = 1, used = 0;
  for (const word of title.split(/\s+/)) {
    if (used && used + 1 + word.length > perLine(size, width)) { lines += 1; used = word.length; } else used += (used ? 1 : 0) + word.length;
  }
  return lines;
};
const longestWord = (title: string) => Math.max(...title.split(/\s+/).map((w) => w.length));
/** The largest of four sizes at which the title fits the room the rest of the card leaves. */
export function titleSize(card: Card): number {
  if (card.figures?.length) {
    const extra = (card.rows ?? []).reduce((sum, r) => sum + (r.strong ? 88 : 48 + 29 * r.parts.length), 0) + (card.strap ? 40 + 32 * linesAt(card.strap, 24 * MONO_WIDER, BESIDE) : 0);
    for (const size of [56, 50, 44, 40, 36, 32]) {
      if (longestWord(card.title) <= perLine(size, BESIDE) && linesAt(card.title, size, BESIDE) * size * 1.12 <= SHEET.height - extra) return size;
    }
    throw new Error(`share image: the title does not fit beside the drawing: "${card.title}"`);
  }
  const extra = (card.rows?.length ?? 0) * 50 + (card.bars?.length ?? 0) * 34 + (card.strap ? 60 : 0);
  const maxLines = (size: number) => Math.min(3, Math.floor((390 - extra) / (size * 1.14)));
  for (const size of [66, 58, 50, 44]) if (linesAt(card.title, size) <= maxLines(size)) return size;
  throw new Error(`share image: the title does not fit in three lines: "${card.title}"`);
}

/** IBM Plex Mono is 0.6 em wide where the estimate for the title font says 0.55. */
const MONO_WIDER = 0.6 / 0.55;

/** Between two "symbol = value" pairs that share a line of the narrow column. */
export const PAIR_GAP = '   ';

/** The text beside a drawing: title at the top of the column, the worked result at the bottom of it. */
function beside(card: Card): Node {
  const label = (s: string) => h('div', { display: 'flex', fontFamily: MONO, fontSize: 18, letterSpacing: '0.06em', color: C.ink3 }, s);
  const resultSize = (text: string) => Math.max(24, Math.min(40, Math.floor(BESIDE / (text.length * 0.6))));
  return h('div', { display: 'flex', flexDirection: 'column', justifyContent: 'space-between', position: 'absolute', left: 76, top: SHEET.y, width: BESIDE, height: SHEET.height },
    h('div', { display: 'flex', fontSize: titleSize(card), fontWeight: 700, lineHeight: 1.12, letterSpacing: '-0.015em', marginTop: -6 }, ogText(card.title)),
    h('div', { display: 'flex', flexDirection: 'column' },
      ...(card.strap ? [h('div', { display: 'flex', fontFamily: MONO, fontSize: 24, lineHeight: 1.35, color: C.ink2, borderTop: `1px solid ${C.rule}`, paddingTop: 16 }, ogText(card.strap))] : []),
      ...(card.rows ?? []).map((r) => h('div', { display: 'flex', flexDirection: 'column', fontFamily: MONO, borderTop: `1px solid ${C.rule}`, padding: r.strong ? '10px 0 0' : '10px 0 12px' },
        label(r.label),
        ...r.parts.map((p) => { const size = r.strong ? resultSize(p) : 22; return h('div', { display: 'flex', fontSize: size, fontWeight: r.strong ? 600 : 400, lineHeight: 1.3, color: r.strong ? C.accent : C.ink }, 
          // Pairs on one line stand apart; each is an equation of its own (see equation()).
          ...p.split(PAIR_GAP).map((pair, i) => h('div', { display: 'flex', marginLeft: i ? 34 : 0 }, ...equation(ogText(pair), size)))); })))));
}

function tree(card: Card): Node {
  const drawn = !!card.figures?.length;
  const size = drawn ? 0 : titleSize(card);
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
      h('div', { display: 'flex', flexDirection: 'column', flexGrow: 1, justifyContent: 'center' }, ...(drawn ? [] : body)),
      h('div', { display: 'flex', justifyContent: 'space-between', fontSize: 24, color: C.ink3 },
        h('span', {}, ogText(card.footer ?? '')),
        h('span', { fontFamily: MONO, fontSize: 22 }, 'calcbasis.com'))),
    ...(drawn ? [beside(card)] : []));
}

/**
 * The fonts of the drawings' labels. satori turns its own text into outlines, but the drawings are handed to resvg as
 * they are, and resvg reads TrueType files only: a woff file is the same tables, compressed one by one.
 */
let drawingFonts: string[] | undefined;
function fontFiles(): string[] {
  if (drawingFonts) return drawingFonts;
  const dir = join(process.cwd(), 'node_modules/.cache/og-fonts');
  mkdirSync(dir, { recursive: true });
  const wanted = [
    ['ibm-plex-mono', 'ibm-plex-mono-latin-400-normal'],
    ...['latin', 'latin-ext', 'greek'].flatMap((set) => [400, 600].map((w) => ['ibm-plex-sans', `ibm-plex-sans-${set}-${w}-normal`])),
  ];
  // Symbols are set in the fonts of the formulas on the pages, which KaTeX brings as TrueType files.
  const katex = ['KaTeX_Math-Italic', 'KaTeX_Main-Regular', 'KaTeX_Main-Italic'].map((name) => join(process.cwd(), 'node_modules/katex/dist/fonts', `${name}.ttf`));
  drawingFonts = [...katex, ...wanted.map(([family, name]) => {
    const file = join(dir, `${name}.ttf`);
    writeFileSync(file, woffToTtf(readFileSync(join(process.cwd(), 'node_modules/@fontsource', family, 'files', `${name}.woff`))));
    return file;
  })];
  return drawingFonts;
}
/** https://www.w3.org/TR/WOFF/: a header of 44 bytes, then 20 bytes per table. */
function woffToTtf(woff: Buffer): Buffer {
  const n = woff.readUInt16BE(12);
  const head = Buffer.alloc(12 + 16 * n);
  head.writeUInt32BE(woff.readUInt32BE(4), 0);
  head.writeUInt16BE(n, 4);
  const pow = Math.floor(Math.log2(n));
  head.writeUInt16BE(16 * 2 ** pow, 6); head.writeUInt16BE(pow, 8); head.writeUInt16BE(16 * (n - 2 ** pow), 10);
  const tables: Buffer[] = [];
  let at = head.length;
  for (let i = 0; i < n; i++) {
    const e = 44 + 20 * i;
    const [offset, packed, size, sum] = [4, 8, 12, 16].map((k) => woff.readUInt32BE(e + k));
    const raw = woff.subarray(offset, offset + packed);
    const table = packed < size ? inflateSync(raw) : raw;
    woff.copy(head, 12 + 16 * i, e, e + 4);
    head.writeUInt32BE(sum, 12 + 16 * i + 4); head.writeUInt32BE(at, 12 + 16 * i + 8); head.writeUInt32BE(size, 12 + 16 * i + 12);
    tables.push(table, Buffer.alloc((4 - (size % 4)) % 4));
    at += size + ((4 - (size % 4)) % 4);
  }
  return Buffer.concat([head, ...tables]);
}

/** What global.css says about the drawings, for resvg. */
const FIGURE_CSS = `.sym text{font-family:'KaTeX_Math','KaTeX_Main';font-style:italic;font-size:21px;fill:${C.ink}}.sym .sub{font-family:'KaTeX_Main';font-size:14px;font-style:normal}.load text{fill:${C.accent}}`
  + `.halo text{paint-order:stroke;stroke:#ffffff;stroke-width:5px;stroke-linejoin:round}.note text{font-family:'IBM Plex Mono';font-size:12px;fill:${C.ink3}}`;

/**
 * resvg does not know orient="auto-start-reverse" and leaves such arrowheads pointing right. Write it out: "auto" for the
 * end of a line, and a second marker, turned round, for its start.
 */
export const arrowheads = (svg: string) => svg
  .replace(/<marker id="([^"]+)"([^>]*?) refX="([\d.]+)"([^>]*?) orient="auto-start-reverse">([\s\S]*?)<\/marker>/g, (_, id, a, refX, b, body) =>
    `<marker id="${id}"${a} refX="${refX}"${b} orient="auto">${body}</marker><marker id="${id}-start"${a} refX="${10 - Number(refX)}"${b} orient="auto"><g transform="rotate(180 5 5)">${body}</g></marker>`)
  .replace(/marker-start="url\(#([^)]+)\)"/g, 'marker-start="url(#$1-start)"');

const resvgFonts = () => ({ loadSystemFonts: false, fontFiles: fontFiles(), defaultFontFamily: 'IBM Plex Sans' });

/** The part of a drawing that is drawn on, with a little room around it, so that it fills the sheet. */
export function crop(svg: string): string {
  const [x, y, w, hgt] = /viewBox="([^"]+)"/.exec(svg)![1].split(/[\s,]+/).map(Number);
  const box = new Resvg(svg.replace(/^<svg[^>]*>/, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${x} ${y} ${w} ${hgt}" width="${w}" height="${hgt}"><style>${FIGURE_CSS}</style>`), { font: resvgFonts() }).innerBBox();
  if (!box) return `${x} ${y} ${w} ${hgt}`;
  // A drawing that is mostly empty is enlarged, but not so far that its labels outgrow the title.
  const [bw, bh] = [Math.max(box.width + 8, w * 0.6), Math.max(box.height + 8, hgt * 0.45)];
  return [box.x + box.width / 2 - bw / 2 + x, box.y + box.height / 2 - bh / 2 + y, bw, bh].map((n) => n.toFixed(1)).join(' ');
}

/** The white sheet with one drawing, or with four in two rows. */
function sheet(figures: string[]): string {
  const { x, y, width, height } = SHEET;
  const four = figures.length > 1;
  const [w, hgt, pad] = four ? [width / 2, height / 2, 16] : [width, height, 24];
  const parts = figures.slice(0, 4).map((raw, i) => {
    const svg = arrowheads(raw);
    const viewBox = crop(svg);
    // Four drawings share one image, so each keeps its own hatch, arrowheads and clip paths.
    const inner = svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/\bid="/g, `id="f${i}-`).replace(/url\(#/g, `url(#f${i}-`).replace(/href="#/g, `href="#f${i}-`)
      .replace(/var\(--(\w+)[^)]*\)/g, (_, v: string) => (v === 'ink' ? C.ink : v === 'paper' ? C.paper : "'IBM Plex Mono'"));
    const own = /^<svg[^>]*?( font-family="[^"]*")?( font-size="[^"]*")?( fill="[^"]*")?>/.exec(svg)!;
    return `<svg x="${x + (i % 2) * w + pad}" y="${y + Math.floor(i / 2) * hgt + pad}" width="${w - 2 * pad}" height="${hgt - 2 * pad}" viewBox="${viewBox}"><g${own.slice(1).map((a) => a ?? '').join('')}>${inner}</g></svg>`;
  });
  const cross = four ? `<path d="M${x + w} ${y}V${y + height}M${x} ${y + hgt}H${x + width}" stroke="${C.rule}"/>` : '';
  return `<style>${FIGURE_CSS}</style><rect x="${x}" y="${y}" width="${width}" height="${height}" fill="#ffffff" stroke="${C.ink}" stroke-width="2"/>${cross}${parts.join('')}`;
}

/** Draw a card. A character none of the fonts has stops the build instead of showing an empty box. */
export async function renderOg(card: Card): Promise<Buffer> {
  const svg = await satori(tree(card) as never, {
    width: OG_WIDTH, height: OG_HEIGHT, fonts: fonts(),
    loadAdditionalAsset: async (_code: string, segment: string) => {
      throw new Error(`share image "${card.title}": no glyph for "${segment}"`);
    },
  });
  if (!card.figures?.length) return new Resvg(svg, { fitTo: { mode: 'width', value: OG_WIDTH } }).render().asPng();
  const drawn = svg.replace(/<\/svg>\s*$/, () => `${sheet(card.figures!)}</svg>`);
  return new Resvg(drawn, { fitTo: { mode: 'width', value: OG_WIDTH }, font: resvgFonts() }).render().asPng();
}

/** Short fingerprint of what a card shows; part of the image address, so a changed image is fetched again. */
export const cardVersion = (card: Card) => createHash('sha256').update(JSON.stringify([TEMPLATE, card])).digest('hex').slice(0, 10);

// The drawings of the calculation pages, prepared for the share images: the same component the page shows,
// rendered to a string, with the page's styles written out because resvg does not see global.css.
import { experimental_AstroContainer as AstroContainer } from 'astro/container';
import Figure from '../components/figures/Figure.astro';
import { FIGURES } from './figures';
import { moodySvg } from './moody';

/** Pages that show a drawing of their own in place of the one in FIGURES. */
const OWN: Record<string, () => string> = { 'mechanical/P-303': moodySvg };

/** Characters of the drawings that none of the fonts in og.ts has, written another way. */
const GLYPHS: Record<string, string> = {
  '⌀': 'Ø', 'ȳ': 'y\u0304', '₁': '<tspan class="sub" dy="5">1</tspan>',
  '⁶': '<tspan dy="-4" font-size="9">6</tspan>', 'ⁿ': '<tspan dy="-4" font-size="9">n</tspan>',
};
/** An attribute written twice is an error in SVG files; a browser reading the page keeps the first one, and so does this. */
const firstAttributes = (tag: string) => {
  const seen = new Set<string>();
  return tag.replace(/\s([\w:-]+)="[^"]*"/g, (attribute, name: string) => (seen.has(name) ? '' : (seen.add(name), attribute)));
};

let container: Promise<AstroContainer> | undefined;
/** The drawing of a calculation as an SVG string; undefined when its page has none. */
export async function figureSvg(id: string): Promise<string | undefined> {
  const own = OWN[id];
  if (own) return own();
  const fig = FIGURES[id];
  if (!fig) return undefined;
  container ??= AstroContainer.create();
  const html = await (await container).renderToString(Figure, { props: { figure: fig.figure, labels: fig.labels, cone: fig.cone } });
  const svg = /<svg[\s\S]*<\/svg>/.exec(html)?.[0];
  if (!svg) throw new Error(`share image ${id}: the figure "${fig.figure}" is not an SVG drawing`);
  // Attributes the development server adds, comments and the space between lines do not belong to the drawing.
  return svg.replace(/ data-astro-[\w-]+(="[^"]*")?/g, '').replace(/<!--[\s\S]*?-->/g, '').replace(/>\s*\n\s*</g, '><').replace(/<\w[^>]*>/g, firstAttributes)
    .replace(/[⌀⁶ⁿ₁ȳ]/g, (c) => GLYPHS[c]);
}

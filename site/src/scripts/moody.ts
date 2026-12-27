// Moves the point on the Moody chart (components/calculators/MoodySection.astro) with the calculator of the page.
import { place } from '../lib/moody.ts';
import { format } from '../calculators/units.ts';
import type { CalculatorEvent } from './calculator.ts';

const point = document.querySelector<HTMLElement>('[data-moody-point]');
const caption = document.querySelector<HTMLElement>('[data-moody-caption]');
document.addEventListener('calculator', (e) => {
  const { values, outcome } = (e as CustomEvent<CalculatorEvent>).detail;
  const f = outcome?.results.darcy_friction_factor;
  if (!point || !caption) return;
  const at = f === undefined ? null : place(values.reynolds_number as number, f);
  point.hidden = !at;
  if (at) { point.style.left = `${at.left}%`; point.style.top = `${at.top}%`; }
  caption.textContent = f === undefined ? '' : `The calculator's values: Re = ${format(values.reynolds_number as number, 4)}, ε/d = ${format(values.relative_roughness as number, 3)}, f = ${format(f, 4)}${at ? '' : ' (off the chart)'}.`;
});

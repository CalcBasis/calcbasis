// Moves the points on the psychrometric charts (components/calculators/PsychroSection.astro) with the calculator.
import { ATMOSPHERE } from '../calculators/humid-air.ts';
import type { System } from '../calculators/view.ts';
import { place } from '../lib/psychro.ts';
import type { CalculatorEvent } from './calculator.ts';

const points = document.querySelectorAll<HTMLElement>('[data-psychro-point]');
document.addEventListener('calculator', (e) => {
  const { values, outcome } = (e as CustomEvent<CalculatorEvent>).detail;
  const { humidity, total_pressure } = outcome?.results ?? {};
  const seaLevel = humidity !== undefined && Math.abs(total_pressure - ATMOSPHERE) < 0.5;
  for (const point of points) {
    const at = seaLevel ? place(values.temperature as number, humidity, point.dataset.psychroPoint as System) : null;
    point.hidden = !at;
    if (at) { point.style.left = `${at.left}%`; point.style.top = `${at.top}%`; }
  }
});

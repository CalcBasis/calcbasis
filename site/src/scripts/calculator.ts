// Runs the calculators on calculation pages (components/calculators/Calculator.astro) as their inputs change.
import { calculatorFor } from '../calculators/index.ts';
import { calculate, InputError, type Limits, type Outcome, type Values } from '../calculators/types.ts';
import { readNumber, toEngine } from '../calculators/units.ts';
import { show, type System } from '../calculators/view.ts';

/** Sent from the form after each change, for figures that follow the calculator. */
export interface CalculatorEvent { values: Values; outcome: Outcome | null }

for (const form of document.querySelectorAll<HTMLFormElement>('form[data-calculator]')) {
  const calculator = calculatorFor(form.dataset.calculator!)!;
  const limits = JSON.parse(form.dataset.limits!) as Limits[];
  const error = form.querySelector<HTMLElement>('[data-error]')!;
  const list = form.querySelector<HTMLElement>('[data-results]')!;
  const warnings = form.querySelector<HTMLElement>('[data-warnings]')!;
  const control = (name: string) => form.elements.namedItem(name) as HTMLInputElement | HTMLSelectElement | null;

  const update = () => {
    const mode = calculator.modes?.find((m) => m.key === control('mode')!.value);
    const values: Values = {};
    let outcome: Outcome | null = null;
    let message = '';
    let wrong = '';
    try {
      for (const f of calculator.fields) {
        const box = form.querySelector<HTMLElement>(`[data-field="${f.name}"]`)!;
        box.hidden = 'optional' in box.dataset && !mode?.fields.includes(f.name);
        const input = control(f.name)!;
        input.removeAttribute('aria-invalid');
        if (box.hidden) continue;
        if (f.choices) { values[f.name] = input.value; continue; }
        const number = readNumber(input.value);
        if (number === null && f.optional) continue;
        if (number === null || Number.isNaN(number)) {
          if (!message) { wrong = f.name; message = number === null ? `Enter a value for ${f.label}.` : `${f.label} is not a number. Use a point as the decimal sign.`; }
          continue;
        }
        values[f.name] = f.quantity ? toEngine(number, f.quantity, control(`${f.name}_unit`)?.value ?? f.units![0]) : number;
      }
      if (message) throw new InputError('missing_input', message);
      outcome = calculate(calculator, limits, values);
    } catch (e) {
      if (!(e instanceof InputError)) throw e;
      message = e.message;
    }
    if (wrong) control(wrong)!.setAttribute('aria-invalid', 'true');
    error.hidden = !message;
    error.textContent = message;
    list.hidden = !outcome;
    warnings.hidden = !outcome?.warnings.length;
    warnings.replaceChildren(...(outcome?.warnings ?? []).map((w) => Object.assign(document.createElement('li'), { textContent: w.message })));
    if (outcome) {
      const system = (form.querySelector<HTMLInputElement>('[name="system"]:checked')?.value ?? 'metric') as System;
      for (const r of calculator.results) {
        const row = list.querySelector<HTMLElement>(`[data-result="${r.name}"]`)!;
        const text = show(calculator, r, outcome, system);
        row.hidden = text === null;
        row.querySelector('dd')!.textContent = text ?? '';
      }
    }
    form.dispatchEvent(new CustomEvent<CalculatorEvent>('calculator', { bubbles: true, detail: { values, outcome } }));
  };

  form.addEventListener('input', update);
  form.addEventListener('submit', (e) => e.preventDefault());
  update(); // a browser may have kept earlier entries over a reload
}

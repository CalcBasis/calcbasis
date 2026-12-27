import type { Calculator, Outcome, Result } from './types.ts';
import { format, fromEngine, unitLabel } from './units.ts';

export type System = 'metric' | 'us';

/** One result as text, or null when this case has no such result. */
export function show(calculator: Calculator, r: Result, outcome: Outcome, system: System): string | null {
  const value = outcome.results[r.name];
  if (value === undefined) return null;
  if (r.names) return r.names[value];
  const zero = Math.abs(value) < (r.floor ?? 1e-12) && r.quantity !== 'temperature';
  if (!r.quantity) return format(zero ? 0 : value, calculator.digits);
  const unit = r[system]!;
  const label = unitLabel(r.quantity, unit);
  return `${format(fromEngine(zero ? 0 : value, r.quantity, unit), calculator.digits)}${label === '°' ? '' : ' '}${label}`;
}

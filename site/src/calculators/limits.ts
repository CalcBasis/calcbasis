import type { Calculator, Limits } from './types.ts';
import { UNITS } from './units.ts';

interface CatalogInput { name: string; unit?: string; required?: boolean; default?: unknown; range?: Partial<Limits> & { reason?: string } }

/** The catalog's limits and defaults of the inputs, with the labels of the calculator. */
export function limitsOf(calculator: Calculator, inputs: CatalogInput[]): Limits[] {
  return inputs.map((p) => {
    const field = calculator.fields.find((f) => f.name === p.name);
    const d = p.default as { value?: number | string } | number | string | null | undefined;
    const start = d && typeof d === 'object' ? d.value : (d ?? undefined);
    const { hard_min, hard_min_exclusive, hard_max, soft_min, soft_max, reason } = p.range ?? {};
    const label = field?.quantity ? (Object.values(UNITS[field.quantity])[0] as { label: string }).label : '1';
    return {
      name: p.name, label: field?.label ?? p.name, unit: label, hard_min, hard_min_exclusive, hard_max, soft_min, soft_max, reason,
      required: p.required, default: start as number | string | undefined,
    };
  });
}

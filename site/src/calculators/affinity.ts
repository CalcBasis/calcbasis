// Pump affinity laws: a copy of mechanical/P-339
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/piping/p339_pump_affinity_laws.py).
import { InputError, type Calculator, type Outcome, type Values } from './types.ts';

const ratio = (v: Values, name: string, text: string): number => {
  const first = v[`${name}_1`] as number | null, second = v[`${name}_2`] as number | null;
  if ((first === null) !== (second === null)) throw new InputError('missing_input', `Enter both ${text}.`);
  return first === null ? 1 : second! / first;
};
const flow = { quantity: 'volume_flow', metric: 'm**3/h', us: 'gal/min' } as const;
const head = { quantity: 'distance', metric: 'm', us: 'ft' } as const;

export const affinity: Calculator = {
  id: 'mechanical/P-339',
  version: '1.0.0',
  title: 'Pump affinity laws calculator',
  digits: 5,
  modesLabel: 'What changes',
  modes: [
    { key: 'speed', label: 'Speed', fields: ['speed_1', 'speed_2'] },
    { key: 'trim', label: 'Impeller diameter', fields: ['impeller_diameter_1', 'impeller_diameter_2'] },
    { key: 'both', label: 'Speed and impeller diameter', fields: ['speed_1', 'speed_2', 'impeller_diameter_1', 'impeller_diameter_2'] },
  ],
  fields: [
    { name: 'speed_1', label: 'Speed now N₁', quantity: 'rotation', units: ['rpm'], start: '1750' },
    { name: 'speed_2', label: 'New speed N₂', quantity: 'rotation', units: ['rpm'], start: '1450' },
    { name: 'impeller_diameter_1', label: 'Impeller diameter now D₁', quantity: 'length', units: ['mm', 'inch'], start: '250' },
    { name: 'impeller_diameter_2', label: 'New impeller diameter D₂', quantity: 'length', units: ['mm', 'inch'], start: '230' },
    { name: 'volumetric_flow_1', label: 'Flow now Q₁', quantity: 'volume_flow', units: ['m**3/h', 'L/s', 'gal/min'], start: '100' },
    { name: 'head_1', label: 'Head now H₁', quantity: 'distance', units: ['m', 'ft'], start: '30' },
    { name: 'power_1', label: 'Shaft power now P₁', quantity: 'power', units: ['kW', 'hp'], start: '11', optional: true },
    { name: 'npsh_required_1', label: 'NPSH required now', quantity: 'distance', units: ['m', 'ft'], optional: true, more: true },
  ],
  results: [
    { name: 'volumetric_flow_2', label: 'New flow Q₂', ...flow, main: true },
    { name: 'head_2', label: 'New head H₂', ...head, main: true },
    { name: 'power_2', label: 'New shaft power P₂', quantity: 'power', metric: 'kW', us: 'hp', main: true },
    { name: 'npsh_required_2', label: 'New NPSH required', ...head },
    { name: 'speed_ratio', label: 'Speed ratio N₂/N₁' },
    { name: 'diameter_ratio', label: 'Diameter ratio D₂/D₁' },
  ],
  run(v): Outcome {
    const speed = ratio(v, 'speed', 'speeds'), trim = ratio(v, 'impeller_diameter', 'impeller diameters');
    if (v.speed_1 === null && v.impeller_diameter_1 === null) throw new InputError('missing_input', 'Enter the two speeds, the two impeller diameters, or both.');
    const k = speed * trim;
    const warnings: Outcome['warnings'] = [];
    const results: Record<string, number> = { volumetric_flow_2: (v.volumetric_flow_1 as number) * k, head_2: (v.head_1 as number) * k ** 2, speed_ratio: speed, diameter_ratio: trim };
    if (v.power_1 !== null) results.power_2 = (v.power_1 as number) * k ** 3;
    if (v.npsh_required_1 !== null) {
      results.npsh_required_2 = (v.npsh_required_1 as number) * speed ** 2;
      if (trim !== 1) warnings.push({ code: 'npsh_not_scaled_for_trim', message: "The NPSH required was scaled with the speed only. A trimmed impeller does not need less NPSH and often needs more: use the maker's curve for it." });
    }
    if (trim < 0.8 || trim > 1) warnings.push({ code: 'trim_outside_range', message: `The diameter ratio ${trim.toFixed(3)} is outside 0.8 to 1.0. The laws hold for small trims of a radial impeller in the same casing. Larger trims lose more head than predicted, and a larger impeller may not fit.` });
    if (speed < 0.5 || speed > 1.2) warnings.push({ code: 'speed_ratio_outside_range', message: `The speed ratio ${speed.toFixed(3)} is outside 0.5 to 1.2. The efficiency does not stay the same over such a change, and the pump and driver limit the overspeed.` });
    return { results, warnings };
  },
};

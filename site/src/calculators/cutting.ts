// Cutting speed and spindle speed: a copy of mechanical/Y-1001
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/manufacturing/y1001_cutting_speed.py).
import { oneOf, type Calculator, type Outcome } from './types.ts';

const spindle = (speed: number, d: number) => (1000 * speed) / (Math.PI * d);
const surface = (rpm: number, d: number) => (Math.PI * d * rpm) / 1000;

export const cutting: Calculator = {
  id: 'mechanical/Y-1001',
  version: '1.0.0',
  title: 'Spindle speed and cutting speed calculator',
  digits: 4,
  modes: [
    { key: 'rpm', label: 'Cutting speed known, find the rpm', fields: ['cutting_speed'] },
    { key: 'speed', label: 'Rpm known, find the cutting speed', fields: ['spindle_speed'] },
  ],
  fields: [
    { name: 'diameter', label: 'Diameter at the cutting edge D', quantity: 'length', units: ['mm', 'inch'], start: '12', help: 'The tool in milling and drilling, the workpiece in turning.' },
    { name: 'cutting_speed', label: 'Cutting speed v_c', quantity: 'cutting_speed', units: ['m/min', 'ft/min'], start: '100', help: "From the tool maker's table for your material. Surface feet per minute is SFM." },
    { name: 'spindle_speed', label: 'Spindle speed n', quantity: 'rotation', units: ['rpm'], start: '3000' },
    { name: 'highest_speed', label: 'Highest spindle speed of the machine', quantity: 'rotation', units: ['rpm'], optional: true },
  ],
  results: [
    { name: 'spindle_speed', label: 'Spindle speed n', quantity: 'rotation', metric: 'rpm', us: 'rpm', main: true },
    { name: 'cutting_speed', label: 'Cutting speed v_c', quantity: 'cutting_speed', metric: 'm/min', us: 'ft/min', main: true },
    { name: 'time_per_turn', label: 'Time for one turn', quantity: 'time', metric: 's', us: 's' },
    { name: 'least_diameter', label: 'Smallest diameter that reaches the cutting speed', quantity: 'length', metric: 'mm', us: 'inch' },
  ],
  run(v): Outcome {
    const d = v.diameter as number, limit = v.highest_speed as number | null;
    const bySpeed = oneOf(v, ['cutting_speed', 'spindle_speed'], 'Give either the cutting speed or the spindle speed.') === 'cutting_speed';
    const wanted = bySpeed ? (v.cutting_speed as number) : surface(v.spindle_speed as number, d);
    let rpm = bySpeed ? spindle(wanted, d) : (v.spindle_speed as number);
    const warnings: Outcome['warnings'] = [];
    const out: Record<string, number> = {};
    if (limit !== null) {
      out.least_diameter = spindle(wanted, limit);
      if (rpm > limit * (1 + 1e-12)) {
        warnings.push({ code: 'speed_limited', message: 'The machine cannot turn that fast; the results hold for its highest speed.' });
        rpm = limit;
      }
    }
    return { results: { spindle_speed: rpm, cutting_speed: surface(rpm, d), time_per_turn: 60 / rpm, ...out }, warnings };
  },
};

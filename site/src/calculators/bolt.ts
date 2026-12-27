// Bolt torque and preload with a nut factor: a copy of mechanical/B-02-short
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/threaded/b02_torque_preload.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

export const bolt: Calculator = {
  id: 'mechanical/B-02-short',
  version: '1.0.1',
  title: 'Bolt torque calculator',
  digits: 4,
  modes: [
    { key: 'torque', label: 'Preload wanted, find the torque', fields: ['preload'] },
    { key: 'preload', label: 'Torque applied, find the preload', fields: ['torque'] },
  ],
  fields: [
    { name: 'nominal_diameter', label: 'Nominal thread diameter d', quantity: 'length', units: ['mm', 'inch'], start: '12', help: 'For example 12 mm for M12 or 0.5 in for a 1/2 in bolt.' },
    { name: 'preload', label: 'Preload F', quantity: 'force', units: ['kN', 'N', 'lbf'], start: '40' },
    { name: 'torque', label: 'Tightening torque T', quantity: 'torque', units: ['N*m', 'lbf*ft', 'lbf*inch'], start: '96' },
    { name: 'nut_factor', label: 'Nut factor K', start: '0.2', help: 'Depends on finish and lubrication. Take it from tests or from the supplier; 0.2 is only a common value for plain, dry bolts.' },
  ],
  results: [
    { name: 'torque', label: 'Tightening torque T', quantity: 'torque', metric: 'N*m', us: 'lbf*ft', main: true },
    { name: 'preload', label: 'Preload F', quantity: 'force', metric: 'kN', us: 'lbf', main: true },
  ],
  run(v): Outcome {
    const d = v.nominal_diameter as number, k = v.nut_factor as number;
    if ((v.torque === null) === (v.preload === null)) throw new InputError('out_of_scope', 'Give either the torque or the preload. The other one is calculated.');
    const torque = v.torque !== null ? (v.torque as number) : (k * (v.preload as number) * d) / 1000;
    const preload = v.preload !== null ? (v.preload as number) : (torque * 1000) / (k * d);
    return {
      results: { torque, preload },
      warnings: [{ code: 'preload_scatter', message: 'A nut factor gives the nominal preload only. Under torque control the preload of single bolts scatters: NASA-STD-5020 allows for ±25 % with lubricated and ±35 % with unlubricated or as-received fasteners.' }],
    };
  },
};

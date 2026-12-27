import { friction } from './friction.ts';
import { gear } from './gear.ts';
import { reynolds } from './reynolds.ts';
import { steam } from './steam.ts';
import type { Calculator } from './types.ts';

/** The calculations with a calculator on their page, in the order the lists show them. */
export const CALCULATORS: Calculator[] = [steam, friction, gear, reynolds];
export const calculatorFor = (id: string): Calculator | undefined => CALCULATORS.find((c) => c.id === id);

import { bolt } from './bolt.ts';
import { cutting } from './cutting.ts';
import { duct } from './duct.ts';
import { friction } from './friction.ts';
import { gear } from './gear.ts';
import { humidAir } from './humid-air.ts';
import { pipe } from './pipe.ts';
import { reynolds } from './reynolds.ts';
import { steam } from './steam.ts';
import type { Calculator } from './types.ts';

/** The calculations with a calculator on their page, in the order the lists show them. */
export const CALCULATORS: Calculator[] = [steam, humidAir, friction, reynolds, duct, pipe, gear, cutting, bolt];
export const calculatorFor = (id: string): Calculator | undefined => CALCULATORS.find((c) => c.id === id);

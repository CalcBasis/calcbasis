import { beam } from './beam.ts';
import { belt } from './belt.ts';
import { bolt } from './bolt.ts';
import { cutting } from './cutting.ts';
import { duct } from './duct.ts';
import { friction } from './friction.ts';
import { gear } from './gear.ts';
import { gearRatio } from './gear-ratio.ts';
import { humidAir } from './humid-air.ts';
import { iSection } from './i-section.ts';
import { pipe } from './pipe.ts';
import { reynolds } from './reynolds.ts';
import { steam } from './steam.ts';
import { water } from './water.ts';
import type { Calculator } from './types.ts';

/** The calculations with a calculator on their page, in the order the lists show them. */
export const CALCULATORS: Calculator[] = [steam, water, humidAir, friction, reynolds, duct, pipe, gear, gearRatio, belt, cutting, bolt, beam, iSection];
export const calculatorFor = (id: string): Calculator | undefined => CALCULATORS.find((c) => c.id === id);

/**
 * Search titles and descriptions written by hand, for pages where the generated ones miss the words
 * people search with. Everything here must be supported by text that is on the page itself:
 * no standard, clause, number or claim that the calculation's own description does not state.
 *
 * title: the whole <title>, used as written (add " | CalcBasis" here when it fits).
 * description: the meta description, also used for og:description, twitter:description and the TechArticle.
 * seeAlso: links shown in the "At a glance" block of the page.
 */
export interface SeoOverride { title?: string; description?: string; seeAlso?: { href: string; text: string }[] }

const FILLET_NOTE = { href: '/notes/one-fillet-weld-three-design-codes/', text: 'One fillet weld, three design codes' };
const BARLOW = { href: '/calculations/mechanical/p-208-barlow-formula/', text: "Barlow's formula for hoop stress and burst pressure" };

export const SEO: Record<string, SeoOverride> = {
  'mechanical/P-123': {
    title: 'Steam table: water and steam properties (IAPWS-IF97)',
    description: 'Steam table values from IAPWS-IF97: enthalpy, density, entropy and heat capacity of water and superheated steam, plus saturated and wet steam properties.',
  },
  'mechanical/W-23': {
    title: 'IIW fatigue class (FAT) of welded details | CalcBasis',
    description: 'Look up the IIW fatigue class (FAT, stress range at 2 million cycles) of common welded steel details for the nominal stress method.',
  },
  'mechanical/B-53': {
    description: 'Margins of safety of a preloaded bolt by NASA-STD-5020: ultimate and yield tension, joint separation, ultimate shear and tension–shear interaction.',
  },
  'mechanical/B-500': {
    description: 'AISC 360-16 bolt spacing and edge distance limits: minimum spacing 2-2/3 d (3 d preferred), minimum edge distance from tables J3.4 and J3.5, and maximums.',
  },
  'mechanical/W-08': {
    title: 'IIW weld fatigue check (FAT class method) | CalcBasis',
    description: 'Weld fatigue check under constant-amplitude loading by the IIW FAT class S-N curves: allowable cycles, permissible stress range, utilisation and damage.',
  },
  'mechanical/P-326': {
    title: 'Bingham plastic pressure drop in pipes | CalcBasis',
    description: 'Pressure drop of a Bingham plastic (mud, sludge, paste) in a straight pipe: Buckingham-Reiner laminar, Darby-Melson turbulent, and start-up pressure.',
  },
  'mechanical/P-113': {
    title: 'ASME B16.5 flange pressure-temperature rating | CalcBasis',
    description: 'Working pressure of ASME B16.5 group 1.1 carbon steel flanges (A105, WCB, LF2), Classes 150 to 2500, at a given temperature, and the lowest adequate class.',
  },
  'mechanical/W-33': {
    title: 'IIW weld fatigue: stress ratio and misalignment corrections',
    description: 'Constant-amplitude IIW FAT class weld fatigue check with stress ratio enhancement for low residual stress and the misalignment magnification k_m.',
  },
  'mechanical/P-208': {
    title: "Barlow's formula: hoop stress and burst pressure | CalcBasis",
    description: "Barlow's formula for a pipe under internal pressure, σ = P·D/(2·t): hoop stress from pressure, or yield and burst pressure estimates from a given stress.",
  },
  'mechanical/P-201': { seeAlso: [BARLOW] },
  'mechanical/P-202': { seeAlso: [BARLOW] },
  'mechanical/P-209': { seeAlso: [BARLOW] },
  'mechanical/W-06': {
    title: 'Fillet weld size calculation for a weld group | CalcBasis',
    description: 'Required fillet weld size: the smallest throat and equal-leg size that keeps the largest stress in a fillet weld group within the allowable stress.',
    seeAlso: [FILLET_NOTE],
  },
  'mechanical/W-12': {
    title: 'EN 1993-1-8 fillet weld minimum size and length rules',
    description: 'EN 1993-1-8 detailing rules for fillet welds: minimum throat of 3 mm, minimum length to count as load-carrying, and the long lap joint reduction factor.',
    seeAlso: [{ href: '/calculations/mechanical/w-06-fillet-weld-sizing/', text: 'Required fillet weld size for a weld group' }, FILLET_NOTE],
  },
  'mechanical/P-804': {
    title: 'Cold pipe condensation: insulation thickness | CalcBasis',
    description: "Cold pipe condensation calculation: smallest insulation thickness that keeps a cold pipe's outer surface above the dew point of the surrounding air.",
  },
  'mechanical/P-403': {
    description: "Viscosity of a gas at a given temperature: Sutherland's law for low-pressure gases, or Lee-Gonzalez-Eakin for natural gas at pressure.",
  },
  'mechanical/B-12': {
    title: 'Bolt shear stress and bearing stress on the hole | CalcBasis',
    description: 'Bolt shear stress (single or multiple shear) and bearing stress between bolt and hole wall, with utilisation against allowable stresses you provide.',
  },
  'mechanical/V-7012': {
    description: 'Rainflow cycle counting of a stress history: number of cycles, largest range, equivalent constant range for an S-N slope and the Miner damage sum.',
  },
  'mechanical/W-15': {
    title: 'Weld cross section, weld metal volume and mass | CalcBasis',
  },
  'mechanical/P-905': {
    description: 'Picks the smallest standard relief valve orifice (letters D to T) whose effective area is at least the required area, for one valve or several equal valves.',
  },
  'mechanical/P-414': {
    description: 'Steam velocity and frictional pressure drop of saturated or superheated steam in a pipe, and the inside diameter that gives a chosen velocity.',
  },
};

/** Meta descriptions of group pages, where the group's own description misses what the group now holds. */
export const GROUP_SEO: Record<string, { description?: string }> = {
  insulation: {
    description: 'Pipe insulation calculations: heat loss, surface temperature, personnel protection, cold pipe condensation control, economic thickness and heat tracing.',
  },
};

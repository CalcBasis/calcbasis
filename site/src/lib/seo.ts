/**
 * Search titles and descriptions written by hand, for pages where the generated ones miss the words
 * people search with. Everything here must be supported by text that is on the page itself:
 * no standard, clause, number or claim that the calculation's own description does not state.
 *
 * title: the whole <title>, used as written (add " | CalcBasis" here when it fits).
 * description: the meta description, also used for og:description, twitter:description and the TechArticle.
 * heading, lead: the page's h1 and first paragraph, where the catalog's name and summary do not say what the page offers.
 * seeAlso: links shown in the "At a glance" block of the page.
 */
export interface SeoOverride { title?: string; description?: string; heading?: string; lead?: string; seeAlso?: { href: string; text: string }[] }

const FILLET_NOTE = { href: '/notes/one-fillet-weld-three-design-codes/', text: 'One fillet weld, three design codes' };
const BARLOW = { href: '/calculations/mechanical/p-208-barlow-formula/', text: "Barlow's formula for hoop stress and burst pressure" };

export const SEO: Record<string, SeoOverride> = {
  'mechanical/P-123': {
    title: 'Steam table and calculator: saturated and superheated steam',
    description: 'Steam tables by temperature and pressure in metric and US units, with a calculator for saturated, wet and superheated steam (IAPWS-IF97).',
    heading: 'Steam tables and steam property calculator (IAPWS-IF97)',
    lead: 'Look up saturated and superheated steam in the tables below, or enter a pressure, a temperature or both to get enthalpy, specific volume, density, entropy and saturation values. All values come from the IAPWS-IF97 industrial formulation, in metric or US units.',
  },
  'mechanical/P-303': {
    title: 'Moody chart and friction factor calculator | CalcBasis',
    description: 'Read the Moody chart or calculate the Darcy friction factor from Reynolds number and relative roughness: Colebrook, Churchill, Swamee-Jain, Haaland, Serghides.',
    heading: 'Moody chart and Darcy friction factor calculator',
    lead: 'Enter the Reynolds number and the relative roughness of the pipe to get the Darcy friction factor, and see the point on the Moody chart below. Laminar flow uses 64/Re. Turbulent flow uses the Colebrook equation or one of four explicit formulas. The Fanning factor, a quarter of the Darcy factor, is shown as well.',
    seeAlso: [{ href: '/calculations/mechanical/p-301-reynolds-number/', text: 'Reynolds number calculator' }],
  },
  'mechanical/P-301': {
    title: 'Reynolds number calculator for pipe flow | CalcBasis',
    description: 'Calculate the Reynolds number from velocity, pipe diameter and viscosity, in metric or US units, and see whether the flow is laminar, critical or turbulent.',
    heading: 'Reynolds number calculator for pipe flow',
    lead: 'Enter the velocity, the inside diameter and the viscosity to get the Reynolds number and the flow regime: laminar below 2000, turbulent above 4000, and uncertain in the critical zone between them.',
    seeAlso: [{ href: '/calculations/mechanical/p-303-friction-factor/', text: 'Moody chart and friction factor calculator' }],
  },
  'mechanical/M-4003': {
    title: 'Gear calculator: spur and helical gear dimensions | CalcBasis',
    description: 'Calculate pitch, outside, root and base diameter, tooth depth and tooth thickness of a spur or helical gear from module and number of teeth, with undercut check.',
    heading: 'Gear calculator: spur and helical gear dimensions',
    lead: 'Enter the module and the number of teeth to get the pitch, outside, root and base diameter of an external gear, its tooth depth and its tooth thickness. Helix angle and profile shift are optional. The calculator warns when the teeth are undercut or too thin at the tip.',
  },
  'mechanical/D-1001': {
    title: 'Psychrometric chart and calculator (°F and °C) | CalcBasis',
    description: 'Psychrometric chart in °F and °C, and a calculator for humid air: relative humidity, wet bulb, dew point, humidity ratio, enthalpy and density at any altitude.',
    heading: 'Psychrometric chart and calculator',
    lead: 'Enter the air temperature and one more property (relative humidity, wet bulb, dew point or humidity ratio) to get all the others, at sea level or at altitude. The point is marked on the psychrometric charts below, one in °C and one in °F.',
  },
  'mechanical/Q-6105': {
    title: 'Duct size calculator and chart (cfm, m³/h) | CalcBasis',
    description: 'Calculate the size of a round or rectangular air duct from the air flow and the friction rate, with velocity and pressure loss. Duct size charts in cfm and m³/h.',
    heading: 'Duct size calculator by equal friction',
    lead: 'Enter the air flow and the friction rate to get the diameter of a round duct or the width of a rectangular one, with the air velocity and the pressure loss. You can also set a highest velocity. The charts below list common air flows in cfm and in m³/h.',
    seeAlso: [{ href: '/calculations/mechanical/q-6102-equivalent-duct-diameter/', text: 'Equivalent diameter of rectangular ducts' }],
  },
  'mechanical/P-101': {
    title: 'Pipe schedule chart: schedule 40, 80 and more | CalcBasis',
    description: 'Pipe schedule chart for steel pipe from NPS 1/8 to 24: outside diameter, wall thickness, inside diameter and weight for schedule 10 to 160, STD, XS and XXS.',
    heading: 'Pipe schedule chart and pipe size calculator',
    lead: 'Pick a nominal pipe size and a schedule to get the outside diameter, wall thickness, inside diameter and weight of steel pipe after ASME B36.10M. The charts below list all sizes from NPS 1/8 to 24, with full schedule 40 and schedule 80 pipe dimensions in inches and millimetres.',
    seeAlso: [{ href: '/calculations/mechanical/p-102-stainless-pipe-dimensions/', text: 'Stainless steel pipe dimensions' }],
  },
  'mechanical/Y-1001': {
    title: 'Cutting speed and RPM calculator (SFM, m/min) | CalcBasis',
    description: 'Calculate spindle speed (rpm) from cutting speed and diameter, or cutting speed from rpm, for milling, drilling and turning. With RPM charts in SFM and m/min.',
    heading: 'Cutting speed and RPM calculator',
    lead: 'Enter the diameter and the cutting speed to get the spindle speed in rpm, or enter the rpm to get the cutting speed in m/min or surface feet per minute (SFM). It works for milling, drilling and turning, and can respect the highest speed of your machine. The spindle speed is the first half of speeds and feeds.',
    seeAlso: [{ href: '/calculations/mechanical/y-1002-feed-per-tooth-rate/', text: 'Feed per tooth and feed rate' }],
  },
  'mechanical/B-02-short': {
    title: 'Bolt torque calculator and bolt torque chart | CalcBasis',
    description: 'Calculate the tightening torque of a bolt from preload and nut factor K, or the preload from the torque. Bolt torque charts for SAE grade 2, 5, 8 and metric 8.8 to 12.9.',
    heading: 'Bolt torque calculator and bolt torque chart',
    lead: 'Enter the bolt diameter, the preload and the nut factor K to get the tightening torque, or enter a torque to get the preload. It uses T = K·F·d. The charts below give torques for inch bolts of SAE grade 2, 5 and 8 and for metric bolts of class 8.8, 10.9 and 12.9.',
    seeAlso: [{ href: '/calculations/mechanical/b-02-long-torque-preload/', text: 'Torque from thread and bearing friction' }],
  },
  'mechanical/P-122': {
    title: 'Water viscosity calculator and chart (°C and °F) | CalcBasis',
    description: 'Dynamic and kinematic viscosity, density and vapour pressure of water from 0 to 150 °C (32 to 302 °F). Calculator, and charts in metric and US units.',
    heading: 'Water viscosity and density calculator',
    lead: 'Enter a water temperature to get the dynamic and kinematic viscosity, the density, the specific weight and the vapour pressure. The charts below list the viscosity and density of water by temperature, in °C and in °F.',
    seeAlso: [{ href: '/calculations/mechanical/p-124-common-gas-properties/', text: 'Properties of air and common gases' }],
  },
  'mechanical/M-4019': {
    title: 'Gear ratio calculator: teeth for any ratio | CalcBasis',
    description: 'Find the numbers of teeth for a wanted gear ratio, with one or two pairs of gears. With the gear ratio formula, speed and torque, and a chart of common ratios.',
    heading: 'Gear ratio calculator',
    lead: 'Enter the gear ratio you want to get the numbers of teeth that come closest, with one pair of gears or two. You can set the least and largest number of teeth and the sum of teeth. If you already have the gears, the formulas below give the ratio, speed and torque.',
    seeAlso: [{ href: '/calculations/mechanical/m-4701-planetary-gear-ratio/', text: 'Planetary gear ratio' }],
  },
  'mechanical/G-3601': {
    title: 'Beam calculator: moment, shear and deflection | CalcBasis',
    description: 'Calculate bending moment, shear force and deflection of simply supported, cantilever and fixed beams under uniform or point load, with a table of beam formulas.',
    heading: 'Beam calculator: moment, shear and deflection',
    lead: 'Choose the supports and the load, and enter the span and the load to get the largest bending moment and shear force. Add E and I to get the deflection. It covers simply supported beams, cantilevers, beams fixed at both ends and beams fixed at one end, in metric and US units.',
    seeAlso: [{ href: '/calculations/mechanical/g-3602-equal-span-continuous-beam/', text: 'Continuous beam with equal spans' }],
  },
  'mechanical/G-1201': {
    title: 'Moment of inertia calculator for I and H beams | CalcBasis',
    description: 'Calculate the moment of inertia, section modulus, radius of gyration, area and weight of an I or H section, with formulas for rectangles, tubes and circles.',
    heading: 'Moment of inertia calculator for I and H sections',
    lead: 'Enter the depth, the flange width and the two thicknesses to get the moment of inertia about both axes, the elastic and plastic section modulus, the radius of gyration, the area and the weight in steel. The table below has the formulas for rectangles, circles and tubes.',
  },
  'mechanical/M-6001': {
    title: 'Belt length calculator for two pulleys (mm, inch) | CalcBasis',
    description: 'Calculate the belt length from two pulley diameters and the centre distance, or the centre distance from the belt length, with the arc of contact and formulas.',
    heading: 'Belt length and pulley centre distance calculator',
    lead: 'Enter the two pulley diameters and the centre distance to get the belt length, or enter a belt length to get the centre distance. You also get the arc of contact on both pulleys and the speed ratio. It works for open and crossed belts, in millimetres and inches.',
    seeAlso: [{ href: '/calculations/mechanical/m-6002-multi-pulley-belt/', text: 'Belt around several pulleys' }],
  },
  'mechanical/P-304': {
    title: 'Pipe pressure drop calculator (psi, kPa) | CalcBasis',
    description: 'Calculate the pressure drop, head loss and velocity in a pipe with the Darcy-Weisbach equation. With a pressure drop chart for water, in gpm and m³/h.',
    heading: 'Pipe pressure drop calculator (Darcy-Weisbach)',
    lead: 'Enter the flow, the inside diameter, the length and the fluid to get the pressure drop, the head loss and the velocity in a straight pipe. The charts below list the pressure drop of water in schedule 40 steel pipe, in psi per 100 ft and in Pa/m.',
    seeAlso: [{ href: '/calculations/mechanical/p-307-hazen-williams/', text: 'Hazen-Williams head loss for water' }],
  },
  'mechanical/P-308': {
    title: 'Manning equation calculator for pipe flow | CalcBasis',
    description: "Calculate gravity flow and velocity in a full or part-full pipe with Manning's equation. With Manning's n values for pipes and flow charts by slope.",
    heading: 'Manning equation calculator for pipe flow',
    lead: "Enter the pipe diameter, the slope, Manning's n and the depth of flow to get the flow and the velocity in a sewer or drain that runs by gravity. The tables below list Manning's n for pipes, the flow of part-full pipes and the flow of full pipes by slope.",
  },
  'mechanical/P-339': {
    title: 'Pump affinity laws calculator: speed and trim | CalcBasis',
    description: 'Calculate the new flow, head and power of a pump after a speed change or an impeller trim with the affinity laws. With formulas and a table by speed.',
    heading: 'Pump affinity laws calculator',
    lead: 'Enter the flow, head and power of a pump and its old and new speed, impeller diameter, or both, to get the new flow, head and power. The table below shows what each step of speed does to flow, head and power.',
    seeAlso: [{ href: '/calculations/mechanical/p-338-pump-head-power/', text: 'Pump head and power' }],
  },
  'mechanical/P-601': {
    title: 'Pipe thermal expansion calculator (mm, inch) | CalcBasis',
    description: 'Calculate how much a pipe grows or shrinks with temperature. With expansion charts for carbon steel, stainless steel, copper and aluminium, in °C and °F.',
    heading: 'Pipe thermal expansion calculator',
    lead: 'Enter the length, the expansion coefficient and the two temperatures to get the change of length of a pipe. The charts below give the expansion per metre and per 100 ft, and the mean coefficient, for carbon steel, stainless steel, copper and aluminium.',
  },
  'mechanical/M-5101': {
    title: 'Compression spring calculator: rate and force | CalcBasis',
    description: 'Calculate the spring rate, force, deflection and stress of a compression spring from wire, coil diameter and coils. With the spring rate formulas.',
    heading: 'Compression spring calculator',
    lead: 'Enter the wire diameter, the mean coil diameter and the number of active coils to get the spring rate. Add a force to get the deflection, or a deflection to get the force. You also get the shear stress in the wire and the stored energy, in metric and US units.',
  },
  'mechanical/M-1201': {
    title: 'Stress concentration factor: stepped shaft | CalcBasis',
    description: 'Stress concentration factors for the shoulder fillet of a stepped shaft in bending, torsion and tension. Calculator, formulas, and tables by r/d and D/d.',
    heading: 'Stress concentration factor for a shaft shoulder fillet',
    lead: 'Enter the two diameters and the fillet radius to get the stress concentration factors for bending, torsion and tension. Add the loads to get the highest stress in the fillet. The tables below list the factors by r/d and D/d.',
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

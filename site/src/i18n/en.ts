export default {
  lang: 'en',
  meta: {
    title: 'CalcBasis: trustworthy engineering calculations for AI agents',
    description:
      'Open-source engineering calculation engine and MCP server for AI agents. Results carry units, validity checks and cited sources. Free public beta.',
  },
  nav: { calculations: 'Calculations', search: 'Search calculations', searchShort: 'Search', checks: 'Checks', connect: 'Connect', errata: 'Errata', changelog: 'Changelog', notes: 'Notes', about: 'About', github: 'GitHub', toTop: 'Back to top' },
  hero: {
    status: 'Status: early development · no release yet',
    title: 'Engineering calculations an AI agent can show its work for.',
    lead: 'CalcBasis is an open-source calculation engine with an MCP server. Agents call a checked method instead of guessing a formula, and get back units, a cited source, and a validity check.',
    primary: 'Follow on GitHub',
    secondary: 'How results are checked',
    // Used instead once the public MCP endpoint is open (MCP_LIVE in site.config.ts).
    live: {
      status: 'Status: public beta · free, no sign-in · calculations may still change',
      primary: 'Connect your agent',
    },
  },
  sheet: {
    methodLabel: 'Method',
    method: 'Torque–preload, nut-factor form',
    sheetLabel: 'Calculation',
    sheet: 'B-02-short',
    inputsLabel: 'Inputs',
    inputs: [
      ['d · nominal diameter', '12 mm'],
      ['F · preload', '40 kN'],
      ['K · nut factor', '0.20'],
    ],
    equationLabel: 'Equation',
    equation: ['T = K · F · d', 'T = 0.20 × 40 000 N × 0.012 m'],
    resultLabel: 'T · tightening torque',
    result: '96 N·m',
    checkTag: 'CHECK',
    check: 'K is inside the typical range of 0.08 to 0.35. No warnings.',
    srcTag: 'SRC',
    src: 'NASA Reference Publication 1228, Fastener Design Manual',
    caption: 'Verification case B-02S-V1 from the repository. The output format shown is not final.',
  },
  checks: {
    title: 'Five checks on every result',
    items: [
      ['Units required', 'Every input and output carries a unit. Mismatched units are rejected.'],
      ['Validity checks', 'Each method states where it applies, and results warn when inputs fall outside that range.'],
      ['Cited sources', 'Every result names the standard or reference method it comes from.'],
      ['Verification cases', 'Every method ships with worked examples that run in CI.'],
      ['Public errata', 'Mistakes are logged in the open, with the fix and the affected versions.'],
    ],
  },
  scope: {
    title: 'What it covers',
    link: (n: number, name: string) => `${n} calculations: ${name}`,
    total: (n: number, name: string) => `All ${n} calculations →`,
    /** Link under a card whose area is still being built. */
    soFar: (n: number) => `${n} calculations so far →`,
    all: (n: number) => `Browse all ${n} calculations`,
    inProgress: 'In progress',
    /** A card with `inProgress` is an area still being built: it shows the tag and the number of calculations the catalog holds today. `planned` is listed, without links, until the catalog has a first group for the area. */
    items: [
      { icon: 'bolt', title: 'Threaded fasteners', text: 'Thread geometry, torque–preload, joint stiffness, bolt stress and fatigue, each run against verification cases.', group: 'bolted-joints' },
      { icon: 'weld', title: 'Welds', text: 'Fillet and butt weld strength, weld groups, fatigue and preheat, each run against verification cases.', group: 'welds' },
      { icon: 'pipe', title: 'Piping', text: 'Pipe data, pressure design, flow and pressure drop, surge, pipe stress, supports, insulation and pressure relief.', idPrefix: 'P-' },
      { icon: 'vessel', title: 'Pressure vessels and heat exchangers', text: 'Shells, heads, covers and openings under internal and external pressure, flanges, supports with wind and seismic loads, stress analysis, and the thermal and mechanical design of heat exchangers.', idPrefix: 'V-', inProgress: true, planned: [] },
      { icon: 'tank', title: 'Storage tanks', text: 'Capacity and mass, the cheapest diameter and height, allowable and combined stresses, volume tables, alarm levels, shell course thickness, highest liquid level, bottom and annular plates, openings in the shell, fixed, supported and floating roofs, internal pressure, vacuum and flood, wind girders, wind overturning and sliding, anchor bolts and straps, ringwall foundations and the full earthquake check of welded storage tanks to API 650, and the inspection and repair of old tanks to API 653. Also dikes and tank spacing, small tanks to UL 142, buried tanks, storage spheres, evaporation losses to AP-42, the boil-off of cold tanks and wall pressures in silos and hoppers. Venting follows as it passes its verification cases.', idPrefix: 'T-', inProgress: true, planned: [] },
      { icon: 'crane', title: 'Cranes', text: 'Duty groups, load cases, test loads, inertia, luffing, slewing torque, slewing and side forces, wheel slip, buffers, cranes that collide, lifting off, load swing, temperature, earthquake and wind on cranes, allowable and combined stresses, welds, friction bolts, web splices, leg flanges, fatigue and load history, plate buckling and struts, wheel loads, moments, box sections, torsion, stresses and deflection of crane girders, vibration, uneven rails, strengthening plates, corroded girders, stepped girder ends, walkways, end carriages, skewed bridge frames, diaphragms, underslung runways, gantry frames, their deflection and braking, launching girders, trolleys, booms, lattice sections and their buckling, jibs with anchor bolts, on walls and below ceilings, articulated jibs, turning a jib by hand, level-luffing jibs and their forces, raising a boom, clearance to the load, used life of hoists, cable crane towers, folding booms, boom counterweights, jib rollers, bridge girder erecting machines, gin poles, derricks, cylinders, guys and ropes, tower crane masts, foot loads, cross bases, climbing inside a building, stacker crane masts, load curves, jibs, counterweights, ties, climbing and turning with the wind, slewing ring loads, ballast, crawler ground pressure and mats, portal slewing cranes, quay crane legs, slewing columns, roller turntables, outrigger beams, driving with a load, floating cranes, hook blocks, container spreaders, rail clamps, strain gauge readings, rails on the ground, lifts with two cranes, outrigger loads and pads, rated load from tipping load, and stability against tipping over every edge and storm, with tie-down ropes, and the tipping angle of mobile cranes, to ISO 4301, 4302, 4304 and 4305 and IS 807. Loads, wind, stresses and stability by the Japanese crane standard. Hoisting factors, heel and trim, and pedestals of ship cranes to Bureau Veritas NR526. Hoisting and rail step factors to ISO 8686-1, tower cranes during erection and mobile cranes on a slope. Gusts at the jib head, lattice masts, rail skates and strain gauge tests of booms. Mast chords, tie rods and their anchors at the building. Slack ropes, camber, level luffing, crawler frames, ladle cranes and lifting towers. Side loads on girders, cranes on tyres, boom sag, tower cranes on rails, festoon cables and closed boxes. Boom stops, storm ties, light crane rails, hydraulic gantries, heat straightening, light mobile gantries and construction hoists. More calculations follow as they pass their verification cases.', idPrefix: 'K-', inProgress: true, planned: [] },
      { icon: 'steel', title: 'Structural steel', text: 'Sections, columns, beams and beam-columns, frame stability, plate girders, joints, trusses, composite beams, cold-formed and stainless members, and fire design.', idPrefix: 'G-', inProgress: true, planned: [] },
      { icon: 'extrusion', title: 'Aluminium structures', text: 'Design strengths, heat-affected zones of welds, local buckling and effective thickness, tension members, columns, beams with lateral buckling, beam-columns and frames, bolts, rivets and welds, roof panels and their clips to the Chinese code GB 50429, and sections, members, beams, plate girders, bolts, welds, sheeting, shells, fatigue and fire to Eurocode 9, curtain wall profiles to JGJ 102, aluminium formwork to JGJ 386, permissible stresses to the Indian code IS 8147, and allowable stresses to the US specification of 1967 for existing structures. Other codes follow as they pass their verification cases.', idPrefix: 'A-', inProgress: true, planned: [] },
      { icon: 'foundation', title: 'Concrete foundations', text: 'Soil properties and blow counts, soil pressure below rectangular, round, ring-shaped and eight-sided footings, bearing capacity of soil and rock, also with inclined loads and to IS 6403, weak layers, stress in the ground, settlement, tilt and consolidation, sliding, overturning, uplift and floating, earthquakes and liquefaction, frost depth, strength of concrete and bars, bending, shear, local pressure and anchorage, plain footings, and punching, shear, moments, bars and detailing of reinforced footings to GB 50007, GB/T 50010, GB 50011 and GB 50135, with concrete also to Eurocode 2, ACI 318-95, IS 456 and the Hong Kong code. Rafts, piles, pile caps, anchors and machine foundations follow as they pass their verification cases.', idPrefix: 'C-', inProgress: true, planned: [] },
      { icon: 'beam', title: 'Concrete structures', text: 'Beams, slabs, columns, walls and joints to the Chinese codes GB/T 50010 and JGJ 3, EN 1992, IS 456 and, for old designs, ACI 318-95: flange width of T-beams, bending, limit depth, bars and their gaps, shear and stirrups, hanger steel, torsion alone and together with bending and shear, crack width, stiffness and long-term deflection, floor frequency, moment redistribution, deep beams, frames in earthquakes, slabs, yield lines, punching, columns, shear walls, coupling beams, joints, corbels and the anchorage of bars. Also prestressed and precast concrete, fire, strengthening, shells, tanks, tall buildings, formwork and tests on site. More follow as they pass their verification cases.', idPrefix: 'R-', inProgress: true, planned: [] },
      { icon: 'load', title: 'Loads', text: 'Wind, snow, seismic and imposed loads for buildings and equipment. Return periods and wind pressure to ASCE 7, EN 1991-1-4 and GB 50009 are in the catalog; the rest follow as they pass their verification cases.', idPrefix: 'L-', inProgress: true, planned: ['Wind pressure and exposure', 'Snow loads', 'Seismic loads', 'Imposed loads', 'Return period and probability'] },
      { icon: 'gear', title: 'Machine elements', text: 'Shafts, keys, rolling bearings, gears, belts, chains, springs and couplings. Limits and fits, tolerance chains, shaft strength, parallel keys and bearing life are in the catalog; the rest follow as they pass their verification cases.', idPrefix: 'M-', inProgress: true, planned: [] },
      { icon: 'fluid', title: 'Hydraulics and pneumatics', text: 'Pumps, motors, hydrostatic and traction drives, variable speed pumps, charge pumps, cylinders with cushioning, stick-slip, rod buckling, heads and trunnions, stop tubes, scissor lifts, orifices, relief, reducing, sequence, check, flow control, servo, cartridge and counterbalance valves, flow dividers, priority valves, manifolds, cavitation, filters, pipe flushing, oil grades and cleanliness, lines, hoses and reservoirs, cold starts, hose whip, accumulators, gas bottles, subsea compensators, pulsation dampers, pressure peaks, natural frequency and position control, circuit efficiency, supply systems compared, press filling, valve reliability, life tests, the heat balance of a power pack, pneumatic cylinders, rotary actuators, air motors and muscles, compressed air supply, ring mains, regulators, aftercoolers, heat recovery, blow nozzles, signal tubes, grippers and vacuum cups, also without contact. Seals and complete circuits follow as they pass their verification cases.', idPrefix: 'F-', inProgress: true, planned: [] },
      { icon: 'pump', title: 'Pumps, fans and compressors', text: 'Specific speed, test curves and measured efficiency, speed control and trimming of centrifugal pumps, installation height, velocity triangles, plunger and metering pumps, wet wells, pump run-down, fan pressures, hot gas and altitude, compression work and discharge temperature, efficiencies, normal and actual gas flow, stages with intercooling, aeration blowers, reciprocating compressors and their rod load, lobe blowers, screw compressors, intercooler condensate, booster stations, tank transfer, gas expanders, noise of several machines, life cycle cost and payback, unequal pumps in parallel, control valve share, closed loops and expansion vessels, solar pumps, jet fans, surge margin, clearance pockets, vacuum lines, pump-down time and leak rate, fluid couplings, acceleration head, rotary pumps, bypass orifices, dissolved gas, irrigation, duct runs and static regain, blowers at site conditions, indicated power, motors on frequency converters, tip speed and Mach number, stability of a head curve, volutes, wear rings, high pressure plunger pumps, boiler feed pumps, choke flow, rod load reversal, valve losses, compressor sequencing, condensers before vacuum pumps, power from gas letdown, energy over a load profile, the least pump efficiency of the European Union and compressor efficiency of the United States, axial thrust, exhaust hoods, dust ducts, stacks, gas mixtures, compressor curves with another gas, a lower air pressure, vacuum conductance, outgassing, gas ballast, motor load, thermodynamic pump tests, Thoma number, balance drums, seal flush, pump valves, air operated diaphragm pumps, peristaltic pumps, priming time, primary and secondary loops, pressure zones of tall buildings, refrigeration compressors, liquid ring pumps, steam turbine drives, loads on foundations, liquid jet pumps, hand pumps, hydraulic power recovery, fan laws, the fan efficiency of the European Union, axial fan thrust, duct thrust, acoustic resonance of compressor pipes, air cycle refrigeration, the noise of pumps, fans, motors and plant rooms, slurry pumps in series, thrust of multistage and vertical pumps, sealless pumps, pipeline filling, compressors in parallel and at reduced flow, compressor impellers and vaneless diffusers, indicator diagrams, compressor flywheels, hydraulic rams, real gas polytropic work, anti-surge recycle, surge at a trip, axial compressor stages, sliding vane compressors, fan blade stress, separation of critical speeds, radial thrust, slurry pumps, bearing housings, pulsation dampeners, pumps as turbines, storm water storage, the first choice of a centrifugal compressor, air ejectors, motors at part load, the number of stages, slip factors, disc friction, trash racks, equivalent duct diameters, duct leakage classes, surge stability, Roots pumps with a backing pump, radial inflow turbines, margins of a pump, inducers, the impeller eye, casing walls, air lift pumps, blade angles of axial fans, voltage unbalance, the heat of motor starts, impeller dimensions, vaned diffusers, rotating stall, steam and gas ejectors, the sound attenuation of ducts, the pump efficiency grades of China, the fan energy index, the centrifugal stress of impellers, axial pump stages, model tests of pump intakes, and fan power at part load. Water hammer, sealing and condition monitoring follow as they pass their verification cases.', idPrefix: 'Q-', inProgress: true, planned: [] },
      { icon: 'conveyor', title: 'Conveyors', text: 'Flow and load per metre of bulk material, capacity, width and speed of belt conveyors, resistance and drive force after the method of ISO 5048, loading points, pulleys, skirts and cleaners, motor power uphill and downhill, belt tensions against slip and sag, and the discharge trajectory. Starting and braking, idlers, screw conveyors, bucket elevators, feeders and pneumatic conveying follow as they pass their verification cases.', idPrefix: 'Z-', inProgress: true, planned: [] },
      { icon: 'separator', title: 'Process vessel sizing', text: 'Settling velocities, gas-liquid and three-phase separators, mist eliminators, coalescers, flare, flash, steam and reflux drums, compressor suction drums, decanters, oil-water separators, agitators, static and jet mixers, sieve and valve trays, packed columns, distillation and absorption stages, cyclones, settling basins, thickeners, centrifuges, cake and bag filters, fixed, fluidized and adsorber beds, surge drums, pulsation bottles, expansion tanks, liquid seals and deaerators. More follows as it passes its verification cases.', idPrefix: 'S-', inProgress: true, planned: [] },
      { icon: 'evaporator', title: 'Evaporation, crystallization, drying and extraction', text: 'State and processes of humid air, vapour pressure, seawater and salt brine, boiling point rise, single and multiple effect evaporators, flash evaporation, vapour recompression, crystal yield and size, moisture of grain and wood, drying rate, thin layer models, drying time and the heat balance of dryers, return air, heat recovery and heat pumps, rotary, drum, tray, belt, tunnel, fluidized bed, flash, steam tube and solar dryers, barometric condensers, evaporation ponds and pools, nucleation, melt crystallization, washing and recrystallization, liquid-liquid extraction in mixer-settlers or columns, and leaching. More follows as it passes its verification cases.', idPrefix: 'D-', inProgress: true, planned: [] },
      { icon: 'heat', title: 'Heat transfer and insulation', text: 'Heat flow through walls, cylinders and spheres of several layers, conductivity that changes with temperature, parallel paths and fasteners through insulation, supports, the highest temperature of plates, rods and balls with a heat source, fins and finned surfaces, heating and cooling over time, freezing and melting, ice and frost depth, heat stores, thermal radiation with view factors, shields, enclosures, furnace gases and sun on tilted surfaces, solar collectors, convection on plates, cylinders, spheres, tubes, ducts and cabinets, insulation of vessels and cold equipment with vapour barriers and touch temperatures, contact and spreading resistance, furnaces with their linings, losses and fuel, cryogenic tanks and lines, heat sinks and cabinets, heat pipes, temperature sensors, air jets, quenching and induction heating, heating loads, networks and ground loops, and walls, windows and roofs of buildings to GB 50176: heat transfer coefficient, thermal bridges, thermal inertia, sol-air temperature, least resistance and condensation. More follows as it passes its verification cases.', idPrefix: 'H-', inProgress: true, planned: [] },
      { icon: 'air', title: 'Heating, ventilation and air conditioning', text: 'Thermal comfort after ISO 7730 with PMV and PPD, draughts, floors and warm or cold surfaces, mean radiant and operative temperature, adaptive comfort of buildings without cooling, wet bulb globe temperature and heat index, heating and cooling loads of rooms and buildings after GB 50736, degree days, fresh air and leaking air loads, supply air for the loads of a room, dew point and bypass factor of cooling coils, systems with return air, fresh air and reheat, winter humidifying, evaporative cooling, filters, condensate traps, heat recovery and fan power, radiators, floor heating and radiant cooling, fresh air, carbon dioxide and pollutants in rooms, air change, ventilation by wind and warm air, balances of workshops, plant rooms, garages, kitchens and clean rooms, air leakage tests, smoke control after GB 51251 with design fires, smoke plumes, exhaust flow, vents, make-up air and pressurised escape stairs, and cooling towers: range and approach, Merkel number, air flow, fill height, cold water at other weather, load or fan speed, evaporation, cycles of concentration and make-up water. More follows as it passes its verification cases.', idPrefix: 'N-', inProgress: true, planned: [] },
      { icon: 'mill', title: 'Machining and manufacturing', text: 'Spindle speed, feed and removal rate, spindle torque and power, chip ratio and shear angle, forces between chip and tool, specific cutting force, cutting temperature, tool life, economic cutting speed, tool cost, turning forces and time, facing, bending of workpieces, tool holders and boring bars, chip thinning, milling power, ball nose cutters and scallop height. Drilling, grinding, sheet metal, forging, casting, moulding, heat treatment and production costs follow as they pass their verification cases.', idPrefix: 'Y-', inProgress: true, planned: [] },
    ],
  },
  use: {
    title: 'Built for agents, read by engineers',
    body: [
      'You use CalcBasis through MCP, from the AI agent you already work with. There is no calculator to click through here. This site is where people read what each method does, where it applies, and where it comes from.',
      'A hosted MCP endpoint is planned. It is not live yet.',
    ],
    bodyLive: [
      'You use CalcBasis through MCP, from the AI agent you already work with. There is no calculator to click through here. This site is where people read what each method does, where it applies, and where it comes from.',
      'The hosted MCP endpoint is in public beta: free, with no sign-in and a daily allowance per network address.',
    ],
    connect: 'How to connect an agent',
  },
  open: {
    title: 'Open core',
    rows: [
      ['License', 'The core engine is AGPL-3.0.'],
      ['Self-host', 'Free, forever.'],
      ['Cloud', 'A hosted service with usage-based billing is planned.'],
      ['Contribute', 'Contributions are welcome. Contributors sign a CLA.'],
    ],
  },
  cta: {
    title: 'No release yet.',
    text: 'The packages on PyPI and npm are name placeholders. The engine runs from source today. Star or watch the repository to see the first release.',
    button: 'Watch on GitHub',
    live: {
      title: 'The public beta is open.',
      text: 'Add one address to your AI agent and it can search, describe and run every calculation on this site. Free during the beta, no sign-in.',
      button: 'Connect your agent',
    },
  },
  footer: {
    line: 'CalcBasis · AGPL-3.0',
    github: 'GitHub',
    contact: 'Contact',
    privacy: 'Privacy',
    disclaimer:
      'Results are for reference only and must be reviewed by a qualified engineer. CalcBasis provides no engineering certification or sign-off. Formulas, sources and verification cases are public so that anyone can check them. Found an error? Report it on GitHub.',
  },
  notFound: { title: 'Page not found', text: 'This page does not exist.', home: 'Back to the home page' },
} as const;

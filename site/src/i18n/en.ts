export default {
  lang: 'en',
  meta: {
    title: 'CalcBasis: trustworthy engineering calculations for AI agents',
    description:
      'Open-source engineering calculation engine and MCP server for AI agents. Results carry units, validity checks and cited sources. Free public beta.',
  },
  nav: { report: 'Report a problem', calculations: 'Calculations', search: 'Search calculations', searchShort: 'Search', checks: 'Checks', connect: 'Connect', errata: 'Errata', changelog: 'Changelog', notes: 'Notes', compare: 'Code comparisons', benchmark: 'Benchmark', about: 'About', github: 'GitHub', toTop: 'Back to top' },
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
    lead: 'Pick an area to see its groups. Every calculation has a page with its formulas, limits, sources and a worked example.',
    count: (n: number) => (n === 1 ? '1 calculation' : `${n} calculations`),
    groups: (n: number) => (n === 1 ? '1 group' : `${n} groups`),
    all: (n: number) => `Browse all ${n.toLocaleString('en-US')} calculations`,
    inProgress: 'Growing now',
    /**
     * Counts, groups and links come from the catalog through the id prefix, so a batch of new calculations needs no edit here.
     * `text` is one short sentence on the kind of problem the area solves, at most 130 characters (check-site.mjs enforces it):
     * the list of what is covered is the catalog's job. An area without calculations is not shown.
     * `inProgress` marks an area that is still getting whole new groups.
     */
    sections: [
      { title: 'Machines and manufacturing', items: [
        { icon: 'bolt', title: 'Threaded fasteners', text: 'Tightening torque, preload, joint stiffness, bolt strength and fatigue.', idPrefix: 'B-' },
        { icon: 'weld', title: 'Welds', text: 'Fillet and butt weld strength, weld groups, fatigue and preheat.', idPrefix: 'W-' },
        { icon: 'gear', title: 'Machine elements', text: 'Shafts, keys, bearings, gears, belts, chains, springs, fits and tolerances.', idPrefix: 'M-' },
        { icon: 'fluid', title: 'Hydraulics and pneumatics', text: 'Pumps, cylinders, valves, accumulators, lines and compressed air.', idPrefix: 'F-' },
        { icon: 'mill', title: 'Machining and manufacturing', text: 'Cutting forces, power, tool life and machining time.', idPrefix: 'Y-', inProgress: true },
        { icon: 'crane', title: 'Cranes', text: 'Girders, booms, wheel loads, fatigue, outriggers and stability against tipping.', idPrefix: 'K-' },
        { icon: 'conveyor', title: 'Conveyors', text: 'Capacity, belt tension, drive power and discharge of conveyors.', idPrefix: 'Z-', inProgress: true },
      ] },
      { title: 'Piping, vessels and rotating equipment', items: [
        { icon: 'pipe', title: 'Piping', text: 'Pressure drop, wall thickness, surge, pipe stress, supports and relief valves.', idPrefix: 'P-' },
        { icon: 'vessel', title: 'Pressure vessels and heat exchangers', text: 'Shells, heads, openings, flanges, supports, tubesheets and exchanger ratings.', idPrefix: 'V-' },
        { icon: 'tank', title: 'Storage tanks', text: 'Shells, bottoms, roofs, wind, earthquake and inspection of tanks.', idPrefix: 'T-' },
        { icon: 'pump', title: 'Pumps, fans and compressors', text: 'Suction head, operating points, power, efficiency, surge and vacuum.', idPrefix: 'Q-' },
      ] },
      { title: 'Process and thermal', items: [
        { icon: 'separator', title: 'Process vessel sizing', text: 'Separators, columns, mixers, cyclones, filters and settling tanks.', idPrefix: 'S-' },
        { icon: 'column', title: 'Distillation and absorption', text: 'Vapour-liquid equilibrium, column stages, absorption and stripping.', idPrefix: 'X-', inProgress: true },
        { icon: 'reactor', title: 'Chemical reactors', text: 'Reaction rates, conversion, reactor size and heat balance.', idPrefix: 'U-', inProgress: true },
        { icon: 'evaporator', title: 'Evaporation, crystallization, drying and extraction', text: 'Evaporators, crystal yield, dryers, humid air and extraction stages.', idPrefix: 'D-' },
        { icon: 'heat', title: 'Heat transfer and insulation', text: 'Walls, fins, convection, radiation, insulation, furnaces and buildings.', idPrefix: 'H-' },
        { icon: 'air', title: 'Heating, ventilation and air conditioning', text: 'Thermal comfort, air conditioning processes and cooling towers.', idPrefix: 'N-', inProgress: true },
      ] },
      { title: 'Structures and loads', items: [
        { icon: 'load', title: 'Loads', text: 'Wind, snow, earthquake and imposed loads to American, European and Chinese codes.', idPrefix: 'L-' },
        { icon: 'steel', title: 'Structural steel', text: 'Members, joints, plate girders, composite beams, cold-formed steel and fire.', idPrefix: 'G-' },
        { icon: 'extrusion', title: 'Aluminium structures', text: 'Members, welds with their softened zones, bolts, sheeting, fatigue and fire.', idPrefix: 'A-' },
        { icon: 'beam', title: 'Concrete structures', text: 'Beams, slabs, columns, walls and joints, crack width, deflection and prestress.', idPrefix: 'R-' },
        { icon: 'foundation', title: 'Concrete foundations', text: 'Bearing capacity, settlement, footings, rafts, piles and anchors.', idPrefix: 'C-' },
        { icon: 'brick', title: 'Masonry structures', text: 'Strength of brick and block masonry, walls, slenderness and bearing of beams.', idPrefix: 'J-', inProgress: true },
      ] },
    ],
  },
  calculators: {
    title: 'Calculate in the browser',
    lead: 'These pages have a calculator you can use right away, with no agent and no sign-in. Each one is compared with the engine every time this site is built.',
    /** By calculation id; the links and the order come from src/calculators. */
    items: {
      'mechanical/P-123': { title: 'Steam tables', text: 'Saturated, wet and superheated steam, in metric and US units.' },
      'mechanical/P-303': { title: 'Moody chart and friction factor', text: 'Darcy friction factor from Reynolds number and pipe roughness.' },
      'mechanical/M-4003': { title: 'Gear calculator', text: 'Diameters and tooth size of spur and helical gears.' },
      'mechanical/P-301': { title: 'Reynolds number calculator', text: 'Laminar or turbulent flow from velocity, diameter and viscosity.' },
      'mechanical/D-1001': { title: 'Psychrometric chart and calculator', text: 'Relative humidity, wet bulb, dew point and enthalpy of air.' },
      'mechanical/Q-6105': { title: 'Duct size calculator', text: 'Round and rectangular air ducts by equal friction, with a size chart.' },
      'mechanical/P-101': { title: 'Pipe schedule chart', text: 'Diameters, wall and weight of steel pipe by NPS and schedule.' },
      'mechanical/Y-1001': { title: 'Cutting speed and RPM calculator', text: 'Spindle speed from cutting speed and diameter, and back.' },
      'mechanical/B-02-short': { title: 'Bolt torque calculator', text: 'Tightening torque from preload, with torque charts for inch and metric bolts.' },
      'mechanical/P-122': { title: 'Water viscosity and density', text: 'Viscosity, density and vapour pressure of water by temperature, in °C and °F.' },
      'mechanical/M-4019': { title: 'Gear ratio calculator', text: 'Numbers of teeth for a wanted gear ratio, in one or two stages.' },
      'mechanical/M-6001': { title: 'Belt length calculator', text: 'Belt length or centre distance of two pulleys, with the arc of contact.' },
      'mechanical/G-3601': { title: 'Beam calculator', text: 'Bending moment, shear and deflection of single-span beams.' },
      'mechanical/G-1201': { title: 'Moment of inertia calculator', text: 'Moment of inertia and section modulus of I and H sections.' },
      'mechanical/P-304': { title: 'Pipe pressure drop calculator', text: 'Pressure drop and head loss in straight pipe, with a chart for water.' },
      'mechanical/P-308': { title: 'Manning equation calculator', text: 'Flow and velocity in sloped pipes, full or part full, with n values.' },
      'mechanical/P-339': { title: 'Pump affinity laws calculator', text: 'New flow, head and power after a speed change or an impeller trim.' },
      'mechanical/P-601': { title: 'Pipe thermal expansion calculator', text: 'Change of length by temperature, with charts for four pipe metals.' },
      'mechanical/M-5101': { title: 'Compression spring calculator', text: 'Spring rate, force, deflection and stress of round wire springs.' },
      'mechanical/M-1201': { title: 'Stress concentration factors', text: 'Shoulder fillet of a stepped shaft in bending, torsion and tension.' },
    } as Record<string, { title: string; text: string }>,
  },
  report: {
    title: 'Help us find the mistakes',
    lead: 'CalcBasis gets better every time someone tries to break it. Check a result against your textbook, your spreadsheet or a job you have already done. If something does not match, tell us. You do not have to be sure.',
    /** Built from the errata log. */
    proof: (reported: number, total: number) => `${reported} of the ${total} confirmed errors so far were found by an AI agent that used the service and filed a report.`,
    proofLink: 'Read the errata',
    kinds: [
      { title: 'A result looks wrong', text: 'The number, the formula, the source or a limit. A rough "I expected about 40" is enough to start.', button: 'Report a wrong result', template: 'calculation-error.yml' },
      { title: 'A calculation is missing', text: 'Tell us what you need to calculate and which code or book you would use. Requests help decide what gets built next.', button: 'Ask for a calculation', template: 'missing-calculation.yml' },
      { title: 'Something is hard to use', text: 'An unclear description, a confusing input, an agent that picked the wrong method, or a plain question.', button: 'Tell us or ask', template: 'feedback.yml' },
    ],
    agentTitle: 'Or let your agent do it',
    agentText: 'No GitHub account needed. After a result that looks off, say this to your agent. Your inputs are attached only if you agree.',
    agentPrompt: 'That result looks wrong. Report it to CalcBasis.',
    nextTitle: 'What happens next',
    next: ['We check the report against the source.', 'A confirmed error is fixed and gets a new verification case, so it does not come back.', 'It goes into the public errata, with credit to you if you want it.'],
  },
  use: {
    title: 'Built for agents, read by engineers',
    body: [
      'You use CalcBasis through MCP, from the AI agent you already work with. This site is where people read what each method does, where it applies, and where it comes from. A few common calculations also have a calculator on their page.',
      'A hosted MCP endpoint is planned. It is not live yet.',
    ],
    bodyLive: [
      'You use CalcBasis through MCP, from the AI agent you already work with. This site is where people read what each method does, where it applies, and where it comes from. A few common calculations also have a calculator on their page.',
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
      ['Contribute', 'Reports need no paperwork. Code contributors sign a CLA.'],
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

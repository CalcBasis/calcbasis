export default {
  lang: 'en',
  meta: {
    title: 'CalcBasis: trustworthy engineering calculations for AI agents',
    description:
      'CalcBasis is an open-source engineering calculation engine with an MCP server. Results carry units, validity checks and cited sources. Early development.',
  },
  nav: { checks: 'Checks', scope: 'Scope', open: 'Open core', github: 'GitHub' },
  hero: {
    status: 'Status: early development · no release yet',
    title: 'Engineering calculations an AI agent can show its work for.',
    lead: 'CalcBasis is an open-source calculation engine with an MCP server. Agents call a checked method instead of guessing a formula, and get back units, a cited source, and a validity check.',
    primary: 'Follow on GitHub',
    secondary: 'How results are checked',
  },
  sheet: {
    methodLabel: 'Method',
    method: 'Tightening torque from preload',
    sheetLabel: 'Sheet',
    sheet: 'Example',
    inputsLabel: 'Inputs',
    inputs: [
      ['d · nominal diameter', '10 mm'],
      ['F · target preload', '25 kN'],
      ['K · nut factor', '0.20'],
    ],
    equationLabel: 'Equation',
    equation: ['T = K · d · F', 'T = 0.20 × 0.010 m × 25 000 N'],
    resultLabel: 'T · tightening torque',
    result: '50 N·m',
    warnTag: 'WARN',
    warn: 'K is an estimate. Preload from torque control scatters widely; verify for critical joints.',
    srcTag: 'SRC',
    src: 'Torque–preload relation, Shigley’s Mechanical Engineering Design',
    caption: 'Illustrative output. The format is not final.',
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
    title: 'Starting with mechanical engineering and manufacturing',
    items: [
      { icon: 'bolt', title: 'Threaded fasteners', text: 'Bolted joints, preload and tightening torque. In development first.' },
      { icon: 'weld', title: 'Welds', text: 'Fillet and butt weld strength checks. In development first.' },
      { icon: 'pipe', title: 'Piping', text: 'Planned after fasteners and welds.' },
    ],
  },
  use: {
    title: 'Built for agents, read by engineers',
    body: [
      'You use CalcBasis through MCP, from the AI agent you already work with. There is no calculator to click through here. This site is where people read what each method does, where it applies, and where it comes from.',
      'A hosted MCP endpoint is planned. It is not live yet.',
    ],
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
    title: 'Nothing to install yet.',
    text: 'The packages on PyPI and npm are name placeholders. Star or watch the repository to see the first release.',
    button: 'Watch on GitHub',
  },
  footer: { line: 'CalcBasis · AGPL-3.0', github: 'GitHub' },
  notFound: { title: 'Page not found', text: 'This page does not exist.', home: 'Back to the home page' },
} as const;

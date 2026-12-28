/**
 * /llms.txt: a short description of the project for agents and other programs that read it.
 * Generated so that the status of the hosted endpoint follows MCP_LIVE.
 */
import { CONTACT_EMAIL, MCP_ENDPOINT, MCP_LIVE } from '../site.config';
import { betaLimits } from '../lib/beta';
import { calculations } from '../lib/catalog';

const status = MCP_LIVE
  ? `The hosted MCP endpoint is in public beta: free, no sign-in, ${betaLimits.runsPerAddress} calculations a day per network address. Calculations can still change during the beta.`
  : 'It is in early development: there is no release yet, and the hosted MCP endpoint is not open yet. The engine can be run from source.';

const connect = MCP_LIVE
  ? `## Connect

- MCP endpoint (Streamable HTTP, no authentication): ${MCP_ENDPOINT}
- [Connect an agent](https://calcbasis.com/agents/): settings for Claude, Cursor, VS Code and other MCP clients, the tools, limits and what is recorded
- Tools: search_calculations, describe_calculation, run_calculation, convert_units, report_issue, ping. Search first, read the description and its limitations, then run. Every dimensioned input needs a unit.

`
  : `## Connect

- [Connect an agent](https://calcbasis.com/agents/): how an agent will connect over MCP once the public endpoint opens, and how to run the engine yourself until then

`;

const text = `# CalcBasis

> CalcBasis is an open-source engineering calculation engine with an MCP server, so AI agents can run engineering calculations they can check instead of guessing formulas. ${status}

Every result carries units, a validity check, and the standard or reference method it comes from. Every method ships with verification cases that run in CI, and mistakes are logged in a public errata.

It covers mechanical, process, building and structural engineering: bolts, welds and machine elements; piping, pumps, compressors and fluid power; pressure vessels, heat exchangers and tanks; heat transfer and HVAC; distillation, reactors and other process equipment; steel, aluminium, concrete, timber and masonry structures, foundations and loads (wind, snow, earthquake); cranes, conveyors and machining. Many calculations follow US, European, Chinese or Indian standards. There are ${calculations.length} calculations. Every open-source calculation has a page with formulas, inputs, limits, sources, a worked example computed by the engine and the list of verification cases. Formulas, sources and verification cases are public so that anyone can check them and report errors.

Results are for reference only and must be reviewed by a qualified engineer.

The core engine is licensed under AGPL-3.0. Self-hosting is free. ${MCP_LIVE ? 'After the beta the hosted service will have accounts and usage-based pricing.' : 'A hosted cloud service with usage-based billing is planned.'} The engine and the open calculations are on PyPI (beta): \`pip install "calcbasis[mcp]" calcbasis-mechanical\` gives the local MCP server \`calcbasis-mcp\`, without the closed-source calculations. There is no npm package; the one with this name is a placeholder.

${connect}## Links

- [Website](https://calcbasis.com/): what CalcBasis is and its current status
- [Calculations](https://calcbasis.com/calculations/): every calculation, with a page per calculation (closed-source ones are described read-only)
- [catalog.json](https://github.com/CalcBasis/calcbasis/blob/main/catalog.json): machine-readable list of every calculation with its inputs, outputs, units, limits and sources
- [Errata](https://calcbasis.com/errata/): confirmed errors and fixes
- [Errata as JSON](https://calcbasis.com/errata.json): every erratum with its cause, affected versions and effect on results
- [Changelog](https://calcbasis.com/changelog/): every change to a calculation, with the reason and the issue or pull request behind it
- [Engineering notes](https://calcbasis.com/notes/): worked comparisons between design codes and how calculations are verified
- [Code comparisons](https://calcbasis.com/compare/): the same design task worked to several codes, with the results side by side
- [Benchmark](https://calcbasis.com/benchmarks/): engineering calculation questions given to language models with and without CalcBasis, with scores, misses and limits
- [Source code](https://github.com/CalcBasis/calcbasis): main repository
- Contact: ${CONTACT_EMAIL}
- [GitHub organization](https://github.com/CalcBasis): project overview in seven languages
`;

export function GET() {
  return new Response(text, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
}

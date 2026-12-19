# CalcBasis

**Auditable engineering calculations for AI agents.**

[![MCP Checkup](https://mcpcheckup.com/badge/calcbasis/mcp.svg)](https://mcpcheckup.com/check/calcbasis/mcp)
[![Glama](https://glama.ai/mcp/servers/CalcBasis/calcbasis/badge)](https://glama.ai/mcp/servers/CalcBasis/calcbasis)

CalcBasis is an open-core calculation engine and MCP server for mechanical engineering. It does not
just hand an agent a formula. Every calculation

- **enforces units** – a dimensioned input without a unit is refused, never guessed;
- **checks applicability** – inputs outside the method's range are refused or flagged, not silently computed;
- **cites its method** – each result lists the sources of the method;
- **is verified** – each calculation ships with reproducible verification cases that run in CI;
- **is reproducible** – results carry the calculation version and a `result_hash`.

> Results are for reference only and must be reviewed by a qualified engineer.
> CalcBasis provides no engineering certification or sign-off.

Status: early development. Calculations are implemented and verified against reproducible cases. Checking is
done in the open: if a result looks wrong, report it with the `report_issue` tool or a GitHub issue.

## What is in this repository

| Path | What |
| --- | --- |
| `packages/calcbasis` | Core engine: units, input validation, applicability checks, provenance, versions, `result_hash`, verification runner. Plain Python, no cloud dependencies. |
| `packages/calcbasis-mechanical` | Mechanical domain pack: threaded fasteners and welds. |
| `validation/` | Verification cases (YAML) for every calculation. |
| `workers/engine` | Cloudflare Python Worker that hosts the engine. |
| `workers/gateway` | Cloudflare TypeScript Worker: MCP server (Streamable HTTP) that calls the engine through a Service Binding. |
| `docs/` | Design notes, deployment guide, spike records. |

## Calculations available now

| ID | Calculation |
| --- | --- |
| `mechanical/B-01` | ISO metric thread geometry and tensile stress area |
| `mechanical/B-02-short` | Torque–preload, nut-factor form `T = K·F·d` |
| `mechanical/B-02-long` | Torque–preload with separate thread and bearing friction |
| `mechanical/B-03` | Preload scatter of a torque-controlled joint (friction range, tool accuracy) |
| `mechanical/B-05` | Bolt stress under working load and yield safety factor |
| `mechanical/B-07` | Thread stripping strength and engagement length |
| `mechanical/B-10` | Nominal bolt strength from the property class (8.8, 10.9, ...) |
| `mechanical/B-11` | Standard metric hexagon bolt, nut, washer and clearance hole dimensions (M3 to M36) |
| `mechanical/B-12` | Bolt in shear and bearing on the hole wall |
| `mechanical/B-15` | Unified inch (UNC, UNF) thread geometry and tensile stress area |
| `mechanical/B-16` | Bolt stress during tightening and permissible assembly preload |
| `mechanical/B-17` | Surface pressure under the bolt head or nut |
| `mechanical/B-18` | Bolt under combined tension and shear |
| `mechanical/B-19` | Bolt design resistances in shear and tension (EN 1993-1-8) |
| `mechanical/B-20` | Preload from the turn angle of the nut (elastic) |
| `mechanical/B-21` | Hole spacing, edge distances and bearing resistance (EN 1993-1-8) |
| `mechanical/B-22` | Bolt tensile and shear strength, combined check (AISC 360, LRFD/ASD) |
| `mechanical/B-23` | Bearing and tearout strength at bolt holes (AISC 360) |
| `mechanical/B-24` | Slip resistance of slip-critical connections (AISC 360) |
| `mechanical/B-25` | Net section and block tearing at bolt holes (EN 1993) |
| `mechanical/B-26` | Tensile yielding, rupture and block shear (AISC 360) |
| `mechanical/B-27` | Thread stripping with nut dilation and thread bending (Alexander model) |
| `mechanical/B-28` | Ordinary and bearing-type high-strength bolts (GB 50017) |
| `mechanical/B-29` | Friction-type high-strength bolts (GB 50017) |
| `mechanical/B-50` | Preload from bolt elongation |
| `mechanical/B-51` | Friction coefficients and nut factor from a torque/clamp-force test |
| `mechanical/B-52` | Maximum and minimum preload from a torque specification (NASA-STD-5020) |
| `mechanical/B-53` | Bolt margins of safety: tension, yield, separation, shear, interaction (NASA-STD-5020) |
| `mechanical/B-54` | Power screw: torque to raise and lower, efficiency, self-locking |
| `mechanical/B-55` | GB 50017 design strengths of steel, welds and bolts, bolt pretension, slip coefficients (data) |
| `mechanical/B-56` | Minimum strength, proof stress and proof load by property class (ISO 898-1 data) |
| `mechanical/B-57` | ISO metric thread tolerances and limits of size (ISO 965-1 formulas) |
| `mechanical/B-58` | Embedding guide values of a bolted joint (VDI 2230 data) |
| `mechanical/B-59` | Load introduction factor n by joint type SV 1 to SV 6 (VDI 2230 data) |
| `mechanical/B-100` | ISO 262 fine pitch metric threads: pitch, diameters, stress area |
| `mechanical/B-101` | ISO 4762 socket head cap screw dimensions |
| `mechanical/B-102` | ISO 898-2 nut proof loads, coarse thread |
| `mechanical/B-103` | ISO 3506-1 stainless steel bolt property classes |
| `mechanical/B-104` | Inch bolt grades (SAE J429, A307, F3125, A193 B7): proof, yield, tensile |
| `mechanical/B-200` | Tightening factor αA by tightening method (VDI 2230 data) |
| `mechanical/B-201` | Friction coefficient classes A to E (VDI 2230 data) |
| `mechanical/B-202` | Assembly preload and tightening torque of standard hexagon bolts (VDI 2230 table values) |
| `mechanical/B-401` | Punching shear resistance under a bolt head or nut (EN 1993-1-8) |
| `mechanical/B-402` | Long joint reduction factor β_Lf (EN 1993-1-8) |
| `mechanical/B-403` | Bolt spacing and edge distance limits (EN 1993-1-8 table 3.3) |
| `mechanical/B-404` | Net area with staggered holes, s²/4p rule (EN 1993-1-1) |
| `mechanical/B-500` | AISC 360 bolt spacing and edge distances (inch) |
| `mechanical/B-600` | Long joint reduction and bolt number increase (GB 50017 11.4.4, 11.4.5) |
| `mechanical/B-601` | Bolt spacing, edge distances and hole sizes (GB 50017 tables 11.5.1, 11.5.2) |
| `mechanical/B-700` | Bolt group properties: centroid, Σx², Σy², Σxy, Σr² and moduli |
| `mechanical/B-701` | Bolt group in eccentric shear, elastic vector method |
| `mechanical/B-702` | Bolt group in tension and bending (rigid plate, no compression zone) |
| `mechanical/B-703` | Bracket bolt group: overturning about the heel and shear |
| `mechanical/B-704` | Clevis pin: shear, bending and bearing |
| `mechanical/B-705` | Lug strength: net section, shear-out and bearing |
| `mechanical/B-706` | Flange coupling bolts: torque by friction or by bolt shear |
| `mechanical/W-01` | Fillet weld throat thickness and effective area |
| `mechanical/W-02` | Weld group properties (welds treated as lines) |
| `mechanical/W-03` | Combined stress in a fillet weld group |
| `mechanical/W-04` | Fillet weld resistance check, directional method (EN 1993-1-8) |
| `mechanical/W-05` | Butt weld stress |
| `mechanical/W-06` | Required fillet weld size for a weld group |
| `mechanical/W-07` | Carbon equivalents (CE, CET, Pcm) and preheat temperature |
| `mechanical/W-10` | Fillet weld resistance, simplified method (EN 1993-1-8) |
| `mechanical/W-100` | Weld group properties of common shapes (box, C, L, H, parallel lines, circle) |
| `mechanical/W-101` | Groove weld cross-section from the joint preparation (V, X, bevel, K, U, J) |
| `mechanical/W-11` | Fillet weld strength per unit length (AISC 360 / AWS D1.1) |
| `mechanical/W-12` | Fillet weld size and length rules (EN 1993-1-8) |
| `mechanical/W-13` | Partial-penetration groove weld: effective throat and strength (AISC 360) |
| `mechanical/W-14` | Heat input and cooling time t8/5 |
| `mechanical/W-15` | Weld metal cross-section, volume and mass |
| `mechanical/W-16` | Fillet weld check (GB 50017) |
| `mechanical/W-17` | Circular fillet weld on a round bar or tube |
| `mechanical/W-18` | Shear flow in a built-up beam and load on its welds |
| `mechanical/W-19` | Fillet weld in a skewed T-joint: throat from leg and dihedral angle |
| `mechanical/W-20` | Plug and slot welds: shear strength (AISC 360) |
| `mechanical/W-200` | Full-strength double fillet weld of a T-joint |
| `mechanical/W-21` | Intermittent fillet weld: segment pitch |
| `mechanical/W-22` | Welding time and cost from weld metal mass |
| `mechanical/W-23` | Fatigue class (FAT) of common welded details, nominal stress method (IIW data) |
| `mechanical/W-24` | Butt weld check (GB 50017) |
| `mechanical/W-25` | Flare groove weld: effective throat and strength (AISC 360) |
| `mechanical/W-26` | Circular-arc weld line: length, centroid, section properties |
| `mechanical/W-27` | Fillet weld resistance to EN 1993-1-8:2024, with the filler metal alternative for S460 and above |
| `mechanical/W-400` | AISC 360 fillet weld group with longitudinal and transverse welds |
| `mechanical/W-604` | BS 7608 S-N curves of the weld classes |
| `mechanical/W-605` | DNV-RP-C203 S-N curves (air, cathodic protection, free corrosion) |
| `mechanical/W-606` | GB 50017 fatigue parameters of the detail categories and allowable stress range |
| `mechanical/W-700` | Deposition rate and bead size from wire feed and travel speed |
| `mechanical/W-800` | Transverse shrinkage of a butt weld (empirical) |

Inputs, outputs, limits, sources and verification cases of every calculation are in the
[capability catalog](CATALOG.md) ([`catalog.json`](catalog.json) for programs). The catalog also lists the
closed-source calculations that the hosted service adds (joint stiffness and load factor, joint separation and
slip, embedding and thermal preload change, the complete bolted joint check, bolt fatigue, bolt groups, weld
fatigue including variable-amplitude load spectra, hot-spot stress and the Eurocode detail category method,
prying action, bolt and weld groups by the instantaneous-centre method, eccentric bolted joints, gasketed
flange bolt loads, bolt circles and bolt groups with a compression zone, notch stress and crack growth fatigue
methods, post-weld improvement, the AISC fatigue stress range) and any that are planned.

To try it from an AI assistant, see the [quick start](docs/quickstart.md). Two step-by-step sessions (a
preloaded bolt in a tapped housing, a bracket welded on three sides) are in the
[worked examples](docs/examples.md).

## Try it locally

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest                                                                  # unit tests + verification cases
uv run python -m calcbasis.validation validation --pack calcbasis_mechanical   # verification report
```

```python
import calcbasis_mechanical  # registers the mechanical calculations
from calcbasis import api

result = api.run_calculation(
    "mechanical/B-02-long",
    {
        "nominal_diameter": {"value": 12, "unit": "mm"},
        "thread_friction": 0.12,
        "bearing_friction": 0.12,
        "bearing_outer_diameter": "18 mm",
        "hole_diameter": "13.5 mm",
        "torque": "80 N*m",
    },
    output_units={"preload": "kN"},
)
print(result["results"]["preload"])  # value, unit, description
print(result["warnings"], result["sources"], result["result_hash"])
```

Leave the unit off (`"nominal_diameter": 12`) and the engine answers with
`{"status": "error", "error": {"code": "missing_unit", "hint": ...}}` instead of a number.

## MCP tools

| Tool | Purpose |
| --- | --- |
| `search_calculations` | Find calculations by keyword |
| `describe_calculation` | Inputs, units, ranges, defaults, assumptions, limits and sources of one calculation |
| `run_calculation` | Run a calculation and get the structured, auditable result |
| `convert_units` | Unit conversion with a dimension check |
| `report_issue` | Report a wrong result, formula, source or limit to the maintainers as a public issue |
| `ping` | Health check |

Found something wrong? Ask your agent to report it with `report_issue`, or open an issue by hand. Reports name
the calculation, its version and the `result_hash`; the inputs are attached only if you agree. See
[docs/reporting-problems.md](docs/reporting-problems.md).

The hosted endpoint is a free public beta without sign-in: `https://mcp.calcbasis.com/mcp`
([how to connect](docs/quickstart.md), limits per network address apply). See
[docs/deploy.md](docs/deploy.md) to run your own on Cloudflare.

### Run it locally (stdio)

The same tools are available as a local MCP server that talks over stdio. Nothing leaves your machine:
no network access, no account, no metering. Locally, `report_issue` only returns a link to a pre-filled issue.

From a checkout of this repository:

```bash
uv sync
uv run calcbasis-mcp --help
```

Then point your MCP client at the command. For example, in a client that uses the `mcpServers` format:

```json
{
  "mcpServers": {
    "calcbasis": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/calcbasis", "calcbasis-mcp"]
    }
  }
}
```

The packages are not on PyPI in a usable version yet. Once they are, the checkout will not be needed:
`pip install "calcbasis[mcp]" calcbasis-mechanical` provides the `calcbasis-mcp` command.

## Contributing

Corrections are very welcome, especially reports of calculation errors. Every change to a
calculation must come with verification cases. See [CONTRIBUTING.md](CONTRIBUTING.md).

Every change to a calculation is public: [CHANGELOG.md](CHANGELOG.md) records the version, the date, what
changed, why, and the issue or pull request behind it, and each calculation carries the same history in
the catalog. A calculation cannot change without a new version; CI enforces it. Confirmed errors are also
listed in [ERRATA.md](ERRATA.md).

## License

The code in this repository is licensed under the [GNU Affero General Public License v3.0](LICENSE)
or later. Self-hosting the open core is free. A commercial license for organisations that cannot
use AGPL software is planned.

# calcbasis

Core engine of [CalcBasis](https://calcbasis.com): a runtime-independent Python
package that runs engineering calculations with

- **enforced units** – every dimensioned input must carry a unit,
- **applicability checks** – out-of-scope inputs are rejected, not silently computed,
- **provenance** – every calculation cites its method sources,
- **verification cases** – every calculation ships with reproducible cases run in CI,
- **reproducibility** – per-calculation versions and a `result_hash`.

Domain packs (for example `calcbasis-mechanical`) register calculations with this engine.

## Install

```bash
pip install "calcbasis[mcp]" calcbasis-mechanical
```

`calcbasis` is the engine and has no calculations of its own. `calcbasis-mechanical` adds the open ones. Install
both in the same version. Python 3.11 or newer.

## Local MCP server

`calcbasis-mcp` serves the calculations to an AI agent over stdio. Nothing leaves your machine. With
[uv](https://docs.astral.sh/uv/) no installation is needed:

```json
{
  "mcpServers": {
    "calcbasis": {
      "command": "uvx",
      "args": ["--from", "calcbasis[mcp]", "--with", "calcbasis-mechanical", "calcbasis-mcp"]
    }
  }
}
```

The first start downloads about 20 MB and compiles the pack, so it takes longer than later ones. If your client
gives up on it, start it again.

The hosted service at `https://mcp.calcbasis.com/mcp` needs no installation and also runs the closed-source
calculations, which are not in these packages. See [calcbasis.com/agents](https://calcbasis.com/agents/).

## Use from Python

```python
import calcbasis_mechanical  # registers the calculations
from calcbasis import api

result = api.run_calculation(
    "mechanical/B-02-short",
    {"nominal_diameter": "12 mm", "nut_factor": 0.2, "preload": "40 kN"},
)
print(result["results"]["torque"])
```

`api.search_calculations("bolt preload torque")` finds an id and `api.describe_calculation(id)` lists its inputs,
limits and sources. A refused request returns `status: "error"` with a hint and no number.

## Versions

The packages are in beta: before 1.0 a minor version (0.2.0) may change the interface, a patch version (0.1.1) does
not. Every calculation also has a version of its own, which is part of each result. Corrected errors are listed in
[ERRATA.md](https://github.com/calcbasis/calcbasis/blob/main/ERRATA.md), so keep the packages up to date.

License: AGPL-3.0-or-later.

Results are for reference only and must be reviewed by a qualified engineer.

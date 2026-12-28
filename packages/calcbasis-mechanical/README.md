# calcbasis-mechanical

The open calculations of [CalcBasis](https://calcbasis.com): bolts, welds, piping, pressure vessels, heat exchangers,
tanks, steel, aluminium, concrete, masonry and timber structures, foundations, loads, cranes, machine elements, fluid
power, pumps and fans, process equipment, heat transfer, HVAC, conveying and manufacturing.

Every calculation enforces units, refuses inputs outside its limits, cites its sources and has verification cases
that run in CI. The full list is in
[CATALOG.md](https://github.com/calcbasis/calcbasis/blob/main/CATALOG.md) and at
[calcbasis.com/calculations](https://calcbasis.com/calculations/).

## Install

```bash
pip install "calcbasis[mcp]" calcbasis-mechanical
```

`calcbasis` is the engine and has no calculations of its own. `calcbasis-mechanical` adds the open ones. Install
both in the same version. Python 3.11 or newer.

Importing `calcbasis_mechanical` registers the calculations with the `calcbasis` engine. The `calcbasis-mcp` command
finds the pack by itself. How to use both: [calcbasis on PyPI](https://pypi.org/project/calcbasis/).

Some calculations are closed-source and run on the hosted service only. Search lists them and marks them as hosted.

License: AGPL-3.0-or-later.

Results are for reference only and must be reviewed by a qualified engineer.

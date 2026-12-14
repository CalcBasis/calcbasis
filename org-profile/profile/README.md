<div align="center">

# CalcBasis

**Trustworthy engineering calculations for AI agents.**

**[English](https://github.com/CalcBasis) · [简体中文](https://github.com/CalcBasis/.github/blob/main/profile/README.zh-CN.md) · [日本語](https://github.com/CalcBasis/.github/blob/main/profile/README.ja.md) · [한국어](https://github.com/CalcBasis/.github/blob/main/profile/README.ko.md) · [Deutsch](https://github.com/CalcBasis/.github/blob/main/profile/README.de.md) · [Français](https://github.com/CalcBasis/.github/blob/main/profile/README.fr.md) · [Español](https://github.com/CalcBasis/.github/blob/main/profile/README.es.md)**

</div>

> [!NOTE]
> CalcBasis is in **early development**. There is no usable release yet; the packages on PyPI and npm are name placeholders. Star or watch this organization to follow progress.

## What we are building

CalcBasis is an open-source engineering calculation engine with an [MCP](https://modelcontextprotocol.io) server, so AI agents can run engineering calculations they can check, instead of guessing formulas.

We start with **mechanical engineering and manufacturing**: threaded fasteners and bolted joints, welds, and piping.

## Why trust it

- **Units required.** Every input and output carries a unit; mismatched units are rejected.
- **Validity checks.** Each method states where it applies, and results warn when inputs fall outside that range.
- **Cited sources.** Every result names the standard or reference method it comes from.
- **Verification cases.** Every method ships with worked examples that run in CI.
- **Public errata.** Mistakes are logged in the open, with the fix and the affected versions.

## Open core

- The core engine is licensed under **AGPL-3.0**. Self-hosting is free, forever.
- A hosted cloud service with usage-based billing is planned.
- Contributions are welcome; contributors sign a CLA.

## Links

- Website: [calcbasis.com](https://calcbasis.com)
- Main repository: [CalcBasis/calcbasis](https://github.com/CalcBasis/calcbasis)
- Packages (placeholders for now): `calcbasis`, `calcbasis-mechanical` on PyPI and npm

# calcbasis

Core engine of [CalcBasis](https://calcbasis.com): a runtime-independent Python
package that runs engineering calculations with

- **enforced units** – every dimensioned input must carry a unit,
- **applicability checks** – out-of-scope inputs are rejected, not silently computed,
- **provenance** – every calculation cites its method sources,
- **verification cases** – every calculation ships with reproducible cases run in CI,
- **reproducibility** – per-calculation versions and a `result_hash`.

Domain packs (for example `calcbasis-mechanical`) register calculations with this engine.

Results are for reference only and must be reviewed by a qualified engineer.

## What changes

<!-- What this pull request does and why. -->

## Calculations affected

<!-- Calculation ids, or "none". -->

## Checklist

- [ ] Lint, unit tests and verification cases pass (`uv run ruff check . && uv run pytest`)
- [ ] New or changed calculations have at least 3 verification cases (including a boundary and a reject case), each with the source of its expected values
- [ ] Expected values were obtained independently of the implementation
- [ ] Method sources are cited; no text or tables are copied from standards or textbooks
- [ ] New or changed calculations have an entry in `CATALOG_CHANGES`; if existing results change, the reason is explained and the calculation version is bumped

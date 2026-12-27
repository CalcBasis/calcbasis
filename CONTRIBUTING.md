# Contributing to CalcBasis

Thank you for helping. The value of CalcBasis is that its results can be trusted, so the rules
below are strict on purpose.

## Reporting a problem or asking for a calculation

This is the contribution that helps most, and it needs no CLA and no code. Open an issue with one of the
[forms](https://github.com/CalcBasis/calcbasis/issues/new/choose):

- **A result looks wrong.** Which calculation, and what looks wrong. You do not have to be sure. The inputs with
  units and the source of the value you expected (publication, public worked example, hand calculation, another
  program) help us confirm it sooner.
- **A calculation is missing.** What you need to calculate and which method you would use. Requests help decide what
  gets built next.
- **Something is hard to use, or a question.**

An agent connected to CalcBasis can file the report for you, without a GitHub account: see
[docs/reporting-problems.md](docs/reporting-problems.md).

Issues are public, so leave out confidential design data. Confirmed errors are fixed, covered by a new
verification case and recorded in [ERRATA.md](ERRATA.md) and in the calculation's change history
([CHANGELOG.md](CHANGELOG.md)), with credit to the reporter unless they prefer none. A new erratum also needs its
root cause in `site/src/data/errata-causes.json`; the site build fails without it.

## Changing or adding a calculation

1. **Verification cases are mandatory.** Each calculation needs at least three cases in
   `validation/`, including one `boundary` case and one `reject` case. Before release it also needs
   one `published` case from public literature or a public-domain source. See
   [validation/README.md](validation/README.md).
2. **Expected values must be independent** of the implementation: a publication, a hand calculation
   or another implementation. Do not paste the engine's own output as the expected value.
3. **Cite the method.** Every calculation lists its sources. Name the standard and clause or the
   publication. Do not copy text or tables from standards or textbooks; restate methods in your own
   words. Prefer public-domain sources (NASA, NIST, FAA, MIL-HDBK, FED-STD).
4. **Every default needs a reason.** If there is no defensible default, make the input required.
5. **Declare the applicability range.** Hard limits reject the request; soft limits add a warning.
6. **Every change is recorded.** A change that can alter a result or the accepted input range bumps the
   calculation's version and adds an entry to `CATALOG_CHANGES` in
   `packages/calcbasis-mechanical/src/calcbasis_mechanical/changes.py`: version, date, kind, what changed,
   why, the effect on results, and the issue or pull request. A new calculation gets an entry of kind
   `added`. CI compares a fingerprint of each calculation with `catalog.lock.json` and fails if the
   definition changed without a new version. For a change that cannot alter any result (a refactoring),
   regenerate the catalog with `--accept <id>` and say so in the pull request. The entries are published in
   [CHANGELOG.md](CHANGELOG.md) and in `catalog.json`.
7. Run before you push:

   ```bash
   uv run ruff check . && uv run ruff format --check .
   uv run pytest
   ```

CI runs lint, unit tests and all verification cases; a failing case blocks the merge.

`CATALOG.md`, `catalog.json`, `CHANGELOG.md` and `catalog.lock.json` are generated from the code and the verification cases. After adding or
changing a calculation, regenerate them and commit the result (CI fails if they are out of date):

```
uv run python -m calcbasis.catalog --pack calcbasis_mechanical --cases validation
```

A new calculation also needs an entry in `packages/calcbasis-mechanical/src/calcbasis_mechanical/presentation.py`:
its group, a URL slug (the lowercase id plus two to four words; a slug is permanent once merged), a few
sentences of guidance on when to use it, and LaTeX for each formula. CI checks that the LaTeX renders in
KaTeX. The fields of `catalog.json` are described in [docs/catalog-schema.md](docs/catalog-schema.md).

## Contributor License Agreement

CalcBasis is open core and dual licensed, which requires that the project holds the rights to
relicense every contribution. All outside contributors therefore sign the
[Contributor License Agreement](CLA.md) once. To sign, post a comment on your first pull request with
exactly this sentence:

> I have read the CLA Document and I hereby sign the CLA

A bot asks for this on your first pull request and records the signature. Pull requests from
contributors who have not signed are not merged.

## Scope

The public repository contains only the AGPL open core. Closed-source modules live elsewhere and
must never be imported here; CI checks this.

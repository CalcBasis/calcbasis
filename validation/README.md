# Verification cases

Every calculation in CalcBasis ships with reproducible verification cases. CI runs all of them on
every push; any deviation outside the declared tolerance blocks the merge.

```bash
uv run python -m calcbasis.validation validation --pack calcbasis_mechanical
```

## Rules

- At least **3 cases per calculation**, including one `boundary` case and one `reject` case
  (an input the calculation must refuse). CI enforces this.
- Before a calculation is released it also needs at least one `published` case, taken from public
  literature or a public-domain source. CI reports calculations that still lack one
  (`--require-published` turns that into a failure; it becomes the default at the M2 release gate).
- Every non-reject case states the **source** of its expected values.
- Expected values of `hand_calculation` cases must be computed independently of the implementation
  (by hand, a spreadsheet or a different closed form), never by copying the engine's output.
- A change that alters an existing expected value must explain why and bump the calculation's version.

## Case kinds

| kind | meaning |
| --- | --- |
| `published` | expected values come from public literature or a public-domain document |
| `hand_calculation` | independent hand or spreadsheet calculation |
| `cross_check` | compared against another independent implementation |
| `boundary` | at the edge of the applicability range |
| `reject` | must be refused with the given error code and an actionable hint |

The file format is documented in `packages/calcbasis/src/calcbasis/validation.py`.

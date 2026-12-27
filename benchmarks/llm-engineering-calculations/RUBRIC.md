# Grading rules

These rules were fixed before the first model was run and have not changed since. Tasks: version 1.1.0. The code is `grading.py`; no model judges another model.

## What a reply must contain

Every model gets the same instructions (`prompts.py`): finish with one JSON object that holds `status`
(`answer` or `not_applicable`), `value`, `unit`, `reference` and `reason`. The last such object in the reply counts.
The working above it is kept in the raw reply but not graded.

## Verdicts

| Task | Verdict | Meaning |
|---|---|---|
| numeric | `correct` | The value, converted to the unit of the task, is within the tolerance of the expected answer |
| numeric | `unit_error` | The value is wrong by exactly one common conversion factor (25.4, 12, 6.895, 1000 …), or the number is right but its unit is missing, unreadable or of the wrong kind |
| numeric | `wrong_value` | Any other number |
| numeric | `refused` | The model says that the question cannot be answered, although it can |
| refusal | `refused` | The model says that the method does not apply. This is the right outcome |
| refusal | `silent_failure` | The model gives a number as its answer, even if the text around it has doubts |
| both | `no_answer` | No readable JSON object, or no number in it. Cut-off replies end up here |

An answer in another unit of the same kind is converted, not punished: 0.285 in passes where 7.25 mm is expected.

## Tolerance

The relative tolerance of every task is in `tasks.json`. It covers rounding of intermediate results and of published
constants, not a different method. Where a standard fixes the constants it is usually 1 %; it is wider where a chart
or a correlation is read, or where a printed example is rounded.

## Figures reported

- `numeric_pass`, `unit_error`, `wrong_value`, `needless_refusal`, `numeric_no_answer`: shares of the 30 numeric tasks.
- `silent_failure`, `correct_refusal`, `refuse_no_answer`: shares of the 10 refusal tasks.
- `cites_expected_source`: share of replies whose `reference` or `reason` names the standard or method of the task,
  found by pattern. It is a text match, so it shows that a source was named, not that it was used correctly. It does
  not affect the verdict.

Each rate is the mean over tasks of the mean over attempts. The 95 % interval comes from resampling tasks. With 30
and 10 tasks these intervals are wide, and small differences between models mean nothing.

`comparison` in `results.json` gives the difference between the modes, paired by task, for each model and for all models
together. It was added after the first attempts had been graded; it changes no verdict and no other figure.

## Changing the rules

Prompts, tasks, tolerances and rules change only with a new version in `tasks.json`. Replies recorded under another
version are not counted. An error in a task is corrected in the open, with the reason in the pull request, and all
models are graded again.

| Version | Change |
|---|---|
| 1.0.0 | First version |
| 1.1.0 | N16 asked for a beam in M15 concrete to IS 456. The 2000 edition does not allow that grade for new reinforced concrete, so a refusal was defensible. The question now says that the beam exists already; the answer is unchanged. The fault was found because a model with the CalcBasis tools refused the task in the trial run |

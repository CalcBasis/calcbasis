# catalog.json

`catalog.json` lists every calculation, open and closed, in a form programs can read. It is generated
from the code and the verification cases by `python -m calcbasis.catalog`; do not edit it by hand.
`CATALOG.md` is the same information for people.

This page describes schema version 2. Version 1 fields are unchanged except `formulas`, which was a
list of strings and is now a list of objects.

## Top level

| Field | Meaning |
| --- | --- |
| `schema_version` | `2`. |
| `engine_version` | Version of the engine that generated the file. |
| `tiers` | The tiers (`open`, `cloud`, `enterprise`) and what each means. |
| `groups` | Table of groups: key, `name` for display, one-line `description`. |
| `counts` | Number of calculations that are `available`, `hosted` and `planned`. |
| `engine_changes` | Changes to the engine and the service that affect every calculation, newest first. Same fields as `changes` below, without `version` and `kind`. |
| `calculations` | One entry per calculation, sorted by `id`. |

## Every calculation

| Field | Meaning |
| --- | --- |
| `id`, `name`, `tier`, `summary`, `related` | As in version 1. |
| `availability` | `available` (in the open-source engine), `hosted` (closed source, on the hosted service) or `planned`. |
| `group` | Key into `groups`. |
| `slug` | URL name: the lowercase id plus two to four English words, for example `b-02-long-torque-preload`. A slug never changes once published. |
| `guidance` | Two to four hand-written sentences: when to use this calculation and when a neighbouring one fits better. |
| `updated` | Date of the newest entry in `changes`, `YYYY-MM-DD` (UTC). See below. |
| `changes` | The calculation's change history, newest first. See below. Closed-source entries may have an empty list. |

## Available calculations also have

| Field | Meaning |
| --- | --- |
| `version`, `available_versions` | As in version 1. |
| `review_status` | `community_verification`: verified by the test cases in this repository and open to checking by anyone (the default). `reviewed`: additionally checked by a named reviewer. Until December 2026 the default value was `pending_engineering_review`; treat it the same way. |
| `inputs`, `outputs`, `intermediates` | As in version 1. Each item with a `symbol` also has `symbol_latex`. Rows of table inputs (`row_fields`) too. An input with `also_accepts` can be written in that form as well, for example the thread size `M12` for a bolt diameter. |
| `formulas` | List of `{ "text": ..., "latex": ... }`. `text` is the plain-text formula of version 1; `latex` is the same formula for KaTeX, without `$` delimiters. |
| `assumptions`, `limitations`, `applicability_checks`, `sources` | As in version 1. |
| `verification` | Number of verification cases, by kind, and the file they are in. |
| `featured_case` | Id of one verification case of kind `hand_calculation` or `published`, to show as the worked example. The case itself is in the `verification.file`. |

Closed-source entries (`hosted`, `planned`) have `summary`, `methods`, `note`, `group`, `slug`,
`guidance` and `updated`, but no inputs, formulas or cases.

## The `changes` history

Every available calculation has at least one entry, and the newest entry always has the calculation's
current `version`. The same history is in [CHANGELOG.md](../CHANGELOG.md) by date.

| Field | Meaning |
| --- | --- |
| `version` | Version of the calculation that the entry applies to. |
| `date` | Date of the change, `YYYY-MM-DD` (UTC). |
| `kind` | `added` (first release), `correction` (a confirmed error was fixed), `change` (method, formula, default or limit changed without the old one being an error), `verification` (cases added, results unchanged) or `maintenance` (code or wording reorganised, results unchanged). |
| `summary` | What changed, in one or two sentences. |
| `reason` | Why. Always present for `correction` and `change`. |
| `effect_on_results` | Size and direction of the difference, and for which inputs. Always present for `correction` and `change`. |
| `erratum` | Id of the entry in [ERRATA.md](../ERRATA.md). Always present for `correction`. |
| `reported_by` | Who reported the problem, when a report led to the change and the reporter agreed to be named. |
| `references` | List of `{ "type": "issue" or "pull_request", "number", "url" }`. |

A `correction` or a `change` always comes with a new version. `catalog.lock.json` holds a fingerprint of
each calculation's inputs, outputs, formulas and code per version; CI fails when the fingerprint changes
while the version stays the same, so a calculation cannot change silently. Wording (descriptions,
summaries, notes) is not part of the fingerprint.

## The `updated` date

`updated` is the date of the newest entry in `changes`, so it moves only when a change to the calculation
is recorded. Edits to a file that leave the calculation as it was do not move it. The website uses it as
the page's modification date and as `lastmod` in the sitemap.

Until December 2026 the date came from git history. That was wrong for catalogs generated in a shallow
clone, where git reports every older file as changed in the oldest commit that was fetched.

## LaTeX

All `latex` and `symbol_latex` strings render in KaTeX with `strict: "error"`. CI runs
`scripts/check_katex.mjs` over the file. The LaTeX for formulas is written by hand in
`calcbasis_mechanical/presentation.py`; symbols are converted automatically, with a table of
exceptions in the same file.

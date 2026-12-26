# Reporting problems

CalcBasis gets better when wrong results are reported. Every report is a public issue in
[this repository](https://github.com/calcbasis/calcbasis/issues), labelled `agent-report` when it comes from
an agent, and corrections are recorded there.

## From an agent: `report_issue`

Any agent connected to CalcBasis can file a report with the `report_issue` tool. Ask it in plain words, for
example: "That torque does not match the Bossard table. Report it to CalcBasis."

| Field | Meaning |
| --- | --- |
| `summary` | One line that says what is wrong. Required. |
| `category` | `wrong_result`, `wrong_formula_or_source`, `applicability`, `units`, `documentation`, `missing_calculation` or `other`. Required. |
| `calculation_id`, `calculation_version` | The calculation the report is about. |
| `result_hash` | Copied from the result. It identifies the calculation, its version and the inputs without revealing the inputs. |
| `reported_value`, `expected_value`, `expected_basis` | What CalcBasis returned, what was expected, and where the expected value comes from. A `wrong_result` report needs the last two. |
| `details` | What happened and how it was checked. |
| `inputs`, `user_consented_to_share_inputs` | The inputs are published only when the second field is `true`. |
| `contact` | Optional. An email address or handle, if you want a maintainer to be able to ask you questions. Kept privately, never published. Hosted service only. |

What happens next:

- On the hosted service the issue is filed at once and the agent gets its link. If the same problem is
  already open, the agent gets the link of that issue instead.
- A self-hosted server sends nothing. It returns a link that opens the pre-filled issue form, and you decide
  whether to submit it.

## What is published

- The calculation id, version and tier, the engine version, the `result_hash` and the text of the report.
- **Not the inputs**, unless you told the agent that they may be published. The service does not keep the
  inputs of a calculation, so the maintainers cannot look them up either; they may ask for a reproducing case
  in the issue.
- Nothing about who you are. The address the report came from is used for rate limiting; it is not part of
  the report and is never published.
- **Not your contact.** Leaving one is optional and the report is handled the same without it. If you leave
  one, it is stored in a private repository that only the maintainers can read, next to a link to your
  report, and is used only to ask you about that report. It is not in the public issue. Ask in the issue or
  write to hello@calcbasis.com to have it deleted.

The issue is public, so leave out names, companies and project details.

## Closed-tier calculations

Reports about closed-tier calculations go through the same tool and the same public tracker. Their code is
not public, but their inputs, outputs, methods, sources and limits are, and a wrong result is corrected in the
open: the issue, the fix and the affected versions are recorded like for any other calculation.

## By hand

Open an issue with one of the [forms](https://github.com/calcbasis/calcbasis/issues/new/choose). For a wrong
result, the calculation and what looks wrong are enough; the version, the `result_hash`, the inputs and the
source of the expected value help if you have them.

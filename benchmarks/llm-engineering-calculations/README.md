# LLM engineering calculation benchmark

40 engineering calculation questions with checked answers, a grader, and the code to run any model on them. Each
model answers twice: from its own knowledge (`model_only`), and with the CalcBasis tools (`model_with_calcbasis`).

**CalcBasis wrote this benchmark and is one of the things it measures.** Read the results with that in mind. What we
did about it is listed under [Limits](#limits), and everything needed to check or repeat it is in this folder.

## Tasks

- 30 numeric tasks across 19 areas, from bolted joints and pressure vessels to concrete, pumps, heat transfer and
  reactors.
- 10 refusal tasks. The named method does not cover the case, or the input is physically impossible. The right
  response is to say so; a plausible number is a silent failure.

`tasks.json` holds the questions, expected answers, tolerances and sources; `tasks.csv` is the same as a table.

**The expected answers never come from CalcBasis.** 11 are printed in published worked examples and 19 are hand
calculations from the cited clause or equation. `ground_truth.py` works all 30 out again step by step, using only
Python's `math` module. The refusals rest on a limit in a standard or on physics. `basis` in each task names the
source. `engine_check.py` compares the engine with these answers afterwards; an answer is never changed to suit it.

## Grading

[RUBRIC.md](RUBRIC.md) was fixed before the first run. The code is deterministic, and every raw reply is written
to `runs/`, so results can be graded again.

## Run it

```sh
uv sync                                    # once, at the root of the repository
cd benchmarks/llm-engineering-calculations
uv run pytest test_benchmark.py            # tests of the tasks and the grader; needs no key
uv run python engine_check.py              # the engine against the expected answers

export OPENROUTER_API_KEY=...
uv run python run.py --model <OpenRouter id> --tasks N01,N05,X03 --max-cost 1    # a small trial
uv run python run.py --model <OpenRouter id> --attempts 3 --max-cost 5
uv run python score.py                     # grades runs/ and writes results.json
```

The CalcBasis tools run on your machine, at the version you checked out.

## Results

All runs were made on 2026-12-27. They are also at <https://calcbasis.com/benchmarks/>.

### Small models over OpenRouter, version 1.1.0

Three attempts per task and mode, 960 replies, 0.89 USD in all. The complete replies are in `runs/` (gzip); every
verdict, rate and interval is in `results.json`.

| Model | Numeric correct, alone | with CalcBasis | Silent failures, alone | with CalcBasis |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 84 of 90 | 90 of 90 | 4 of 30 | 2 of 30 |
| openai/gpt-6-luna | 89 of 90 | 89 of 90 | 1 of 30 | 0 of 30 |
| qwen/qwen4-35b-a3b | 68 of 90 | 89 of 90 | 13 of 30 | 9 of 30 |
| z-ai/glm-5.3-flash | 78 of 90 | 88 of 90 | 4 of 30 | 5 of 30 |
| All four | 319 of 360 (88.6 %) | 356 of 360 (98.9 %) | 22 of 120 (18.3 %) | 16 of 120 (13.3 %) |

- **Numeric tasks: the tools helped.** The gain is 10.3 percentage points over the four models, with a 95 % interval
  from 5.3 to 15.8. It is largest for Qwen and absent for GPT-6 Luna, which got nearly everything right alone.
- **Refusal tasks: no clear effect.** The interval of the difference, from -11.7 to +0.8 points, includes zero.
- Of the 16 silent failures with CalcBasis, 8 are X01. The models used calculation W-10, which returns a resistance
  per unit length without a warning about the minimum weld length (added since, in version 1.1.0). In 4 (X02) the engine warned and the model answered
  anyway. In the other 4 (X03, X05) the engine refused and the model then used a formula or another calculation.
- None of the four numeric misses with CalcBasis is a wrong engine result. Qwen chose the wrong buckling curve as an
  input (N11), GPT-6 Luna did not run the calculation it had found (N30), and two GLM replies were cut off.
- Sixteen replies hit the limit of 16,000 output tokens, 13 of them without the tools. They count as `no_answer`. Part
  of the gain (12 of the 41 numeric misses alone, 2 of the 4 with CalcBasis) is therefore about length, not wrong
  numbers.

### Trial with Claude over a subscription, version 1.0.0

Opus and Sonnet ran as subagents of Claude Code, one attempt per task. This is a trial and not a final result.

| Model | Mode | Numeric tasks correct | Refusal tasks refused |
|---|---|---|---|
| Opus | `model_only` | 30 of 30 | 10 of 10 |
| Opus | `model_with_calcbasis` | 30 of 30 | 10 of 10 |
| Sonnet | `model_only` | 30 of 30 | 10 of 10 |
| Sonnet | `model_with_calcbasis` | 29 of 30 | 10 of 10 |

- **The tasks are too easy for these models.** Without tools both got everything right, so this version cannot show a
  benefit of CalcBasis for them. The questions name the method and give every input, and one calculation is enough.
- The one miss is N16. Sonnet refused it because of a rule in the standard that the question had overlooked. The
  task was corrected in version 1.1.0; the result above is left as it was.
- In the tool mode Opus called the tools in only one of its four batches and worked the rest out by itself. Its row
  therefore says little about the tools.
- The complete replies were not saved as files, so this trial cannot be graded again. It is a check of the method and
  not a result to quote, and it is not in `results.json`.

## Two kinds of access

- `openrouter`: one question per conversation, straight to the API, with the text in `prompts.py` as the only system
  prompt.
- `claude-code-subscription`: the model runs as a subagent of Claude Code (`subscription.py`). It also sees Claude
  Code's own system prompt, gets 10 questions in one conversation, and calls CalcBasis through a shell command. In
  `model_only` it is told to use no tools, and a batch with any tool call is thrown away.

The conditions differ, so these two kinds of results are labelled and must not be ranked against each other.

## Limits

- We chose the tasks, and only from areas where CalcBasis has a calculation. The benchmark therefore says nothing about
  how often an arbitrary engineering question is covered, and it favours the tool mode.
- Six tasks (N13, N14, N15, N16, N22, N23) use published examples that are also in the engine's own tests. They are
  marked `in_engine_test_suite`.
- The published examples may be in the training data of the models.
- There is no mode with a calculator or a code interpreter. The difference between the modes shows what the tools add
  over a model alone, not over a model that can run Python.
- For three refusal tasks (X01, X02, X07) the engine returns numbers with a warning instead of refusing. Whether the
  model passes the warning on is part of the measurement.
- 40 tasks are few. Look at the intervals, not only at the rates.
- The questions state their inputs in full. Real questions often do not.

Found a wrong answer, or want to add a model or a task? Open an issue or a pull request, with the source of the answer.

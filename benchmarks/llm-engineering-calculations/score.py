"""Grade the raw replies in runs/ and write results.json. Also keeps tasks.csv in step with tasks.json.

uv run python score.py            # writes results.json when there are runs, and tasks.csv
uv run python score.py --check    # fails if a written file is out of date
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from grading import _interval, grade, summarize

HERE = Path(__file__).parent


def tasks_csv(data: dict) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("id kind area title prompt value unit rel_tol basis citation url note in_engine_test_suite".split())
    for t in data["tasks"]:
        a, b = t["answer"] or {}, t["basis"]
        row = [t["id"], t["kind"], t["area"], t["title"], t["prompt"], a.get("value"), a.get("unit"), a.get("rel_tol")]
        writer.writerow([*row, b["type"], b["citation"], b["url"], b["note"], t["in_engine_test_suite"]])
    return out.getvalue()


def read_rows(path: Path) -> list[dict]:
    text = gzip.decompress(path.read_bytes()).decode() if path.suffix == ".gz" else path.read_text()
    return [json.loads(line) for line in text.splitlines()]


def results(data: dict, runs: Path) -> dict | None:
    """One entry per model, access path and mode; only runs of the current benchmark version count."""
    tasks = {t["id"]: t for t in data["tasks"]}
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for path in sorted(runs.glob("*.jsonl*")):
        for row in read_rows(path):
            if row["benchmark_version"] == data["version"]:
                groups[row["model"], row["access"], row["mode"]].append(row)
    if not groups:
        return None
    entries = []
    for (model, access, mode), rows in sorted(groups.items()):
        graded = [{"task": r["task"], "attempt": r["attempt"]} | grade(tasks[r["task"]], r["reply"]) for r in rows]
        costs = [r["cost_usd"] for r in rows if r.get("cost_usd") is not None]
        entries.append(
            {
                "model": model,
                "access": access,
                "mode": mode,
                "dates": sorted({r["date"][:10] for r in rows}),
                "engine_commits": sorted({r["engine_commit"] for r in rows}),
                "temperature": sorted({str(r.get("temperature")) for r in rows}),
                "cost_usd": round(sum(costs), 4) if costs else None,
                "summary": summarize(data["tasks"], graded),
                "replies": graded,
            }
        )
    return {
        "benchmark": data["benchmark"],
        "benchmark_version": data["version"],
        "comparison": comparison(data, entries),
        "entries": entries,
    }


def comparison(data: dict, entries: list[dict]) -> list[dict]:
    """Tools minus no tools, task by task: per model and for all models of one kind of access together."""
    shares: dict[tuple, dict[str, dict[str, list[float]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    good = {"numeric": ("numeric_pass", "correct"), "refuse": ("silent_failure", "silent_failure")}
    kinds = {t["id"]: t["kind"] for t in data["tasks"]}
    for e in entries:
        for r in e["replies"]:
            figure, verdict = good[kinds[r["task"]]]
            for model in (e["model"], "all"):
                shares[e["access"], model, figure][r["task"]][e["mode"]].append(r["verdict"] == verdict)
    rows = []
    for (access, model, figure), tasks in sorted(shares.items()):
        pairs = [m for m in tasks.values() if len(m) == 2]
        mean = {k: [sum(m[k]) / len(m[k]) for m in pairs] for k in ("model_only", "model_with_calcbasis")}
        gaps = [b - a for a, b in zip(mean["model_only"], mean["model_with_calcbasis"], strict=True)]
        if gaps:
            row = {k: round(sum(v) / len(v), 4) for k, v in mean.items()}
            row |= {"difference": round(sum(gaps) / len(gaps), 4), "interval_95": _interval(gaps)}
            rows.append({"access": access, "model": model, "figure": figure} | row)
    return rows


def main() -> None:
    data = json.loads((HERE / "tasks.json").read_text())
    files = {"tasks.csv": tasks_csv(data)}
    scored = results(data, HERE / "runs")
    if scored:
        files["results.json"] = json.dumps(scored, ensure_ascii=False, indent=1) + "\n"
    stale = [n for n, text in files.items() if not (HERE / n).exists() or (HERE / n).read_text() != text]
    if "--check" in sys.argv:
        sys.exit(f"Out of date: {', '.join(stale)}. Run score.py." if stale else 0)
    for name in stale:
        (HERE / name).write_text(files[name])
    for c in scored["comparison"] if scored else []:
        print(c["model"], c["figure"], c["model_only"], "->", c["model_with_calcbasis"], c["interval_95"], sep=" | ")
    for e in scored["entries"] if scored else []:
        s = e["summary"]
        cells = [f"{k} {s[k]['rate']}" for k in ("numeric_pass", "unit_error", "needless_refusal", "silent_failure")]
        print(e["model"], e["access"], e["mode"], f"n={s['attempts']}", *cells, sep=" | ")


if __name__ == "__main__":
    main()

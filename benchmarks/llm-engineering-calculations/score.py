"""Grade the raw replies in runs/ and write results.json. Also keeps tasks.csv in step with tasks.json.

uv run python score.py            # writes results.json when there are runs, and tasks.csv
uv run python score.py --check    # fails if a written file is out of date
"""

from __future__ import annotations

import csv
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from grading import grade, summarize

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


def results(data: dict, runs: Path) -> dict | None:
    """One entry per model, access path and mode; only runs of the current benchmark version count."""
    tasks = {t["id"]: t for t in data["tasks"]}
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for path in sorted(runs.glob("*.jsonl")):
        for line in path.read_text().splitlines():
            row = json.loads(line)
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
    return {"benchmark": data["benchmark"], "benchmark_version": data["version"], "entries": entries}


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
    for e in scored["entries"] if scored else []:
        s = e["summary"]
        cells = [f"{k} {s[k]['rate']}" for k in ("numeric_pass", "unit_error", "needless_refusal", "silent_failure")]
        print(e["model"], e["access"], e["mode"], f"n={s['attempts']}", *cells, sep=" | ")


if __name__ == "__main__":
    main()

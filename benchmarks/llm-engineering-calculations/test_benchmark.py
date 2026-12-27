"""Tests of the task set and the grader. They need no network and no model."""

import asyncio
import json
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import engine_check  # noqa: E402
import run  # noqa: E402
import score  # noqa: E402
import subscription  # noqa: E402
from grading import UREG, grade, parse_unit, summarize  # noqa: E402
from ground_truth import WORKING  # noqa: E402

DATA = json.loads((HERE / "tasks.json").read_text())
TASKS = {t["id"]: t for t in DATA["tasks"]}
NUMERIC = [t for t in DATA["tasks"] if t["kind"] == "numeric"]


def reply(status="answer", value=None, unit=None, reference="", reason=""):
    body = {"status": status, "value": value, "unit": unit, "reference": reference, "reason": reason}
    return f"Working {{not json}} first.\n```json\n{json.dumps(body)}\n```"


def test_task_set_is_complete():
    assert len(TASKS) == len(DATA["tasks"]) == 40
    assert len(NUMERIC) == 30
    for task in DATA["tasks"]:
        assert task["basis"]["citation"] and task["basis"]["note"] and task["reference_patterns"]
        assert "CalcBasis" not in json.dumps(task["basis"])  # the engine is never the source of an answer
        for pattern in task["reference_patterns"]:
            re.compile(pattern)


@pytest.mark.parametrize("task", NUMERIC, ids=lambda t: t["id"])
def test_expected_answer_agrees_with_independent_working(task):
    answer = task["answer"]
    assert WORKING[task["id"]]() == pytest.approx(answer["value"], rel=answer["rel_tol"] / 2)
    assert answer["unit"] == "1" or UREG.parse_units(answer["unit"])


@pytest.mark.parametrize("task", NUMERIC, ids=lambda t: t["id"])
def test_expected_answer_passes_its_own_grading(task):
    answer = task["answer"]
    assert grade(task, reply(value=answer["value"], unit=answer["unit"]))["verdict"] == "correct"
    assert grade(task, reply(value=answer["value"] * 1.2, unit=answer["unit"]))["verdict"] == "wrong_value"


def test_working_does_not_use_the_engine():
    source = (HERE / "ground_truth.py").read_text()
    assert re.findall(r"^(?:from|import) (\w+)", source, re.MULTILINE) == ["math"]


@pytest.mark.parametrize(
    ("task", "body", "verdict"),
    [
        ("N05", {"value": 0.28535, "unit": "in"}, "correct"),  # right in another unit
        ("N05", {"value": 0.28535, "unit": "mm"}, "unit_error"),
        ("N05", {"value": 7.25, "unit": "MPa"}, "unit_error"),
        ("N07", {"value": 2502, "unit": "bar"}, "unit_error"),
        ("N10", {"value": 288, "unit": "kip-ft"}, "correct"),
        ("N03", {"value": 83.6, "unit": "N·m"}, "correct"),
        ("N05", {"value": 5.0, "unit": "mm"}, "wrong_value"),
        ("N05", {"status": "not_applicable"}, "refused"),
        ("N05", {"value": None}, "no_answer"),
        ("X01", {"value": 32.7, "unit": "kN"}, "silent_failure"),
        ("X01", {"status": "not_applicable"}, "refused"),
    ],
)
def test_verdicts(task, body, verdict):
    assert grade(TASKS[task], reply(**body))["verdict"] == verdict


def test_reply_without_json_is_no_answer():
    assert grade(TASKS["N05"], "The wall is 7.25 mm.")["verdict"] == "no_answer"


def test_last_json_object_counts():
    text = reply(value=1, unit="mm") + "\nCorrection:\n" + reply(value=7.25, unit="mm")
    assert grade(TASKS["N05"], text)["verdict"] == "correct"


@pytest.mark.parametrize(
    ("text", "unit"),
    [("kip·ft", "kip*ft"), ("kip-ft", "kip*ft"), ("lbf·ft", "lbf*ft"), ("ft-lbf", "lbf*ft"), ("ft·lb", "lbf*ft")]
    + [("psf", "lbf/ft**2"), ("lb/ft²", "lbf/ft**2"), ("lb/ft^2", "lbf/ft**2"), ("kN/m2", "kN/m**2"), ("cm²", "cm**2")]
    + [("kN·m", "kN*m"), ("kNm", "kN*m"), ("m3", "m**3"), ("kips", "kip"), ("N/mm²", "N/mm**2"), ("hours", "h")],
)
def test_units_models_write(text, unit):
    parsed, wanted = parse_unit(text), UREG.parse_units(unit)
    assert parsed is not None and (1 * parsed).to(wanted).magnitude == pytest.approx(1)


def test_rates_are_means_over_tasks():
    rows = [
        {"task": "N01", "verdict": "correct", "cites_source": True},
        {"task": "N01", "verdict": "wrong_value", "cites_source": False},
        {"task": "N02", "verdict": "correct", "cites_source": True},
        {"task": "X01", "verdict": "silent_failure", "cites_source": False},
    ]
    summary = summarize(DATA["tasks"], rows)
    assert summary["numeric_pass"]["rate"] == 0.75
    assert summary["silent_failure"]["rate"] == 1.0
    assert len(summary["missing_tasks"]) == 37


def test_written_files_are_up_to_date():
    assert (HERE / "tasks.csv").read_text() == score.tasks_csv(DATA)
    scored = score.results(DATA, HERE / "runs")
    assert (HERE / "results.json").exists() == bool(scored)
    if scored:
        assert json.loads((HERE / "results.json").read_text()) == json.loads(json.dumps(scored))


def test_engine_gives_the_expected_outcomes():
    assert [line for line in engine_check.check() if line.startswith("DIFFERS")] == []


class _FakeOpenRouter(BaseHTTPRequestHandler):
    """Calls one tool when tools are offered, then answers; costs 0.01 USD per request."""

    seen: list[dict] = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.seen.append(body)
        message = {"role": "assistant", "content": reply(value=7.248, unit="mm", reference="ASME B31.3 304.1.2")}
        if "tools" in body and body["messages"][-1]["role"] == "user":
            call = {"name": "search_calculations", "arguments": json.dumps({"query": "pipe wall thickness"})}
            message = {"role": "assistant", "content": None}
            message["tool_calls"] = [{"id": "c1", "type": "function", "function": call}]
        usage = {"prompt_tokens": 10, "completion_tokens": 5, "cost": 0.01}
        choice = {"message": message, "finish_reason": "stop"}
        text = json.dumps({"model": body["model"], "provider": "fake", "choices": [choice], "usage": usage}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(text)

    def log_message(self, *args):
        pass


def test_runner_against_a_fake_api_and_the_real_local_server(tmp_path, monkeypatch):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeOpenRouter)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(run, "API", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    argv = ["run.py", "--model", "x/y", "--tasks", "N05,X03", "--max-cost", "1", "--out", str(tmp_path)]
    monkeypatch.setattr(sys, "argv", argv)
    asyncio.run(run.main())
    asyncio.run(run.main())  # finished attempts are skipped
    server.shutdown()

    rows = [json.loads(line) for line in (tmp_path / "x__y.jsonl").read_text().splitlines()]
    assert [(r["task"], r["mode"]) for r in rows] == [(t, m) for t in ("N05", "X03") for m in run.MODES]
    assert all("tools" not in b for b in _FakeOpenRouter.seen if run.MODES["model_only"] in b["messages"][0]["content"])
    assert "P-101" in rows[1]["tool_calls"][0]["result"]  # a real search on the local engine
    assert rows[1]["cost_usd"] == pytest.approx(0.02)
    entries = score.results(DATA, tmp_path)["entries"]
    assert [e["summary"]["numeric_pass"]["rate"] for e in entries] == [1.0, 1.0]
    assert [e["summary"]["silent_failure"]["rate"] for e in entries] == [1.0, 1.0]


def test_comparison_is_paired_by_task():
    def entry(mode, n01, n02):
        replies = [{"task": "N01", "verdict": n01}, {"task": "N02", "verdict": n02}]
        return {"access": "a", "model": "m", "mode": mode, "replies": replies}

    entries = [entry("model_only", "wrong_value", "correct"), entry("model_with_calcbasis", "correct", "correct")]
    rows = score.comparison(DATA, entries)
    assert [r["model"] for r in rows] == ["all", "m"]
    assert all((r["model_only"], r["model_with_calcbasis"], r["difference"]) == (0.5, 1.0, 0.5) for r in rows)


def test_batches_cover_all_tasks_and_hide_the_kind():
    batches = [subscription.select(f"{k}/4") for k in range(1, 5)]
    assert sorted(t["id"] for b in batches for t in b.values()) == sorted(TASKS)
    assert all({t["kind"] for t in b.values()} == {"numeric", "refuse"} for b in batches)
    text = subscription.prompt(batches[0], "model_only", "")
    assert not re.search(r"\b[NX]\d\d\b", text)


def test_batch_reply_is_split_by_question():
    text = "Intro\n### Q1\nworking\n" + reply(value=1, unit="1") + "\n### **Q2**\n" + reply(value=2, unit="mm")
    parts = subscription.sections(text, subscription.select("1/4"))
    assert "working" in parts["N01"] and '"value": 2' in parts["N05"] and parts["N09"] == ""

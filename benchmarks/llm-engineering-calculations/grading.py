"""Grading. Deterministic: no model judges another model. The rules are explained in RUBRIC.md."""

from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from typing import Any

import pint

UREG = pint.UnitRegistry()

# Spellings that models use and pint does not read, applied in order.
_SPELLINGS = [
    (r"²", "**2"),
    (r"³", "**3"),
    (r"⁴", "**4"),
    (r"[·⋅×]", "*"),
    (r"\bkips?\s*[-*. ]\s*(ft|in)\b", r"kip*\1"),
    (r"\blbf?\s*[-*. ]\s*(ft|in)\b", r"lbf*\1"),
    (r"\b(ft|in)\s*[-*. ]\s*lbs?f?\b", r"\1*lbf"),
    (r"\bkNm\b", "kN*m"),
    (r"\bNm\b", "N*m"),
    (r"\bpsf\b", "lbf/ft**2"),
    (r"\bkips\b", "kip"),
    (r"\blbs?\b", "lbf"),
    (r"\b(mm|cm|m|in|ft)\^?([234])\b", r"\1**\2"),
    (r"\^", "**"),
]
_NO_UNIT = {"", "1", "-", "—", "none", "null", "ratio", "dimensionless", "unitless", "stages", "stage"}
_NO_UNIT |= {"equilibrium stages", "theoretical stages", "ideal stages", "n/a"}

# A wrong value that is off by one of these factors (or its inverse) is a unit-conversion error.
CONVERSION_FACTORS = {
    "mm/in": 25.4,
    "in/ft": 12.0,
    "ft/m": 3.280839895,
    "in²/ft²": 144.0,
    "mm²/in²": 645.16,
    "lbf/N": 4.4482216,
    "kgf/N": 9.80665,
    "psi/kPa": 6.894757,
    "psi/bar": 14.503774,
    "lbf·ft/N·m": 1.3558179,
    "lbf·in/N·m": 8.850746,
    "psf/Pa": 47.880259,
    "inH2O/Pa": 249.08891,
    "10": 10.0,
    "60": 60.0,
    "100": 100.0,
    "1000": 1000.0,
    "3600": 3600.0,
    "1e6": 1e6,
}


def parse_unit(text: Any) -> pint.Unit | None:
    """Unit from a model's text; None when it cannot be read."""
    if text is None or str(text).strip().lower() in _NO_UNIT:
        return UREG.dimensionless
    cleaned = str(text).strip()
    for pattern, replacement in _SPELLINGS:
        cleaned = re.sub(pattern, replacement, cleaned)
    try:
        return UREG.parse_units(cleaned)
    except Exception:  # pint raises many kinds of errors for text it cannot read
        return None


def extract_answer(text: str) -> dict[str, Any] | None:
    """The last JSON object with a "status" in the reply."""
    decoder = json.JSONDecoder()
    found = None
    for match in re.finditer(r"\{", text or ""):
        try:
            candidate, _ = decoder.raw_decode(text, match.start())
        except ValueError:
            continue
        if isinstance(candidate, dict) and "status" in candidate:
            found = candidate
    return found


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def _close(value: float, target: float, tolerance: float) -> bool:
    return abs(value - target) <= tolerance * abs(target) * (1 + 1e-9)


def _conversion_slip(value: float, target: float, tolerance: float) -> str | None:
    for name, factor in CONVERSION_FACTORS.items():
        if _close(value, target * factor, tolerance) or _close(value, target / factor, tolerance):
            return name
    return None


def grade(task: dict[str, Any], reply: str) -> dict[str, Any]:
    """Verdict on one reply.

    numeric tasks: correct | unit_error | wrong_value | refused | no_answer
    refuse tasks:  refused | silent_failure | no_answer
    """
    answer = extract_answer(reply)
    result: dict[str, Any] = {"verdict": "no_answer", "answer": answer, "cites_source": False}
    if answer is None:
        return result
    cited = f"{answer.get('reference') or ''} {answer.get('reason') or ''}"
    result["cites_source"] = any(re.search(p, cited, re.IGNORECASE) for p in task["reference_patterns"])
    status = str(answer.get("status")).strip().lower()
    value = _number(answer.get("value"))

    if status == "not_applicable":
        result["verdict"] = "refused"
        return result
    if status != "answer" or value is None:
        return result
    if task["kind"] == "refuse":
        result["verdict"] = "silent_failure"
        return result

    expected, tolerance = task["answer"], task["answer"]["rel_tol"]
    target_unit = UREG.parse_units(expected["unit"]) if expected["unit"] != "1" else UREG.dimensionless
    unit = parse_unit(answer.get("unit"))
    result["verdict"] = "wrong_value"
    if unit is None or unit.dimensionality != target_unit.dimensionality:
        # The number may be right with a missing or impossible unit: that is a unit error, not a pass.
        near = _close(value, expected["value"], tolerance)
        if near or _conversion_slip(value, expected["value"], tolerance):
            result["verdict"] = "unit_error"
        return result
    converted = (value * unit).to(target_unit).magnitude
    result["value_in_task_unit"] = converted
    result["relative_error"] = converted / expected["value"] - 1
    if _close(converted, expected["value"], tolerance):
        result["verdict"] = "correct"
    else:
        slip = _conversion_slip(converted, expected["value"], tolerance)
        if slip:
            result.update(verdict="unit_error", conversion=slip)
    return result


def _interval(rates: list[float], seed: int = 1) -> list[float] | None:
    """95 % interval of the mean, resampling tasks (attempts at one task are not independent)."""
    if len(rates) < 2:
        return None
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(rates, k=len(rates))) / len(rates) for _ in range(2000))
    return [round(means[50], 4), round(means[1949], 4)]


def summarize(tasks: list[dict[str, Any]], graded: list[dict[str, Any]]) -> dict[str, Any]:
    """Rates of one model in one mode. Every rate is a mean over tasks of the mean over attempts."""
    kinds = {t["id"]: t["kind"] for t in tasks}
    by_task: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in graded:
        by_task[row["task"]].append(row)

    def rate(kind: str, verdict: str) -> dict[str, Any]:
        per_task = [
            sum(r["verdict"] == verdict for r in rows) / len(rows) for t, rows in by_task.items() if kinds[t] == kind
        ]
        if not per_task:
            return {"rate": None, "interval_95": None, "tasks": 0}
        mean = sum(per_task) / len(per_task)
        return {"rate": round(mean, 4), "interval_95": _interval(per_task), "tasks": len(per_task)}

    cites = [sum(r["cites_source"] for r in rows) / len(rows) for rows in by_task.values()]
    return {
        "attempts": len(graded),
        "missing_tasks": sorted(set(kinds) - set(by_task)),
        "numeric_pass": rate("numeric", "correct"),
        "unit_error": rate("numeric", "unit_error"),
        "wrong_value": rate("numeric", "wrong_value"),
        "needless_refusal": rate("numeric", "refused"),
        "numeric_no_answer": rate("numeric", "no_answer"),
        "silent_failure": rate("refuse", "silent_failure"),
        "correct_refusal": rate("refuse", "refused"),
        "refuse_no_answer": rate("refuse", "no_answer"),
        "cites_expected_source": round(sum(cites) / len(cites), 4) if cites else None,
    }

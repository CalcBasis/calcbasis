"""Verification cases: YAML files run against the engine with declared tolerances.

File format (one file per calculation)::

    calculation: mechanical/B-01
    cases:
      - id: B-01-V1
        title: M12 coarse thread
        kind: published        # published | hand_calculation | cross_check | boundary | reject
        source: where the expected numbers come from
        inputs:
          nominal_diameter: {value: 12, unit: mm}
        output_units: {stress_area: mm**2}      # optional
        expect:
          results:
            stress_area: {value: 84.3, unit: mm**2, rel_tol: 0.002}
          warnings: [non_standard_pitch]        # codes that must be present (optional)
          no_warnings: true                     # optional
      - id: B-01-V3
        kind: reject
        inputs: {...}
        expect_error: out_of_scope

Requires PyYAML (``pip install calcbasis[validation]``).
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import api, units
from .registry import Registry, default_registry

KINDS = ("published", "hand_calculation", "cross_check", "boundary", "reject")
DEFAULT_REL_TOL = 0.005  # PRD: verification cases within 0.5 % unless a case says otherwise
MIN_CASES_PER_CALCULATION = 3


@dataclass
class Case:
    calculation: str
    id: str
    kind: str
    data: dict[str, Any]
    path: Path

    @property
    def title(self) -> str:
        return self.data.get("title", "")


@dataclass
class CaseResult:
    case: Case
    passed: bool
    messages: list[str] = field(default_factory=list)


def load_cases(root: Path | str) -> list[Case]:
    import yaml

    # The C parser reads the same YAML several times faster; it is missing where PyYAML was built without libyaml.
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    root = Path(root)
    files = sorted(root.rglob("*.yaml")) if root.is_dir() else [root]
    cases: list[Case] = []
    seen: set[str] = set()
    for path in files:
        doc = yaml.load(path.read_text(encoding="utf-8"), Loader=loader)
        if not isinstance(doc, dict) or "calculation" not in doc or "cases" not in doc:
            raise ValueError(f"{path}: expected top-level keys 'calculation' and 'cases'.")
        for raw in doc["cases"]:
            case_id = raw.get("id")
            kind = raw.get("kind")
            if not case_id or case_id in seen:
                raise ValueError(f"{path}: case id missing or duplicated: {case_id!r}")
            if kind not in KINDS:
                raise ValueError(f"{path}: case {case_id}: kind must be one of {KINDS}.")
            if kind != "reject" and not raw.get("source"):
                raise ValueError(f"{path}: case {case_id}: a 'source' for the expected values is required.")
            if (kind == "reject") != ("expect_error" in raw):
                raise ValueError(f"{path}: case {case_id}: 'expect_error' is required for, and only for, kind: reject.")
            seen.add(case_id)
            cases.append(Case(doc["calculation"], case_id, kind, raw, path))
    return cases


def run_case(case: Case, registry: Registry | None = None) -> CaseResult:
    data = case.data
    result = api.run_calculation(
        case.calculation,
        data.get("inputs", {}),
        output_units=data.get("output_units"),
        calculation_version=data.get("calculation_version"),
        registry=registry,
    )
    messages: list[str] = []
    if "expect_error" in data:
        if result["status"] != "error":
            messages.append(f"expected error {data['expect_error']!r} but the calculation returned a result")
        elif result["error"]["code"] != data["expect_error"]:
            messages.append(
                f"expected error {data['expect_error']!r}, got {result['error']['code']!r}: {result['error']['message']}"
            )
        elif not result["error"].get("hint"):
            messages.append("error has no hint for the agent (PRD FR-7)")
        return CaseResult(case, not messages, messages)

    if result["status"] != "ok":
        return CaseResult(case, False, [f"unexpected error {result['error']['code']}: {result['error']['message']}"])

    expect = data.get("expect", {})
    everything = {**result["results"], **result["intermediates"]}
    for name, want in (expect.get("results") or {}).items():
        if name not in everything:
            messages.append(f"output {name!r} missing from result")
            continue
        got = everything[name]
        got_value = got["value"]
        if want.get("unit") and want["unit"] != got["unit"]:
            got_value = units.convert(got_value, got["unit"], want["unit"])
        rel_tol = float(want.get("rel_tol", DEFAULT_REL_TOL))
        abs_tol = float(want.get("abs_tol", 0.0))
        if not math.isclose(got_value, float(want["value"]), rel_tol=rel_tol, abs_tol=abs_tol):
            deviation = abs(got_value - want["value"]) / abs(want["value"]) if want["value"] else float("inf")
            messages.append(
                f"{name}: got {got_value!r} {want.get('unit', got['unit'])}, expected {want['value']!r} "
                f"(deviation {deviation:.3%}, tolerance {rel_tol:.3%})"
            )
    codes = [w["code"] for w in result["warnings"]]
    for code in expect.get("warnings") or []:
        if code not in codes:
            messages.append(f"expected warning {code!r}, got {codes}")
    if expect.get("no_warnings") and codes:
        messages.append(f"expected no warnings, got {codes}")
    if not result.get("result_hash", "").startswith("sha256:"):
        messages.append("result_hash missing")
    return CaseResult(case, not messages, messages)


def coverage_problems(cases: Iterable[Case], registry: Registry | None = None) -> list[str]:
    """Every registered calculation needs enough cases, including a boundary and a rejected one."""
    reg = registry or default_registry
    by_calc: dict[str, list[Case]] = {}
    for case in cases:
        by_calc.setdefault(case.calculation, []).append(case)
    problems: list[str] = []
    for calc_id in reg.ids():
        have = by_calc.get(calc_id, [])
        kinds = {c.kind for c in have}
        if len(have) < MIN_CASES_PER_CALCULATION:
            problems.append(f"{calc_id}: {len(have)} verification case(s), need at least {MIN_CASES_PER_CALCULATION}")
        if "reject" not in kinds:
            problems.append(f"{calc_id}: needs a 'reject' case (out-of-scope input must be refused)")
        if "boundary" not in kinds:
            problems.append(f"{calc_id}: needs a 'boundary' case")
    for calc_id in by_calc:
        if calc_id not in reg.ids():
            problems.append(f"{calc_id}: cases exist but the calculation is not registered")
    return problems


def missing_published(cases: Iterable[Case], registry: Registry | None = None) -> list[str]:
    """Calculations without a case from published literature (required before a release, PRD section 10)."""
    reg = registry or default_registry
    published = {c.calculation for c in cases if c.kind == "published"}
    return [calc_id for calc_id in reg.ids() if calc_id not in published]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run CalcBasis verification cases.")
    parser.add_argument("path", help="YAML file or directory of verification cases")
    parser.add_argument("--pack", action="append", default=[], help="Python module of a domain pack to import")
    parser.add_argument(
        "--require-published",
        action="store_true",
        help="fail when a calculation has no case from published literature (release gate)",
    )
    args = parser.parse_args(argv)
    import importlib

    for module in args.pack:
        importlib.import_module(module)

    cases = load_cases(args.path)
    failed = 0
    for case in cases:
        outcome = run_case(case)
        print(f"{'PASS' if outcome.passed else 'FAIL'}  {case.id:<16} {case.kind:<17} {case.title}")
        for message in outcome.messages:
            print(f"      {message}")
        failed += not outcome.passed
    problems = coverage_problems(cases)
    for problem in problems:
        print(f"COVERAGE  {problem}")
    unpublished = missing_published(cases)
    for calc_id in unpublished:
        print(f"{'COVERAGE' if args.require_published else 'NOTE'}  {calc_id}: no case from published literature yet")
    if args.require_published:
        problems = problems + unpublished
    print(f"\n{len(cases) - failed}/{len(cases)} cases passed, {len(problems)} coverage problem(s).")
    return 1 if failed or problems else 0


if __name__ == "__main__":
    sys.exit(main())

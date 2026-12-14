"""The committed catalog must match what the code generates (PRD section 11.5)."""

import json
from pathlib import Path

import calcbasis_mechanical  # noqa: F401  (registers the pack)
from calcbasis import catalog, validation

ROOT = Path(__file__).parent.parent
REGENERATE = "uv run python -m calcbasis.catalog --pack calcbasis_mechanical --cases validation"


def _catalog():
    return catalog.build(cases=validation.load_cases(ROOT / "validation"), cases_root=ROOT)


def test_catalog_entries_are_complete():
    assert catalog.problems(_catalog()) == []


def test_committed_catalog_is_up_to_date():
    built = _catalog()
    assert json.loads((ROOT / "catalog.json").read_text(encoding="utf-8")) == built, f"Run: {REGENERATE}"
    assert (ROOT / "CATALOG.md").read_text(encoding="utf-8") == catalog.render_markdown(built), f"Run: {REGENERATE}"


def test_catalog_lists_closed_tier_calculations_without_details():
    entries = {e["id"]: e for e in _catalog()["calculations"]}
    hosted = entries["mechanical/B-04"]
    assert hosted["availability"] == "hosted" and hosted["tier"] == "cloud"
    assert "inputs" not in hosted and "formulas" not in hosted
    planned = entries["mechanical/B-14"]
    assert planned["availability"] == "planned" and "inputs" not in planned
    available = entries["mechanical/W-03"]
    assert available["availability"] == "available" and available["verification"]["cases"] >= 3
    assert available["verification"]["file"] == "validation/mechanical/W-03.yaml"

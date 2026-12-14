"""Run every YAML verification case under pytest (this is the CI regression gate)."""

from pathlib import Path

import calcbasis_mechanical  # noqa: F401  (registers the pack)
import pytest
from calcbasis import validation

CASES = validation.load_cases(Path(__file__).parent)


@pytest.mark.parametrize("case", CASES, ids=[c.id for c in CASES])
def test_case(case):
    outcome = validation.run_case(case)
    assert outcome.passed, "; ".join(outcome.messages)


def test_every_calculation_has_enough_cases():
    assert validation.coverage_problems(CASES) == []

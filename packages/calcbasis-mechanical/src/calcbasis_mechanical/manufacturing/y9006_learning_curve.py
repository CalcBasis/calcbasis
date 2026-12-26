"""mechanical/Y-9006 — learning curve (unit formulation)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAO_LEARNING, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-9006"


EXACT = 2000


def _power_sum(first: int, last: int, b: float) -> float:
    """Sum of x^b; the tail by the Euler-Maclaurin formula."""
    split = min(last, max(first, EXACT))
    total = math.fsum(x**b for x in range(first, split + 1))
    if last > split:
        area = math.log(last / split) if b == -1.0 else (last ** (b + 1.0) - split ** (b + 1.0)) / (b + 1.0)
        total += area + 0.5 * (last**b - split**b) + b / 12.0 * (last ** (b - 1.0) - split ** (b - 1.0))
    return total


def _formula(v, ctx):
    if v["slope"] is not None:
        reject_unused(CALC_ID, v, ("second_value", "second_unit"), "a given slope")
        b = math.log2(v["slope"] / 100.0)
    else:
        need(CALC_ID, v, ("second_value", "second_unit"), "a curve without slope")
        if v["second_unit"] == v["known_unit"]:
            raise scope_error(CALC_ID, "both values belong to the same unit.", "Give two different units.")
        b = math.log(v["second_value"] / v["known_value"]) / math.log(v["second_unit"] / v["known_unit"])
        if not -1.0 <= b <= 1e-12:
            raise scope_error(CALC_ID, "the two units give no slope from 50 to 100 %.", "Check the two values.")
    first, last = int(v["first_wanted"]), int(v["last_wanted"])
    if last < first:
        raise scope_error(CALC_ID, "the lot ends before it starts.", "Exchange first_wanted and last_wanted.")
    start = v["known_value"] / v["known_unit"] ** b
    total = start * _power_sum(first, last, b)
    return {
        "used_slope": 100.0 * 2.0**b,
        "exponent": b,
        "first_unit_value": start,
        "last_unit_value": start * last**b,
        "lot_total": total,
        "lot_average": total / (last - first + 1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Learning curve (unit formulation)",
        version="1.0.0",
        summary="Time or cost of any unit, of a lot and on average when each doubling lowers the unit value to a fixed share, and the slope from two known units.",
        keywords=(
            "learning curve",
            "experience curve",
            "unit formulation",
            "Crawford",
            "cost improvement",
            "学习曲线",
            "经验曲线",
            "熟练曲线",
            "单件法",
        ),
        inputs=(
            Param(
                "known_value", "Time or cost of the known unit.", symbol="Y_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "known_unit",
                "Number of this unit.",
                symbol="X_1",
                required=False,
                default=1,
                default_reason="first unit",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "slope",
                "Learning slope: value after doubling over value before.",
                unit="percent",
                symbol="S",
                required=False,
                hard_max=100.0,
                hard_min=50.0,
            ),
            Param(
                "second_value",
                "Value of a second unit, to get the slope.",
                symbol="Y_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("second_unit", "Number of the second unit.", symbol="X_2", required=False, hard_min=1.0, whole=True),
            Param(
                "first_wanted",
                "First unit of the lot wanted.",
                symbol="X_a",
                required=False,
                default=1,
                default_reason="from the start",
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
            Param(
                "last_wanted",
                "Last unit of the lot wanted.",
                symbol="X_b",
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
        ),
        outputs=(
            Output("used_slope", "Slope used.", "percent", "S_u"),
            Output("exponent", "Exponent b.", "1", "b"),
            Output("first_unit_value", "Value of unit 1.", "1", "A"),
            Output("last_unit_value", "Value of the last unit of the lot.", "1", "Y_b"),
            Output("lot_total", "Sum over the lot.", "1", "Y_t"),
            Output("lot_average", "Mean over the lot.", "1", "Y_m"),
        ),
        formulas=(
            "Y = A·X^b, b = ln(S)/ln(2)",
            "b = ln(Y_2/Y_1)/ln(X_2/X_1)",
            "Y_t = A·Σ X^b from X_a to X_b",
        ),
        assumptions=(
            "The same slope holds from the first to the last unit.",
            "The value of single units follows the curve, not the running average.",
        ),
        limitations=(
            "Not the same as the cumulative average method: a slope from one method must not be used in the other.",
            "Breaks in production lose part of the learning.",
            "Machine-paced work learns little; hand work learns more.",
        ),
        sources=(GAO_LEARNING,),
        related=(
            "mechanical/Y-9001",
            "mechanical/Y-9101",
        ),
        formula=_formula,
    )
)

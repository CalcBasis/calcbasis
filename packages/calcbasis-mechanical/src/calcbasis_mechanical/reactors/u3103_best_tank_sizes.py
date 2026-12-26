"""mechanical/U-3103 — best sizes of stirred tanks in series."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import Calculation, Output, Param, register

from ._common import DESIGN_EQUATIONS, bisect, own, positive, scope_error
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw

CALC_ID = "mechanical/U-3103"


def _formula(v, ctx):
    law = RateLaw(CALC_ID, v)
    n, s, count = law.order, law.speed, round(v["tanks"])
    if n <= 0.0:
        raise scope_error(CALC_ID, "for order 0 every division is as good.", "Give an order above 0.")
    goal = -math.log1p(-v["conversion"])

    def chain(first):
        """-ln y after each tank if the first tank reaches the value first, with the best sizes after it."""
        path = [0.0, first]
        for _ in range(count - 1):
            path.append(path[-1] + math.log1p(n * math.expm1(path[-1] - path[-2])) / n)
        return path

    first = bisect(lambda u: chain(u)[-1] - goal, 0.0, goal)
    path = chain(first)
    spaces = [math.exp(n * b) * (math.exp(-a) - math.exp(-b)) / s for a, b in pairwise(path)]
    total = sum(spaces)

    def after_equal(space):
        y = 1.0
        for _ in range(count):
            inlet = y
            y = bisect(lambda z, inlet=inlet: z + s * space * z**n - inlet, 0.0, inlet, 80)
        return y

    top = total * count
    equal = count * bisect(lambda u: math.exp(-goal) - after_equal(u), 0.0, top, 80)
    out = {"space_total": total, "space_equal": equal, "saving": max(1.0 - total / equal, 0.0)}
    out |= {f"space_{i}": x for i, x in enumerate(spaces, 1)}
    out |= {f"left_{i}": math.exp(-u) for i, u in enumerate(path[1:-1], 1)}
    if v["flow"] is not None:
        out["volume_total"] = v["flow"] * total / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best sizes of stirred tanks in series",
        version="1.0.0",
        summary=(
            "Sizes of two to five stirred tanks in series that need the least total volume for a conversion, with "
            "the concentration after each tank and the total volume of equal tanks for comparison."
        ),
        keywords=(
            "optimum CSTR series volume",
            "unequal stirred tanks",
            "minimum total volume",
            "tank sizes in series",
            "串联釜",
            "最佳体积分配",
            "最小总体积",
            "不等体积釜",
            "多釜串联优化",
        ),
        inputs=(
            ORDER,
            *RATE_CONSTANTS,
            CONCENTRATION,
            Param("tanks", "Number of tanks.", unit="1", symbol="N", hard_min=2.0, hard_max=5.0, whole=True),
            Param(
                "conversion",
                "Conversion after the last tank.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            positive("flow", "Volume flow.", "m**3/h", "q", required=False),
        ),
        outputs=(
            Output("space_total", "Total space time with the best sizes.", "min", "τ_t"),
            Output("space_equal", "Total space time with equal tanks.", "min", "τ_g"),
            Output("saving", "Volume saved by the best sizes.", "1", "x_v"),
            Output("space_1", "Space time of tank 1.", "min", "τ_1"),
            Output("space_2", "Space time of tank 2.", "min", "τ_2"),
            Output("space_3", "Space time of tank 3.", "min", "τ_3"),
            Output("space_4", "Space time of tank 4.", "min", "τ_4"),
            Output("space_5", "Space time of tank 5.", "min", "τ_5"),
            Output("left_1", "Share of A left after tank 1.", "1", "y_1"),
            Output("left_2", "Share of A left after tank 2.", "1", "y_2"),
            Output("left_3", "Share of A left after tank 3.", "1", "y_3"),
            Output("left_4", "Share of A left after tank 4.", "1", "y_4"),
            Output("volume_total", "Total volume with the best sizes.", "m**3", "V_t"),
        ),
        formulas=(
            "s = k·C_A0^(n−1) = r_0/C_A0",
            "τ_i = (y_(i−1) − y_i)/(s·y_i^n), y_0 = 1, y_N = 1 − X",
            "y_(i+1)^(−n) = y_i^(−n)·[1 + n·(y_(i−1)/y_i − 1)]",
            "x_v = 1 − τ_t/τ_g, V_t = q·τ_t/60",
        ),
        assumptions=("Constant density, the same temperature in all tanks, each ideally mixed.",),
        limitations=(
            (
                "For a first order reaction equal tanks are best. For other orders the gain is small, mostly a few "
                "percent, so equal tanks are often cheaper."
            ),
            "Order 0 needs the same volume in every way and is not covered.",
        ),
        sources=(
            own(
                "Least sum of the tank volumes",
                "The derivative of the total volume by each concentration in between is set to zero.",
            ),
            DESIGN_EQUATIONS,
        ),
        related=(
            "mechanical/U-3102",
            "mechanical/U-3101",
        ),
        formula=_formula,
    )
)

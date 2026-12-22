"""mechanical/L-5110 — force from sliding snow on snowguards and obstacles, EN 1991-1-3 6.4."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._en_snow import en1991_1_3

CALC_ID = "mechanical/L-5110"


def _formula(v, ctx):
    f = v["roof_snow_load"] * v["plan_width"] * math.sin(math.radians(v["slope"]))
    out = {"sliding_force": f}
    if v["guard_spacing"] is not None:
        out["force_per_support"] = f * v["guard_spacing"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow sliding force on snowguards (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Force per metre from snow sliding down a pitched roof onto a snowguard or obstacle, Fs = s b sin α, "
            "with zero friction (EN 1991-1-3 6.4), and the force per support for a given support spacing."
        ),
        keywords=(
            "EN 1991-1-3",
            "snowguard",
            "snow fence",
            "sliding snow",
            "欧标挡雪栅",
            "雪滑落力",
            "挡雪板",
        ),  # fmt: skip
        inputs=(
            Param(
                "roof_snow_load",
                "Most onerous undrifted roof snow load on the sliding area.",
                unit="kN/m^2",
                symbol="s",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "plan_width",
                "Plan width from the guard to the next guard or the ridge.",
                unit="m",
                symbol="b",
                hard_min=0.0,
            ),  # fmt: skip
            Param("slope", "Roof pitch.", unit="deg", symbol="α", hard_min=0.0, hard_max=90.0),
            Param(
                "guard_spacing",
                "Spacing of the guard supports along the eaves.",
                unit="m",
                symbol="e",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("sliding_force", "Force per metre along the guard, in the direction of slide.", "kN/m", "F_s"),
            Output("force_per_support", "Force on one support.", "kN", "F_s e"),
        ),
        formulas=("F_s = s b sin α", "F = F_s e"),
        assumptions=("Friction between snow and roof taken as zero (6.4(1)).",),
        limitations=("Dynamic impact of avalanching snow is not covered.",),
        sources=(
            en1991_1_3(
                "6.4, expression (6.5)",
                "Fs = s b sin α, s the most onerous undrifted roof load on the sliding area, b the plan "
                "width to the next guard or the ridge, friction zero.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5104",),
        formula=_formula,
    )
)

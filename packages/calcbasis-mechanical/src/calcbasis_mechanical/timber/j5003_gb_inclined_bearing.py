"""mechanical/J-5003 — bearing strength of timber at an angle to the grain (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-5003"


def _formula(v, ctx):
    along, across, angle = v["compressive_strength"], v["bearing_strength"], v["angle"]
    if across > along:
        raise scope_error(
            CALC_ID, "the strength across the grain is above the one along it.", "Check that the two are not swapped."
        )
    ratio = 1.0
    if angle > 10.0:
        ratio = 1.0 / (1.0 + (along / across - 1.0) * (angle - 10.0) / 80.0 * math.sin(math.radians(angle)))
    return {"inclined_strength": ratio * along, "ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Bearing strength of timber at an angle to the grain (GB 50005)",
        version="1.0.0",
        summary="Design bearing strength of timber for a force at any angle between along and across the grain.",
        keywords=(
            "bearing at an angle to the grain",
            "inclined grain",
            "notched joint",
            "斜纹承压",
            "齿连接",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Design bearing strength across the grain.",
                unit="MPa",
                symbol="f_c,90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle between the force and the grain: 0 along, 90 across.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("inclined_strength", "Design bearing strength at the angle.", "MPa", "f_cα"),
            Output("ratio", "It as a share of the strength along the grain.", "1", "k"),
        ),
        formulas=(
            "α ≤ 10°: f_cα = f_c",
            "α > 10°: f_cα = f_c/(1 + (f_c/f_c,90 - 1)·(α - 10°)/80°·sin α)",
        ),
        assumptions=("The contact face is at right angles to the force.",),
        limitations=(
            GB_SCOPE,
            "For a notched joint take the strength across the grain for a part of the face.",
        ),
        sources=(gb50005("4.3.3", "Equations 4.3.3-1 and 4.3.3-2."),),
        related=(
            "mechanical/J-5001",
            "mechanical/J-6007",
        ),
        formula=_formula,
    )
)

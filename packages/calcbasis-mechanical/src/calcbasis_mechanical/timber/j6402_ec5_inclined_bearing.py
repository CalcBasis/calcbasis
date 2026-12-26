"""mechanical/J-6402 — compression at an angle to the grain (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, F_CD, en1995, wrong

CALC_ID = "mechanical/J-6402"


def _formula(v, ctx):
    along, across = v["compressive_strength"], v["bearing_factor"] * v["bearing_strength_90"]
    if across > along * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the strength across the grain is above that along it.", "Check the two strengths.")
    turn, area = math.radians(v["angle"]), v["width"] * v["length"]
    strength = along / (along / across * math.sin(turn) ** 2 + math.cos(turn) ** 2)
    stress = 1000.0 * v["force"] / area
    if stress > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The surface is pressed too hard. Make it larger.")
    return {
        "stress": stress,
        "strength": strength,
        "utilization": stress / strength,
        "capacity": strength * area / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression at an angle to the grain (Eurocode 5)",
        version="1.0.0",
        summary="Checks a timber surface that is pressed at an angle to the grain, as under a rafter foot or in a step joint.",
        keywords=(
            "compression at an angle",
            "inclined to the grain",
            "bearing",
            "step joint",
            "rafter foot",
            "斜纹受压",
            "斜纹承压",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "force",
                "Design force square to the pressed surface.",
                unit="kN",
                symbol="F_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width", "Width of the pressed surface.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "length", "Length of the pressed surface.", unit="mm", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "angle", "Angle between the force and the grain.", unit="deg", symbol="α", hard_min=0.0, hard_max=90.0
            ),
            F_CD,
            Param(
                "bearing_strength_90",
                "Design compressive strength across the grain.",
                unit="MPa",
                symbol="f_c,90,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_factor",
                "Factor for bearing across the grain by the kind of support, from mechanical/J-6401.",
                symbol="k_c,90",
                hard_min=1.0,
                hard_max=1.75,
                required=False,
                default=1.0,
                default_reason="no increase",
            ),
        ),
        outputs=(
            Output("stress", "Compressive stress on the surface.", "MPa", "σ_c,α"),
            Output("strength", "Design strength at this angle.", "MPa", "f_c,α,d"),
            Output("utilization", "Utilization.", "1", "U"),
            Output("capacity", "Largest design force.", "kN", "F_R"),
        ),
        formulas=(
            "σ_c,α = F_d/(b·l)",
            "f_c,α,d = f_c,0,d/(f_c,0,d/(k_c,90·f_c,90,d)·sin²α + cos²α)",
        ),
        assumptions=("The pressure is even over the surface.",),
        limitations=(
            EC5_SCOPE,
            "The force along the surface, as in a step joint, needs a check of its own: friction does not count.",
            "Splitting and shear of the wood beside the surface are not covered.",
        ),
        sources=(en1995("6.2.2", "Equation 6.16."),),
        related=(
            "mechanical/J-6401",
            "mechanical/J-5303",
            "mechanical/J-7001",
        ),
        formula=_formula,
    )
)

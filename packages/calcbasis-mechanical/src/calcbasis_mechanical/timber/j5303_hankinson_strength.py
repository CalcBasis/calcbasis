"""mechanical/J-5303 — strength of timber at an angle to the grain (Hankinson)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is883

CALC_ID = "mechanical/J-5303"


def _formula(v, ctx):
    angle, power = math.radians(v["angle"]), v["exponent"]
    along, across = v["strength_along"], v["strength_across"]
    # abs() because the cosine of 90 degrees can come out a hair below zero.
    strength = along * across / (along * math.sin(angle) ** power + across * abs(math.cos(angle)) ** power)
    if v["stress"] > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The stress is above the strength at this angle.")
    return {"strength": strength, "utilization": v["stress"] / strength, "ratio": strength / along}


register(
    Calculation(
        id=CALC_ID,
        name="Strength of timber at an angle to the grain (Hankinson)",
        version="1.0.0",
        summary="Strength of wood under a force at an angle to its grain from the strengths along and across it, by the Hankinson formula.",
        keywords=(
            "Hankinson",
            "angle to grain",
            "bearing",
            "compression",
            "斜纹强度",
            "斜纹承压",
            "夹角",
            "IS 883",
            "timber",
            "wood",
            "木材",
        ),
        inputs=(
            Param(
                "strength_along",
                "Strength along the grain, of any kind: design, permissible or mean.",
                unit="MPa",
                symbol="f_P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_across",
                "Strength across the grain, of the same kind.",
                unit="MPa",
                symbol="f_Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle", "Angle between the force and the grain.", unit="deg", symbol="θ", hard_min=0.0, hard_max=90.0
            ),
            Param(
                "exponent",
                "Power of sine and cosine. 2 for compression and bearing.",
                symbol="n",
                required=False,
                default=2.0,
                default_reason="compression, as in IS 883",
                hard_min=1.5,
                hard_max=2.5,
            ),
            Param(
                "stress",
                "Stress in the direction of the force. Brings the utilization.",
                unit="MPa",
                symbol="σ",
                required=False,
                default=0.0,
                default_reason="only the strength is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("strength", "Strength at this angle.", "MPa", "f_cθ"),
            Output("utilization", "Utilization, 0 without a stress.", "1", "U"),
            Output("ratio", "Strength at this angle over that along the grain.", "1", "r"),
        ),
        formulas=("f_cθ = f_P·f_Q/(f_P·sin^n θ + f_Q·cos^n θ)",),
        assumptions=("Both strengths are of the same kind and hold the same factors.",),
        limitations=(
            "GB 50005 uses another curve below and above 10°: take mechanical/J-5005 for it.",
            "With a power other than 2 the formula is a fit to tests; take the power from the tests or the code you follow.",
        ),
        sources=(
            is883(
                "7.5.8.3.1 (g)",
                "Bearing stress at an angle to the grain, with the power 2. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-5201",
            "mechanical/J-6603",
            "mechanical/J-7001",
        ),
        formula=_formula,
    )
)

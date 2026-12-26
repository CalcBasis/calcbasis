"""mechanical/J-4004 — seismic shear strength of masonry (GB/T 50011)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_SCOPE, gb50003, gb50011

CALC_ID = "mechanical/J-4004"


_TABLE = {  # Table 7.2.6; the value for blocks at 0 comes from the equation of the commentary
    "brick": ((0.0, 0.80), (1.0, 0.99), (3.0, 1.25), (5.0, 1.47), (7.0, 1.65), (10.0, 1.90), (12.0, 2.05)),
    "block": (
        (0.0, 1.00),
        (1.0, 1.23),
        (3.0, 1.69),
        (5.0, 2.15),
        (7.0, 2.57),
        (10.0, 3.02),
        (12.0, 3.32),
        (16.0, 3.92),
    ),
}


def _formula(v, ctx):
    ratio, points = v["stress"] / v["shear_strength"], _TABLE[v["masonry"]]
    last = points[-1][0]
    factor = points[-1][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if ratio <= x1:
            factor = y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
            break
    counted = min(ratio, last)
    if ratio > last * (1.0 + 1e-9):
        ctx.warn("table_end", f"The table ends at a ratio of {last:g}. More vertical stress is not counted.")
    if v["masonry"] == "block" and ratio < 1.0:
        ctx.warn(
            "below_table",
            "The table for blocks starts at a ratio of 1. Below it the equation of the commentary is used.",
        )
    if v["masonry"] == "brick":
        theory = math.sqrt(1.0 + 0.45 * counted) / 1.2
    else:
        theory = 1.0 + 0.23 * counted if counted <= 6.5 else 1.52 + 0.15 * counted
    return {
        "strength": factor * v["shear_strength"],
        "stress_factor": factor,
        "stress_ratio": ratio,
        "theory_factor": theory,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear strength of masonry (GB/T 50011)",
        version="1.0.0",
        summary="Design shear strength of brick and block masonry against earthquakes, from the static shear strength and the vertical stress.",
        keywords=(
            "seismic shear strength",
            "normal stress factor",
            "stepped crack",
            "vertical stress",
            "抗震抗剪强度",
            "正应力影响系数",
            "阶梯形截面",
            "fvE",
            "masonry",
            "seismic",
            "earthquake",
            "砌体",
            "抗震",
            "地震",
        ),
        inputs=(
            Param(
                "masonry",
                "brick: solid or perforated brick. block: small hollow concrete blocks.",
                kind="choice",
                choices=("brick", "block"),
            ),
            Param(
                "shear_strength",
                "Design shear strength of the masonry f_v with its adjustment factors, from mechanical/J-1005, or f_vg of grouted blocks from J-1003.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress",
                "Mean vertical stress in the wall at mid height of the storey, from the representative gravity load, without load factors.",
                unit="MPa",
                symbol="σ_0",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("strength", "Design shear strength against earthquakes.", "MPa", "f_vE"),
            Output("stress_factor", "Factor for the vertical stress, Table 7.2.6.", "1", "ζ_N"),
            Output("stress_ratio", "Vertical stress over shear strength.", "1", "r_σ"),
            Output("theory_factor", "The same factor from the equations of the commentary.", "1", "ζ_t"),
        ),
        formulas=(
            "f_vE = ζ_N·f_v",
            "r_σ = σ_0/f_v",
            "brick: ζ_t = √(1 + 0.45·r_σ)/1.2",
            "block: ζ_t = 1 + 0.23·r_σ up to 6.5, 1.52 + 0.15·r_σ up to 16",
        ),
        assumptions=(
            "Between the values of the table the factor runs in a straight line.",
            "For brick the table ends at 12. Beyond that the value at 12 is kept, which is on the safe side.",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "GB 50003-2011, 10.2.1 and 10.3.1 have the same rule.",
            "The representative gravity load is the dead load and half of the live load on ordinary floors.",
        ),
        sources=(
            gb50011("7.2.6", "Equation and Table 7.2.6, and equations 5 to 7 of the commentary."),
            gb50003("10.2.1, 10.3.1", "The same rule in the masonry code."),
        ),
        related=(
            "mechanical/J-1005",
            "mechanical/J-1003",
            "mechanical/J-4005",
            "mechanical/J-4006",
        ),
        formula=_formula,
    )
)

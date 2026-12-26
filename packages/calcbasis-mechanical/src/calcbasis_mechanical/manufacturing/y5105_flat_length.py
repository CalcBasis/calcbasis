"""mechanical/Y-5105 — flat length of a bent sheet metal part."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FAB_K, FOLD, k_factor, scope_error

CALC_ID = "mechanical/Y-5105"


def _formula(v, ctx):
    thick, flanges, bends = v["thickness"], [r["outer_length"] for r in v["flanges"]], v["bends"]
    if len(bends) != len(flanges) - 1:
        raise scope_error(
            CALC_ID, f"{len(flanges)} flanges need {len(flanges) - 1} bends, not {len(bends)}.", "Complete the tables."
        )
    setbacks, allowances = [], []
    for row in bends:
        theta, radius = math.radians(row["bend_angle"]), row["inside_radius"]
        factor = v["k_factor"] if v["k_factor"] is not None else k_factor(radius / thick)
        setbacks.append((radius + thick) * math.tan(theta / 2.0))
        allowances.append(theta * (radius + factor * thick))
    ends = [0.0, *setbacks, 0.0]
    straight = [a - ends[i] - ends[i + 1] for i, a in enumerate(flanges)]
    shortest = min(straight)
    if shortest < -1e-9 * max(flanges):
        raise scope_error(
            CALC_ID,
            f"flange {straight.index(shortest) + 1} is shorter than its bends.",
            "Its outer length must reach past the bend; check radius and angle.",
        )
    deduction = 2.0 * sum(setbacks) - sum(allowances)
    return {
        "flat_length": sum(flanges) - deduction,
        "sum_outer": sum(flanges),
        "sum_allowance": sum(allowances),
        "sum_deduction": deduction,
        "shortest_straight": max(shortest, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flat length of a bent sheet metal part",
        version="1.0.0",
        summary="Length of the flat blank of a part with one or several bends from the outer flange lengths, with allowance and deduction of each bend added up.",
        keywords=(
            "flat pattern",
            "flat length",
            "bend deduction",
            "bend allowance",
            "展开长度",
            "折弯扣除",
            "钣金展开",
            "下料长度",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flanges",
                "Straight parts in order, each measured to the outer corners.",
                kind="table",
                fields=(
                    Param(
                        "outer_length",
                        "Length to the outer corner or corners.",
                        unit="mm",
                        symbol="A_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=51,
            ),
            Param(
                "bends",
                "Bends in the same order, one fewer than the flanges.",
                kind="table",
                fields=(
                    Param(
                        "bend_angle",
                        "Angle through which the sheet is bent (0° is flat).",
                        unit="deg",
                        symbol="θ_i",
                        hard_max=179.0,
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("inside_radius", "Inside radius.", unit="mm", symbol="R_i", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "k_factor",
                "K-factor of all bends; leave out for the rule by radius and thickness.",
                symbol="K",
                required=False,
                hard_max=0.6,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("flat_length", "Length of the flat blank.", "mm", "L"),
            Output("sum_outer", "Sum of the outer lengths.", "mm", "A"),
            Output("sum_allowance", "Sum of the bend allowances.", "mm", "BA"),
            Output("sum_deduction", "Sum of the bend deductions.", "mm", "BD"),
            Output("shortest_straight", "Shortest straight part left between two bends or at an end.", "mm", "s_min"),
        ),
        formulas=(
            "L = Σ A_i − Σ BD_i",
            "BD_i = 2·(R_i + t)·tan(θ_i/2) − BA_i",
            "BA_i = θ_i·(R_i + K·t)",
        ),
        assumptions=(
            "All bends are parallel and the sheet does not stretch along the neutral line.",
            "For angles above 90° the outer length also runs to the point where the outer faces meet.",
        ),
        limitations=(
            "Drawings often give inner lengths or, for sharp angles, lengths to the tangent: convert them first.",
            "The shortest flange that a die can hold is in mechanical/Y-5110.",
        ),
        sources=(
            FOLD,
            FAB_K,
        ),
        related=(
            "mechanical/Y-5104",
            "mechanical/Y-5110",
            "mechanical/Y-5101",
            "mechanical/P-1008",
        ),
        formula=_formula,
    )
)

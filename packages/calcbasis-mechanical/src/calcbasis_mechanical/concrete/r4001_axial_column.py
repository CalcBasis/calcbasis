"""mechanical/R-4001 — Column with ties under an axial force (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    weak_concrete,
)
from ._column import (
    AXIAL,
    BAR_GRADE,
    least_total,
    round_stability,
    stability,
)

CALC_ID = "mechanical/R-4001"


def _formula(v, ctx):
    b, grade, steel = v["width"], v["concrete"], v["steel"]
    fc = CONCRETE[grade][0]
    # 4.2.3: at most 400 MPa count under a central force
    fy = min(STEEL[steel][1], 400.0)
    if v["shape"] == "circle":
        if v["height"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a round column has no height.", hint="Give its diameter as width."
            )
        gross, slenderness = math.pi * b**2 / 4.0, v["effective_length"] * 1000.0 / b
        factor = round_stability(slenderness)
    else:
        other = v["height"] if v["height"] is not None else b
        gross, slenderness = b * other, v["effective_length"] * 1000.0 / min(b, other)
        factor = stability(slenderness)
    if factor is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a slenderness of {slenderness:.4g} is above Table 6.2.15.",
            hint="Use a larger section or hold the column in between.",
        )
    force = v["force"] * 1000.0

    def strength(area: float) -> float:
        concrete = gross - area if area > 0.03 * gross else gross
        return 0.9 * factor * (fc * concrete + fy * area)

    least = least_total(grade, steel) * gross
    needed = max(force / (0.9 * factor) - fc * gross, 0.0) / fy
    if needed > 0.03 * gross:
        needed = (force / (0.9 * factor) - fc * gross) / (fy - fc)
    area = v["steel_area"] if v["steel_area"] is not None else max(needed, least)
    if area >= gross:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars would fill the section.",
            hint="Use a larger section or stronger concrete.",
        )
    ratio = 100.0 * area / gross
    if ratio > 5.0 * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "More than 5 % of bars. Use a larger section or stronger concrete (9.3.1).")
    if area < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The code asks for at least {least:.4g} mm² of bars (Table 8.5.1).")
    weak_concrete(grade, steel, ctx)
    capacity = strength(area)
    return {
        "steel_needed": max(needed, least),
        "capacity": capacity / 1000.0,
        "utilization": 100.0 * force / capacity,
        "stability_factor": factor,
        "slenderness": slenderness,
        "steel_ratio": ratio,
        "steel_by_force": needed,
        "least_steel": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column with ties under an axial force (GB/T 50010)",
        version="1.0.0",
        summary="Strength, needed bars and buckling factor of a rectangular or round concrete column with ordinary ties under a central compression, to GB/T 50010, 6.2.15.",
        keywords=(
            "axially loaded column",
            "tied column",
            "stability factor",
            "slenderness",
            "column capacity",
            "轴心受压柱",
            "普通箍筋柱",
            "稳定系数",
            "柱承载力",
            "长细比",
            "GB 50010",
        ),
        inputs=(
            AXIAL,
            Param(
                "shape",
                "Shape of the section. For circle, width is the diameter.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual column",
            ),
            positive("width", "Shorter side of the rectangle, or the diameter of a round column.", "mm", "b"),
            positive("height", "Longer side of the rectangle. Left out: a square.", "mm", "h", False),
            positive("effective_length", "Effective length of the column, from R-4003.", "m", "l_0"),
            CONCRETE_GRADE,
            BAR_GRADE,
            positive("steel_area", "Area of all bars along the column, if they are known.", "mm**2", "A'_s", False),
        ),
        outputs=(
            Output("steel_needed", "Bars that are needed in all, not below the least steel.", "mm**2", "A_n"),
            Output("capacity", "Strength of the column with the given or the needed bars.", "kN", "N_u"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("stability_factor", "Factor for buckling.", "1", "φ"),
            Output("slenderness", "Effective length over the shorter side or the diameter.", "1", "r_l"),
            Output("steel_ratio", "Bars over the gross section.", "percent", "ρ"),
            Output("steel_by_force", "Bars that the force needs.", "mm**2", "A_N"),
            Output("least_steel", "Least bars of the code.", "mm**2", "A_min"),
        ),
        formulas=(
            "N_u = 0.9·φ·(f_c·A + f'_y·A'_s), η = N/N_u",
            "above 3 % of bars: A − A'_s in place of A",
            "φ from Table 6.2.15 with r_l = l_0/b, for a round column l_0/d, linear between the values",
            "A_N = (N/(0.9·φ) − f_c·A)/f'_y, above 3 % of bars: divided by f'_y − f_c",
            "A_min = 0.60, 0.55, 0.50 % of A for HPB300, HRB400, HRB500, 0.10 % more above C60",
        ),
        assumptions=("Bars and concrete shorten together until both reach their strength.",),
        limitations=(
            SCOPE,
            "The force acts in the middle. With a moment use R-4104 or R-4105.",
            "The ties must follow 9.3.2 (R-4005).",
            "HRB500 bars count with 400 MPa here (4.2.3).",
        ),
        sources=(
            gb50010("6.2.15, Table 6.2.15", "Strength and factor for buckling."),
            gb50010("4.2.3, Table 8.5.1, 9.3.1", "Strength of the bars and limits of their amount."),
        ),
        related=(
            "mechanical/R-4002",
            "mechanical/R-4003",
            "mechanical/R-4005",
        ),
        formula=_formula,
    )
)

"""mechanical/C-7002 — Bending moment of a three-pile cap (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50007, jgj94, positive
from ._pile_cap import COLUMN_SHAPE, NET_LOADS, RULES, SCOPE, column_sides

CALC_ID = "mechanical/C-7002"


def _formula(v, ctx):
    sides = column_sides(v, CALC_ID)
    load, spacing, short = v["pile_load"], v["spacing"], v["short_spacing"]
    c1, c2 = sides[1], sides[0]
    if short is None:
        if abs(c1 - c2) > 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the formula for three equal sides is for a square or round column.",
                hint="Give short_spacing equal to spacing to use the formulas with two column sides.",
            )
        moment = load / 3.0 * (spacing - math.sqrt(3.0) / 4.0 * c1)
        found = {"moment": moment}
    else:
        ratio = short / spacing
        if ratio > 1.0 + 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: short_spacing is longer than spacing.",
                hint="spacing is the length of the two equal sides.",
            )
        if ratio < 0.5 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the short side is less than half the long side.",
                hint="Design the cap as a two-pile cap with a changing section (C-7008).",
            )
        root = math.sqrt(4.0 - ratio**2)
        found = {
            "moment": load / 3.0 * (spacing - 0.75 / root * c1),
            "base_moment": load / 3.0 * (short - 0.75 / root * c2),
            "spacing_ratio": ratio,
        }
    if min(found["moment"], found.get("base_moment", 1.0)) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the column covers the piles.",
            hint="Check the size of the column and the spacing.",
        )
    if v["effective_depth"] is not None:
        arm = 0.9 * v["steel_strength"] * v["effective_depth"]
        found["steel"] = found["moment"] * 1e6 / arm
        if "base_moment" in found:
            found["base_steel"] = found["base_moment"] * 1e6 / arm
    return found


register(
    Calculation(
        id=CALC_ID,
        name="Bending moment of a three-pile cap (JGJ 94)",
        version="1.0.0",
        summary="Design moment of a triangular cap on three piles with equal or two equal sides, and the steel of each band of bars, to JGJ 94-2008, 5.9.2, and GB 50007-2011, 8.5.18.",
        keywords=(
            "three-pile cap",
            "triangular pile cap",
            "pile cap moment",
            "three piles",
            "isosceles pile cap",
            "三桩承台",
            "三角形承台",
            "等边三桩承台",
            "等腰三桩承台",
            "承台弯矩",
            "三桩承台配筋",
            "板带",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            positive(
                "pile_load",
                "Largest design load of the three piles, without the weight of the cap and of the soil on it.",
                "kN",
                "N_max",
            ),
            positive(
                "spacing",
                "Distance between the centres of the piles. For two equal sides, the length of these sides.",
                "m",
                "s_a",
            ),
            positive(
                "short_spacing",
                "Distance between the two piles at the base, for a cap with two equal sides.",
                "m",
                "s_b",
                False,
            ),
            COLUMN_SHAPE,
            positive("column_x", "Side of the column along the base of the cap, or its diameter.", "m", "c_2"),
            positive(
                "column_y",
                "Side of the column across the base. Leave out for a square or round column.",
                "m",
                "c_1",
                False,
            ),
            RULES,
            positive("effective_depth", "Effective depth of the cap, for the steel.", "mm", "h_0", False),
            positive(
                "steel_strength", "Design strength of the bars.", "MPa", "f_y", default=360.0, default_reason="HRB400"
            ),
        ),
        outputs=(
            Output(
                "moment",
                "Moment of the band along each side. With two equal sides, of the bands along these sides.",
                "kN*m",
                "M_1",
            ),
            Output("base_moment", "Moment of the band along the short side.", "kN*m", "M_2"),
            Output("steel", "Steel of the band for M_1.", "mm**2", "A_s1"),
            Output("base_steel", "Steel of the band along the short side.", "mm**2", "A_s2"),
            Output("spacing_ratio", "Short spacing over long spacing.", "1", "α"),
        ),
        formulas=(
            "three equal sides: M_1 = N_max/3·(s_a − √3/4·c_1)",
            "two equal sides: M_1 = N_max/3·(s_a − 0.75/√(4 − α²)·c_1)",
            "two equal sides: M_2 = N_max/3·(α·s_a − 0.75/√(4 − α²)·c_2), α = s_b/s_a",
            "round column: c_1 = c_2 = 0.8·d_c (jgj94) or 0.886·d_c (gb50007)",
            "A_s = M/(0.9·f_y·h_0)",
        ),
        assumptions=(
            NET_LOADS,
            "The moment is the mean of two yield line results: with the yield line at the column face and at the column centre.",
            "Each moment belongs to the band from the centre of the cap to its edge. The bars run along the three sides.",
        ),
        limitations=(
            SCOPE,
            "The innermost three bars must form a triangle that lies inside the column (4.2.3).",
            "Below a ratio of 0.5 the code treats the cap as a two-pile cap.",
            "The least steel of 0.15 % is not checked here.",
        ),
        sources=(
            jgj94("5.9.2", "Moments of caps on three piles."),
            gb50007("8.5.18", "The same moments, and how they were found."),
        ),
        related=(
            "mechanical/C-7001",
            "mechanical/C-7004",
            "mechanical/C-7105",
            "mechanical/C-7010",
        ),
        formula=_formula,
    )
)

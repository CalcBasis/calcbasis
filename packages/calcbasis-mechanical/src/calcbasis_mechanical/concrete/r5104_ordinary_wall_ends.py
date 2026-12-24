"""mechanical/R-5104 — Ordinary ends of a concrete wall (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    jgj3,
)
from ._wall import (
    EDGE_FORM,
    SCOPE_WALL,
    WALL_GRADE,
    ZONE,
    edge_form,
)

CALC_ID = "mechanical/R-5104"
# share of the core area, number and diameter of bars, diameter and spacing of ties
RULES = {
    "bottom": {
        "one": (0.010, 6, 16.0, 8.0, 100.0),
        "two": (0.008, 6, 14.0, 8.0, 150.0),
        "three": (0.006, 6, 12.0, 6.0, 150.0),
        "four": (0.005, 4, 12.0, 6.0, 200.0),
    },
    "upper": {
        "one": (0.008, 6, 14.0, 8.0, 150.0),
        "two": (0.006, 6, 12.0, 8.0, 200.0),
        "three": (0.005, 4, 12.0, 6.0, 200.0),
        "four": (0.004, 4, 12.0, 6.0, 250.0),
    },
}


def _formula(v, ctx):
    grade, b = v["seismic_grade"], v["thickness"]
    form, size, wide = edge_form(v, CALC_ID)
    if form == "straight":
        area = b * max(b, 400.0)
    elif form == "flange":
        area = b * (size + 300.0)
    elif form == "corner":
        area = size * b + 300.0 * (size + b)
    else:
        area = size * wide
    share, bars, diameter, tie, spacing = RULES[v["zone"]].get(grade, (0.0, 4, 12.0, 6.0, 250.0))
    result = {}
    if v["complex_building"] == "yes" and grade != "none":
        share += 0.001
        result["tie_volume"] = 10.0 * max(CONCRETE[v["concrete"]][0], CONCRETE["C35"][0]) / STEEL[v["tie_steel"]][1]
    by_ratio, by_bars = share * area, bars * math.pi * diameter**2 / 4.0
    needed = max(by_ratio, by_bars)
    result.update(
        {
            "core_area": area,
            "least_steel": needed,
            "steel_by_ratio": by_ratio,
            "steel_by_bars": by_bars,
            "bar_count": float(bars),
            "least_bar_diameter": diameter,
            "least_tie_diameter": tie,
            "largest_spacing": spacing,
        }
    )
    if v["end_steel"] is not None:
        result["utilization"] = 100.0 * needed / v["end_steel"]
        if v["end_steel"] < needed * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The vertical bars of the end are too few.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ordinary ends of a concrete wall (JGJ 3)",
        version="1.0.0",
        summary="Least vertical bars and ties at the ends of a concrete shear wall that need no confinement, by seismic grade and zone, to JGJ 3, 7.2.16.",
        keywords=(
            "boundary element",
            "ordinary boundary element",
            "wall end bars",
            "shear wall",
            "构造边缘构件",
            "暗柱配筋",
            "墙端钢筋",
            "边缘构件",
            "JGJ 3",
        ),
        inputs=(
            WALL_GRADE,
            ZONE,
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            EDGE_FORM,
            positive(
                "end_size",
                "Thickness of the flange, or depth of the end column along the wall. Not for straight.",
                "mm",
                "b_f",
                False,
            ),
            positive(
                "end_width",
                "Whole length of the flange, or width of the end column across the wall. Not for straight.",
                "mm",
                "h_f",
                False,
            ),
            Param(
                "complex_building",
                "yes: linked towers, split levels, or a tall building of height class B. They need more.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary building",
            ),
            CONCRETE_GRADE,
            Param(
                "tie_steel",
                "Grade of the ties.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            positive("end_steel", "Vertical bars in the end, if they are known.", "mm**2", "A_s", False),
        ),
        outputs=(
            Output("least_steel", "Least vertical bars in the end.", "mm**2", "A_min"),
            Output("steel_by_ratio", "Bars from the ratio.", "mm**2", "A_r"),
            Output("steel_by_bars", "Bars from the least number and diameter.", "mm**2", "A_b"),
            Output("core_area", "Area of the end in which these bars stand.", "mm**2", "A_c"),
            Output("bar_count", "Least number of bars.", "1", "n"),
            Output("least_bar_diameter", "Least diameter of these bars.", "mm", "d"),
            Output("least_tie_diameter", "Least diameter of the ties.", "mm", "d_v"),
            Output("largest_spacing", "Largest spacing of the ties.", "mm", "s_max"),
            Output("tie_volume", "Least volume of ties. Only for a complex building.", "percent", "ρ_v"),
            Output("utilization", "Least bars over the given bars. Only with end_steel.", "percent", "η"),
        ),
        formulas=(
            "A_min = max(A_r, A_b), A_r = k_s·A_c, A_b = n·π·d²/4, η = A_min/A_s",
            "bottom zone: k_s = 1.0, 0.8, 0.6, 0.5 %; n·d = 6 d16, 6 d14, 6 d12, 4 d12 for grades one to four",
            "above it: k_s = 0.8, 0.6, 0.5, 0.4 %; 6 d14, 6 d12, 4 d12, 4 d12",
            "ties in the bottom zone: d_v = 8, 8, 6, 6 mm, s_max = 100, 150, 150, 200 mm; above it s_max = 150, 200, 200, 250 mm",
            "without an earthquake: 4 d12, d_v = 6 mm, s_max = 250 mm",
            "A_c = b_w·max(b_w, 400 mm) for a straight end, b_w·(b_f + 300 mm) at a flange, b_f·b_w + 300 mm·(b_f + b_w) at a corner, b_f·h_f for an end column",
            "complex building: k_s 0.1 % more, ρ_v = 0.1·f_c/f_yv, f_c at least that of C35",
        ),
        assumptions=("The bars stand in the shaded area of Figure 7.2.16.",),
        limitations=(
            SCOPE_WALL,
            "Strength may ask for more vertical bars (mechanical/R-5001).",
            "An end column with a point load follows the rules of a frame column (mechanical/R-4305).",
            "Legs of ties stand at most 300 mm apart, and at most two spacings of the vertical bars.",
        ),
        sources=(jgj3("7.2.16", "Ordinary ends of walls: table and shaded areas."),),
        related=(
            "mechanical/R-5103",
            "mechanical/R-5102",
            "mechanical/R-5105",
        ),
        formula=_formula,
    )
)

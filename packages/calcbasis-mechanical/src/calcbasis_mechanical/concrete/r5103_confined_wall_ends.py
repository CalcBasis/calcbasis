"""mechanical/R-5103 — Confined ends of a concrete wall (JGJ 3)."""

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
    GEOMETRY,
    SCOPE_WALL,
    edge_form,
)

CALC_ID = "mechanical/R-5103"


def _formula(v, ctx):
    grade = v["seismic_grade"]
    b, h, ratio = v["thickness"], v["length"], v["axial_ratio"]
    bound = {"one": 0.2 if v["intensity_9"] == "yes" else 0.3}.get(grade, 0.4)
    high = ratio > bound
    straight = 0.15 if bound > 0.2 else 0.20
    form, size, wide = edge_form(v, CALC_ID)
    held = form
    if (form in ("flange", "corner") and wide < 3.0 * size) or (form == "column" and min(size, wide) < 2.0 * b):
        held = "straight"
        ctx.warn(
            "weak_end",
            "The flange or end column is too small to help, so the length is that of a straight end (note 2 of Table 7.2.15).",
        )
    share = straight + (0.05 if high else 0.0) - (0.05 if held != "straight" else 0.0)
    least = max(b, 400.0) if held == "straight" else size + 300.0
    length = max(share * h, least)
    if form == "straight":
        area = b * max(b, length / 2.0, 400.0)
    elif form == "flange":
        area = size * (b + 2.0 * max(size, 300.0)) + b * max(b, 300.0)
    elif form == "corner":
        area = size * (b + max(size, 300.0)) + b * max(b, 300.0)
    else:
        area = size * wide + 300.0 * b
    value = 0.20 if high else 0.12
    volume = value * max(CONCRETE[v["concrete"]][0], CONCRETE["C35"][0]) / STEEL[v["tie_steel"]][1]
    percent, bars, diameter, spacing = {
        "one": (0.012, 8.0, 16.0, 100.0),
        "two": (0.010, 6.0, 16.0, 150.0),
        "three": (0.010, 6.0, 14.0, 150.0),
    }[grade]
    by_ratio, by_bars = percent * area, bars * math.pi * diameter**2 / 4.0
    needed = max(by_ratio, by_bars)
    result = {
        "zone_length": length,
        "length_share": share,
        "tie_value": value,
        "tie_volume": 100.0 * volume,
        "outer_volume": 50.0 * volume,
        "tie_volume_alone": 70.0 * volume,
        "core_area": area,
        "least_steel": needed,
        "steel_by_ratio": by_ratio,
        "steel_by_bars": by_bars,
        "largest_spacing": spacing,
    }
    if v["end_steel"] is not None:
        result["utilization"] = 100.0 * needed / v["end_steel"]
        if v["end_steel"] < needed * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The vertical bars of the end are too few.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Confined ends of a concrete wall (JGJ 3)",
        version="1.0.0",
        summary="Length, tie volume and vertical bars of the confined ends of a concrete shear wall in an earthquake, for straight ends, flanges, corners and end columns, to JGJ 3, 7.2.15.",
        keywords=(
            "confined boundary element",
            "special boundary element",
            "wall end ties",
            "shear wall",
            "约束边缘构件",
            "暗柱",
            "端柱",
            "翼墙",
            "配箍特征值",
            "体积配箍率",
            "JGJ 3",
        ),
        inputs=(
            Param("seismic_grade", "Seismic grade of the wall.", kind="choice", choices=("one", "two", "three")),
            Param(
                "intensity_9",
                "yes: the site has intensity 9.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most places have less",
            ),
            positive("axial_ratio", "Axial force ratio of the wall under gravity (mechanical/R-5102).", "1", "μ_N"),
            *GEOMETRY,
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
            CONCRETE_GRADE,
            Param(
                "tie_steel",
                "Grade of the ties.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            positive("end_steel", "Vertical bars in the core of the end, if they are known.", "mm**2", "A_s", False),
        ),
        outputs=(
            Output("zone_length", "Length of the confined end along the wall.", "mm", "l_c"),
            Output("length_share", "Share of the wall length from the table.", "1", "k_c"),
            Output("tie_value", "Characteristic value of the ties in the core.", "1", "λ_v"),
            Output(
                "tie_volume", "Least volume of ties in the core, over the volume of the concrete.", "percent", "ρ_v"
            ),
            Output(
                "tie_volume_alone",
                "Part of it that the ties must bring alone, if anchored horizontal wall bars count for the rest.",
                "percent",
                "ρ_t",
            ),
            Output("outer_volume", "Least volume of ties in the rest of the length.", "percent", "ρ_o"),
            Output("core_area", "Area of the core with the vertical bars.", "mm**2", "A_c"),
            Output("least_steel", "Least vertical bars in the core.", "mm**2", "A_min"),
            Output("steel_by_ratio", "Bars from the ratio.", "mm**2", "A_r"),
            Output("steel_by_bars", "Bars from the least number and diameter.", "mm**2", "A_b"),
            Output("largest_spacing", "Largest spacing of the ties.", "mm", "s_max"),
            Output("utilization", "Least bars over the given bars. Only with end_steel.", "percent", "η"),
        ),
        formulas=(
            "l_c = max(k_c·h_w, l_min), l_min = max(b_w, 400 mm) for a straight end, b_f + 300 mm for the others",
            "straight end: k_c = 0.15 for low μ_N, 0.20 for high; grade one at intensity 9: 0.20 and 0.25; other ends 0.05 less",
            "high: μ_N > 0.3 for grade one, 0.2 at intensity 9, 0.4 for two and three",
            "λ_v = 0.12 for low μ_N, 0.20 for high; ρ_v = λ_v·f_c/f_yv, f_c at least that of C35",
            "ρ_o = ρ_v/2, ρ_t = 0.7·ρ_v",
            "A_c = b_w·max(b_w, l_c/2, 400 mm) for a straight end, b_f·h_f + 300 mm·b_w for an end column",
            "flange: A_c = b_f·(b_w + n·max(b_f, 300 mm)) + b_w·max(b_w, 300 mm), n = 2, at a corner n = 1",
            "A_min = max(A_r, A_b), A_r = 1.2, 1.0, 1.0 % of A_c, A_b = 8 d16, 6 d16, 6 d14 for grades one, two, three",
            "η = A_min/A_s",
        ),
        assumptions=("The ties hold the concrete at the end of the wall together while it is crushed and released.",),
        limitations=(
            SCOPE_WALL,
            "Strength may ask for more vertical bars (mechanical/R-5001).",
            "Legs of ties stand at most 300 mm apart, and at most two spacings of the vertical bars.",
            "A flange shorter than three times its thickness, or a column thinner than two walls, counts as a straight end for the length.",
        ),
        sources=(jgj3("7.2.15", "Confined ends of walls: table, core and bars."),),
        related=(
            "mechanical/R-5102",
            "mechanical/R-5104",
            "mechanical/R-5001",
            "mechanical/R-4306",
        ),
        formula=_formula,
    )
)

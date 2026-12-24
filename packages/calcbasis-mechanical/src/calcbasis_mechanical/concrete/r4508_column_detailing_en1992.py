"""mechanical/R-4508 — Smallest and largest bars and ties of a column (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    BAR_STRENGTH,
    COLUMN_SHAPE,
    SCOPE_EN,
    check_range,
    column_shape,
    en1992,
)

CALC_ID = "mechanical/R-4508"


def _formula(v, ctx):
    fy = v["yield_strength"]
    check_range("en1992", 30.0, fy, CALC_ID)
    area, _ = column_shape(v, CALC_ID)
    short = v["height"] if v["shape"] == "circular" else min(v["height"], v["width"])
    long = v["height"] if v["shape"] == "circular" else max(v["height"], v["width"])
    if long > 4.0 * short * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the longer side is more than 4 times the shorter one, so this is a wall.",
            hint="Use the rules for walls, see mechanical/R-5501.",
        )
    thin, thick = v["bar_diameter"], v["largest_bar"]
    if thick is None:
        thick = thin
    elif thick < thin:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: largest_bar must not be below bar_diameter.",
            hint="bar_diameter is the thinnest long bar.",
        )
    by_force = 0.10 * v["axial_force"] * 1e3 / (fy / 1.15)
    least = max(by_force, 0.002 * area)
    spacing = min(20.0 * thin, short, 400.0)
    result = {
        "minimum_steel": least,
        "steel_by_force": by_force,
        "maximum_steel": 0.04 * area,
        "maximum_steel_laps": 0.08 * area,
        "minimum_tie": max(6.0, thick / 4.0),
        "tie_spacing": spacing,
        "tie_spacing_ends": 0.6 * spacing,
        "dense_length": long,
    }
    if thin < 8.0 * (1.0 - 1e-9):
        ctx.warn("bars_too_thin", "The long bars must be at least 8 mm thick.")
    count = v["bars"]
    if count is not None:
        chosen = count * math.pi * thin**2 / 4.0 if v["steel_area"] is None else v["steel_area"]
        if count < 4:
            ctx.warn("too_few_bars", "A column needs a bar in each corner, and a round one at least 4 bars.")
    else:
        chosen = v["steel_area"]
    if chosen is not None:
        result.update({"chosen_steel": chosen, "steel_ratio": 100.0 * chosen / area})
        if chosen < least * (1.0 - 1e-9):
            ctx.warn("steel_below_minimum", "The long bars are below the smallest amount.")
        if chosen > 0.04 * area * (1.0 + 1e-9):
            ctx.warn("steel_above_maximum", "The long bars are above 4 % of the section, the most outside laps.")
    if v["tie_diameter"] is not None and v["tie_diameter"] < result["minimum_tie"] * (1.0 - 1e-9):
        ctx.warn("ties_too_thin", "The ties are thinner than the code allows.")
    if v["chosen_spacing"] is not None and v["chosen_spacing"] > spacing * (1.0 + 1e-9):
        ctx.warn("ties_too_far_apart", "The ties are farther apart than the code allows.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Smallest and largest bars and ties of a column (EN 1992-1-1)",
        version="1.0.0",
        summary="Limits for the long bars, the tie diameter and the tie spacing of a column, with a check of your bars, to EN 1992-1-1, 9.5.",
        keywords=(
            "minimum reinforcement",
            "maximum reinforcement",
            "column ties",
            "link spacing",
            "column detailing",
            "EN 1992",
            "Eurocode 2",
            "柱最小配筋",
            "箍筋间距",
            "箍筋直径",
            "欧标柱构造",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("axial_force", "Design axial force, positive in compression.", "kN", "N_Ed"),
            positive("bar_diameter", "Diameter of the thinnest long bar.", "mm", "φ"),
            BAR_STRENGTH,
            positive("largest_bar", "Diameter of the thickest long bar, if the bars differ.", "mm", "φ_max", False),
            Param(
                "bars",
                "Number of long bars, to check your choice.",
                whole=True,
                unit="1",
                symbol="n_b",
                required=False,
                hard_min=1,
            ),
            positive(
                "steel_area",
                "Area of all long bars, if they differ. It replaces the area from bars.",
                "mm**2",
                "A_in",
                False,
            ),
            positive("tie_diameter", "Diameter of your ties.", "mm", "φ_w", False),
            positive("chosen_spacing", "Spacing of your ties along the column.", "mm", "s", False),
        ),
        outputs=(
            Output("minimum_steel", "Smallest area of the long bars.", "mm**2", "A_min"),
            Output("steel_by_force", "Part of this rule that follows the axial force.", "mm**2", "A_N"),
            Output("maximum_steel", "Largest area outside laps.", "mm**2", "A_max"),
            Output("maximum_steel_laps", "Largest area at laps.", "mm**2", "A_lap"),
            Output("minimum_tie", "Smallest diameter of the ties.", "mm", "φ_min"),
            Output("tie_spacing", "Largest spacing of the ties.", "mm", "s_max"),
            Output("tie_spacing_ends", "Largest spacing near beams and slabs and at laps.", "mm", "s_end"),
            Output("dense_length", "Length above and below a beam or slab with the smaller spacing.", "mm", "l_d"),
            Output("chosen_steel", "Area of your bars.", "mm**2", "A_s"),
            Output("steel_ratio", "This area over the section.", "percent", "ρ"),
        ),
        formulas=(
            "A_min = max(A_N, 0.002·A_c), A_N = 0.10·N_Ed/f_yd, f_yd = f_yk/1.15",
            "A_max = 0.04·A_c, A_lap = 0.08·A_c",
            "φ_min = max(6 mm, φ_max/4)",
            "s_max = min(20·φ, b, 400 mm), b is the shorter side or the diameter",
            "s_end = 0.6·s_max",
            "l_d is the longer side of the section",
            "A_s = n_b·π·φ²/4, or A_in, ρ = A_s/A_c",
        ),
        assumptions=("The ties are anchored and close around the long bars.",),
        limitations=(
            SCOPE_EN,
            "At laps the smaller spacing counts if the long bars are thicker than 14 mm, with at least 3 ties in the lap.",
            "Each corner bar needs a tie, and no pressed bar may be more than 150 mm from a bar that is held by a tie.",
            "For columns against earthquakes see mechanical/R-4509.",
            "Ties from welded mesh may be 5 mm thick.",
        ),
        sources=(
            en1992("9.5.2", "Long bars."),
            en1992("9.5.3", "Ties."),
        ),
        related=(
            "mechanical/R-4506",
            "mechanical/R-4509",
            "mechanical/R-4005",
        ),
        formula=_formula,
    )
)

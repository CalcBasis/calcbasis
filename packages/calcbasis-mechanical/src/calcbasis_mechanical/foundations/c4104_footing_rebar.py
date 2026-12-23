"""mechanical/C-4104 — reinforcement of a footing slab in one direction (GB 50007, 8.2.12 and 8.2.13)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import (
    EFFECTIVE_DEPTH,
    SCOPE,
    SECTION,
    YIELD,
    equivalent_width,
    gb50007,
    gb55003,
    positive,
)

CALC_ID = "mechanical/C-4104"


def _formula(v, ctx):
    h0, h, across = v["effective_depth"], v["height"], v["spread_side"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="effective_depth is the height less cover and half a bar.",
        )
    if (v["bar_diameter"] is None) != (v["bar_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give bar_diameter and bar_spacing together.",
            hint="Leave both out to get only the area of steel that is needed.",
        )
    width = equivalent_width(v, across, CALC_ID)
    by_moment = v["moment"] * 1e6 / (0.9 * v["steel_strength"] * h0)
    least = 0.0015 * width * 1000.0 * h
    needed = max(by_moment, least)
    if by_moment < least:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement of 0.15 % decides, not the moment.")
    result = {
        "required_steel": needed,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "steel_per_metre": needed / across,
        "equivalent_width": width,
    }
    if v["bar_side"] is not None:
        ratio = across / v["bar_side"]
        result["side_ratio"] = ratio
        if 2.0 <= ratio <= 3.0:
            share = 1.0 - ratio / 6.0
            result["band_share"] = share
            result["band_steel"] = share * needed
            result["band_width"] = v["bar_side"]
            ctx.warn(
                "middle_band",
                f"These bars run the short way: put {share:.3g} of the steel into the middle {v['bar_side']:g} m.",
            )
        elif ratio > 3.0:
            ctx.warn("long_footing", "The base is more than three times as long as wide; 8.2.13 does not cover this.")
    if v["bar_diameter"] is not None:
        dia, spacing = v["bar_diameter"], v["bar_spacing"]
        given = math.pi * dia**2 / 4.0 * 1000.0 * across / spacing
        result["provided_steel"] = given
        result["utilization"] = 100.0 * needed / given
        if needed > given * (1.0 + 1e-9):
            ctx.warn("too_little_steel", f"The bars give {given:.4g} mm² and {needed:.4g} mm² are needed.")
        if dia < 10.0 or not 100.0 <= spacing <= 200.0:
            ctx.warn("bar_rules", "The code asks for bars of at least 10 mm at a spacing of 100 to 200 mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement of a footing slab (GB 50007)",
        version="1.0.0",
        summary=(
            "Steel for the moment of a footing in one direction, the smallest steel of 0.15 % for stepped and sloped sections, "
            "the band of closer bars in long footings and a check of chosen bars, to GB 50007-2011, 8.2.12 and 8.2.13."
        ),
        keywords=(
            "footing reinforcement",
            "footing rebar",
            "minimum steel footing",
            "short direction bars",
            "基础底板配筋",
            "最小配筋率",
            "独立基础配筋",
            "短向钢筋",
            "GB 50007",
        ),
        inputs=(
            positive("moment", "Design moment at the section, for the whole side.", "kN*m", "M"),
            YIELD,
            EFFECTIVE_DEPTH,
            positive("height", "Height of the footing at the section.", "mm", "h"),
            positive("spread_side", "Side of the base over which these bars are spread.", "m", "l"),
            *SECTION,
            positive(
                "bar_side", "Side of the base along these bars, to check the band in the middle.", "m", "b", False
            ),
            positive("bar_diameter", "Diameter of the chosen bars.", "mm", "d_s", False),
            positive("bar_spacing", "Spacing of the chosen bars.", "mm", "s", False),
        ),
        outputs=(
            Output("required_steel", "Steel area that is needed on the whole side.", "mm**2", "A_s"),
            Output("steel_by_moment", "Steel for the moment.", "mm**2", "A_s1"),
            Output("minimum_steel", "Smallest steel, 0.15 % of the section.", "mm**2", "A_smin"),
            Output("steel_per_metre", "Needed steel per metre, spread evenly.", "mm**2/m", "a_s"),
            Output("equivalent_width", "Width of the equal rectangle.", "m", "b_e"),
            Output("side_ratio", "Spread side over bar side.", "1", "ω"),
            Output("band_share", "Share of the steel in the middle band.", "1", "λ"),
            Output("band_steel", "Steel in the middle band.", "mm**2", "A_sb"),
            Output("band_width", "Width of the middle band.", "m", "b_b"),
            Output("provided_steel", "Steel of the chosen bars.", "mm**2", "A_sp"),
            Output("utilization", "Needed over chosen steel.", "percent", "η"),
        ),
        formulas=(
            "A_s1 = M/(0.9·f_y·h_0), A_smin = 0.0015·b_e·h, A_s = max(A_s1, A_smin), a_s = A_s/l",
            "stepped: b_e = [l·(h_0 − h_1) + b_2·h_1]/h_0",
            "sloped: b_e = l·[1 − 0.5·(h_1/h_0)·(1 − b_2/l)]",
            "ω = l/b, 2 ≤ ω ≤ 3: λ = 1 − ω/6, A_sb = λ·A_s in the middle width b_b = b",
            "A_sp = (π·d_s²/4)·l/s, η = A_s/A_sp",
        ),
        assumptions=(
            "The smallest steel refers to the full height h with the width of the equal rectangle.",
            "The bars outside the middle band share the rest evenly.",
        ),
        limitations=(
            SCOPE,
            "One direction for each call; the moments come from mechanical/C-4103.",
            "For a stepped footing, take the larger steel from the column face and the steps.",
        ),
        sources=(
            gb50007(
                "8.2.12, expression (8.2.12), with the commentary of 8.2.11", "Steel for the moment and smallest steel."
            ),
            gb50007("8.2.13, expression (8.2.13)", "Middle band for the short bars."),
            gb50007("Appendix U and 8.2.1", "Equal rectangle; smallest bar and spacing."),
            gb55003("6.2.4", "The smallest steel of 0.15 % is mandatory."),
        ),
        related=("mechanical/C-4103", "mechanical/C-4106", "mechanical/C-4005"),
        formula=_formula,
    )
)

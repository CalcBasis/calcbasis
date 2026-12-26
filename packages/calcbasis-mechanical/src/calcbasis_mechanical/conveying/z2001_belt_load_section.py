"""mechanical/Z-2001 — cross section of the load on a flat or troughed belt."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import (
    BELT_WIDTH,
    CENTRE_ROLL,
    IDLER_LENGTHS,
    IDLER_SET,
    SECTION,
    SURCHARGE,
    TROUGH,
    belt_code,
    section_of,
)

CALC_ID = "mechanical/Z-2001"


def _formula(v, ctx):
    width, (lower, upper, surface, depth) = section_of(CALC_ID, v, ctx)
    return {
        "area": lower + upper,
        "lower_area": lower,
        "upper_area": upper,
        "used_width": width,
        "surface_width": surface,
        "load_depth": depth,
        "edge_margin": (v["belt_width"] - width) / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross section of the load on a flat or troughed belt",
        version="1.0.0",
        summary="Largest cross section of bulk material on a belt over three equal or unequal rollers, two rollers or a flat belt, with the loaded width and the depth of the load.",
        keywords=(
            "belt conveyor cross sectional area",
            "troughed belt load area",
            "surcharge angle",
            "trough angle",
            "edge distance",
            "输送带横截面积",
            "物料断面积",
            "槽角",
            "动堆积角",
            "带边余量",
        ),
        inputs=(
            BELT_WIDTH,
            IDLER_SET,
            TROUGH,
            SURCHARGE,
            CENTRE_ROLL,
        ),
        outputs=(
            Output("area", "Cross section of the load.", "m**2", "A"),
            Output("lower_area", "Part below the line between the edges.", "m**2", "S_2"),
            Output("upper_area", "Heaped part above it.", "m**2", "S_1"),
            Output("used_width", "Width of belt covered with material.", "mm", "b"),
            Output("surface_width", "Width of the load, measured level.", "mm", "c"),
            Output("load_depth", "Depth of the load in the middle.", "mm", "h"),
            Output("edge_margin", "Free belt at each edge.", "mm", "e"),
        ),
        formulas=(
            "b = 0.9·B − 0.05 m for B ≤ 2 m, else b = B − 0.25 m",
            "w = (b − l_3)/2, S_2 = w·sin λ·(l_3 + w·cos λ)",
            "c = l_3 + 2·w·cos λ, S_1 = c²·(2ψ − sin 2ψ)/(8·sin²ψ)",
            "A = S_1 + S_2, h = w·sin λ + (c/2)·tan(ψ/2)",
        ),
        assumptions=(
            "The heap has the shape of a segment of a circle that meets the belt edge line at the surcharge angle.",
            "The belt follows the rollers; l_3 = 0 for two rollers and l_3 = b for a flat belt.",
        ),
        limitations=(
            "This is the most a belt holds on a level run. A real belt runs with less: see mechanical/Z-2006.",
            "The tables of the code differ from this geometry by up to 1 % for three rollers and widths up to 2 m, apart from a few misprinted values.",
        ),
        sources=(
            SECTION,
            belt_code(
                "Clause 8.4.3, equations 2 and 3, figures 2 to 4",
                "Read for the loaded width and the shape of the section; tables 7 and 8 serve as verification cases.",
            ),
            IDLER_LENGTHS,
        ),
        related=(
            "mechanical/Z-2006",
            "mechanical/Z-2007",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)

"""mechanical/R-6103 — Hidden beam in a flat slab for earthquakes (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-6103"


def _formula(v, ctx):
    c, h = v["column_width"], v["thickness"]
    most = c + 3.0 * h
    width = v["beam_width"] if v["beam_width"] is not None else most
    if width < c:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: beam_width is below column_width.",
            hint="The hidden beam is at least as wide as the column.",
        )
    if width > most * (1.0 + 1e-9):
        ctx.warn("too_wide", "The hidden beam reaches more than 1.5 slab thicknesses beyond the column.")
    top = 0.5 * v["strip_top_steel"]
    inner = max(width - 2.0 * v["cover"], 0.0)
    given = v["top_steel"] if v["top_steel"] is not None else top
    result = {
        "largest_width": most,
        "least_top_steel": top,
        "least_bottom_steel": 0.5 * given,
        "dense_zone": 3.0 * h,
        "dense_spacing": 100.0,
        "spacing": 0.75 * h,
        "dense_legs": float(max(math.ceil(inner / 250.0 * (1.0 - 1e-9)) + 1, 2)),
        "legs": float(max(math.ceil(inner / (2.0 * h) * (1.0 - 1e-9)) + 1, 2)),
        "stirrup_diameter": 8.0,
    }
    if v["top_steel"] is not None:
        result["utilization"] = 100.0 * top / v["top_steel"]
        if v["top_steel"] < top * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The hidden beam holds less than half of the top bars of the column strip.")
    if v["bottom_steel"] is not None:
        result["bottom_utilization"] = 100.0 * 0.5 * given / v["bottom_steel"]
        if v["bottom_steel"] < 0.5 * given * (1.0 - 1e-9):
            ctx.warn("too_little_bottom_steel", "The bottom bars should be at least half of the top bars.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hidden beam in a flat slab for earthquakes (GB/T 50010)",
        version="1.0.0",
        summary="Width, bars and stirrups of the hidden beam in the column strip of a flat slab without column heads, to GB/T 50010, 11.9.5.",
        keywords=(
            "hidden beam",
            "flat slab",
            "column strip",
            "stirrups",
            "earthquake",
            "GB 50010",
            "暗梁",
            "柱上板带",
            "板柱结构",
            "无柱帽",
            "加密区",
        ),
        inputs=(
            positive("column_width", "Width of the column across the hidden beam.", "mm", "b_c"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("strip_top_steel", "Area of all top bars of the column strip at the support.", "mm**2", "A_cs"),
            positive("beam_width", "Chosen width of the hidden beam. Left out: the largest one.", "mm", "b_h", False),
            positive("top_steel", "Top bars within the hidden beam, for a check.", "mm**2", "A_t", False),
            positive("bottom_steel", "Bottom bars within the hidden beam, for a check.", "mm**2", "A_b", False),
            Param(
                "cover",
                "Distance from the side of the hidden beam to the centre of the outer stirrup legs.",
                unit="mm",
                symbol="c",
                default=30.0,
                default_reason="a usual value",
                hard_min=0.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("largest_width", "Largest width of the hidden beam.", "mm", "b_max"),
            Output("least_top_steel", "Least top bars within it at the support.", "mm**2", "A_tmin"),
            Output("utilization", "Least top bars over the given ones.", "percent", "η"),
            Output("least_bottom_steel", "Least bottom bars within it.", "mm**2", "A_bmin"),
            Output("bottom_utilization", "Least bottom bars over the given ones.", "percent", "η_b"),
            Output("dense_zone", "Length of the zone with dense stirrups from the face of the column.", "mm", "l_d"),
            Output("dense_spacing", "Largest spacing of the stirrups there.", "mm", "s_d"),
            Output("dense_legs", "Least number of stirrup legs there.", "1", "n_d"),
            Output("spacing", "Largest spacing of the stirrups elsewhere.", "mm", "s"),
            Output("legs", "Least number of stirrup legs elsewhere.", "1", "n"),
            Output("stirrup_diameter", "Least diameter of the stirrups.", "mm", "d_min"),
        ),
        formulas=(
            "b_max = b_c + 2·1.5·h",
            "A_tmin = A_cs/2, η = A_tmin/A_t",
            "A_bmin = A_t/2, η_b = A_bmin/A_b",
            "l_d = 3·h, s_d = 100 mm",
            "n_d = (b_h − 2·c)/250 mm + 1, rounded up",
            "s = 3·h/4, n = (b_h − 2·c)/(2·h) + 1, rounded up",
            "d_min = 8 mm",
        ),
        assumptions=(
            "The hidden beam ties the slab to the column when the earthquake changes the sign of the moment.",
        ),
        limitations=(
            SCOPE,
            "For flat slabs without column heads that must resist earthquakes.",
            "The slab stays a flat slab. The hidden beam must not count as a beam that carries the slab at its edge.",
            "The bottom bars through the column must also hold the slab after punching, see R-3311.",
        ),
        sources=(
            gb50010("11.9.5", "Hidden beams in flat slabs."),
            gb50011("6.6.4", "The same rules for buildings with walls."),
        ),
        related=(
            "mechanical/R-3311",
            "mechanical/R-6101",
            "mechanical/R-6102",
        ),
        formula=_formula,
    )
)

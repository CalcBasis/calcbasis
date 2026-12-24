"""mechanical/R-3210 — Deflection of a flat slab by crossing strips."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_EN,
    en1992,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3210"


def _sag(load, across, span, width, inertia, ends, middle):
    """Sag of a strip in mm times the modulus, from its two moments in the middle of the span.

    load over the whole panel, ends and middle: share of this strip of the total moment.
    """
    total = load / 1000.0 * across * span**2 / 8.0
    return span**2 / (48.0 * inertia * width) * (5.0 * (middle + ends) - 6.0 * ends) * total


def _formula(v, ctx):
    spans = v["span_x"] * 1000.0, v["span_y"] * 1000.0
    strip = 0.5 * min(spans)
    inertia = v["thickness"] ** 3 / 12.0
    soft = v["modulus"] * 1000.0 / (1.0 + v["creep"])
    ends, middle = v["support_share"] / 100.0, 1.0 - v["support_share"] / 100.0
    sags = []
    for span, across in (spans, spans[::-1]):
        for width, top, low, cracked in (
            (strip, v["column_strip_support"] / 100.0, v["column_strip_span"] / 100.0, v["column_strip_stiffness"]),
            (
                across - strip,
                1.0 - v["column_strip_support"] / 100.0,
                1.0 - v["column_strip_span"] / 100.0,
                v["middle_strip_stiffness"],
            ),
        ):
            sags.append(
                _sag(v["load"], across, span, width, inertia * cracked / 100.0, ends * top, middle * low) / soft
            )
    first, second = sags[0] + sags[3], sags[2] + sags[1]
    centre = (first + second) / 2.0
    result = {
        "column_strip_x": sags[0],
        "middle_strip_x": sags[1],
        "column_strip_y": sags[2],
        "middle_strip_y": sags[3],
        "centre_deflection": centre,
        "diagonal_ratio": math.hypot(*spans) / centre,
        "strip_width": strip,
    }
    if min(sags) <= 0.0:
        ctx.warn("strip_moves_up", "One strip moves up with these shares. Check the shares of the moments.")
    if max(first, second) > 1.25 * min(first, second):
        ctx.warn(
            "two_ways_differ",
            "The two ways to the middle of the panel differ by more than 25 %. The shares of the moments do not fit this panel well.",
        )
    if v["limit_ratio"] is not None:
        result["limit"] = max(spans) / v["limit_ratio"]
        result["utilization"] = 100.0 * centre / result["limit"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("over_limit", "The deflection is above the limit. Use a thicker slab or less load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a flat slab by crossing strips",
        version="1.0.0",
        summary="Deflection in the middle of a panel of a flat slab on columns: the sag of the column strip in one direction and of the middle strip across it, with cracking and creep.",
        keywords=(
            "flat slab",
            "flat plate",
            "deflection",
            "crossing strips",
            "equivalent frame",
            "column strip",
            "middle strip",
            "sag",
            "EN 1992-1-1",
            "无梁楼板",
            "板柱",
            "挠度",
            "柱上板带",
            "跨中板带",
            "交叉板带",
        ),
        inputs=(
            positive("span_x", "Distance of the columns in direction x.", "m", "l_x"),
            positive("span_y", "Distance of the columns in direction y.", "m", "l_y"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("load", "Load on the slab for this check, with its own weight.", "kPa", "q"),
            positive("modulus", "Elastic modulus of the concrete.", "GPa", "E_c"),
            not_negative("creep", "Creep coefficient. 0 for the first moment (mechanical/R-1101).", "1", "φ"),
            Param(
                "support_share",
                "Share of the total moment that acts over the columns. 66.7 % for an inner panel with equal spans.",
                unit="percent",
                symbol="m_s",
                default=66.66666666666667,
                default_reason="a panel that is held at both ends",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "column_strip_support",
                "Part of the column strip in the moment over the columns.",
                unit="percent",
                symbol="s_1",
                default=75.0,
                default_reason="Table I.1 gives 60 to 80 %",
                hard_min=60.0,
                hard_max=80.0,
            ),
            Param(
                "column_strip_span",
                "Part of the column strip in the moment in the span.",
                unit="percent",
                symbol="s_2",
                default=60.0,
                default_reason="Table I.1 gives 50 to 70 %",
                hard_min=50.0,
                hard_max=70.0,
            ),
            Param(
                "column_strip_stiffness",
                "Stiffness of the column strip with its cracks over the stiffness without cracks.",
                unit="percent",
                symbol="k_c",
                default=100.0,
                default_reason="no cracks",
                hard_min=5.0,
                hard_max=100.0,
            ),
            Param(
                "middle_strip_stiffness",
                "The same for the middle strip.",
                unit="percent",
                symbol="k_m",
                default=100.0,
                default_reason="no cracks",
                hard_min=5.0,
                hard_max=100.0,
            ),
            Param(
                "limit_ratio",
                "Allowed deflection as span over this number, such as 250. The longer span counts.",
                unit="1",
                symbol="n",
                required=False,
                hard_min=50.0,
                hard_max=2000.0,
            ),
        ),
        outputs=(
            Output("column_strip_x", "Sag of the column strip along x.", "mm", "δ_cx"),
            Output(
                "middle_strip_x",
                "Sag of the middle strip along x, measured from the column strips across it.",
                "mm",
                "δ_mx",
            ),
            Output("column_strip_y", "Sag of the column strip along y.", "mm", "δ_cy"),
            Output(
                "middle_strip_y",
                "Sag of the middle strip along y, measured from the column strips across it.",
                "mm",
                "δ_my",
            ),
            Output("centre_deflection", "Deflection in the middle of the panel against the columns.", "mm", "δ"),
            Output("diagonal_ratio", "Diagonal of the panel over this deflection.", "1", "l_d/δ"),
            Output("strip_width", "Width of the column strip.", "mm", "b_c"),
            Output("limit", "Allowed deflection.", "mm", "δ_lim"),
            Output("utilization", "Needed strength over the design strength.", "percent", "η"),
        ),
        formulas=(
            "b_c = 0.5·min(l_x, l_y), b_m = l_across − b_c",
            "M_0 = q·l_across·l²/8",
            "M_s = s·m_s·M_0, M_f = s·(1 − m_s)·M_0 for each strip",
            "E = E_c/(1 + φ), I = k·b·h³/12",
            "δ_strip = l²·(5·(M_f + M_s) − 6·M_s)/(48·E·I)",
            "δ = [(δ_cx + δ_my) + (δ_cy + δ_mx)]/2",
        ),
        assumptions=(
            "Each strip is a beam under an even load with the same moment at both ends.",
            "The middle of the panel is reached in two ways: along x and then along y, or the other way round. The page takes the mean.",
            "The shares of the strips follow EN 1992-1-1, Table I.1.",
        ),
        limitations=(
            SCOPE_EN,
            "This is a simple method. It suits panels with even loads and spans that do not differ much. For other panels use a finite element model with cracked sections.",
            "An edge or corner panel sags more, because one end turns. Lower support_share for it.",
            "Shrinkage is not included. Take the stiffness of a cracked strip from the page for beams.",
            "The drop panels and the size of the columns are left out, which is on the safe side.",
        ),
        sources=(
            en1992("I.1.2 and Table I.1", "Strips and shares of the moments."),
            statics,
        ),
        related=(
            "mechanical/R-3304",
            "mechanical/R-2513",
            "mechanical/R-1101",
        ),
        formula=_formula,
    )
)

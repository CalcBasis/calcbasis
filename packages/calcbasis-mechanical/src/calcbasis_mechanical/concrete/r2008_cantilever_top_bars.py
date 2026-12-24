"""mechanical/R-2008 — Top bars of a cantilever beam: where they may bend down (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    least_ratio,
    limit_depth,
    stress_block,
)

CALC_ID = "mechanical/R-2008"


def _formula(v, ctx):
    b, h, h0, reach = v["width"], v["height"], v["effective_depth"], v["length"] * 1000.0
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    count, bent, d = round(v["bar_count"]), round(v["bent_bars"]), v["bar_diameter"]
    if count - bent < 2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at least 2 top bars must run to the end of the cantilever.",
            hint="Bend down fewer bars or use more bars.",
        )
    line, tip = v["line_load"], v["point_load"] * 1000.0
    if line <= 0.0 and tip <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give line_load, point_load or both.",
            hint="Without a load no top bars are needed.",
        )
    fy = STEEL[v["steel"]][1]
    stress = stress_block(v["concrete"])[0] * CONCRETE[v["concrete"]][0]
    most = limit_depth(v["concrete"], v["steel"]) * h0

    def strength(bars):
        x = min(fy * bars * math.pi * d * d / 4.0 / (stress * b), most)
        return stress * b * x * (h0 - x / 2.0)

    moment = line * reach**2 / 2.0 + tip * reach
    full = strength(count)
    area = math.pi * d * d / 4.0
    result = {
        "moment": moment / 1e6,
        "moment_strength": full / 1e6,
        "utilization": 100.0 * moment / full,
        "steel_area": count * area,
        "end_hook": 12.0 * d,
    }
    if moment > full * (1.0 + 1e-9):
        ctx.warn("overloaded", "The moment at the support is above the strength. Use more or thicker bars.")
    if fy * count * area > stress * b * most * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel", "The concrete crushes before all top bars yield. The bars above the limit do not count."
        )
    if count * area < least_ratio(v["concrete"], v["steel"]) * b * h * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The top bars are below the smallest steel ratio of a beam (Table 8.5.1).")
    if bent:
        left = strength(count - bent)
        rest = (math.sqrt(tip * tip + 2.0 * line * left) - tip) / line if line > 0.0 else left / tip
        free = max(reach - rest, 0.0)
        slope = math.tan(math.radians(v["bend_angle"]))
        start = max(h0 / 2.0, free - (h / 2.0 - (h - h0)) / slope)
        foot = start + (h - 2.0 * (h - h0)) / slope
        result.update(
            {
                "strength_left": left / 1e6,
                "not_needed_at": free,
                "bend_start": start,
                "bend_foot": foot,
                "foot_length": 10.0 * d,
            }
        )
        if foot + 10.0 * d > reach:
            ctx.warn(
                "no_room", "The bent bars do not fit before the end of the cantilever. Run them to the end instead."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Top bars of a cantilever beam: where they may bend down (GB/T 50010)",
        version="1.0.0",
        summary="Bending strength at the support of a concrete cantilever, how many top bars may bend down and where, and the hooks and end lengths, to GB/T 50010, 9.2.4, 9.2.7 and 9.2.8.",
        keywords=(
            "cantilever beam",
            "top bars",
            "bent-down bars",
            "anchorage",
            "hook",
            "GB 50010",
            "悬臂梁",
            "上部钢筋",
            "钢筋弯下",
            "弯折长度",
            "梁端锚固",
        ),
        inputs=(
            positive("length", "Length of the cantilever from the face of the support.", "m", "L"),
            zero(
                "line_load", "Design load along the beam, own weight included.", "kN/m", "q", "no load along the beam"
            ),
            zero("point_load", "Design load at the free end.", "kN", "P", "no load at the end"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Distance from the bottom to the centre of the top bars.", "mm", "h_0"),
            CONCRETE_GRADE,
            BARS,
            Param("bar_count", "Number of all top bars at the support.", whole=True, unit="1", symbol="n", hard_min=2),
            positive("bar_diameter", "Diameter of the top bars.", "mm", "d"),
            Param(
                "bent_bars",
                "Number of top bars that bend down in one row. Not the corner bars.",
                whole=True,
                unit="1",
                symbol="n_b",
                hard_min=0,
                default=0,
                default_reason="all bars run to the end",
            ),
            Param(
                "bend_angle",
                "Angle between the bent bars and the beam. The code names 45° and 60°.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="usual angle",
                hard_min=45.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength at the support.", "kN*m", "M_u"),
            Output("moment", "Moment at the support.", "kN*m", "M"),
            Output("utilization", "Moment over the strength.", "percent", "η"),
            Output("bend_start", "Distance from the support at which the bent bars may leave the top.", "mm", "x_1"),
            Output("not_needed_at", "Distance from the support from which the straight bars are enough.", "mm", "x_c"),
            Output("bend_foot", "Distance from the support at which the bent bars reach the bottom.", "mm", "x_2"),
            Output("foot_length", "Length of the bent bars along the bottom after the bend.", "mm", "l_f"),
            Output("end_hook", "Length of the hook down at the free end.", "mm", "l_h"),
            Output("strength_left", "Bending strength of the straight bars alone.", "kN*m", "M_1"),
            Output("steel_area", "Area of all top bars.", "mm**2", "A_s"),
        ),
        formulas=(
            "M = q·L²/2 + P·L",
            "M_u = α_1·f_c·b·x·(h_0 − x/2), x = f_y·n·(π·d²/4)/(α_1·f_c·b) ≤ ξ_b·h_0",
            "M_1: the same with n − n_b bars",
            "q·(L − x_c)²/2 + P·(L − x_c) = M_1",
            "x_1 = max(h_0/2, x_c − (h_0 − h/2)/tan(α))",
            "x_2 = x_1 + (2·h_0 − h)/tan(α)",
            "l_h = 12·d, l_f = 10·d",
            "η = M/M_u",
        ),
        assumptions=(
            "The top bars are used up at the face of the support.",
            "The bent bars cross the middle of the beam height where the straight bars alone are enough, or farther out.",
        ),
        limitations=(
            SCOPE,
            "For one row of bent bars. At least two bars, the corner bars, run to the free end.",
            "Shear needs its own check, for example with R-2102 or R-2103.",
            "The anchorage of the top bars behind the support comes from C-1411.",
        ),
        sources=(
            gb50010("9.2.4", "Top bars of cantilever beams."),
            gb50010("9.2.7 and 9.2.8", "Bends: angle, end length and place."),
            gb50010("6.2.10", "Bending strength."),
        ),
        related=(
            "mechanical/R-2105",
            "mechanical/R-2002",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)

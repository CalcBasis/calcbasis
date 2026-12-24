"""mechanical/R-3005 — Least steel and bar spacing of a slab (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import BAR_STRENGTH, CYLINDER, SCOPE_EN, check_range, en1992, en_mean_tension

CALC_ID = "mechanical/R-3005"


def _formula(v, ctx):
    f, fy, h, d = v["concrete_strength"], v["yield_strength"], v["thickness"], v["effective_depth"]
    check_range("en1992", f, fy, CALC_ID)
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below thickness.",
            hint="Take off the cover and half a bar.",
        )
    least = max(0.26 * en_mean_tension(f) / fy, 0.0013) * 1000.0 * d
    most = 0.04 * 1000.0 * h
    by_moment = v["steel_by_moment"]
    needed = max(by_moment, least)
    peak = v["peak_zone"] == "yes"
    limit = min(2.0 * h, 250.0) if peak else min(3.0 * h, 400.0)
    cross_limit = min(3.0 * h, 400.0) if peak else min(3.5 * h, 450.0)
    bar = math.pi * v["bar_diameter"] ** 2 / 4.0
    small = math.pi * v["cross_diameter"] ** 2 / 4.0
    best = min(1000.0 * bar / needed, limit)
    real = v["spacing"] if v["spacing"] is not None else best
    main = 1000.0 * bar / real
    cross = 0.2 * main
    result = {
        "steel_needed": needed,
        "least_steel": least,
        "most_steel": most,
        "largest_spacing": best,
        "spacing_limit": limit,
        "steel": main,
        "cross_steel": cross,
        "cross_spacing": min(1000.0 * small / cross, cross_limit),
        "support_steel": 0.5 * by_moment,
        "edge_steel": max(0.15 * by_moment, least),
        "inner_edge_steel": max(0.25 * by_moment, least),
    }
    if v["span"] is not None:
        result["edge_length"] = 0.2 * v["span"]
    if real > limit * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The main bars may stand at most {limit:.4g} mm apart.")
    elif main < needed * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The slab needs {needed:.4g} mm² of main bars per metre.")
    if main > most * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "The main steel is above 4 % of the concrete. Away from laps this is not allowed.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least steel and bar spacing of a slab (EN 1992-1-1)",
        version="1.0.0",
        summary="Smallest and largest main steel of a solid slab per metre, cross bars, largest bar spacings and top steel at edges that are partly held, to EN 1992-1-1, 9.3.1.",
        keywords=(
            "slab reinforcement",
            "minimum reinforcement",
            "maximum bar spacing",
            "secondary reinforcement",
            "partial fixity",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标板配筋",
            "最小配筋",
            "分布钢筋",
            "钢筋间距",
        ),
        inputs=(
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Distance from the compressed face to the centre of the main bars.", "mm", "d"),
            CYLINDER,
            BAR_STRENGTH,
            positive(
                "steel_by_moment", "Main steel that the largest moment of the span needs, per metre.", "mm**2/m", "a_m"
            ),
            positive("bar_diameter", "Diameter of the main bars.", "mm", "φ"),
            positive("spacing", "Spacing of the main bars, if you know it.", "mm", "s", False),
            Param(
                "cross_diameter",
                "Diameter of the cross bars.",
                unit="mm",
                symbol="φ_c",
                default=8.0,
                default_reason="a usual size",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "peak_zone",
                "yes: the zone of the largest moment, or one with point loads. The bars must stand closer there.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the rest of the slab",
            ),
            positive("span", "Length of the span, for the length of the top bars.", "m", "l", False),
        ),
        outputs=(
            Output("steel_needed", "Main steel that is needed.", "mm**2/m", "a_n"),
            Output("least_steel", "Smallest main steel.", "mm**2/m", "a_min"),
            Output("most_steel", "Largest main steel away from laps.", "mm**2/m", "a_max"),
            Output("largest_spacing", "Largest spacing of the main bars that fits steel and rules.", "mm", "s_n"),
            Output("spacing_limit", "Largest spacing by the rule alone.", "mm", "s_max"),
            Output("steel", "Main steel at the spacing that is used.", "mm**2/m", "a_s"),
            Output("cross_steel", "Cross bars of a one-way slab.", "mm**2/m", "a_c"),
            Output("cross_spacing", "Largest spacing of the cross bars.", "mm", "s_c"),
            Output("support_steel", "Bottom steel that must reach the support of a simple slab.", "mm**2/m", "a_su"),
            Output("edge_steel", "Top steel at an end support that holds the slab a little.", "mm**2/m", "a_e"),
            Output("inner_edge_steel", "The same at an inner support.", "mm**2/m", "a_i"),
            Output("edge_length", "Length of this top steel from the face of the support.", "m", "l_e"),
        ),
        formulas=(
            "a_min = max(0.26·f_ctm/f_yk, 0.0013)·d",
            "a_max = 0.04·h",
            "a_n = max(a_m, a_min), a_s = π·φ²/4/s",
            "s_max = min(3·h, 400 mm), in peak zones min(2·h, 250 mm)",
            "s_n = min(π·φ²/4/a_n, s_max)",
            "a_c = 0.2·a_s, s_c = min(π·φ_c²/4/a_c, 3.5·h, 450 mm), in peak zones 3·h and 400 mm",
            "a_su = 0.5·a_m",
            "a_e = max(0.15·a_m, a_min), a_i = max(0.25·a_m, a_min), l_e = 0.2·l",
        ),
        assumptions=(
            "The slab carries its load one way. In a two-way slab both directions are main directions.",
            "Steel and moment are taken as proportional, so 15 % and 25 % of the moment become the same shares of the steel. This is on the safe side.",
        ),
        limitations=(
            SCOPE_EN,
            "The spacings and steel shares are the recommended values. A National Annex may change them.",
            "Where a brittle failure does little harm, the standard also allows 1.2 times the steel of the moment as the smallest steel.",
            "Crack widths may ask for closer bars (mechanical/R-2510).",
            "Corners that cannot lift need extra bars. The standard gives no amount.",
        ),
        sources=(en1992("9.3.1.1, 9.3.1.2, 9.2.1.1", "Steel limits, spacings and top steel."),),
        related=(
            "mechanical/R-2506",
            "mechanical/R-2510",
            "mechanical/R-3002",
        ),
        formula=_formula,
    )
)

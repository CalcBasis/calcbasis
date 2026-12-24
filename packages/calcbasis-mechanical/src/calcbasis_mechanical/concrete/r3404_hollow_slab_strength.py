"""mechanical/R-3404 — Bending and shear strength of a hollow slab (JGJ/T 268)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
    least_ratio,
    limit_depth,
    stress_block,
)
from ._voided import SCOPE_VOIDED, jgj268, tube_unit

CALC_ID = "mechanical/R-3404"


def _formula(v, ctx):
    h, tube, rib = v["thickness"], v["tube_diameter"], v["rib"]
    width, _, _, _ = tube_unit(CALC_ID, h, tube, rib)
    grade, steel = v["concrete"], v["steel"]
    ft = CONCRETE[grade][1]
    flange = (h - tube) / 2.0
    h0 = h - v["bar_centre"]
    if v["bar_centre"] >= flange + tube / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars lie above the middle of the slab.",
            hint="bar_centre is measured from the face under tension.",
        )
    alpha1, _ = stress_block(grade)
    fc = alpha1 * CONCRETE[grade][0]
    fy = STEEL[steel][1]
    limit = min(flange, limit_depth(grade, steel) * h0)
    depth = fy * v["bars"] / (fc * 1000.0)
    if depth > limit * (1.0 + 1e-9):
        ctx.warn(
            "flange_too_thin",
            "The compressed concrete reaches into the tubes. The strength is taken with the flange alone.",
        )
    used = min(depth, limit)
    moment = fc * 1000.0 * used * (h0 - used / 2.0) / 1e6
    along = v["direction"] == "along"
    result = {"moment_strength": moment, "compression_depth": depth, "flange": flange, "effective_depth": h0}
    if along:
        shear = 0.7 * ft * rib * h0 / width
    else:
        beta = (h + tube) / (2.0 * width)
        by_flanges, by_rib = 0.5 * ft * (h - tube), 0.5 * beta * ft * rib
        shear = min(by_flanges, by_rib)
        result.update({"flange_shear": by_flanges, "rib_shear": by_rib, "across_factor": beta})
    result["shear_strength"] = shear
    least = least_ratio(grade, steel) * 1000.0 * h
    result["least_bars"] = least
    if v["bars"] < least * (1.0 - 1e-9):
        ctx.warn("few_bars", "The bars are below the least ratio of GB/T 50010, 8.5.1, taken on the full thickness.")
    if v["moment"] is not None:
        result["moment_utilization"] = 100.0 * v["moment"] / moment
        inside = h0**2 - 2e6 * v["moment"] / (fc * 1000.0)
        if inside > 0.0 and h0 - math.sqrt(inside) <= limit * (1.0 + 1e-9):
            result["needed_bars"] = fc * 1000.0 * (h0 - math.sqrt(inside)) / fy
        if v["moment"] > moment * (1.0 + 1e-9):
            ctx.warn("too_weak_in_bending", "The slab is too weak in bending.")
    if v["shear"] is not None:
        result["shear_utilization"] = 100.0 * v["shear"] / shear
        if v["shear"] > shear * (1.0 + 1e-9):
            ctx.warn(
                "too_weak_in_shear", "The slab is too weak in shear. Use wider ribs or a solid zone near the support."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending and shear strength of a hollow slab (JGJ/T 268)",
        version="1.0.0",
        summary="Bending and shear strength per metre of a cast-in-place hollow slab with round tubes and without stirrups, along or across the tubes, to JGJ/T 268 and GB/T 50010.",
        keywords=(
            "hollow floor",
            "voided slab",
            "shear strength",
            "bending strength",
            "void tubes",
            "slab without stirrups",
            "空心楼盖",
            "空心板受剪",
            "填充管",
            "横向受剪",
            "受弯承载力",
            "JGJ/T 268",
        ),
        inputs=(
            Param(
                "direction",
                "along: moment and shear act along the tubes. across: at right angles to them.",
                kind="choice",
                choices=("along", "across"),
            ),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("tube_diameter", "Outer diameter of the tubes.", "mm", "D"),
            positive("rib", "Clear distance between two tubes.", "mm", "b_w"),
            CONCRETE_GRADE,
            BARS,
            positive("bars", "Bars under tension per metre of slab.", "mm**2", "A_s"),
            Param(
                "bar_centre",
                "Distance from the face under tension to the centre of the bars.",
                unit="mm",
                symbol="a_s",
                default=25.0,
                default_reason="bars of 10 mm with 20 mm of cover",
                hard_min=10.0,
                hard_max=100.0,
            ),
            not_negative("moment", "Moment per metre, design value.", "kN*m/m", "M", False),
            not_negative("shear", "Shear force per metre, design value.", "kN/m", "V", False),
        ),
        outputs=(
            Output("moment_strength", "Bending strength per metre.", "kN*m/m", "M_u"),
            Output("shear_strength", "Shear strength per metre.", "kN/m", "V_u"),
            Output("moment_utilization", "Moment over strength.", "percent", "η_M"),
            Output("shear_utilization", "Shear force over strength.", "percent", "η_V"),
            Output("needed_bars", "Bars per metre for the moment.", "mm**2", "A_sn"),
            Output("least_bars", "Least bars per metre.", "mm**2", "A_min"),
            Output("compression_depth", "Depth of the compressed concrete that the bars need.", "mm", "x"),
            Output("flange", "Concrete above the tubes.", "mm", "h_f"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
            Output("flange_shear", "Shear strength of the flanges, across.", "kN/m", "V_f"),
            Output("rib_shear", "Shear strength of the ribs, across.", "kN/m", "V_r"),
            Output("across_factor", "Factor of the ribs, across.", "1", "β"),
        ),
        formulas=(
            "M_u = α_1·f_c·x·(h_0 − x/2) per unit width, x = f_y·A_s/(α_1·f_c) ≤ min(h_f, ξ_b·h_0)",
            "h_f = (h − D)/2, b = D + b_w",
            "Along the tubes: V_u = 0.7·f_t·b_w·h_0/b",
            "Across the tubes: V_u = min(0.5·f_t·(h − D), 0.5·β·f_t·b_w)",
            "β = (h + D)/(2·(D + b_w))",
            "A_min = max(0.2 %, 0.45·f_t/f_y)·h",
        ),
        assumptions=(
            "The tubes lie at mid height.",
            "The slab has no stirrups and no tendons.",
        ),
        limitations=(
            SCOPE_VOIDED,
            "A slab with tendons may add their part V_p to the shear strength (6.3.5). It is left out here.",
            "Near columns the slab must be solid, and punching must be checked (6.3.6, R-3301).",
            "For boxes with stirrups in the ribs check each rib as an I- or T-beam (R-2001, R-2102).",
        ),
        sources=(
            jgj268("6.1.2 and 6.3.3 to 6.3.5", "Bending and shear strength."),
            gb50010("6.2.10 and 8.5.1", "Bending strength and least bars."),
        ),
        related=(
            "mechanical/R-3401",
            "mechanical/R-3402",
            "mechanical/R-3403",
            "mechanical/R-3301",
        ),
        formula=_formula,
    )
)

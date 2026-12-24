"""mechanical/R-2503 — Shear from a load near a support (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    LINK_ANGLE,
    SCOPE_EN,
    check_range,
    en1992,
    en_shear,
    en_softening,
)

CALC_ID = "mechanical/R-2503"


def _formula(v, ctx):
    f, b, d, gap = v["concrete_strength"], v["width"], v["effective_depth"], v["load_distance"]
    check_range("en1992", f, None, CALC_ID)
    if gap > 2.0 * d * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is farther than 2·d from the support, so its shear force is not reduced.",
            hint="Use mechanical/R-2502.",
        )
    share = max(gap, 0.5 * d) / (2.0 * d)
    whole = v["near_shear"] + v["other_shear"]
    reduced = share * v["near_shear"] + v["other_shear"]
    ratio = 100.0 * v["steel_area"] / (b * d)
    concrete = en_shear(f, ratio, d) * b * d / 1e3
    limit = 0.5 * b * d * en_softening(f) * v["long_term_factor"] * f / 1.5 / 1e3
    pull = v["link_strength"] / 1.15 * math.sin(math.radians(v["link_angle"]))
    needed = 0.0 if reduced <= concrete * (1.0 + 1e-9) else reduced * 1e3 / pull
    result = {
        "reduction": share,
        "whole_shear": whole,
        "reduced_shear": reduced,
        "concrete_strength_shear": concrete,
        "concrete_use": 100.0 * reduced / concrete,
        "shear_limit": limit,
        "limit_use": 100.0 * whole / limit,
        "needed_links": needed,
        "link_zone": 0.75 * gap,
        "steel_ratio": ratio,
    }
    if gap < 0.5 * d * (1.0 - 1e-9):
        ctx.warn(
            "very_close_load",
            "The load is closer than d/2, so the reduction uses d/2. Check the strut and the bearing too, for example with mechanical/R-6303.",
        )
    if whole > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force without the reduction is above the limit of the concrete. Use a larger section or stronger concrete.",
        )
    given = v["link_area"]
    if given is not None:
        carried = given * pull / 1e3
        result["link_shear"] = carried
        result["utilization"] = max(100.0 * whole / limit, 100.0 * reduced / max(carried, concrete))
        if reduced > max(carried, concrete) * (1.0 + 1e-9):
            ctx.warn("links_too_weak", "The links within the middle part cannot carry the reduced shear force.")
    elif needed == 0.0:
        ctx.warn(
            "minimum_links",
            "The concrete carries the reduced shear force. A beam still needs the least links of mechanical/R-2506.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear from a load near a support (EN 1992-1-1)",
        version="1.0.0",
        summary="Shear check of a beam or corbel with a load on top closer than twice the effective depth to the support, with the reduction by β = a_v/(2·d), the strength without links and the links that cross the strut, to EN 1992-1-1, 6.2.2 (6) and 6.2.3 (8).",
        keywords=(
            "shear near support",
            "short shear span",
            "concentrated load near support",
            "direct strut action",
            "enhanced shear",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "支座附近集中荷载",
            "短剪跨",
            "剪力折减",
        ),
        inputs=(
            positive(
                "near_shear",
                "Design shear force at the support from the load near the support, not reduced.",
                "kN",
                "V_F",
            ),
            zero(
                "other_shear", "Design shear force at the support from all other loads.", "kN", "V_o", "no other loads"
            ),
            positive(
                "load_distance",
                "Clear distance from the edge of the support to the edge of the load. With a soft bearing, measure to the centre of the bearing.",
                "mm",
                "a_v",
            ),
            positive("width", "Smallest width of the web.", "mm", "b_w"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            not_negative("steel_area", "Bars in tension that are fully anchored at the support.", "mm**2", "A_sl"),
            CYLINDER,
            ALPHA_CC,
            Param(
                "link_strength",
                "Characteristic yield strength of the links.",
                unit="MPa",
                symbol="f_ywk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            LINK_ANGLE,
            positive(
                "link_area",
                "Area of all link legs within the middle three quarters of the distance a_v, for a check.",
                "mm**2",
                "A_sw",
                False,
            ),
        ),
        outputs=(
            Output("reduction", "Factor for the load near the support.", "1", "β"),
            Output("whole_shear", "Shear force without the reduction.", "kN", "V_Ed"),
            Output("reduced_shear", "Shear force with the reduction.", "kN", "V_red"),
            Output("concrete_strength_shear", "Shear strength without links.", "kN", "V_Rdc"),
            Output("concrete_use", "Reduced shear force over this strength.", "percent", "η_c"),
            Output("shear_limit", "Largest shear force without the reduction.", "kN", "V_lim"),
            Output("limit_use", "Shear force without the reduction over this limit.", "percent", "η_l"),
            Output(
                "needed_links",
                "Link area within the middle part. Zero if the concrete alone is enough.",
                "mm**2",
                "A_req",
            ),
            Output("link_zone", "Length of the middle part where the links count.", "mm", "l_w"),
            Output("steel_ratio", "Bars in tension over the section.", "percent", "ρ_l"),
            Output("link_shear", "Shear force that the given links carry.", "kN", "V_s"),
            Output("utilization", "Largest use with the given links.", "percent", "η"),
        ),
        formulas=(
            "β = max(a_v, 0.5·d)/(2·d), a_v ≤ 2·d",
            "V_Ed = V_F + V_o, V_red = β·V_F + V_o",
            "V_Ed ≤ V_lim = 0.5·b_w·d·ν·f_cd, ν = 0.6·(1 − f_ck/250), f_cd = α_cc·f_ck/1.5",
            "V_Rdc = max[0.12·k·(100·ρ_l·f_ck)^(1/3), 0.035·k^1.5·√f_ck]·b_w·d, k = 1 + √(200/d) ≤ 2",
            "If V_red > V_Rdc: A_req = V_red/(f_ywd·sin α), f_ywd = f_ywk/1.15",
            "l_w = 0.75·a_v, V_s = A_sw·f_ywd·sin α",
        ),
        assumptions=(
            "The load acts on top of the beam and the support holds it from below.",
            "The bars in tension are fully anchored at the support.",
        ),
        limitations=(
            SCOPE_EN,
            "The reduction is only for the links and for the strength without links, not for the limit of the concrete.",
            "Without axial force. The strength of the concrete and of the links do not add up.",
            "For a load hung from the bottom of the beam add hanger bars, see mechanical/R-2107.",
        ),
        sources=(
            en1992("6.2.2 (6), Expressions (6.2) and (6.5)", "Reduction without links and limit."),
            en1992("6.2.3 (8), Expression (6.19), Figure 6.6", "Links near the support."),
        ),
        related=(
            "mechanical/R-2502",
            "mechanical/R-2508",
            "mechanical/R-6202",
            "mechanical/R-6303",
        ),
        formula=_formula,
    )
)

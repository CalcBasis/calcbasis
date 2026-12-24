"""mechanical/R-6203 — Beam end with a notch, half joint (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-6203"


def _formula(v, ctx):
    f, fy, b, d = v["concrete_strength"], v["yield_strength"], v["width"], v["nib_depth"]
    check_range("en1992", f, fy, CALC_ID)
    design = v["long_term_factor"] * f / v["concrete_factor"]
    node = (1.0 - f / 250.0) * design
    share, force = v["sloping_share"] / 100.0, v["support_force"] * 1e3
    straight = (1.0 - share) * force
    pull = fy / 1.15
    level = v["level_force"] * 1e3
    moment = straight * v["hanger_distance"] + level * v["tie_height"]
    use = 2.0 * moment / (b * d**2 * node)
    if use >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the nib is too shallow for this force.",
            hint="Use a deeper nib, a wider beam, stronger concrete or more sloping bars.",
        )
    pressed = d * (1.0 - math.sqrt(1.0 - use))
    arm = d - pressed / 2.0
    angle = math.radians(v["bar_slope"])
    tie = moment / arm + level
    result = {
        "arm": arm,
        "pressed_depth": pressed,
        "level_tie": tie / 1e3,
        "level_steel": tie / pull,
        "hanger_steel": straight / pull,
        "sloping_steel": share * force / math.sin(angle) / pull,
        "node_limit": 0.85 * node,
    }
    if straight > 0.0:
        lean = math.degrees(math.atan(arm / v["hanger_distance"]))
        result["strut_angle"] = lean
        if lean < 45.0 * (1.0 - 1e-9):
            ctx.warn(
                "flat_strut",
                "The strut in the nib is flatter than 45°. Move the hanger bars closer to the bearing or make the nib deeper.",
            )
    bearing = force / (b if v["bearing_width"] is None else v["bearing_width"]) / v["bearing_length"]
    result.update({"bearing_stress": bearing, "bearing_use": 100.0 * bearing / (0.85 * node)})
    if bearing > 0.85 * node * (1.0 + 1e-9):
        ctx.warn(
            "bearing_pressure", "The pressure at the bearing is above the limit of the node. Use a larger bearing."
        )
    if share > 0.5 * (1.0 + 1e-9):
        ctx.warn(
            "many_sloping_bars",
            "More than half of the force goes into sloping bars. They are hard to anchor in the short nib, so check their anchorage with care.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam end with a notch, half joint (EN 1992-1-1)",
        version="1.0.0",
        summary="Hanger bars, level bars and sloping bars of a beam end that is cut away at the bottom, with the pressure at the bearing, by strut-and-tie models to EN 1992-1-1, 10.9.4.6 and 6.5.",
        keywords=(
            "half joint",
            "dapped end",
            "notched beam end",
            "strut and tie",
            "hanger reinforcement",
            "nib",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "缺口梁",
            "企口梁",
            "拉压杆模型",
        ),
        inputs=(
            positive("support_force", "Design support force.", "kN", "F_Ed"),
            zero(
                "level_force",
                "Design level force at the bearing that pulls on the nib.",
                "kN",
                "H_Ed",
                "no level force; take a part of the support force for a bearing with friction",
            ),
            positive("nib_depth", "Effective depth of the nib, from its top to the level bars.", "mm", "d_n"),
            positive("hanger_distance", "Distance from the support force to the axis of the hanger bars.", "mm", "a_h"),
            Param(
                "tie_height",
                "Height of the axis of the level bars above the bearing.",
                unit="mm",
                symbol="e_h",
                default=50.0,
                default_reason="cover, bar and pad",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("bearing_length", "Length of the bearing along the beam.", "mm", "l_b"),
            positive("bearing_width", "Width of the bearing. Left out: the width of the beam.", "mm", "b_b", False),
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            Param(
                "sloping_share",
                "Part of the support force that sloping bars carry.",
                unit="percent",
                symbol="p_s",
                default=0.0,
                default_reason="only hanger bars",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "bar_slope",
                "Angle of these bars to the axis of the beam.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="the usual bend",
                hard_min=30.0,
                hard_max=60.0,
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("hanger_steel", "Hanger bars next to the notch.", "mm**2", "A_h"),
            Output("level_steel", "Level bars at the bottom of the nib.", "mm**2", "A_l"),
            Output("sloping_steel", "Sloping bars.", "mm**2", "A_i"),
            Output("level_tie", "Force of the level bars.", "kN", "T_l"),
            Output("arm", "Lever arm in the nib.", "mm", "z"),
            Output("pressed_depth", "Depth of the pressed zone at the top of the nib.", "mm", "x"),
            Output("strut_angle", "Slope of the strut in the nib.", "deg", "θ"),
            Output("bearing_stress", "Pressure at the bearing.", "MPa", "σ_Ed"),
            Output("node_limit", "Limit of this pressure.", "MPa", "σ_Rd"),
            Output("bearing_use", "Pressure over limit.", "percent", "η_b"),
        ),
        formulas=(
            "F_v = (1 − p_s)·F_Ed, M = F_v·a_h + H_Ed·e_h",
            "M = b·x·ν'·f_cd·z, z = d_n − x/2, ν' = 1 − f_ck/250, f_cd = α_cc·f_ck/γ_c",
            "T_l = M/z + H_Ed, A_l = T_l/f_yd, f_yd = f_yk/1.15",
            "A_h = F_v/f_yd, A_i = p_s·F_Ed/(f_yd·sin α)",
            "tan θ = z/a_h",
            "σ_Ed = F_Ed/(b_b·l_b) ≤ σ_Rd = 0.85·ν'·f_cd",
        ),
        assumptions=(
            "Two models of Figure 10.4 may work together: a strut to hanger bars, and sloping bars that hang the force from the top of the nib.",
            "The support force acts at the centre of the bearing.",
        ),
        limitations=(
            SCOPE_EN,
            "The standard shows the models only in principle. The forces here follow from statics.",
            "The hanger bars must go around the bottom bars of the full beam, and those need a full anchorage there. The level bars must run into the full beam past the hanger bars by their anchorage length.",
            "Check shear in the full beam and in the nib too, see mechanical/R-2502.",
            "The crack at the inner corner opens early. Check its width where water or salt can get in.",
            "The pressure under the bearing itself, with its tolerances, is in mechanical/R-6502.",
        ),
        sources=(
            en1992("10.9.4.6, Figure 10.4", "Models for half joints."),
            en1992("6.5.2 to 6.5.4", "Struts, ties and nodes."),
            statics,
        ),
        related=(
            "mechanical/R-6202",
            "mechanical/R-6301",
            "mechanical/R-6502",
            "mechanical/R-2508",
        ),
        formula=_formula,
    )
)

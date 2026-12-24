"""mechanical/R-6202 — Corbel with a strut-and-tie model (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_shear,
)

CALC_ID = "mechanical/R-6202"


def _formula(v, ctx):
    f, fy, b, d = v["concrete_strength"], v["yield_strength"], v["width"], v["effective_depth"]
    check_range("en1992", f, fy, CALC_ID)
    height, reach, down, side = v["height"], v["distance"], v["vertical_force"] * 1e3, v["horizontal_force"] * 1e3
    if d >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Measure it from the bottom of the corbel at the column to the main bars.",
        )
    crush = (1.0 - f / 250.0) * v["long_term_factor"] * f / v["concrete_factor"]
    steel = fy / 1.15
    bearing = down / (b * crush)
    lever = reach + bearing / 2.0
    # moment about the node at the column. The horizontal force acts at the top face, above the tie
    moment = down * lever + side * (height - d)
    root = d * d - 2.0 * moment / (b * crush)
    if root <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the corbel is too shallow. The concrete at the column cannot balance the load.",
            hint="Make the corbel deeper or wider, or use stronger concrete.",
        )
    arm = (d + math.sqrt(root)) / 2.0
    if arm / lever < 1.0 - 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the strut would be flatter than 45 degrees.",
            hint="Annex J.3 is for loads closer to the column than the lever arm. Make the corbel deeper, or design a cantilever beam.",
        )
    if arm / lever > 2.5:
        arm = 2.5 * lever
        ctx.warn("steep_strut", "The strut would be steeper than tan θ = 2.5, so a smaller lever arm is used.")
    slope = arm / lever
    push = moment / arm
    pull = push + side
    area = pull / steel
    sine, cosine = slope / math.sqrt(1.0 + slope**2), 1.0 / math.sqrt(1.0 + slope**2)
    strut = down / sine
    plate = v["plate_length"]
    thick = plate * sine + 2.0 * (height - d) * cosine
    allowed = 0.85 * crush
    pressure, stress = down / (b * plate), strut / (b * thick)
    result = {
        "main_steel": area,
        "tie_force": pull / 1e3,
        "strut_force": strut / 1e3,
        "strut_angle": math.degrees(math.atan(slope)),
        "lever_arm": arm,
        "node_stress": max(pressure, stress),
        "node_strength": allowed,
        "node_utilization": 100.0 * max(pressure, stress) / allowed,
    }
    if max(pressure, stress) > allowed * (1.0 + 1e-9):
        ctx.warn(
            "node_too_weak",
            "The concrete under the plate is pressed too hard. Use a longer plate or stronger concrete.",
        )
    shear = en_shear(f, 100.0 * area / (b * d), d) * b * d
    result["concrete_shear"] = shear / 1e3
    if reach <= 0.5 * height:
        result["level_links"] = 0.25 * area
    elif down > shear:
        result["upright_links"] = 0.5 * down / steel
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Corbel with a strut-and-tie model (EN 1992-1-1)",
        version="1.0.0",
        summary="Main bars, links and stresses in the concrete of a short corbel on a column, from a strut-and-tie model with the limits of EN 1992-1-1, 6.5 and Annex J.3.",
        keywords=(
            "corbel",
            "bracket",
            "strut and tie",
            "short cantilever",
            "node",
            "EN 1992",
            "Eurocode 2",
            "欧标牛腿",
            "牛腿拉压杆",
            "牛腿配筋",
        ),
        inputs=(
            positive("vertical_force", "Design vertical force on the corbel.", "kN", "F_Ed"),
            zero(
                "horizontal_force",
                "Design horizontal force away from the column at the top face, as from shrinkage of the beam.",
                "kN",
                "H_Ed",
                "a bearing without friction",
            ),
            positive("distance", "Distance from the face of the column to the vertical force.", "mm", "a_c"),
            positive("height", "Height of the corbel at the face of the column.", "mm", "h_c"),
            positive("effective_depth", "Depth from the bottom of the corbel to the main bars.", "mm", "d"),
            positive("width", "Width of the corbel. The loading plate is taken as wide as this.", "mm", "b"),
            positive("plate_length", "Length of the loading plate, away from the column.", "mm", "l_p"),
            CYLINDER,
            BAR_STRENGTH,
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("main_steel", "Area of the main bars.", "mm**2", "A_s"),
            Output(
                "level_links",
                "Area of closed horizontal or sloping links, for loads close to the column.",
                "mm**2",
                "A_h",
            ),
            Output("upright_links", "Area of closed vertical links, for loads farther out.", "mm**2", "A_v"),
            Output("tie_force", "Force of the main bars.", "kN", "F_t"),
            Output("strut_force", "Force of the sloping strut.", "kN", "F_c"),
            Output("strut_angle", "Angle between the strut and the main bars.", "deg", "θ"),
            Output("lever_arm", "Lever arm at the column.", "mm", "z_0"),
            Output("node_stress", "Largest stress at the node under the plate.", "MPa", "σ_n"),
            Output("node_strength", "Stress that this node may take.", "MPa", "σ_2"),
            Output("node_utilization", "Stress over strength at this node.", "percent", "η"),
            Output("concrete_shear", "Shear force that needs no vertical links.", "kN", "V_Rdc"),
        ),
        formulas=(
            "A_s = F_t/f_yd, F_t = [F_Ed·a + H_Ed·(h_c − d)]/z_0 + H_Ed, f_yd = f_yk/1.15",
            "a = a_c + F_Ed/(2·b·σ_1), σ_1 = (1 − f_ck/250)·f_cd, f_cd = α_cc·f_ck/γ_c",
            "z_0 = [d + √(d² − 2·(F_Ed·a + H_Ed·(h_c − d))/(b·σ_1))]/2, not above 2.5·a",
            "F_c = F_Ed/sin θ, tan θ = z_0/a, 1.0 ≤ tan θ ≤ 2.5",
            "σ_n = max(F_Ed/(b·l_p), F_c/(b·w)), w = l_p·sin θ + 2·(h_c − d)·cos θ",
            "σ_2 = 0.85·σ_1, η = σ_n/σ_2",
            "a_c ≤ 0.5·h_c: A_h = 0.25·A_s",
            "a_c > 0.5·h_c and F_Ed > V_Rdc: A_v = 0.5·F_Ed/f_yd",
            "V_Rdc = v_Rdc·b·d by 6.2.2 with the steel A_s",
        ),
        assumptions=(
            "The load goes to the column through one sloping strut, and the main bars hold its top.",
            "The concrete at the bottom of the corbel is pressed to its full strength, which gives the shortest lever arm.",
        ),
        limitations=(
            SCOPE_EN,
            "Anchor the main bars at both ends: behind the plate and at the far face of the column. This is not checked.",
            "The column must take the force and its moment.",
            "For the Chinese rules see mechanical/R-6201.",
        ),
        sources=(
            en1992("J.3", "Angle of the strut and links of corbels."),
            en1992("6.5.4", "Strength of the nodes."),
            en1992("6.2.2", "Shear strength without links."),
        ),
        related=(
            "mechanical/R-6201",
            "mechanical/R-6301",
            "mechanical/R-6401",
        ),
        formula=_formula,
    )
)

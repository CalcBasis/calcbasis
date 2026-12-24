"""mechanical/R-7307 — Hollow core slab: shear and joints (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_shear,
    en_tension,
)

CALC_ID = "mechanical/R-7307"


def _formula(v, ctx):
    f, area, inertia = v["concrete_strength"], v["area"], v["inertia"]
    check_range("en1992", f, None, CALC_ID)
    web, d = v["web_width"], v["effective_depth"]
    pull = en_tension(f, v["concrete_factor"])
    crush = f / v["concrete_factor"]
    press = v["prestress_force"] * 1e3 / area
    share = min(v["section_distance"] / v["transfer_length"], 1.0)
    clear = inertia * web / v["first_moment"] * math.sqrt(pull**2 + share * press * pull) / 1e3
    bottom = share * press * (1.0 + v["eccentricity"] * area / v["bottom_modulus"])
    limit_moment = v["bottom_modulus"] * (pull + bottom) / 1e6
    ratio = min(v["tendon_area"] / (web * d), 0.02)
    axial = min(share * press, 0.2 * crush)
    bent = (en_shear(f, 100.0 * ratio, d) * 1.5 / v["concrete_factor"] + 0.15 * axial) * web * d / 1e3
    least = 0.035 * min(1.0 + math.sqrt(200.0 / d), 2.0) ** 1.5 * math.sqrt(f)
    bent = max(bent, (least + 0.15 * axial) * web * d / 1e3)
    cracked = v["moment"] > limit_moment * (1.0 + 1e-9)
    strength = bent if cracked else clear
    result = {
        "shear_strength": strength,
        "uncracked_strength": clear,
        "cracked_strength": bent,
        "cracking_moment": limit_moment,
        "cracked": 1.0 if cracked else 0.0,
        "transfer_share": share,
        "mean_pressure": press,
        "tension_strength": pull,
    }
    if v["shear"] is not None:
        result["utilization"] = 100.0 * v["shear"] / strength
        if v["shear"] > strength * (1.0 + 1e-9):
            ctx.warn(
                "shear_too_high",
                "The shear force is above the strength. Use a deeper unit, fill some cores or share the load.",
            )
    if v["unit_width"] is not None and v["even_load"] is not None:
        result["unit_joint_shear"] = v["even_load"] * v["unit_width"] / 3.0
    elif v["unit_width"] is not None or v["even_load"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shear between units needs unit_width and even_load.",
            hint="Give both, or leave both out.",
        )
    if v["floor_shear"] is not None:
        if v["joint_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: floor_shear needs joint_height.",
                hint="Give the height of the grouted joint.",
            )
        limit = 0.1 if v["joint_surface"] == "very_smooth" else 0.15
        stress = v["floor_shear"] / v["joint_height"]
        result.update(
            {"floor_joint_stress": stress, "floor_joint_limit": limit, "floor_joint_use": 100.0 * stress / limit}
        )
        if stress > limit * (1.0 + 1e-9):
            ctx.warn(
                "joint_overloaded",
                "The stress along the joints is above the limit for a floor that works as a stiff plate. Add a topping or shear keys with bars.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hollow core slab: shear and joints (EN 1992-1-1)",
        version="1.0.0",
        summary="Shear strength of a prestressed hollow core slab without links, near the support where it has no bending cracks and further in where it has, with the shear between units and in a floor that works as a stiff plate.",
        keywords=(
            "hollow core slab",
            "prestressed slab",
            "web shear tension",
            "transfer length",
            "joint between units",
            "diaphragm",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "空心板",
            "预应力空心板",
            "抗剪",
            "板缝",
        ),
        inputs=(
            CYLINDER,
            SAFETY,
            positive("area", "Concrete area of the unit.", "mm**2", "A_c"),
            positive("inertia", "Second moment of area of the unit.", "mm**4", "I"),
            positive("first_moment", "First moment of the area above the centroid, about the centroid.", "mm**3", "S"),
            positive("web_width", "Width of all webs together at the centroid.", "mm", "b_w"),
            positive("bottom_modulus", "Section modulus for the bottom edge.", "mm**3", "Z_b"),
            positive("effective_depth", "Effective depth of the tendons.", "mm", "d"),
            positive(
                "tendon_area", "Area of the bonded tendons that reach far enough past the section.", "mm**2", "A_p"
            ),
            not_negative("eccentricity", "Distance from the centroid down to the tendons.", "mm", "e"),
            positive(
                "prestress_force", "Prestressing force of the unit after losses, times its partial factor.", "kN", "P"
            ),
            positive("transfer_length", "Upper design value of the transfer length.", "mm", "l_pt2"),
            positive("section_distance", "Distance from the end of the tendons to the section.", "mm", "l_x"),
            not_negative("moment", "Design moment at this section.", "kN*m", "M_Ed"),
            positive("shear", "Design shear force of the unit at this section, for a check.", "kN", "V_Ed", False),
            positive("unit_width", "Width of one unit, for the shear between units.", "m", "b_e", False),
            positive("even_load", "Design even load on the floor, for the shear between units.", "kPa", "q_Ed", False),
            positive(
                "floor_shear",
                "Shear force per metre of joint in a floor that carries loads sideways.",
                "kN/m",
                "v_F",
                False,
            ),
            positive("joint_height", "Height of the grouted joint.", "mm", "h_j", False),
            Param(
                "joint_surface",
                "Face of the units at the joint.",
                kind="choice",
                choices=("very_smooth", "smooth", "rough"),
                default="very_smooth",
                default_reason="the lowest limit",
            ),
        ),
        outputs=(
            Output("shear_strength", "Shear strength at the section.", "kN", "V_Rd"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("uncracked_strength", "Strength where bending does not crack the unit.", "kN", "V_Rc1"),
            Output("cracked_strength", "Strength where it does.", "kN", "V_Rc2"),
            Output("cracking_moment", "Moment that brings the bottom to the design tensile strength.", "kN*m", "M_cr"),
            Output("cracked", "1 if the moment is above it, else 0.", "1", "k_c"),
            Output("transfer_share", "Share of the prestress that has been transferred.", "1", "α_l"),
            Output("mean_pressure", "Prestress over the area.", "MPa", "σ_cp"),
            Output("tension_strength", "Design tensile strength.", "MPa", "f_ctd"),
            Output("unit_joint_shear", "Shear force per metre between two units from an even load.", "kN/m", "v_Ed"),
            Output("floor_joint_stress", "Stress along the joint from floor_shear.", "MPa", "τ_j"),
            Output("floor_joint_limit", "Its limit.", "MPa", "τ_Rj"),
            Output("floor_joint_use", "Stress over limit.", "percent", "η_j"),
        ),
        formulas=(
            "α_l = l_x/l_pt2 ≤ 1, σ_cp = P/A_c, f_ctd = 0.7·f_ctm/γ_c",
            "M_cr = Z_b·[f_ctd + α_l·σ_cp·(1 + e·A_c/Z_b)]",
            "M_Ed ≤ M_cr: V_Rc1 = I·b_w/S·√(f_ctd² + α_l·σ_cp·f_ctd)",
            "M_Ed > M_cr: V_Rc2 = (v_c + 0.15·σ_a)·b_w·d, σ_a = min(α_l·σ_cp, 0.2·f_ck/γ_c)",
            "v_c = max[0.18/γ_c·k·(100·ρ·f_ck)^(1/3), 0.035·k^1.5·√f_ck], ρ = A_p/(b_w·d) ≤ 0.02, k = 1 + √(200/d) ≤ 2",
            "v_Ed = q_Ed·b_e/3",
            "τ_j = v_F/h_j ≤ τ_Rj, τ_Rj = 0.10 MPa for very smooth faces and 0.15 MPa for smooth and rough ones",
        ),
        assumptions=(
            "The unit has no links and lies on two supports.",
            "The least width of the webs is near the centroid. If it is not, check the other level as well.",
        ),
        limitations=(
            SCOPE_EN,
            "EN 1168, the product standard of hollow core slabs, has a more exact formula for the webs near the support. This page uses only EN 1992-1-1.",
            "No check is needed closer to the support than the point where a line at 45° from the edge of the bearing meets the centroid.",
            "Bending of the supports themselves, such as thin steel beams, lowers the shear strength. This is not included.",
            "Use the lower design value of the transfer length only for the stresses at the release.",
        ),
        sources=(
            en1992("6.2.2 (1) and (2)", "Expressions (6.2) and (6.4)."),
            en1992("10.9.3 (5) and (12)", "Shear between units and in stiff floors."),
        ),
        related=(
            "mechanical/R-3407",
            "mechanical/R-7110",
            "mechanical/R-8002",
            "mechanical/R-2502",
        ),
        formula=_formula,
    )
)

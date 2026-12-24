"""mechanical/R-2505 — Torsion and shear of a rectangular beam (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_cot,
    en_softening,
    en_tension,
)

CALC_ID = "mechanical/R-2505"


def _formula(v, ctx):
    f, fy, b, h, edge = v["concrete_strength"], v["yield_strength"], v["width"], v["height"], v["bar_distance"]
    check_range("en1992", f, fy, CALC_ID)
    twist, force = v["torsion"] * 1e6, v["shear"] * 1e3
    d = h - edge
    around = 2.0 * (b + h)
    wall = max(b * h / around, 2.0 * edge)
    if wall >= min(b, h) / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the walls of the thin tube would fill the whole section.",
            hint="bar_distance is measured from the edge to the centre of the long bars. The section is too small for this cover.",
        )
    core, path = (b - wall) * (h - wall), 2.0 * (b + h - 2.0 * wall)
    arm = 0.9 * d
    design = v["long_term_factor"] * f / v["concrete_factor"]
    strength, steel = en_softening(f) * design, fy / 1.15
    use = twist / (2.0 * strength * core * wall) + force / (b * arm * strength)
    cot = v["cot_theta"]
    if cot is None:
        cot = en_cot(use)
    if cot is None or use * (1.0 + cot**2) / cot > 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the struts would crush under torsion and shear.",
            hint="Make the section wider or deeper, use stronger concrete, or let a given cot_theta come closer to 1.",
        )
    share = cot / (1.0 + cot**2)
    ring = twist / (2.0 * core * steel * cot)
    cross = force / (arm * steel * cot)
    least = 0.08 * math.sqrt(f) / fy * b
    leg = max(ring + cross / 2.0, least / 2.0)
    crack = 2.0 * core * wall * en_tension(f, v["concrete_factor"])
    depth, ratio = min(1.0 + math.sqrt(200.0 / d), 2.0), min(v["tension_steel"] / (b * d), 0.02)
    by_steel = 0.18 / v["concrete_factor"] * depth * (100.0 * ratio * f) ** (1.0 / 3.0)
    plain = max(by_steel, 0.035 * depth**1.5 * math.sqrt(f)) * b * d
    whole = twist / crack + force / plain
    if whole <= 1.0:
        ctx.warn(
            "minimum_steel_is_enough",
            "The concrete carries torsion and shear without cracks, so the smallest links and bars are enough.",
        )
    return {
        "leg_links": leg * 1e3,
        "torsion_links": ring * 1e3,
        "shear_links": cross * 1e3,
        "minimum_links": least * 1e3,
        "long_steel": twist * path * cot / (2.0 * core * steel),
        "cot_used": cot,
        "strut_angle": math.degrees(math.atan(1.0 / cot)),
        "strut_utilization": 100.0 * use / share,
        "torsion_capacity": 2.0 * strength * core * wall * share / 1e6,
        "shear_capacity": b * arm * strength * share / 1e3,
        "cracking_torsion": crack / 1e6,
        "cracking_ratio": 100.0 * whole,
        "wall_thickness": wall,
        "core_area": core,
        "largest_spacing": min(around / 8.0, 0.75 * d, b, h),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Torsion and shear of a rectangular beam (EN 1992-1-1)",
        version="1.0.0",
        summary="Closed links and long bars of a rectangular beam in torsion with shear, with the check of the struts, to EN 1992-1-1, 6.3.",
        keywords=(
            "torsion",
            "torsion links",
            "thin-walled section",
            "combined shear and torsion",
            "longitudinal torsion steel",
            "EN 1992",
            "Eurocode 2",
            "欧标受扭",
            "弯剪扭",
            "抗扭箍筋",
            "抗扭纵筋",
        ),
        inputs=(
            positive("torsion", "Design torsion.", "kN*m", "T_Ed"),
            zero("shear", "Design shear force in the same section.", "kN", "V_Ed", "torsion alone"),
            positive("width", "Width of the section.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("bar_distance", "Distance from the edge to the centre of the long bars.", "mm", "a_s"),
            CYLINDER,
            BAR_STRENGTH,
            zero(
                "tension_steel",
                "Bending steel in tension. It only helps in the check whether the smallest steel is enough.",
                "mm**2",
                "A_sl",
                "no help from the bending steel",
            ),
            Param(
                "cot_theta",
                "Slope of the struts, from 1.0 to 2.5, the same for torsion and shear. Without it, the flattest strut that does not crush counts.",
                unit="1",
                symbol="cot θ",
                required=False,
                hard_min=1.0,
                hard_max=2.5,
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output(
                "leg_links",
                "Links to provide, one outer leg, per metre. It is for torsion and half of the shear.",
                "mm**2/m",
                "a_1",
            ),
            Output("torsion_links", "Links for torsion, one leg.", "mm**2/m", "a_T"),
            Output("shear_links", "Links for shear, all legs.", "mm**2/m", "a_V"),
            Output("minimum_links", "Smallest links, all legs.", "mm**2/m", "a_min"),
            Output(
                "long_steel",
                "Long bars for torsion, spread around the section. Add them to the bending steel.",
                "mm**2",
                "A_T",
            ),
            Output("cot_used", "Slope of the struts.", "1", "c"),
            Output("strut_angle", "Angle between the struts and the axis.", "deg", "θ"),
            Output("strut_utilization", "Use of the struts by torsion and shear together.", "percent", "η_c"),
            Output("torsion_capacity", "Torsion alone at which the struts crush.", "kN*m", "T_max"),
            Output("shear_capacity", "Shear force alone at which the struts crush.", "kN", "V_max"),
            Output("cracking_torsion", "Torsion that cracks the concrete.", "kN*m", "T_Rdc"),
            Output(
                "cracking_ratio",
                "Use of the concrete without cracks. Up to 100 % the smallest steel is enough.",
                "percent",
                "η_0",
            ),
            Output("wall_thickness", "Thickness of the walls of the thin tube.", "mm", "t_ef"),
            Output("core_area", "Area inside the middle of the walls.", "mm**2", "A_k"),
            Output("largest_spacing", "Largest spacing of the links.", "mm", "s_max"),
        ),
        formulas=(
            "t_ef = max(b·h/u, 2·a_s), u = 2·(b + h)",
            "A_k = (b − t_ef)·(h − t_ef), u_k = 2·(b + h − 2·t_ef)",
            "a_T = T_Ed/(2·A_k·f_yd·c), a_V = V_Ed/(z·f_yd·c), z = 0.9·(h − a_s), f_yd = f_yk/1.15",
            "A_T = T_Ed·u_k·c/(2·A_k·f_yd)",
            "η_c = T_Ed/T_max + V_Ed/V_max ≤ 1",
            "T_max = 2·ν·f_cd·A_k·t_ef·c/(1 + c²), V_max = b·z·ν·f_cd·c/(1 + c²)",
            "ν = 0.6·(1 − f_ck/250), f_cd = α_cc·f_ck/γ_c",
            "c = cot θ, 1.0 ≤ c ≤ 2.5; if not given, the largest c with η_c ≤ 1",
            "a_1 = max(a_T + a_V/2, a_min/2), a_min = 0.08·√f_ck/f_yk·b",
            "T_Rdc = 2·A_k·t_ef·f_ctd, f_ctd = 0.7·f_ctm/γ_c",
            "η_0 = T_Ed/T_Rdc + V_Ed/V_Rdc, V_Rdc by 6.2.2 with A_sl",
            "s_max = min[u/8, 0.75·(h − a_s), b, h]",
        ),
        assumptions=(
            "The section works as a thin tube, and the inside of a solid beam does not count.",
            "The links are closed and vertical, and two outer legs share the shear force.",
        ),
        limitations=(
            SCOPE_EN,
            "For a rectangular section without axial force. A T-beam is split into rectangles that share the torsion by their stiffness.",
            "Torsion that only comes from the frame bending together may often be left out, see 6.3.1 (2).",
            "The bending steel is not part of the result. In the compressed part of the beam the long bars may be fewer.",
            "Put a long bar in each corner, and the others at most 350 mm apart.",
        ),
        sources=(
            en1992("6.3.2", "Design for torsion."),
            en1992("6.2.2, 6.2.3", "Shear with and without links."),
            en1992("9.2.3", "Torsion links and long bars."),
        ),
        related=(
            "mechanical/R-2502",
            "mechanical/R-2501",
            "mechanical/R-2506",
            "mechanical/R-2204",
        ),
        formula=_formula,
    )
)

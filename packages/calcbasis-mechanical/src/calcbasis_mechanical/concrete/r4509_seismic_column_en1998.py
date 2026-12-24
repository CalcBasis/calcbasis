"""mechanical/R-4509 — Seismic column: capacity shear and confining hoops (EN 1998-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    DUCTILITY,
    ES,
    SAFETY,
    check_range,
    curvature_ductility,
    en1998_1,
)

CALC_ID = "mechanical/R-4509"


def _formula(v, ctx):
    f, fy, hoop_steel = v["concrete_strength"], v["yield_strength"], v["hoop_strength"]
    check_range("en1992", f, fy, CALC_ID)
    high, base = v["ductility_class"] == "high", v["zone"] == "base"
    b, h, edge, s, tie = v["width"], v["height"], v["hoop_distance"], v["hoop_spacing"], v["hoop_diameter"]
    core_b, core_h = b - 2.0 * edge, h - 2.0 * edge
    if min(core_b, core_h) <= s / 2.0 or min(core_b, core_h) <= tie:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the core inside the hoops is too small for this spacing.",
            hint="hoop_distance goes from the edge of the concrete to the centre of the hoop.",
        )
    area = b * h
    design, steel = f / v["concrete_factor"], fy / 1.15
    ductility = curvature_ductility(v, CALC_ID)
    pressed = v["axial_force"] * 1e3 / (area * design)
    limit = 0.55 if high else 0.65
    clear, extra = v["clear_height"], 1.3 if high else 1.1
    top, foot = v["strength_top"], v["strength_foot"]
    shear = extra * (top * min(1.0, v["beam_ratio_top"]) + foot * min(1.0, v["beam_ratio_foot"])) / clear
    across, along = v["bars_across"], v["bars_along"]
    gap_b, gap_h = core_b / (across - 1), core_h / (along - 1)
    in_plan = 1.0 - 2.0 * ((across - 1) * gap_b**2 + (along - 1) * gap_h**2) / (6.0 * core_b * core_h)
    in_height = (1.0 - s / (2.0 * core_b)) * (1.0 - s / (2.0 * core_h))
    effect = max(in_plan, 0.0) * in_height
    if effect <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: so few held bars do not confine the core.",
            hint="Hold more long bars with hoops or cross-ties.",
        )
    one = math.pi * tie**2 / 4.0
    volume = one * (across * core_h + along * core_b) / (core_b * core_h * s)
    given = volume * hoop_steel / 1.15 / design
    by_ductility = (
        max(30.0 * ductility * pressed * steel / ES * b / core_b - 0.035, 0.0) / effect if base or high else 0.0
    )
    least = (0.12 if base else 0.08) if high else (0.08 if base else 0.0)
    needed = max(by_ductility, least)
    thin, thick = v["bar_diameter"], v["largest_bar"] if v["largest_bar"] is not None else v["bar_diameter"]
    if thick < thin:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: largest_bar must not be below bar_diameter.",
            hint="bar_diameter is the thinnest long bar.",
        )
    if high:
        inner = min(core_b, core_h) - tie
        largest = min(inner / 3.0, 125.0, 6.0 * thin)
        smallest = max(6.0, 0.4 * thick * math.sqrt(fy / hoop_steel))
        zone = max(1.5 * max(b, h), clear * 1e3 / 6.0, 600.0)
    else:
        largest = min(min(core_b, core_h) / 2.0, 175.0, 8.0 * thin)
        smallest = 6.0
        zone = max(max(b, h), clear * 1e3 / 6.0, 450.0)
    if clear * 1e3 / max(b, h) < 3.0:
        zone = clear * 1e3
    held = 150.0 if high else 200.0
    result = {
        "capacity_shear": shear,
        "axial_ratio": pressed,
        "axial_limit": limit,
        "ductility_factor": ductility,
        "critical_length": zone,
        "confinement": effect,
        "hoop_ratio": given,
        "needed_ratio": needed,
        "utilization": 100.0 * needed / given,
        "largest_spacing": largest,
        "smallest_hoop": smallest,
        "bar_gap": max(gap_b, gap_h),
        "largest_gap": held,
    }
    if v["steel_area"] is not None:
        share = v["steel_area"] / area
        result["steel_ratio"] = 100.0 * share
        if not 0.01 * (1 - 1e-9) <= share <= 0.04 * (1 + 1e-9):
            ctx.warn("steel_ratio_out_of_range", "The long bars must be 1 to 4 % of the section.")
    if pressed > limit * (1.0 + 1e-9):
        ctx.warn(
            "axial_force_too_high",
            f"The axial force ratio is above the limit of {limit:g}. Use a larger column or stronger concrete.",
        )
    if given < needed * (1.0 - 1e-9):
        ctx.warn(
            "too_few_hoops",
            "The hoops do not confine the core enough. Use thicker hoops, more cross-ties or a smaller spacing.",
        )
    if s > largest * (1.0 + 1e-9):
        ctx.warn("hoops_too_far_apart", "The spacing of the hoops is above the largest one.")
    if tie < smallest * (1.0 - 1e-9):
        ctx.warn("hoops_too_thin", "The hoops are thinner than the code allows.")
    if max(gap_b, gap_h) > held * (1.0 + 1e-9):
        ctx.warn("bars_too_far_apart", "The bars that hoops hold are too far apart. Hold more bars.")
    if min(across, along) < 3:
        ctx.warn("bar_between_corners", "Each side of the column needs at least one bar between the corners.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic column: capacity shear and confining hoops (EN 1998-1)",
        version="1.0.0",
        summary="Shear force from the plastic hinges, ductility and confining hoops of the end zones of a column in a building of medium or high ductility, to EN 1998-1, 5.4 and 5.5.",
        keywords=(
            "capacity design",
            "confinement",
            "critical region",
            "ductile column",
            "hoops",
            "curvature ductility",
            "DCM",
            "DCH",
            "EN 1998",
            "Eurocode 8",
            "欧标抗震柱",
            "约束箍筋",
            "能力设计",
            "延性",
        ),
        inputs=(
            Param(
                "ductility_class",
                "Ductility class of the building: medium (DCM) or high (DCH).",
                kind="choice",
                choices=("medium", "high"),
            ),
            Param(
                "zone",
                "base for the end of the column at the foot of the building, above for all other end zones.",
                kind="choice",
                choices=("base", "above"),
            ),
            positive("width", "Width of the section, across the bending.", "mm", "b_c"),
            positive("height", "Depth of the section in the direction of the bending.", "mm", "h_c"),
            positive("clear_height", "Clear height of the column.", "m", "l_cl"),
            positive("axial_force", "Design axial force, positive in compression.", "kN", "N_Ed"),
            positive(
                "strength_top",
                "Moment strength of the column at its top, with the axial force of the seismic case.",
                "kN*m",
                "M_1",
            ),
            positive("strength_foot", "Moment strength at its foot.", "kN*m", "M_2"),
            Param(
                "beam_ratio_top",
                "Sum of the moment strengths of the beams over that of the columns at the top joint. Above 1 the column yields first, and 1 counts.",
                unit="1",
                symbol="r_1",
                default=1.0,
                default_reason="the column yields first, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_ratio_foot",
                "The same ratio at the joint at the foot.",
                unit="1",
                symbol="r_2",
                default=1.0,
                default_reason="the column yields first, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            *DUCTILITY,
            positive(
                "hoop_distance", "Distance from the edge of the concrete to the centre of the outer hoop.", "mm", "c_h"
            ),
            positive("hoop_diameter", "Diameter of the hoops and cross-ties.", "mm", "d_bw"),
            positive("hoop_spacing", "Spacing of the hoops along the column.", "mm", "s"),
            Param(
                "bars_across",
                "Number of long bars held by hoops or cross-ties along each side of length width, with the corners.",
                whole=True,
                unit="1",
                symbol="n_b",
                hard_min=2,
            ),
            Param(
                "bars_along",
                "The same number along each side of length height.",
                whole=True,
                unit="1",
                symbol="n_h",
                hard_min=2,
            ),
            positive("bar_diameter", "Diameter of the thinnest long bar.", "mm", "d_bL"),
            positive("largest_bar", "Diameter of the thickest long bar, if the bars differ.", "mm", "d_bM", False),
            positive("steel_area", "Area of all long bars.", "mm**2", "A_s", False),
            CYLINDER,
            BAR_STRENGTH,
            Param(
                "hoop_strength",
                "Characteristic yield strength of the hoops.",
                unit="MPa",
                symbol="f_ywk",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SAFETY,
        ),
        outputs=(
            Output("capacity_shear", "Shear force to design the column for, when plastic hinges form.", "kN", "V_Ed"),
            Output("axial_ratio", "Axial force ratio.", "1", "ν_d"),
            Output("axial_limit", "Largest axial force ratio.", "1", "ν_max"),
            Output("ductility_factor", "Curvature ductility that the end zone needs.", "1", "μ_φ"),
            Output("critical_length", "Length of the end zone.", "mm", "l_cr"),
            Output("confinement", "Effect of the hoops on the core.", "1", "α"),
            Output("hoop_ratio", "Mechanical volume ratio of your hoops.", "1", "ω_wd"),
            Output("needed_ratio", "Ratio that you need.", "1", "ω_req"),
            Output("utilization", "Needed ratio over the given one.", "percent", "η"),
            Output("largest_spacing", "Largest spacing of the hoops in the end zone.", "mm", "s_max"),
            Output("smallest_hoop", "Smallest diameter of the hoops.", "mm", "d_min"),
            Output("bar_gap", "Largest distance between held bars.", "mm", "b_i"),
            Output("largest_gap", "Limit for this distance.", "mm", "b_max"),
            Output("steel_ratio", "Long bars over the section.", "percent", "ρ_l"),
        ),
        formulas=(
            "V_Ed = γ_Rd·[M_1·min(1, r_1) + M_2·min(1, r_2)]/l_cl, γ_Rd = 1.1 for DCM, 1.3 for DCH",
            "ν_d = N_Ed/(b_c·h_c·f_cd), f_cd = f_ck/γ_c, ν_max = 0.65 for DCM, 0.55 for DCH",
            "μ_φ = 2·q_o − 1 for T_1 ≥ T_C; μ_φ = 1 + 2·(q_o − 1)·T_C/T_1 below; 1.5 times for bars of class B",
            "α·ω_req = 30·μ_φ·ν_d·ε_syd·b_c/b_o − 0.035, ε_syd = f_yk/(1.15·E_s), b_o = b_c − 2·c_h",
            "ω_req ≥ 0.08 for DCM at the base; ω_req ≥ 0.12 for DCH at the base, 0.08 above",
            "α = [1 − Σb_i²/(6·b_o·h_o)]·[1 − s/(2·b_o)]·[1 − s/(2·h_o)], h_o = h_c − 2·c_h",
            "ω_wd = A_1·(n_b·h_o + n_h·b_o)/(b_o·h_o·s)·f_ywd/f_cd, A_1 = π·d_bw²/4, f_ywd = f_ywk/1.15",
            "s_max = min(b_o/2, 175 mm, 8·d_bL) for DCM; s_max = min(b_in/3, 125 mm, 6·d_bL) for DCH, b_in is the core inside the hoops",
            "l_cr = max(h_c, l_cl/6, 450 mm) for DCM; l_cr = max(1.5·h_c, l_cl/6, 600 mm) for DCH; the whole height if l_cl/h_c < 3",
            "d_min = 6 mm; for DCH also 0.4·d_bM·√(f_ydL/f_ydw)",
            "b_i = max[b_o/(n_b − 1), h_o/(n_h − 1)], b_max = 200 mm for DCM, 150 mm for DCH, ρ_l = A_s/(b_c·h_c)",
        ),
        assumptions=(
            "The held bars lie at equal distances on each side, and their distances count from hoop centre to hoop centre, which is on the safe side.",
            "Each held bar has a straight leg of a hoop or cross-tie across the whole core.",
        ),
        limitations=(
            "Uses the values that EN 1998-1 recommends. A National Annex may change them.",
            "The column is rectangular. Round columns have other factors.",
            "The shear strength for this force follows from EN 1992-1-1 and is not checked.",
            "For DCM the column above the base needs no calculated hoop ratio. Its spacing and diameter still count.",
            "For DCH above the base, 2/3 of the behaviour factor may count if the columns are stronger than the beams. Enter the lower basic_factor yourself.",
            "Check both directions of the column.",
        ),
        sources=(
            en1998_1("5.4.2.3", "Capacity shear force of columns."),
            en1998_1("5.4.3.2", "Columns of medium ductility."),
            en1998_1("5.5.3.2", "Columns of high ductility."),
            en1998_1("5.2.3.4", "Curvature ductility."),
        ),
        related=(
            "mechanical/R-2805",
            "mechanical/R-6202",
            "mechanical/R-4508",
            "mechanical/R-4306",
        ),
        formula=_formula,
    )
)

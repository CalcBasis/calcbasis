"""mechanical/R-2205 — Reinforcement for bending, shear and torsion together (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    ALONG,
    BARS,
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    TOP_FLANGE,
    beam_torsion,
    bending_steel,
    core,
    crushing,
    flanges,
    gb50010,
    least_ratio,
    limit_depth,
    part_steel,
    section_factor,
    shear_share,
    side_share,
    stirrup_spacing,
    stirrup_strength,
    stress_block,
    torsion_factor,
    weak_concrete,
)

CALC_ID = "mechanical/R-2205"


def _formula(v, ctx):
    h0 = v["height"] - v["tension_cover"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    if abs(v["legs"] - round(v["legs"])) > 1e-9 or v["legs"] < 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: legs must be a whole number of at least 2.",
            hint="Torsion needs a closed stirrup, which has 2 legs.",
        )
    grade, steel, b, h = v["concrete"], v["steel"], v["width"], v["height"]
    sizes = flanges(v, CALC_ID)
    wide, thick, low_wide, low_thick = sizes
    if thick >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: flange_height must be below the effective depth.",
            hint="The tension bars must lie below the flange.",
        )
    fc, ft, _ = CONCRETE[grade]
    fy, fyv, zeta = STEEL[steel][1], stirrup_strength(v["stirrup_steel"]), v["strength_ratio"]
    web, factor = section_factor(h0, thick, low_thick, h, b)
    if web / b > 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is more than six times as high as it is wide.",
            hint="6.4.1 leaves such thin webs to special rules.",
        )
    force, torsion = v["shear"] * 1000.0, v["torsion"] * 1e6
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    parts = beam_torsion(b, h, sizes)
    modulus = sum(part[1] for part in parts)
    base = ft * b * h0
    use = 100.0 * (force / (b * h0) + torsion / (0.8 * modulus)) / (factor * crushing(grade) * fc)
    small_shear, small_torsion = force <= 0.5 * share * base, torsion <= 0.175 * ft * modulus
    alpha, _ = stress_block(grade)
    bend = bending_steel(
        v["moment"] * 1e6,
        b,
        h0,
        wide,
        thick,
        alpha * fc,
        fy,
        limit_depth(grade, steel),
        v["compression_cover"],
        CALC_ID,
    )

    web_modulus = parts[0][1]
    web_torsion = torsion * web_modulus / modulus
    if small_torsion:
        beta, shear_part, torsion_part = 0.5, share * base, web_torsion
        ctx.warn(
            "torsion_neglected",
            "The torsion is below 0.175·f_t·W_t, so 6.4.12 leaves it out of the strength. The smallest torsion steel stays.",
        )
    elif small_shear:
        beta, shear_part, torsion_part = 1.0, force, 0.35 * ft * web_modulus
        ctx.warn("shear_neglected", "The shear force is so small that 6.4.12 leaves it out of the strength.")
    else:
        beta = torsion_factor(force, web_torsion, web_modulus, b, h0, ratio)
        shear_part, torsion_part = (1.5 - beta) * share * base, beta * 0.35 * ft * web_modulus
    upright = max(force - shear_part, 0.0) / (fyv * h0)
    core_width, core_height = b - 2.0 * v["core_cover"], h - 2.0 * v["core_cover"]
    area, around = core(h, b, v["core_cover"], CALC_ID)
    leg, along = part_steel(web_torsion, torsion_part, area, around, zeta, fy, fyv)
    outer = max(upright / v["legs"] + leg, 0.28 * ft / fyv * b / 2.0)
    slenderness = min(torsion / (force * b), 2.0) if force > 0.0 else 2.0
    least_along = 0.6 * math.sqrt(slenderness) * ft / fy * b * h
    if leg > 0.0:
        least_along = max(least_along, 0.6 * fyv * leg * around / fy)
    bars = max(along, least_along)
    levels, edge, between = side_share(b, core_width, core_height)
    least_bend = least_ratio(grade, steel) * (b * h + (low_wide - b) * low_thick)
    result = {
        "tension_side": max(bend["tension"], least_bend) + edge * bars,
        "each_level": between * bars if levels > 2 else 0.0,
        "compressed_side": bend["compression"] + edge * bars,
        "bar_levels": float(levels),
        "outer_leg": 1000.0 * outer,
        "spacing": min(math.pi * v["stirrup_diameter"] ** 2 / 4.0 / outer, stirrup_spacing(h, True)),
        "limit_use": use,
        "bending_steel": max(bend["tension"], least_bend),
        "torsion_bars": bars,
        "torsion_factor": beta,
        "shear_steel": 1000.0 * upright,
        "torsion_leg": 1000.0 * leg,
        "web_torsion": web_torsion / 1e6,
        "torsion_modulus": modulus,
    }
    for name, value, length, thickness in parts[1:]:
        moment = torsion * value / modulus
        zone, rim = core(length, thickness, v["core_cover"], CALC_ID)
        one, steel_along = part_steel(moment, moment if small_torsion else 0.35 * ft * value, zone, rim, zeta, fy, fyv)
        one_least = max(one, 0.28 * ft / fyv * min(length, thickness) / 2.0)
        along_least = 0.6 * math.sqrt(2.0) * ft / fy * length * thickness
        if one > 0.0:
            along_least = max(along_least, 0.6 * fyv * one_least * rim / fy)
        result.update({f"{name}_stirrups": 1000.0 * one_least, f"{name}_bars": max(steel_along, along_least)})
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes before the steel yields. Make the section larger or use stronger concrete.",
        )
    if bend["compression"] > 0.0:
        ctx.warn(
            "compression_steel",
            "The concrete alone cannot carry the moment. A deeper beam is often cheaper than steel on both sides.",
        )
    if bend["tension"] < least_bend:
        ctx.warn("minimum_steel_governs", "The smallest bending steel decides, not the moment.")
    weak_concrete(grade, steel, ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement for bending, shear and torsion together (GB/T 50010)",
        version="1.0.0",
        summary="Bars at the tension side, at the sides and at the compressed side and the stirrups of a rectangular, T- or I-shaped beam with a moment, a shear force and a torsion moment, to GB/T 50010, 6.4.9, 6.4.12 and 6.4.13.",
        keywords=(
            "bending shear torsion",
            "combined",
            "edge beam",
            "torsion bars",
            "canopy beam",
            "side bars",
            "弯剪扭构件",
            "弯剪扭配筋",
            "雨篷梁",
            "边框架梁",
            "受扭纵筋",
            "箍筋叠加",
            "吊车梁",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Design moment. It presses the flange of a T-section.", "kN*m", "M"),
            not_negative("shear", "Design shear force.", "kN", "V"),
            positive("torsion", "Design torsion moment.", "kN*m", "T"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("tension_cover", "Distance from the tension edge to the centre of the tension bars.", "mm", "a_s"),
            positive(
                "core_cover",
                "Distance from the surface to the inside of the stirrup: concrete cover plus diameter of the stirrup.",
                "mm",
                "c_i",
            ),
            CONCRETE_GRADE,
            BARS,
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Number of legs of one set of stirrups across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
            Param(
                "strength_ratio",
                "Strength of the bars along the beam over the strength of the stirrups, ζ. The code allows 0.6 to 1.7.",
                unit="1",
                symbol="ζ",
                default=1.2,
                default_reason="the commentary names 1.2 as the best value",
                hard_min=0.6,
                hard_max=1.7,
            ),
            *LOAD_KIND,
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of the compression bars.",
                "mm",
                "a'_s",
                False,
            ),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
        ),
        outputs=(
            Output(
                "tension_side", "Steel at the tension side: bending and its part of the torsion bars.", "mm**2", "A_b"
            ),
            Output("each_level", "Torsion bars at each level between, both sides together.", "mm**2", "A_m"),
            Output("compressed_side", "Steel at the compressed side.", "mm**2", "A_t"),
            Output("bar_levels", "Levels of bars over the height, with top and bottom.", "1", "m"),
            Output(
                "outer_leg",
                "Area of one outer stirrup leg per metre, for shear and torsion together.",
                "mm**2/m",
                "a_o",
            ),
            Output("spacing", "Largest spacing of the stirrups.", "mm", "s"),
            Output("limit_use", "Use of the section limit.", "percent", "η"),
            Output("bending_steel", "Tension steel for bending.", "mm**2", "A_s"),
            Output("torsion_bars", "All torsion bars along the web.", "mm**2", "A_stl"),
            Output("torsion_factor", "Factor for the concrete in torsion.", "1", "β_t"),
            Output("shear_steel", "Stirrups for shear per metre, all legs.", "mm**2/m", "a_v"),
            Output("torsion_leg", "One stirrup leg per metre for torsion.", "mm**2/m", "a_t"),
            Output("web_torsion", "Torsion of the web.", "kN*m", "T_w"),
            Output("torsion_modulus", "Plastic torsion modulus of the section.", "mm**3", "W_t"),
            Output("flange_stirrups", "One stirrup leg per metre in the compressed flange.", "mm**2/m", "a'_f"),
            Output("flange_bars", "Torsion bars along the compressed flange.", "mm**2", "A'_lf"),
            Output("tension_flange_stirrups", "One stirrup leg per metre in the tension flange.", "mm**2/m", "a_f"),
            Output("tension_flange_bars", "Torsion bars along the tension flange.", "mm**2", "A_lf"),
        ),
        formulas=(
            "T ≤ 0.175·f_t·W_t: bending and shear alone; V ≤ 0.35·f_t·b·h_0 (concentrated loads 0.875/(λ + 1)): bending and torsion alone",
            "A_s from M as in R-2001, not below ρ_min·(b·h + (b_f − b)·h_f)",
            "T_w = T·W_tw/W_t, β_t with T_w and W_tw as in R-2204",
            "a_v = (V − (1.5 − β_t)·α_cv·f_t·b·h_0)/(f_yv·h_0)",
            "a_t = (T_w − β_t·0.35·f_t·W_tw)/(1.2·√ζ·f_yv·A_cor), A_stl = ζ·f_yv·a_t·u_cor/f_y ≥ 0.6·√(T/(V·b))·f_t/f_y·b·h",
            "a_o = a_v/n + a_t ≥ 0.28·f_t/f_yv·b/2, s = (π·d_v²/4)/a_o, not above Table 9.2.9",
            "A_b = A_s + k_e·A_stl, A_t = A'_s + k_e·A_stl, k_e = (b_cor + h_cor/(m − 1))/u_cor",
            "A_m = 2·h_cor/((m − 1)·u_cor)·A_stl, levels at most 200 mm and b apart",
            "flanges: torsion alone as in R-2202",
        ),
        assumptions=(
            ALONG,
            "Torsion spreads over the rectangles of the section in proportion to their plastic modulus (6.4.5).",
            "The torsion bars are spread evenly around the stirrup, and each level takes the length of the edge nearest to it.",
            "Moment, shear force and torsion act at the same section.",
            "Only the outer legs count for torsion and for the smallest stirrup ratio.",
        ),
        limitations=(
            SCOPE,
            "Rectangular, T- and I-sections without axial force or prestress. Box sections follow 6.4.10.",
            "The bars of the flange in bending and its torsion bars must also be added where they lie together.",
            "All torsion bars are anchored like tension bars at the supports (9.2.5).",
            "Crack width and deflection need their own checks.",
        ),
        sources=(
            gb50010("6.4.5, 6.4.8, 6.4.9, 6.4.12 and 6.4.13", "Bending, shear and torsion together."),
            gb50010("8.5.1, 9.2.5, 9.2.9 and 9.2.10", "Smallest steel and layout of the bars."),
        ),
        related=(
            "mechanical/R-2001",
            "mechanical/R-2201",
            "mechanical/R-2204",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)

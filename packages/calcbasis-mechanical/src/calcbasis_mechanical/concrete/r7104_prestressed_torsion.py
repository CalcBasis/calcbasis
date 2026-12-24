"""mechanical/R-7104 — Torsion with shear in a prestressed beam (JGJ 369)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    core,
    crushing,
    gb50010,
    part_steel,
    plastic_torsion,
    shear_share,
    stirrup_spacing,
    stirrup_strength,
    torsion_factor,
    web_factor,
)
from ._prestress import jgj369

CALC_ID = "mechanical/R-7104"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if not h / 2.0 < h0 < h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must lie between half of the height and the height.",
            hint="Check the sizes in mm.",
        )
    if h < b:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: height must be at least width.", hint="These formulas are for upright beams."
        )
    if h0 / b > 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is more than six times as high as it is wide.",
            hint="Such thin webs need special rules.",
        )
    grade = v["concrete"]
    fc, ft, _ = CONCRETE[grade]
    fy, fyv = STEEL[v["steel"]][1], stirrup_strength(v["stirrup_steel"])
    whole = v["transformed_area"] if v["transformed_area"] is not None else b * h
    push = min(v["prestress"] * 1000.0, 0.3 * fc * whole)
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    modulus = plastic_torsion(b, h)
    force, torsion = v["shear"] * 1000.0, v["torsion"] * 1e6
    zeta = min(v["strength_ratio"], 1.7)
    helps = v["strength_ratio"] >= 1.7 * (1.0 - 1e-9) and v["eccentricity"] <= h / 6.0 * (1.0 + 1e-9)
    if push > 0.0 and not helps:
        ctx.warn(
            "prestress_not_counted",
            "The prestress helps against torsion only with a strength ratio of 1.7 and an eccentricity of at most h/6.",
        )
    beta = torsion_factor(force, torsion, modulus, b, h0, ratio) if force > 0.0 else 1.0
    extra = 0.05 * push / whole if helps else 0.0
    by_concrete = beta * (0.35 * ft + extra) * modulus
    in_shear = (1.5 - beta) * (share * ft * b * h0 + 0.05 * push) if force > 0.0 else 0.0
    area, around = core(h, b, v["core_cover"], CALC_ID)
    leg, _ = part_steel(torsion, by_concrete, area, around, zeta, fy, fyv)
    upright = max(force - in_shear, 0.0) / (fyv * h0)
    limit = web_factor(h0 / b) * crushing(grade) * fc
    use = 100.0 * (force / (b * h0) + torsion / (0.8 * modulus)) / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes before the steel yields. Make the section larger or use stronger concrete.",
        )
    acting = force / (b * h0) + torsion / modulus
    free = 0.7 * ft + 0.05 * push / (b * h0)
    if acting <= free:
        ctx.warn(
            "smallest_steel_enough",
            "Shear and torsion are so small that 5.6.1 asks for no strength check. The smallest steel is enough.",
        )
    least = 0.28 * ft / fyv * b / 2.0
    outer = leg + upright / v["legs"]
    chosen = max(outer, least)
    if outer < least:
        ctx.warn("minimum_stirrups_govern", "The smallest stirrup ratio decides, not the strength.")
    along = v["strength_ratio"] * fyv * leg * around / fy
    result = {
        "outer_leg": 1000.0 * chosen,
        "torsion_leg": 1000.0 * leg,
        "shear_steel": 1000.0 * upright,
        "torsion_bars": along,
        "limit_use": use,
        "no_check_use": 100.0 * acting / free,
        "concrete_torsion": by_concrete / 1e6,
        "concrete_shear": in_shear / 1000.0,
        "torsion_factor": beta,
        "minimum_leg": 1000.0 * least,
        "prestress_used": push / 1000.0,
        "torsion_modulus": modulus,
    }
    if v["stirrup_diameter"] is not None:
        result["spacing"] = min(math.pi * v["stirrup_diameter"] ** 2 / 4.0 / chosen, stirrup_spacing(h, True))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torsion with shear in a prestressed beam (JGJ 369)",
        version="1.0.0",
        summary="Stirrups and bars of a rectangular prestressed concrete beam for torsion, alone or with a shear force, with the help of the prestress, to JGJ 369, 5.6.",
        keywords=(
            "prestressed beam",
            "torsion",
            "shear and torsion",
            "closed stirrups",
            "torsional strength",
            "预应力混凝土",
            "受扭承载力",
            "剪扭构件",
            "受扭箍筋",
            "预应力构件受扭",
            "βt",
            "JGJ 369",
        ),
        inputs=(
            positive("torsion", "Design torsion moment.", "kN*m", "T"),
            zero("shear", "Design shear force.", "kN", "V", "torsion alone"),
            *LOAD_KIND,
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "h_0"),
            positive("core_cover", "From the face of the beam to the inside of the stirrup.", "mm", "c_k"),
            CONCRETE_GRADE,
            BARS,
            STIRRUP_STEEL,
            positive(
                "prestress",
                "Force in the tendons and bars when the concrete stress at their level is zero (5.1.11).",
                "kN",
                "N_p0",
            ),
            not_negative("eccentricity", "Distance of this force from the centre of the section.", "mm", "e_p0"),
            positive(
                "transformed_area",
                "Area of the transformed section. Left out: width times height.",
                "mm**2",
                "A_0",
                False,
            ),
            Param(
                "strength_ratio",
                "Strength of the bars along the beam over that of the stirrups. The prestress counts only from 1.7 on.",
                unit="1",
                symbol="ζ",
                default=1.7,
                default_reason="the prestress then helps",
                hard_min=0.6,
                hard_max=3.0,
            ),
            Param(
                "legs",
                "Number of stirrup legs along the shear force.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=2.0,
                hard_max=12.0,
            ),
            positive("stirrup_diameter", "Diameter of the stirrups, for their spacing.", "mm", "d_v", False),
        ),
        outputs=(
            Output("outer_leg", "Area of one outer stirrup leg for each metre of the beam.", "mm**2/m", "a_o"),
            Output("spacing", "Largest spacing of the stirrups. Only with stirrup_diameter.", "mm", "s"),
            Output(
                "torsion_bars",
                "Area of all bars along the beam for torsion, spread around the section.",
                "mm**2",
                "A_stl",
            ),
            Output("torsion_leg", "Part of the outer leg for torsion.", "mm**2/m", "a_t"),
            Output("shear_steel", "All legs for shear.", "mm**2/m", "a_v"),
            Output("limit_use", "Use of the section limit.", "percent", "η_l"),
            Output("no_check_use", "Stress over that up to which no strength check is needed.", "percent", "η_0"),
            Output("concrete_torsion", "Torsion that concrete and prestress carry.", "kN*m", "T_c"),
            Output("concrete_shear", "Shear force that concrete and prestress carry.", "kN", "V_c"),
            Output("torsion_factor", "Factor for the concrete in torsion with shear.", "1", "β_t"),
            Output("minimum_leg", "Smallest outer leg.", "mm**2/m", "a_min"),
            Output("prestress_used", "Prestress that counts.", "kN", "N_p"),
            Output("torsion_modulus", "Plastic torsion modulus.", "mm**3", "W_t"),
        ),
        formulas=(
            "W_t = b²·(3·h − b)/6, N_p = min(N_p0, 0.3·f_c·A_0)",
            "T_c = β_t·(0.35·f_t + 0.05·N_p/A_0)·W_t; without N_p for ζ < 1.7 or e_p0 > h/6",
            "a_t = (T − T_c)/(1.2·√ζ_1·f_yv·A_cor), ζ_1 = min(ζ, 1.7), A_cor = (b − 2·c_k)·(h − 2·c_k)",
            "A_stl = ζ·f_yv·a_t·u_cor/f_y, u_cor = 2·(b + h − 4·c_k)",
            "V_c = (1.5 − β_t)·(α_cv·f_t·b·h_0 + 0.05·N_p), a_v = (V − V_c)/(f_yv·h_0)",
            "β_t = 1.5/[1 + 0.5·V·W_t/(T·b·h_0)], 0.5 ≤ β_t ≤ 1; 1 without shear",
            "Beams with point loads: α_cv = 1.75/(λ + 1), and 0.2·(λ + 1) for 0.5 in β_t; else α_cv = 0.7",
            "a_o = max(a_t + a_v/n, a_min), a_min = 0.14·f_t·b/f_yv",
            "η_l = [V/(b·h_0) + T/(0.8·W_t)]/(k·β_c·f_c), k = 0.25 to 0.20",
            "η_0 = [V/(b·h_0) + T/W_t]/[0.7·f_t + 0.05·N_p/(b·h_0)]",
        ),
        assumptions=("The bars and stirrups yield, and cracks run around the beam at 45°.",),
        limitations=(
            SCOPE,
            "Follows JGJ 369-2016, 5.6. No newer edition was found in December 2026; check before use.",
            "Equation 5.6.3-3 of the source copy puts W_t beside the prestress only. We take W_t for both parts, as in GB/T 50010, 6.4.8.",
            "The bars for bending and the tendons come on top. The smallest bars for torsion follow mechanical/R-2204.",
            "Sections with flanges and boxes are not covered.",
        ),
        sources=(
            jgj369("5.6.1 to 5.6.3", "Torsion with shear and prestress."),
            gb50010("6.4.1 and 9.2.10", "Section limit and least stirrups."),
        ),
        related=(
            "mechanical/R-2202",
            "mechanical/R-2204",
            "mechanical/R-7103",
        ),
        formula=_formula,
    )
)

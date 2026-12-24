"""mechanical/R-2204 — Stirrups and bars for shear with torsion, rectangular beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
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
    side_share,
    stirrup_spacing,
    stirrup_strength,
    torsion_factor,
    weak_concrete,
    web_factor,
)

CALC_ID = "mechanical/R-2204"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    if abs(v["legs"] - round(v["legs"])) > 1e-9 or v["legs"] < 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: legs must be a whole number of at least 2.",
            hint="Torsion needs a closed stirrup, which has 2 legs.",
        )
    grade, steel, b, h, h0 = v["concrete"], v["steel"], v["width"], v["height"], v["effective_depth"]
    fc, ft, _ = CONCRETE[grade]
    fy, fyv, zeta = STEEL[steel][1], stirrup_strength(v["stirrup_steel"]), v["strength_ratio"]
    web = h0
    if web / b > 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is more than six times as high as it is wide.",
            hint="6.4.1 leaves such thin webs to special rules.",
        )
    force, torsion = v["shear"] * 1000.0, v["torsion"] * 1e6
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    modulus = plastic_torsion(b, h)
    beta = torsion_factor(force, torsion, modulus, b, h0, ratio)
    shear_part, torsion_part = (1.5 - beta) * share * ft * b * h0, beta * 0.35 * ft * modulus
    upright = max(force - shear_part, 0.0) / (fyv * h0)
    area, around = core(h, b, v["core_cover"], CALC_ID)
    leg, along = part_steel(torsion, torsion_part, area, around, zeta, fy, fyv)
    outer = upright / v["legs"] + leg
    least = 0.28 * ft / fyv * b / 2.0
    chosen = max(outer, least)
    least_bars = 0.6 * math.sqrt(min(torsion / (force * b), 2.0)) * ft / fy * b * h
    if leg > 0.0:
        least_bars = max(least_bars, 0.6 * fyv * leg * around / fy)
    bars = max(along, least_bars)
    levels, _, _ = side_share(b, b - 2.0 * v["core_cover"], h - 2.0 * v["core_cover"])
    limit = web_factor(web / b) * crushing(grade) * fc
    use = 100.0 * (force / (b * h0) + torsion / (0.8 * modulus)) / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes before the steel yields. Make the section larger or use stronger concrete.",
        )
    if force / (b * h0) + torsion / modulus <= 0.7 * ft:
        ctx.warn(
            "smallest_steel_enough",
            "Shear and torsion are so small that 6.4.2 asks for no strength check. The smallest steel is enough.",
        )
    if outer < least:
        ctx.warn("minimum_stirrups_govern", "The smallest stirrup ratio decides, not the strength.")
    weak_concrete(grade, steel, ctx)
    result = {
        "outer_leg": 1000.0 * chosen,
        "spacing": min(math.pi * v["stirrup_diameter"] ** 2 / 4.0 / chosen, stirrup_spacing(h, True)),
        "torsion_bars": bars,
        "bar_levels": float(levels),
        "limit_use": use,
        "torsion_factor": beta,
        "shear_steel": 1000.0 * upright,
        "torsion_leg": 1000.0 * leg,
        "concrete_shear": shear_part / 1000.0,
        "concrete_torsion": torsion_part / 1e6,
        "minimum_leg": 1000.0 * least,
        "minimum_bars": least_bars,
        "torsion_modulus": modulus,
    }
    if ratio > 0.0:
        result["shear_span_ratio"] = ratio
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stirrups and bars for shear with torsion, rectangular beam (GB/T 50010)",
        version="1.0.0",
        summary="Stirrups and bars along a rectangular concrete beam for a shear force together with a torsion moment, where both share the strength of the concrete, to GB/T 50010, 6.4.8.",
        keywords=(
            "shear and torsion",
            "torsion",
            "closed stirrups",
            "interaction",
            "edge beam",
            "剪扭构件",
            "受剪扭承载力",
            "剪扭相关",
            "βt",
            "受扭箍筋",
            "边梁",
            "雨篷梁",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force.", "kN", "V"),
            positive("torsion", "Design torsion moment.", "kN*m", "T"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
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
        ),
        outputs=(
            Output(
                "outer_leg",
                "Area of one outer stirrup leg per metre, for shear and torsion together.",
                "mm**2/m",
                "a_o",
            ),
            Output("spacing", "Largest spacing of the stirrups.", "mm", "s"),
            Output("torsion_bars", "All bars along the beam for torsion.", "mm**2", "A_stl"),
            Output("bar_levels", "Least number of levels over the height for these bars.", "1", "m"),
            Output("limit_use", "Use of the section limit.", "percent", "η"),
            Output("torsion_factor", "Factor for the concrete in torsion.", "1", "β_t"),
            Output("shear_steel", "Stirrups for shear per metre, all legs.", "mm**2/m", "a_v"),
            Output("torsion_leg", "One stirrup leg per metre for torsion.", "mm**2/m", "a_t"),
            Output("concrete_shear", "Shear force that the concrete carries.", "kN", "V_c"),
            Output("concrete_torsion", "Torsion that the concrete carries.", "kN*m", "T_c"),
            Output("minimum_leg", "Smallest outer leg per metre.", "mm**2/m", "a_m"),
            Output("minimum_bars", "Smallest area of the bars.", "mm**2", "A_m"),
            Output("torsion_modulus", "Plastic torsion modulus.", "mm**3", "W_t"),
            Output("shear_span_ratio", "Shear span ratio, 1.5 to 3.", "1", "λ"),
        ),
        formulas=(
            "β_t = 1.5/(1 + 0.5·V·W_t/(T·b·h_0)), concentrated loads: 0.2·(λ + 1) in place of 0.5; 0.5 ≤ β_t ≤ 1",
            "V_c = (1.5 − β_t)·α_cv·f_t·b·h_0, α_cv = 0.7 or 1.75/(λ + 1)",
            "T_c = β_t·0.35·f_t·W_t",
            "a_v = (V − V_c)/(f_yv·h_0), a_t = (T − T_c)/(1.2·√ζ·f_yv·A_cor)",
            "a_o = max(a_v/n + a_t, a_m), a_m = 0.28·f_t/f_yv·b/2, s = (π·d_v²/4)/a_o, not above Table 9.2.9",
            "A_stl = max(ζ·f_yv·a_t·u_cor/f_y, A_m), A_m = 0.6·√(T/(V·b))·f_t/f_y·b·h, T/(V·b) ≤ 2",
            "η = (V/(b·h_0) + T/(0.8·W_t))/(k_s·β_c·f_c)",
        ),
        assumptions=(
            "The steel for shear and for torsion is added, and only the concrete part is shared.",
            "Only the outer legs count for torsion and for the smallest stirrup ratio (9.2.10).",
            "The spacing follows the stricter column of Table 9.2.9.",
        ),
        limitations=(
            SCOPE,
            "Rectangular sections without axial force or prestress. T- and I-sections with bending are in R-2205.",
            "Bending needs its own bars on top of these (R-2205).",
            "The stirrups are closed, with hooks of 135° and straight ends of 10 diameters.",
            "Where the torsion comes only from the turning of a beam that is held by its slab, the spacing should stay below 0.75·b.",
        ),
        sources=(
            gb50010("6.4.1 to 6.4.4 and 6.4.8", "Shear and torsion together."),
            gb50010("9.2.5, 9.2.9 and 9.2.10", "Smallest bars and stirrups."),
        ),
        related=(
            "mechanical/R-2201",
            "mechanical/R-2202",
            "mechanical/R-2205",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)

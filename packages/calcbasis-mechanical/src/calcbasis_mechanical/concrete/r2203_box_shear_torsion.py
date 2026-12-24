"""mechanical/R-2203 — Box section in torsion and shear (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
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
    shear_share,
    stirrup_spacing,
    stirrup_strength,
    torsion_factor,
    web_factor,
)

CALC_ID = "mechanical/R-2203"


def _formula(v, ctx):
    wide, high, wall, slab, h0 = v["width"], v["height"], v["wall_thickness"], v["slab_thickness"], v["effective_depth"]
    if h0 >= high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    clear, hollow = high - 2.0 * slab, wide - 2.0 * wall
    if clear <= 0.0 or hollow <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the walls leave no hole.", hint="Use R-2204 for a full section.")
    if wide > high * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: width must be the shorter side.",
            hint="The torsion modulus of 6.4.3 is written for a box that is at least as high as it is wide.",
        )
    if wall < wide / 7.0 * (1.0 - 1e-9) or wall > slab * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the side walls must have b_h/7 or more and must not be thicker than top and bottom.",
            hint="6.4.1 sets both limits.",
        )
    if clear / wall > 6.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the side walls are more than six times as high as they are thick.",
            hint="6.4.1 leaves such thin walls to special rules.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fy, fyv, zeta = STEEL[v["steel"]][1], stirrup_strength(v["stirrup_steel"]), v["strength_ratio"]
    force, torsion, b = v["shear"] * 1000.0, v["torsion"] * 1e6, 2.0 * wall
    modulus = wide**2 / 6.0 * (3.0 * high - wide) - hollow**2 / 6.0 * (3.0 * clear - hollow)
    thin = min(2.5 * wall / wide, 1.0)
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    beta = torsion_factor(force, torsion, thin * modulus, b, h0, ratio)
    shear_part = (1.5 - beta) * share * ft * b * h0
    torsion_part = 0.35 * thin * beta * ft * modulus
    upright = max(force - shear_part, 0.0) / (fyv * h0)
    area, around = core(high, wide, v["core_cover"], CALC_ID)
    leg, along = part_steel(torsion, torsion_part, area, around, zeta, fy, fyv)
    least = 0.28 * ft / fyv * wide / 2.0
    chosen = max(upright / 2.0 + leg, least)
    least_bars = 0.6 * math.sqrt(min(torsion / (force * wide), 2.0) if force > 0.0 else 2.0) * ft / fy * wide * high
    if leg > 0.0:
        least_bars = max(least_bars, 0.6 * fyv * leg * around / fy)
    limit = web_factor(clear / wall) * crushing(v["concrete"]) * fc
    use = 100.0 * (force / (b * h0) + torsion / (0.8 * modulus)) / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes before the steel yields. Make the walls thicker or use stronger concrete.",
        )
    if force / (b * h0) + torsion / modulus <= 0.7 * ft:
        ctx.warn(
            "smallest_steel_enough",
            "Shear and torsion are so small that 6.4.2 asks for no strength check. The smallest steel is enough.",
        )
    if upright / 2.0 + leg < least:
        ctx.warn("minimum_stirrups_govern", "The smallest stirrup ratio decides, not the strength.")
    result = {
        "outer_leg": 1000.0 * chosen,
        "spacing": min(math.pi * v["stirrup_diameter"] ** 2 / 4.0 / chosen, stirrup_spacing(high, True)),
        "torsion_bars": max(along, least_bars),
        "limit_use": use,
        "torsion_factor": beta,
        "wall_factor": thin,
        "torsion_modulus": modulus,
        "concrete_shear": shear_part / 1000.0,
        "concrete_torsion": torsion_part / 1e6,
        "shear_steel": 1000.0 * upright,
        "torsion_leg": 1000.0 * leg,
        "minimum_leg": 1000.0 * least,
        "minimum_bars": least_bars,
    }
    if ratio > 0.0:
        result["shear_span_ratio"] = ratio
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Box section in torsion and shear (GB/T 50010)",
        version="1.0.0",
        summary="Stirrups and bars of a hollow box beam for torsion, alone or with a shear force, to GB/T 50010, 6.4.6 and 6.4.10.",
        keywords=(
            "box section",
            "hollow section",
            "torsion",
            "shear and torsion",
            "box girder",
            "closed stirrups",
            "GB 50010",
            "箱形截面",
            "受扭承载力",
            "剪扭构件",
            "箱梁",
            "受扭箍筋",
        ),
        inputs=(
            positive("torsion", "Design torsion moment.", "kN*m", "T"),
            zero("shear", "Design shear force.", "kN", "V", "torsion alone"),
            *LOAD_KIND,
            positive("width", "Width of the whole box, the shorter side.", "mm", "b_h"),
            positive("height", "Height of the whole box.", "mm", "h_h"),
            positive("wall_thickness", "Thickness of one side wall.", "mm", "t_w"),
            positive("slab_thickness", "Thickness of top and bottom, both the same.", "mm", "t_f"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            positive(
                "core_cover",
                "Distance from the surface to the inside of the outer stirrup: concrete cover plus diameter of the stirrup.",
                "mm",
                "c_i",
            ),
            CONCRETE_GRADE,
            BARS,
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the outer stirrups.", "mm", "d_v"),
            Param(
                "strength_ratio",
                "Strength of the bars along the beam over the strength of the stirrups. The code allows 0.6 to 1.7.",
                unit="1",
                symbol="ζ",
                default=1.2,
                default_reason="the commentary names 1.2 as the best value",
                hard_min=0.6,
                hard_max=1.7,
            ),
        ),
        outputs=(
            Output(
                "outer_leg", "Area of one outer stirrup leg per metre, for shear and torsion together.", "mm**2/m", "a"
            ),
            Output("spacing", "Largest spacing of these stirrups.", "mm", "s"),
            Output("torsion_bars", "All bars along the beam for torsion, spread around the edge.", "mm**2", "A_stl"),
            Output("limit_use", "Shear and torsion over the section limit.", "percent", "η"),
            Output("torsion_factor", "Factor for torsion with shear.", "1", "β_t"),
            Output("wall_factor", "Factor for thin walls.", "1", "α_h"),
            Output("torsion_modulus", "Plastic torsion modulus.", "mm**3", "W_t"),
            Output("concrete_shear", "Shear force that the concrete carries.", "kN", "V_c"),
            Output("concrete_torsion", "Torsion that the concrete carries.", "kN*m", "T_c"),
            Output("shear_steel", "Area of all legs per metre for shear.", "mm**2/m", "a_V"),
            Output("torsion_leg", "Area of one outer leg per metre for torsion.", "mm**2/m", "a_T"),
            Output("minimum_leg", "Smallest area of one outer leg per metre.", "mm**2/m", "a_min"),
            Output("minimum_bars", "Smallest area of the torsion bars.", "mm**2", "A_min"),
            Output("shear_span_ratio", "Shear span ratio.", "1", "λ"),
        ),
        formulas=(
            "W_t = b_h²·(3·h_h − b_h)/6 − (b_h − 2·t_w)²·(3·h_w − (b_h − 2·t_w))/6, h_w = h_h − 2·t_f",
            "α_h = 2.5·t_w/b_h ≤ 1",
            "β_t = 1.5/(1 + 0.5·V·α_h·W_t/(T·b·h_0)), from 0.5 to 1, b = 2·t_w, with a point load 0.2·(λ + 1) instead of 0.5",
            "V_c = α_cv·(1.5 − β_t)·f_t·b·h_0, α_cv = 0.7 or 1.75/(λ + 1)",
            "T_c = 0.35·α_h·β_t·f_t·W_t",
            "a_V = (V − V_c)/(f_yv·h_0), a_T = (T − T_c)/(1.2·√ζ·f_yv·A_cor)",
            "a = max(a_V/2 + a_T, a_min), a_min = 0.28·f_t/f_yv·b_h/2",
            "A_stl = ζ·f_yv·a_T·u_cor/f_y ≥ A_min = 0.6·√(T/(V·b_h))·f_t/f_y·b_h·h_h, T/(V·b_h) ≤ 2",
            "η = (V/(b·h_0) + T/(0.8·W_t))/(k_s·β_c·f_c)",
        ),
        assumptions=(
            "A_cor and u_cor are the area and the perimeter inside the outer stirrup.",
            "The smallest stirrups and bars count the full width b_h of the box, which is on the safe side.",
            "Each side wall carries half of the shear force.",
        ),
        limitations=(
            SCOPE,
            "For a box with one hole, walls of the same thickness on both sides, and no axial force or prestress.",
            "Bending needs its own bars, which come on top.",
            "The local bending of the walls and of the top slab is not checked.",
        ),
        sources=(
            gb50010("6.4.6 and 6.4.10", "Box section in torsion, and in shear with torsion."),
            gb50010("6.4.1 to 6.4.3", "Section limit and torsion modulus."),
            gb50010("9.2.5, 9.2.9 and 9.2.10", "Smallest bars and stirrups."),
        ),
        related=(
            "mechanical/R-2201",
            "mechanical/R-2202",
            "mechanical/R-2204",
        ),
        formula=_formula,
    )
)

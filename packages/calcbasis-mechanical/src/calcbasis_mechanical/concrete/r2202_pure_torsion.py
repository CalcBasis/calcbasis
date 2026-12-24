"""mechanical/R-2202 — Reinforcement for torsion alone (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    TOP_FLANGE,
    beam_torsion,
    core,
    crushing,
    flanges,
    gb50010,
    part_steel,
    stirrup_spacing,
    stirrup_strength,
    weak_concrete,
    web_factor,
)

CALC_ID = "mechanical/R-2202"


def _formula(v, ctx):
    grade, steel, b, h = v["concrete"], v["steel"], v["width"], v["height"]
    sizes = flanges(v, CALC_ID)
    fc, ft, _ = CONCRETE[grade]
    fy, fyv, zeta = STEEL[steel][1], stirrup_strength(v["stirrup_steel"]), v["strength_ratio"]
    torsion = v["torsion"] * 1e6
    parts = beam_torsion(b, h, sizes)
    modulus = sum(part[1] for part in parts)
    slender = max(h - sizes[1] - sizes[3], 1.0) / b
    if slender > 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is more than six times as high as it is wide.",
            hint="6.4.1 leaves such thin webs to special rules.",
        )
    limit = 0.8 * modulus * web_factor(slender) * crushing(grade) * fc
    bar = math.pi * v["stirrup_diameter"] ** 2 / 4.0
    table = stirrup_spacing(h, True)
    result = {"torsion_modulus": modulus, "section_limit": limit / 1e6, "concrete_share": 0.35 * ft * modulus / 1e6}
    bars = 0.0
    for name, value, length, thickness in parts:
        moment = torsion * value / modulus
        area, around = core(length, thickness, v["core_cover"], CALC_ID)
        leg, along = part_steel(moment, 0.35 * ft * value, area, around, zeta, fy, fyv)
        least_leg = 0.28 * ft / fyv * min(length, thickness) / 2.0
        least_along = 0.6 * math.sqrt(2.0) * ft / fy * length * thickness
        if leg > 0.0:
            least_along = max(least_along, 0.6 * fyv * max(leg, least_leg) * around / fy)
        chosen, needed = max(leg, least_leg), max(along, least_along)
        if name == "web" and (leg < least_leg or along < least_along):
            ctx.warn("minimum_steel_governs", "The smallest stirrups or bars of the code decide in the web.")
        bars += needed
        result.update(
            {
                f"{name}_torsion": moment / 1e6,
                f"{name}_stirrups": 1000.0 * chosen,
                f"{name}_bars": needed,
                f"{name}_spacing": min(bar / chosen, table),
            }
        )
    result["all_bars"] = bars
    result["limit_use"] = 100.0 * torsion / limit
    if torsion > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes before the steel yields. Make the section larger or use stronger concrete.",
        )
    if torsion <= 0.7 * ft * modulus:
        ctx.warn(
            "smallest_steel_enough",
            "The torsion is so small that 6.4.2 asks for no strength check. The smallest steel is enough.",
        )
    weak_concrete(grade, steel, ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement for torsion alone (GB/T 50010)",
        version="1.0.0",
        summary="Closed stirrups and bars along a rectangular, T- or I-shaped concrete member in torsion without shear, with the smallest amounts of the code, to GB/T 50010, 6.4.4 and 6.4.5.",
        keywords=(
            "torsion",
            "pure torsion",
            "torsion reinforcement",
            "closed stirrups",
            "longitudinal torsion bars",
            "纯扭构件",
            "受扭承载力",
            "受扭箍筋",
            "受扭纵筋",
            "配筋强度比",
            "扭矩配筋",
            "GB 50010",
        ),
        inputs=(
            positive("torsion", "Design torsion moment.", "kN*m", "T"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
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
                "strength_ratio",
                "Strength of the bars along the beam over the strength of the stirrups, ζ. The code allows 0.6 to 1.7.",
                unit="1",
                symbol="ζ",
                default=1.2,
                default_reason="the commentary names 1.2 as the best value",
                hard_min=0.6,
                hard_max=1.7,
            ),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
        ),
        outputs=(
            Output(
                "web_stirrups", "Area of one leg of the closed stirrups per metre, web or rectangle.", "mm**2/m", "a_w"
            ),
            Output("web_spacing", "Largest spacing of these stirrups.", "mm", "s_w"),
            Output("web_bars", "All bars along the web, spread around its edge.", "mm**2", "A_lw"),
            Output("all_bars", "All bars along the member for torsion.", "mm**2", "A_stl"),
            Output("limit_use", "Torsion over the section limit.", "percent", "η"),
            Output("section_limit", "Largest torsion for the section.", "kN*m", "T_max"),
            Output("concrete_share", "Torsion that the concrete carries.", "kN*m", "T_c"),
            Output("torsion_modulus", "Plastic torsion modulus.", "mm**3", "W_t"),
            Output("web_torsion", "Torsion of the web.", "kN*m", "T_w"),
            Output("flange_torsion", "Torsion of the compressed flange.", "kN*m", "T'_f"),
            Output("flange_stirrups", "Area of one stirrup leg per metre in the compressed flange.", "mm**2/m", "a'_f"),
            Output("flange_spacing", "Largest spacing of the stirrups in this flange.", "mm", "s'_f"),
            Output("flange_bars", "Bars along the compressed flange.", "mm**2", "A'_lf"),
            Output("tension_flange_torsion", "Torsion of the tension flange.", "kN*m", "T_f"),
            Output(
                "tension_flange_stirrups", "Area of one stirrup leg per metre in the tension flange.", "mm**2/m", "a_f"
            ),
            Output("tension_flange_spacing", "Largest spacing of the stirrups in this flange.", "mm", "s_f"),
            Output("tension_flange_bars", "Bars along the tension flange.", "mm**2", "A_lf"),
        ),
        formulas=(
            "W_t = Σ W_ti (R-2201), T_i = T·W_ti/W_t, T_c = 0.35·f_t·W_t",
            "a_i = (T_i − 0.35·f_t·W_ti)/(1.2·√ζ·f_yv·A_cor)",
            "A_li = ζ·f_yv·a_i·u_cor/f_y",
            "A_cor = b_cor·h_cor, u_cor = 2·(b_cor + h_cor), inside the stirrup of each rectangle",
            "a_i ≥ 0.28·f_t/f_yv·b_i/2",
            "A_li ≥ 0.6·√2·f_t/f_y·b_i·h_i, and ζ ≥ 0.6 with the bars that are chosen",
            "s_i = (π·d_v²/4)/a_i, not above Table 9.2.9",
            "T_max = 0.8·W_t·k_s·β_c·f_c, η = T/T_max",
        ),
        assumptions=(
            "Torsion spreads over the rectangles of the section in proportion to their plastic modulus (6.4.5).",
            "Each flange counts as the rectangle beside the web, with its own closed stirrup.",
            "The spacing follows the stricter column of Table 9.2.9.",
        ),
        limitations=(
            SCOPE,
            "No shear force. With shear use R-2204, with bending as well R-2205.",
            "Spread the bars evenly around the edge, at most 200 mm and at most the short side apart, with one in each corner (9.2.5).",
            "The stirrups are closed, with hooks of 135° and straight ends of 10 diameters (9.2.10).",
            "Box sections and members with an axial force follow 6.4.6, 6.4.7 and 6.4.11.",
        ),
        sources=(
            gb50010("6.4.1 to 6.4.5", "Section limit, torsion strength and the split into rectangles."),
            gb50010("9.2.5, 9.2.9 and 9.2.10", "Smallest bars and stirrups."),
        ),
        related=(
            "mechanical/R-2201",
            "mechanical/R-2204",
            "mechanical/R-2205",
        ),
        formula=_formula,
    )
)

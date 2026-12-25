"""mechanical/A-3303 — aluminium beams to SP 128.13330."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, load, need, outside, passes, positive
from ._sp128 import SP_NOTE, STRENGTH, WORKING, relative, sp128

CALC_ID = "mechanical/A-3303"
LEVELS = {  # table 15: terms of the limit on (l_ef/b)·sqrt(R/E)
    "top_flange": (0.35, 0.0032, 0.76, 0.02),
    "bottom_flange": (0.57, 0.0032, 0.92, 0.02),
    "pure_bending": (0.41, 0.0032, 0.73, 0.016),
}
SHEAR = ("static_moment", "inertia", "web_thickness", "shear_strength")


def _limit(v):
    width, depth = v["flange_width"], need(v, "flange_distance", "The check for lateral buckling")
    ratio = width / need(v, "flange_thickness", "The check for lateral buckling")
    if ratio > 35.0 * (1.0 + EPS) or not 1.0 - EPS <= depth / width <= 6.0 * (1.0 + EPS):
        raise outside(
            CALC_ID,
            "the rule for beams without a lateral check holds for h/b from 1 to 6 and b/t up to 35.",
            "Change the section, or leave the flange out and check lateral buckling elsewhere.",
        )
    ratio = max(15.0, ratio)
    first, second, third, fourth = LEVELS[v["load_level"]]
    limit = 0.45 * (first + second * ratio + (third - fourth * ratio) * width / depth)
    return 1.2 * limit if v["flange_joint"] == "riveted_or_bolted" else limit


def _formula(v, ctx):
    strength = v["design_strength"] * v["working_factor"]
    net, gross = v["net_modulus"], v["gross_modulus"]
    if net > gross * (1.0 + EPS):
        raise bad("The net section modulus is above the gross one.", "Check the two values.")
    stress = v["moment"] * 1.0e6 / net
    out = {"stress": stress, "bending_utilization": stress / strength, "resistance": net * strength / 1.0e6}
    uses = [out["bending_utilization"]]
    if v["shear"] is not None:
        first, inertia, web, shear_strength = (need(v, name, "The shear check") for name in SHEAR)
        out["shear_stress"] = v["shear"] * 1.0e3 * first / (inertia * web)
        if v["hole_pitch"] is not None:
            hole = need(v, "hole_diameter", "A web with holes")
            if hole >= v["hole_pitch"]:
                raise bad("The holes are wider than their spacing.", "Check the pitch and the diameter.")
            out["shear_stress"] *= v["hole_pitch"] / (v["hole_pitch"] - hole)
        out["shear_utilization"] = out["shear_stress"] / (shear_strength * v["working_factor"])
        uses.append(out["shear_utilization"])
    if v["flange_width"] is not None:
        length = need(v, "effective_length", "The check for lateral buckling")
        out["lateral_slenderness"] = length / v["flange_width"] * relative(v["design_strength"])
        out["lateral_limit"] = _limit(v)
        held = out["lateral_slenderness"] <= out["lateral_limit"] * (1.0 + EPS)
        factor = 1.0 if held else v["lateral_factor"]
        if factor is None:
            ctx.warn("lateral_buckling_open", "The beam can buckle sideways. Its factor φ_b is needed for that check.")
        elif not held:
            out["stability_utilization"] = v["moment"] * 1.0e6 / (factor * gross * strength)
            uses.append(out["stability_utilization"])
    else:
        ctx.warn(
            "lateral_buckling_open",
            "Lateral buckling is not checked. Give the flange, or be sure that a deck holds it.",
        )
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The beam")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beam: bending, shear and the need for a lateral buckling check (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Bending and shear of an aluminium beam by SP 128.13330.2016, and the distance between lateral supports up to "
            "which no check for lateral buckling is needed."
        ),
        keywords=(
            "SP 128.13330 aluminium beam bending shear",
            "Russian code aluminium beam no lateral buckling check",
            "изгибаемый элемент алюминий прочность СП 128",
            "общая устойчивость балки алюминий таблица 15",
            "俄标 铝合金 梁 抗弯 抗剪",
            "俄罗斯规范 铝梁 整体稳定 免验算",
        ),
        inputs=(
            load("moment", "Design moment about the strong axis.", "kN*m", "M"),
            positive("net_modulus", "Net elastic section modulus, the smaller one.", "mm**3", "W_n"),
            positive("gross_modulus", "Gross section modulus of the compression flange.", "mm**3", "W_c"),
            STRENGTH,
            WORKING,
            load("shear", "Design shear force.", "kN", "Q", required=False),
            positive(
                "static_moment",
                "First moment of area of the part beyond the neutral axis.",
                "mm**3",
                "S",
                required=False,
            ),
            positive("inertia", "Second moment of area of the section.", "mm**4", "I", required=False),
            positive("web_thickness", "Thickness of the web, or of all webs together.", "mm", "t_w", required=False),
            positive("shear_strength", "Design shear strength R_s of the metal.", "MPa", "R_s", required=False),
            positive("hole_pitch", "Pitch of a row of holes in the web.", "mm", "s", required=False),
            positive("hole_diameter", "Diameter of these holes.", "mm", "d", required=False),
            positive(
                "flange_width",
                "Width of the compression flange of an I-beam. With it the need for a lateral check is found.",
                "mm",
                "b",
                required=False,
            ),
            positive("flange_thickness", "Thickness of the compression flange.", "mm", "t", required=False),
            positive("flange_distance", "Distance between the centrelines of the flanges.", "mm", "h", required=False),
            positive(
                "effective_length", "Distance between lateral supports of that flange.", "mm", "l_ef", required=False
            ),
            choice(
                "load_level",
                "Where the load acts: top_flange, bottom_flange, or pure_bending (also for any level when the span has "
                "supports between).",
                *LEVELS,
                default="top_flange",
                default_reason="The lowest limit.",
            ),
            choice(
                "flange_joint",
                "How the flanges are joined to the web.",
                "welded_or_extruded",
                "riveted_or_bolted",
                default="welded_or_extruded",
                default_reason="The lower limit.",
            ),
            positive(
                "lateral_factor",
                "Lateral buckling factor φ_b by annex D of the amended code, if the beam needs that check.",
                "1",
                "φ_b",
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization of the checks made.", "1", "U"),
            Output("resistance", "Moment that the net section can carry.", "kN*m", "M_R"),
            Output("stress", "Bending stress.", "MPa", "σ", intermediate=True),
            Output("bending_utilization", "Bending stress over the design strength.", "1", "U_1"),
            Output("shear_stress", "Largest shear stress in the web.", "MPa", "τ"),
            Output("shear_utilization", "Shear stress over the design shear strength.", "1", "U_2"),
            Output("lateral_slenderness", "Relative slenderness of the compression flange.", "1", "λ_b"),
            Output("lateral_limit", "Value up to which no lateral check is needed.", "1", "λ_ub"),
            Output("stability_utilization", "Utilization for lateral buckling with your φ_b.", "1", "U_3"),
        ),
        formulas=(
            "σ = M/W_n, U_1 = σ/(R·γ_c), M_R = W_n·R·γ_c",
            "τ = Q·S/(I·t_w)·s/(s − d), U_2 = τ/(R_s·γ_c)",
            "λ_b = l_ef/b·sqrt(R/E), E = 70 000 N/mm²",
            "λ_ub = 0.45·(0.35 + 0.0032·b/t + (0.76 − 0.02·b/t)·b/h) (top flange)",
            "λ_ub = 0.45·(0.57 + 0.0032·b/t + (0.92 − 0.02·b/t)·b/h) (bottom flange)",
            "λ_ub = 0.45·(0.41 + 0.0032·b/t + (0.73 − 0.016·b/t)·b/h) (pure bending)",
            "U_3 = M/(φ_b·W_c·R·γ_c) for λ_b > λ_ub",
        ),
        assumptions=(
            SP_NOTE,
            "b/t below 15 counts as 15. With riveted or bolted flanges the limit is 1.2 times higher.",
            "The tension flange is at least 0.75 times as wide as the compression flange.",
        ),
        limitations=(
            "It does not find φ_b. Amendment 1 of 2024 replaced annex D, and its formulas could not be read.",
            "The combined stress at the web, torsion and bending about both axes are not checked.",
            "For buckling of the web and flanges see A-5305.",
        ),
        sources=(sp128("7.3.1, 7.3.4, 7.3.5, table 15, formulas (17), (18), (21), (22)", "Beams."),),
        related=("mechanical/A-5305", "mechanical/A-3001", "mechanical/A-3004"),
        formula=_formula,
    )
)

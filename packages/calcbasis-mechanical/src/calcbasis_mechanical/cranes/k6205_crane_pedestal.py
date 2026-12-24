"""mechanical/K-6205 — round pedestal of a ship crane (BV NR526)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BUREAU, STATICS, bureau, optional_zero, positive

CALC_ID = "mechanical/K-6205"


def _formula(v, ctx):
    outer, wall, swl = v["diameter"], v["thickness"], v["safe_load"]
    if 2.0 * wall >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius.",
            hint="thickness must be less than half of diameter.",
        )
    inner = outer - 2.0 * wall
    area = math.pi / 4.0 * (outer**2 - inner**2)
    modulus = math.pi / 32.0 * (outer**4 - inner**4) / outer
    strength = min(v["yield_strength"], v["tensile_strength"] / 1.2)
    least = 6.0 if swl <= 1.0 else (7.5 if swl >= 5.0 else 0.375 * (swl + 15.0))
    if swl <= 5.0:
        limit = 23500.0 / strength
    elif swl < 160.0:
        limit = 47000.0 * swl / (strength * (swl + 5.0))
    else:
        limit = 45600.0 / strength
    limit = min(limit, 150.0)
    bending, push = v["moment"] * 1e6 / modulus, v["force"] * 1e3 / area
    stress = bending + push
    allowed = (0.71 if v["loads"] == "with_wind" else 0.63) * strength
    out = {
        "area": area / 100.0,
        "modulus": modulus / 1000.0,
        "design_strength": strength,
        "bending_stress": bending,
        "axial_stress": push,
        "stress": stress,
        "allowable_stress": allowed,
        "utilization": 100.0 * stress / allowed,
        "simple_utilization": 100.0 * stress / (0.60 * strength),
        "least_thickness": least,
        "ratio": outer / wall,
        "largest_ratio": limit,
    }
    if out["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", "The stress in the pedestal is above the permissible stress.")
    if wall < least * (1.0 - 1e-9):
        ctx.warn("too_thin", "The wall is thinner than the smallest thickness of the rules.")
    if out["ratio"] > limit * (1.0 + 1e-9):
        ctx.warn(
            "wall_buckling", "The wall is too thin for its diameter. Use a thicker wall or prove it against buckling."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round pedestal of a ship crane",
        version="1.0.0",
        summary="Stress in the round pedestal of a deck crane from moment and vertical force, with the permissible stress, smallest wall thickness and largest ratio of diameter to thickness of Bureau Veritas rules NR526.",
        keywords=(
            "crane pedestal strength",
            "deck crane pedestal diameter to thickness ratio",
            "ship crane pedestal minimum thickness",
            "起重机底座圆筒 强度",
            "船用起重机 基座 筒体 径厚比",
            "甲板吊 底座 最小厚度",
        ),
        inputs=(
            positive("safe_load", "Safe working load of the crane.", "t", "SWL"),
            positive("diameter", "Outer diameter of the pedestal.", "mm", "D"),
            positive("thickness", "Wall thickness.", "mm", "t"),
            positive("yield_strength", "Smallest yield strength of the steel.", "MPa", "R_eH", hard_max=1500.0),
            positive("tensile_strength", "Smallest tensile strength of the steel.", "MPa", "R_m", hard_max=2000.0),
            positive("moment", "Largest moment in the section, with the duty coefficient.", "kN*m", "M"),
            optional_zero("force", "Vertical force in the section for the same case.", "kN", "Q", "bending only"),
            Param(
                "loads",
                "no_wind: load cases Ia, Ib and II. with_wind: the same with the wind allowed at work.",
                kind="choice",
                choices=("no_wind", "with_wind"),
                symbol="loads",
                default="no_wind",
                default_reason="lower permissible stress",
            ),
        ),
        outputs=(
            Output("stress", "Largest compression in the wall.", "MPa", "σ"),
            Output("bending_stress", "Part from the moment.", "MPa", "σ_b"),
            Output("axial_stress", "Part from the vertical force.", "MPa", "σ_c"),
            Output("allowable_stress", "Permissible stress.", "MPa", "σ_a"),
            Output("utilization", "Stress in percent of the permissible stress.", "percent", "η"),
            Output(
                "simple_utilization", "Stress in percent of 0.60·R_e, the limit of the short check.", "percent", "η_s"
            ),
            Output("design_strength", "Design yield stress.", "MPa", "R_e"),
            Output("least_thickness", "Smallest wall thickness of the rules.", "mm", "t_min"),
            Output("ratio", "Diameter over thickness.", "1", "r"),
            Output("largest_ratio", "Largest ratio without a buckling check.", "1", "r_max"),
            Output("area", "Steel area of the section.", "cm**2", "S"),
            Output("modulus", "Section modulus.", "cm**3", "W"),
        ),
        formulas=(
            "d = D − 2·t, S = π·(D² − d²)/4, W = π·(D⁴ − d⁴)/(32·D)",
            "R_e = min(R_eH, R_m/1.2)",
            "σ_b = M/W, σ_c = Q/S, σ = σ_b + σ_c",
            "σ_a = 0.63·R_e (no wind), 0.71·R_e (with wind), η = σ/σ_a, η_s = σ/(0.60·R_e)",
            "t_min = 6.0 mm (SWL ≤ 1 t), 0.375·(SWL + 15), 7.5 mm (SWL ≥ 5 t)",
            "r = D/t, r_max = min(150, k_D/R_e), k_D = 23500 (SWL ≤ 5 t), 47000·SWL/(SWL + 5), 45600 (SWL ≥ 160 t)",
        ),
        assumptions=(
            "The pedestal is a plain round tube at the section, without doors or cut-outs.",
            "SWL is in t, stresses in MPa and thickness in mm in the formulas for the limits.",
        ),
        limitations=(
            BUREAU,
            "Shear, torsion and overall buckling of a tall pedestal are not included. The rules have more criteria for them.",
            "The rules allow the short check with 0.60·R_e only for certain proportions. Ask the class society about yours.",
            "Take off the corrosion allowance from the thickness before you enter it.",
            "The deck and the hull below the pedestal need their own check.",
        ),
        sources=(
            bureau(
                "chapter 2, section 1, [3.3] and [3.4], and section 3, [2.3] and [3.1]",
                "Smallest thickness, ratio of diameter to thickness, safety factors, and the stress in the pedestal.",
            ),
            STATICS,
        ),
        related=("mechanical/K-6202", "mechanical/K-6201", "mechanical/K-6012", "mechanical/K-5108"),
        formula=_formula,
    )
)

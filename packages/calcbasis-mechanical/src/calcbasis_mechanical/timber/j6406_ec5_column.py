"""mechanical/J-6406 — timber column with buckling and bending (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    DEPTH,
    E_05,
    EC5_SCOPE,
    F_CD,
    F_MZD,
    MOMENT_Y,
    MOMENT_Z,
    TIMBER,
    WIDTH,
    bending_stresses,
    column_factor,
    en1995,
    missing,
    two_axes,
)

CALC_ID = "mechanical/J-6406"


def _formula(v, ctx):
    width, depth, strength = v["width"], v["depth"], v["compressive_strength"]
    slender = [
        1000.0 * length * math.sqrt(12.0) / side
        for length, side in (
            (v["buckling_length_strong"], depth),
            (v["buckling_length_weak"], width),
        )
    ]
    relative = [x / math.pi * math.sqrt(v["compressive_strength_k"] / v["modulus_5"]) for x in slender]
    k_y, k_z = (column_factor(x, v["timber"]) for x in relative)
    stress = 1000.0 * v["axial_force"] / (width * depth)
    strong, weak = bending_stresses(v)
    if strong > 0.0 or weak > 0.0:
        if v["bending_strength"] is None:
            raise missing(CALC_ID, "a moment needs bending_strength.", "Give the design bending strength.")
        strong /= v["bending_strength"]
        weak /= v["bending_strength_weak"] or v["bending_strength"]
    if max(relative) <= 0.3:
        use = two_axes((stress / strength) ** 2, strong, weak, 0.7)
        use = max(use, stress / strength)
    else:
        use = max(stress / (k_y * strength) + strong + 0.7 * weak, stress / (k_z * strength) + 0.7 * strong + weak)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The column is not strong enough.")
    return {
        "utilization": use,
        "axial_capacity": min(k_y, k_z) * strength * width * depth / 1000.0,
        "factor_strong": k_y,
        "factor_weak": k_z,
        "slenderness_strong": slender[0],
        "slenderness_weak": slender[1],
        "relative_strong": relative[0],
        "relative_weak": relative[1],
        "compressive_stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber column with buckling and bending (Eurocode 5)",
        version="1.0.0",
        summary="Buckling of a rectangular timber column about both axes, with bending if there is any, and the axial load it can carry.",
        keywords=(
            "timber column",
            "buckling",
            "kc",
            "relative slenderness",
            "post",
            "stud",
            "木柱",
            "稳定系数",
            "压弯",
            "墙骨柱",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            TIMBER,
            Param(
                "axial_force", "Design compressive force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True
            ),
            WIDTH,
            DEPTH,
            Param(
                "buckling_length_strong",
                "Buckling length for bending about the strong axis, in the direction of the depth.",
                unit="m",
                symbol="l_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "buckling_length_weak",
                "Buckling length for the direction of the width.",
                unit="m",
                symbol="l_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            F_CD,
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength along the grain.",
                unit="MPa",
                symbol="f_c,0,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            E_05,
            MOMENT_Y,
            MOMENT_Z,
            Param(
                "bending_strength",
                "Design bending strength for the strong axis. Needed with a moment.",
                unit="MPa",
                symbol="f_m,y,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            F_MZD,
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("axial_capacity", "Largest axial force without bending.", "kN", "N_Rd"),
            Output("factor_strong", "Buckling factor for the strong axis.", "1", "k_c,y"),
            Output("factor_weak", "Buckling factor for the weak axis.", "1", "k_c,z"),
            Output("slenderness_strong", "Slenderness ratio, strong axis.", "1", "λ_y"),
            Output("slenderness_weak", "Slenderness ratio, weak axis.", "1", "λ_z"),
            Output("relative_strong", "Relative slenderness, strong axis.", "1", "λ_rel,y"),
            Output("relative_weak", "Relative slenderness, weak axis.", "1", "λ_rel,z"),
            Output("compressive_stress", "Compressive stress.", "MPa", "σ_c,0,d"),
        ),
        formulas=(
            "λ = l·√12/h, λ_rel = λ/π·√(f_c,0,k/E_0,05)",
            "k = 0.5·(1 + β_c·(λ_rel - 0.3) + λ_rel²), k_c = 1/(k + √(k² - λ_rel²))",
            "σ_c,0,d/(k_c,y·f_c,0,d) + σ_m,y,d/f_m,y,d + k_m·σ_m,z,d/f_m,z,d ≤ 1",
            "σ_c,0,d/(k_c,z·f_c,0,d) + k_m·σ_m,y,d/f_m,y,d + σ_m,z,d/f_m,z,d ≤ 1",
            "both λ_rel ≤ 0.3: (σ_c,0,d/f_c,0,d)² in place of the first term; β_c = 0.2 (solid), 0.1 (glulam, LVL); k_m = 0.7",
        ),
        assumptions=(
            "The column is straight within L/300 for solid timber and L/500 for glulam and LVL (section 10).",
            "The section is a full rectangle over the whole length.",
        ),
        limitations=(
            EC5_SCOPE,
            "The buckling length depends on the ends and the frame; it is an input here.",
            "If the beam-column can also twist sideways, check mechanical/J-6407 too.",
            "The pressure on the sill below the column needs mechanical/J-6401.",
        ),
        sources=(en1995("6.3.2, 6.2.4", "Equations 6.19 to 6.29."),),
        related=(
            "mechanical/J-6401",
            "mechanical/J-6405",
            "mechanical/J-6407",
            "mechanical/J-5101",
        ),
        formula=_formula,
    )
)

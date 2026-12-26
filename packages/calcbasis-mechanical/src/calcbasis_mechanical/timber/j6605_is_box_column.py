"""mechanical/J-6605 — timber box column (IS 883)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_E, IS_FCP, IS_FORCE, IS_LENGTH, IS_SCOPE, is883, scope_error

CALC_ID = "mechanical/J-6605"


def _formula(v, ctx):
    outer, plank = v["outer_side"], v["plank_thickness"]
    core = outer - 2.0 * plank
    other = v["other_side"] or outer
    if core <= 0.0:
        raise scope_error(CALC_ID, "the planks leave no core.", "Use the solid column of mechanical/J-6604.")
    if other < outer:
        raise scope_error(CALC_ID, "other_side is below outer_side.", "Give the smaller side as outer_side.")
    area = outer * other - core * (other - 2.0 * plank)
    strength = v["compressive_strength"]
    factor = 0.80 - 0.20 * (plank - 25.0) / 25.0
    limit = math.pi / 2.0 * math.sqrt(factor * v["modulus"] / (5.0 * strength))
    ratio = 1000.0 * v["length"] / math.hypot(outer, core)
    if ratio < 8.0:
        allowed, kind = strength, 1
    elif ratio <= limit:
        allowed, kind = strength * (1.0 - (ratio / limit) ** 4 / 3.0), 2
    else:
        allowed, kind = min(strength, 0.329 * factor * v["modulus"] / ratio**2), 3
    stress = 1000.0 * v["force"] / area
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column is not strong enough.")
    return {
        "utilization": stress / allowed,
        "permissible_stress": allowed,
        "capacity": allowed * area / 1000.0,
        "stress": stress,
        "slenderness": ratio,
        "slenderness_limit": limit,
        "column_class": kind,
        "area": area,
        "plank_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber box column (IS 883)",
        version="1.0.0",
        summary="Permissible load of a hollow column nailed from planks of 25 mm to 50 mm, from its slenderness.",
        keywords=(
            "box column",
            "built-up column",
            "hollow column",
            "plank",
            "箱形柱",
            "组合柱",
            "空心木柱",
            "木板",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            IS_LENGTH,
            Param(
                "outer_side",
                "Least overall width of the box.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("plank_thickness", "Thickness of the planks.", unit="mm", symbol="t", hard_min=25.0, hard_max=50.0),
            Param(
                "other_side",
                "Overall width of the other side. Without it the box is square.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            IS_FCP,
            IS_E,
            IS_FORCE,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("permissible_stress", "Permissible stress.", "MPa", "f_c"),
            Output("capacity", "Permissible load.", "kN", "N_p"),
            Output("stress", "Stress in the planks.", "MPa", "f_ac"),
            Output("slenderness", "Slenderness of the box.", "1", "λ"),
            Output("slenderness_limit", "Limit between intermediate and long columns.", "1", "K_9"),
            Output("column_class", "1: short. 2: intermediate. 3: long.", "1", "class"),
            Output("area", "Area of the planks.", "mm**2", "A"),
            Output("plank_factor", "Factor for the thickness of the planks.", "1", "U_t"),
        ),
        formulas=(
            "λ = S/√(d_1² + d_2²), d_2 = d_1 - 2·t",
            "λ < 8: f_c = q·f_cp",
            "λ ≤ K_9: f_c = q·f_cp·(1 - 1/3·(λ/K_9)⁴)",
            "λ > K_9: f_c = 0.329·U_t·E/λ²",
            "K_9 = π/2·√(U_t·E/(5·q·f_cp)), q = 1",
            "U_t = 0.80 for 25 mm, 0.60 for 50 mm",
        ),
        assumptions=(
            "Four planks with solid blocks at the ends and in between, and hinged ends.",
            "Between planks of 25 mm and 50 mm the factor runs on a straight line.",
        ),
        limitations=(
            IS_SCOPE,
            "The nails that join the planks are not checked.",
        ),
        sources=(
            is883(
                "4, 7.6.2.1 to 7.6.2.5",
                "Classes, constants and stresses of box columns. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-6604",
            "mechanical/J-6606",
            "mechanical/J-6607",
        ),
        formula=_formula,
    )
)

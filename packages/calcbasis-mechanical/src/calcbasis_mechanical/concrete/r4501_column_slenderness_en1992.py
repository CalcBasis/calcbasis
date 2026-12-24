"""mechanical/R-4501 — Effective length and slenderness limit of a column (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    COLUMN_SHAPE,
    CYLINDER,
    SCOPE_EN,
    check_range,
    column_shape,
    en1992,
)

CALC_ID = "mechanical/R-4501"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    area, inertia = column_shape(v, CALC_ID)
    ends, clear = (v["flexibility_1"], v["flexibility_2"]), v["clear_height"]
    result = {}
    if v["effective_length"] is not None:
        length = v["effective_length"]
    else:
        if None in ends or clear is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give effective_length, or clear_height with flexibility_1 and flexibility_2.",
                hint="The flexibility is 0.1 for a nearly rigid end. A very large number is a hinge.",
            )
        k1, k2 = (max(k, 0.1) for k in ends)
        if min(ends) < 0.1:
            ctx.warn("too_rigid", "A flexibility below 0.1 was raised to 0.1, because a fully rigid end is rare.")
        if v["bracing"] == "braced":
            factor = 0.5 * math.sqrt((1.0 + k1 / (0.45 + k1)) * (1.0 + k2 / (0.45 + k2)))
        else:
            factor = max(math.sqrt(1.0 + 10.0 * k1 * k2 / (k1 + k2)), (1.0 + k1 / (1.0 + k1)) * (1.0 + k2 / (1.0 + k2)))
        length = factor * clear
        result["length_factor"] = factor
    slender = length * 1e3 / math.sqrt(inertia / area)
    design = v["long_term_factor"] * f / 1.5
    use = v["axial_force"] * 1e3 / (area * design)
    creep = 0.7 if v["creep_ratio"] is None else 1.0 / (1.0 + 0.2 * v["creep_ratio"])
    steel = 1.1
    if v["steel_area"] is not None:
        steel = math.sqrt(1.0 + 2.0 * v["steel_area"] * fy / 1.15 / (area * design))
    shape = 0.7
    if v["moment_ratio"] is not None:
        if abs(v["moment_ratio"]) > 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: moment_ratio must be −1 to 1.",
                hint="It is the smaller end moment over the larger one.",
            )
        if v["bracing"] == "braced":
            shape = 1.7 - v["moment_ratio"]
        else:
            ctx.warn("ratio_not_used", "The moment ratio does not count for an unbraced column. The code takes 1.0.")
    limit = 20.0 * creep * steel * shape / math.sqrt(use)
    result.update(
        {
            "effective_length_used": length,
            "slenderness": slender,
            "slenderness_limit": limit,
            "relative_force": use,
            "creep_factor": creep,
            "steel_factor": steel,
            "moment_factor": shape,
            "utilization": 100.0 * slender / limit,
        }
    )
    if slender > limit * (1.0 + 1e-9):
        ctx.warn(
            "second_order_needed",
            "The column is slender. Add the second-order moment, see mechanical/R-4503 or mechanical/R-4504.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Effective length and slenderness limit of a column (EN 1992-1-1)",
        version="1.0.0",
        summary="Effective length of a column from the stiffness of its ends, its slenderness, and the limit below which second-order effects may be ignored, to EN 1992-1-1, 5.8.3.",
        keywords=(
            "effective length",
            "slenderness ratio",
            "slenderness limit",
            "braced column",
            "unbraced column",
            "second order effects",
            "EN 1992",
            "Eurocode 2",
            "欧标柱",
            "计算长度",
            "长细比限值",
            "二阶效应",
        ),
        inputs=(
            Param(
                "bracing",
                "braced if walls or cores hold the floors against sway, unbraced if the frame itself does.",
                kind="choice",
                choices=("braced", "unbraced"),
            ),
            *COLUMN_SHAPE,
            positive("axial_force", "Design axial force, positive in compression.", "kN", "N_Ed"),
            CYLINDER,
            BAR_STRENGTH,
            positive("clear_height", "Clear height of the column between the ends that hold it.", "m", "l", False),
            not_negative(
                "flexibility_1",
                "Flexibility k of the end 1: rotation over moment of the beams there, times E·I/l of the column.",
                "1",
                "k_1",
                False,
            ),
            not_negative("flexibility_2", "Flexibility k of the end 2.", "1", "k_2", False),
            positive(
                "effective_length",
                "Effective length, if you know it. It replaces the three inputs before.",
                "m",
                "l_0",
                False,
            ),
            not_negative("creep_ratio", "Effective creep ratio. Without it, the factor A is 0.7.", "1", "φ_ef", False),
            positive("steel_area", "Area of all long bars. Without it, the factor B is 1.1.", "mm**2", "A_s", False),
            Param(
                "moment_ratio",
                "Smaller end moment over the larger one, positive if both pull on the same side. Without it, or with loads between the ends, the factor C is 0.7.",
                unit="1",
                symbol="r_m",
                required=False,
            ),
            ALPHA_CC,
        ),
        outputs=(
            Output("effective_length_used", "Effective length.", "m", "l_e"),
            Output("length_factor", "Effective length over the clear height.", "1", "β"),
            Output("slenderness", "Slenderness of the column.", "1", "λ"),
            Output("slenderness_limit", "Slenderness below which second-order effects may be ignored.", "1", "λ_lim"),
            Output("utilization", "Slenderness over the limit.", "percent", "η"),
            Output("relative_force", "Axial force over the strength of the concrete section.", "1", "n"),
            Output("creep_factor", "Factor for creep.", "1", "A"),
            Output("steel_factor", "Factor for the bars.", "1", "B"),
            Output("moment_factor", "Factor for the shape of the moments.", "1", "C"),
        ),
        formulas=(
            "l_e = β·l, or l_0 if given",
            "braced: β = 0.5·√{[1 + k_1/(0.45 + k_1)]·[1 + k_2/(0.45 + k_2)]}",
            "unbraced: β = max{√[1 + 10·k_1·k_2/(k_1 + k_2)], [1 + k_1/(1 + k_1)]·[1 + k_2/(1 + k_2)]}",
            "λ = l_e/i, i = √(I/A_c)",
            "λ_lim = 20·A·B·C/√n",
            "n = N_Ed/(A_c·f_cd), f_cd = α_cc·f_ck/1.5",
            "A = 1/(1 + 0.2·φ_ef), or 0.7",
            "B = √[1 + 2·A_s·f_yd/(A_c·f_cd)], f_yd = f_yk/1.15, or 1.1",
            "C = 1.7 − r_m, or 0.7; always 0.7 for an unbraced column",
            "η = λ/λ_lim",
        ),
        assumptions=(
            "The column has the same section over its height and is part of a regular frame.",
            "The gross concrete section counts, without cracks and bars.",
        ),
        limitations=(
            SCOPE_EN,
            "The stiffness of the beams must include cracks if they crack.",
            "Take r_m = 1 if the moments come mostly from imperfections or loads between the ends.",
            "Check both directions of the column. The one with the lower stiffness is not always the worse one.",
            "The check of whole buildings against sway in 5.8.3.3 is not covered.",
        ),
        sources=(
            en1992("5.8.3.1", "Slenderness limit."),
            en1992("5.8.3.2", "Slenderness and effective length."),
        ),
        related=(
            "mechanical/R-4502",
            "mechanical/R-4503",
            "mechanical/R-4504",
            "mechanical/R-4003",
        ),
        formula=_formula,
    )
)

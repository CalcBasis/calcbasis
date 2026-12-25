"""mechanical/R-1404 — Redistribution of moments and rotation of hinges (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_strains,
)

CALC_ID = "mechanical/R-1404"


def _formula(v, ctx):
    f, ratio = v["concrete_strength"], v["axis_ratio"]
    check_range("en1992", f, None, CALC_ID)
    if ratio >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: axis_ratio must be below 1.",
            hint="It is the depth of the neutral axis over the effective depth, after the redistribution.",
        )
    constant = 0.44 if f <= 50.0 else 0.54
    slope = 1.25 * (0.6 + 0.0014 / en_strains(f).ultimate)
    floor = 0.8 if v["steel_class"] == "A" else 0.7
    least = max(constant + slope * ratio, floor)
    most = v["elastic_moment"] * min(least, 1.0)
    result = {
        "least_ratio": min(least, 1.0),
        "largest_redistribution": 100.0 * max(1.0 - least, 0.0),
        "least_moment": most,
        "class_limit": floor,
    }
    if least >= 1.0:
        ctx.warn(
            "no_redistribution",
            "The neutral axis is too deep, so the moment must not be reduced here. Use a deeper section or compression steel.",
        )
    chosen = v["design_moment"]
    if chosen is not None:
        if chosen > v["elastic_moment"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: design_moment must not be above elastic_moment.",
                hint="Check the section with the reduced moment, not the one that gets more.",
            )
        share = chosen / v["elastic_moment"]
        result["ratio"] = share
        result["deepest_axis"] = (share - constant) / slope if share > constant else 0.0
        if share < min(least, 1.0) * (1.0 - 1e-9):
            ctx.warn(
                "too_much_redistribution",
                "The moment is reduced more than the code allows without a check of the rotation.",
            )
    basic = v["basic_rotation"]
    if basic is not None:
        if v["steel_class"] == "A":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the code gives no rotation for bars of class A.",
                hint="Use bars of class B or C where hinges form.",
            )
        limit = 0.45 if f <= 50.0 else 0.35
        if ratio > limit * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the neutral axis is too deep for a hinge. The limit is {limit:g} times the effective depth.",
                hint="Make the section deeper or add compression steel.",
            )
        if v["shear_slenderness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: basic_rotation needs shear_slenderness.",
                hint="Use the distance from the largest moment to the point of zero moment over the effective depth.",
            )
        factor = math.sqrt(v["shear_slenderness"] / 3.0)
        result.update({"slenderness_factor": factor, "allowed_rotation": factor * basic})
        if v["rotation"] is not None:
            result["utilization"] = 100.0 * v["rotation"] / (factor * basic)
            if v["rotation"] > factor * basic * (1.0 + 1e-9):
                ctx.warn("rotation_too_large", "The hinge turns more than the section can bear.")
    elif v["rotation"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a check of the rotation needs basic_rotation.",
            hint="Read it from Figure 5.6N of EN 1992-1-1.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Redistribution of moments and rotation of hinges (EN 1992-1-1)",
        version="1.0.0",
        summary="How far the elastic moments of a continuous beam or slab may be moved, and the check of a plastic hinge by its rotation, to EN 1992-1-1, 5.5 and 5.6.3.",
        keywords=(
            "support moment",
            "redistribute",
            "支座弯矩调幅",
            "moment redistribution",
            "plastic hinge",
            "rotation capacity",
            "continuous beam",
            "ductility class",
            "neutral axis depth",
            "EN 1992",
            "Eurocode 2",
            "弯矩重分布",
            "弯矩调幅",
            "塑性铰",
            "转动能力",
        ),
        inputs=(
            positive("elastic_moment", "Moment from the elastic analysis.", "kN*m", "M_el"),
            positive(
                "axis_ratio", "Depth of the neutral axis over the effective depth, after the redistribution.", "1", "ξ"
            ),
            Param(
                "steel_class",
                "Ductility class of the bars. Class A is the least ductile, common in welded mesh.",
                kind="choice",
                choices=("A", "B", "C"),
            ),
            CYLINDER,
            positive("design_moment", "Reduced moment that you want to use.", "kN*m", "M_Ed", False),
            positive(
                "basic_rotation",
                "Basic value of the allowed rotation, read from Figure 5.6N of the code.",
                "mrad",
                "θ_pl",
                False,
            ),
            positive(
                "shear_slenderness",
                "Distance from the largest moment to the point of zero moment over the effective depth, or M/(V·d).",
                "1",
                "λ_s",
                False,
            ),
            positive(
                "rotation",
                "Rotation of the hinge from the analysis, with mean values of the materials.",
                "mrad",
                "θ_s",
                False,
            ),
        ),
        outputs=(
            Output("least_ratio", "Smallest allowed ratio of the reduced moment to the elastic one.", "1", "δ_min"),
            Output("largest_redistribution", "Largest reduction of the moment.", "percent", "r"),
            Output("least_moment", "Smallest moment that you may design for.", "kN*m", "M_min"),
            Output("class_limit", "Limit from the class of the bars.", "1", "k_5"),
            Output("ratio", "Ratio of the chosen moment to the elastic one.", "1", "δ"),
            Output("deepest_axis", "Deepest neutral axis over the effective depth for this ratio.", "1", "ξ_max"),
            Output("slenderness_factor", "Factor for the shear slenderness.", "1", "k_λ"),
            Output("allowed_rotation", "Allowed rotation of the hinge.", "mrad", "θ_R"),
            Output("utilization", "Rotation over the allowed one.", "percent", "η"),
        ),
        formulas=(
            "δ_min = max(k_1 + k_2·ξ, k_5), at most 1",
            "k_1 = 0.44 for f_ck ≤ 50 MPa; k_1 = 0.54 above",
            "k_2 = 1.25·(0.6 + 0.0014/ε_cu2)",
            "k_5 = 0.7 for class B and C; k_5 = 0.8 for class A",
            "r = 1 − δ_min, M_min = δ_min·M_el",
            "δ = M_Ed/M_el, ξ_max = (δ − k_1)/k_2",
            "θ_R = k_λ·θ_pl, k_λ = √(λ_s/3), η = θ_s/θ_R",
        ),
        assumptions=(
            "The beam or slab is continuous and mostly in bending, and the spans next to each other differ by a factor of 2 at most.",
            "The other moments go up so that the whole stays in balance with the loads.",
        ),
        limitations=(
            SCOPE_EN,
            "The basic rotation is an input, because the code gives it only as a figure. It is for bars of class B and C.",
            "Do not redistribute the moments of columns, and not where the rotation is unsure, as in the corners of prestressed frames.",
            "Cracks and sag at service load need the elastic moments.",
        ),
        sources=(
            en1992("5.5", "Limited redistribution after a linear analysis."),
            en1992("5.6.3", "Rotation of plastic hinges."),
        ),
        related=(
            "mechanical/R-1403",
            "mechanical/R-2501",
            "mechanical/R-1007",
        ),
        formula=_formula,
    )
)

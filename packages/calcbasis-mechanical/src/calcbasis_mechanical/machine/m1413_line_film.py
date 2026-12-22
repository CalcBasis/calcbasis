"""mechanical/M-1413 — elastohydrodynamic film thickness of a line contact."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._contact import (
    APPLICATIONS,
    FULLY_FLOODED,
    LUBRICANT,
    MATERIAL,
    curvature,
    effective_modulus,
    positive,
    radius,
)

CALC_ID = "mechanical/M-1413"


def _formula(v, ctx):
    total = 1.0 / v["radius_1"] + curvature(CALC_ID, v, "radius_2")
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hollow surface is not larger than the roller inside it.",
            hint="For a roller in a ring give radius_2 negative and larger in amount than radius_1.",
        )
    r = 1.0 / total
    modulus = effective_modulus(v)
    speed = v["dynamic_viscosity"] * 1e-9 * v["mean_speed"] * 1e3 / (modulus * r)  # MPa·s · mm/s / (N/mm)
    material = v["pressure_viscosity_coefficient"] * 1e-3 * modulus
    load = v["load"] / v["contact_length"] / (modulus * r)
    return {
        "min_film_thickness": 2.65 * speed**0.70 * material**0.54 * load**-0.13 * r * 1e3,
        "central_film_thickness": 3.06 * speed**0.69 * material**0.56 * load**-0.10 * r * 1e3,
        "relative_radius": r,
        "effective_modulus": modulus,
        "speed_parameter": speed,
        "material_parameter": material,
        "load_parameter": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Oil film thickness of a line contact (Dowson-Higginson)",
        version="1.0.0",
        summary=(
            "Smallest and central elastohydrodynamic oil film of a line contact, such as gear teeth, cams and "
            "cylindrical rollers, from load, speed, viscosity and the radii of the surfaces."
        ),
        keywords=(
            "elastohydrodynamic lubrication",
            "EHL",
            "EHD film thickness",
            "Dowson Higginson",
            "minimum film thickness",
            "line contact",
            "gear tooth lubrication",
            "oil film",
            "弹流润滑",
            "弹性流体动力润滑",
            "油膜厚度",
            "最小油膜厚度",
            "线接触",
            "齿轮油膜",
        ),
        inputs=(
            positive("load", "Force on the contact.", "N", "F"),
            positive("contact_length", "Length of the line of contact.", "mm", "l"),
            positive("radius_1", "Radius of surface 1 in the direction of motion.", "mm", "R_1"),
            radius("radius_2", "Radius of surface 2 in the direction of motion.", "R_2"),
            *LUBRICANT,
            *MATERIAL,
        ),
        outputs=(
            Output("min_film_thickness", "Smallest film thickness.", "um", "h_min"),
            Output("central_film_thickness", "Film thickness in the middle of the contact.", "um", "h_c"),
            Output("relative_radius", "Relative radius of curvature.", "mm", "R_x", intermediate=True),
            Output("effective_modulus", "Effective modulus of the pair.", "MPa", "E'", intermediate=True),
            Output("speed_parameter", "Dimensionless speed.", "1", "U", intermediate=True),
            Output("material_parameter", "Dimensionless material parameter.", "1", "G", intermediate=True),
            Output("load_parameter", "Dimensionless load.", "1", "W", intermediate=True),
        ),
        formulas=(
            "1/R_x = 1/R_1 + 1/R_2",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2]",
            "U = η_0·u/(E'·R_x), G = α·E', W = F/(l·E'·R_x)",
            "h_min = 2.65·R_x·U^0.70·G^0.54·W^(−0.13)",
            "h_c = 3.06·R_x·U^0.69·G^0.56·W^(−0.10)",
        ),
        assumptions=(
            "Smooth surfaces, enough oil in front of the contact, no heating of the oil in the inlet.",
            "The viscosity rises exponentially with pressure, and the load is spread evenly over the length.",
        ),
        limitations=(
            "High speed heats the oil in the inlet and too little oil starves the contact; both make the film thinner.",
            "The formula is for heavily loaded hard surfaces. Rubber, plastics and very light loads follow other laws.",
            "Whether the film separates the surfaces depends on their roughness; see mechanical/M-1415.",
        ),
        sources=(FULLY_FLOODED, APPLICATIONS),
        related=("mechanical/M-1414", "mechanical/M-1415", "mechanical/M-1402"),
        formula=_formula,
    )
)

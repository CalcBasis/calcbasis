"""mechanical/F-1205 — effective bulk modulus of oil in an elastic pipe, cylinder or hose."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import GHOLIZADEH, oil_modulus, positive

CALC_ID = "mechanical/F-1205"

LAME = Source(
    title="CalcBasis derivation from the Lamé equations of a thick-walled tube without axial stress",
    license_status="own_derivation",
    note="Relative growth of the inside area 2·u/r under internal pressure; for a thin wall it becomes D/(t·E).",
)


def _formula(v, ctx):
    hose, wall = v["container_modulus"], v["wall_thickness"]
    if (hose is None) == (wall is None):
        raise CalcError(
            "missing_input" if hose is None else "invalid_value",
            f"{CALC_ID}: give either the wall_thickness of a pipe or cylinder, or the container_modulus of a hose.",
            hint="A pipe needs inside_diameter and wall_thickness; for a hose take the modulus from its maker.",
        )
    if hose is None:
        inside = v["inside_diameter"]
        if inside is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: inside_diameter is needed together with wall_thickness.",
                hint="Give the inside diameter of the pipe or cylinder.",
            )
        outside = inside + 2.0 * wall
        stretch = (outside**2 + inside**2) / (outside**2 - inside**2) + v["poisson_ratio"]
        hose = v["elastic_modulus"] / (2.0 * stretch)
    oil = v["bulk_modulus"]
    effective = 1.0 / (1.0 / oil + 1.0 / hose)
    return {
        "effective_bulk_modulus": effective,
        "modulus_ratio": effective / oil,
        "wall_modulus": hose,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective bulk modulus of oil in a pipe, cylinder or hose that stretches",
        version="1.0.0",
        summary=(
            "Bulk modulus that the oil seems to have when the walls around it give way: 1/K_e = 1/K + 1/K_c. The "
            "modulus of a pipe or cylinder follows from its diameters by the Lamé equations; for a hose give the "
            "value of the maker. Steel pipes change little, hoses can halve the stiffness or worse."
        ),
        keywords=(
            "bulk modulus",
            "effective bulk modulus",
            "hose compliance",
            "pipe elasticity",
            "wall elasticity",
            "container",
            "hydraulic stiffness",
            "体积弹性模量",
            "软管柔度",
            "管壁弹性",
            "有效体积弹性模量",
        ),
        inputs=(
            oil_modulus("Bulk modulus of the oil, with its air if there is any (mechanical/F-1204)."),
            positive("inside_diameter", "Inside diameter of the pipe or cylinder.", "mm", "D_i", required=False),
            positive("wall_thickness", "Wall thickness. Give this or container_modulus.", "mm", "t", required=False),
            positive(
                "container_modulus",
                "Pressure rise over relative volume growth of a hose, from its maker. Give this or wall_thickness.",
                "MPa",
                "K_c",
                required=False,
            ),
            positive(
                "elastic_modulus",
                "Elastic modulus of the wall.",
                "MPa",
                "E",
                required=False,
                default=210000.0,
                default_reason="steel pipe or cylinder barrel",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the wall.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("effective_bulk_modulus", "Bulk modulus of oil and walls together.", "MPa", "K_e"),
            Output("modulus_ratio", "Effective modulus over the modulus of the oil.", "1", "k_K"),
            Output("wall_modulus", "Modulus of the container.", "MPa", "K_c"),
        ),
        formulas=(
            "K_c = E/(2·((D_o² + D_i²)/(D_o² − D_i²) + ν)), D_o = D_i + 2·t",
            "1/K_e = 1/K + 1/K_c",
            "k_K = K_e/K",
        ),
        assumptions=("Elastic wall without axial stress, as in a pipe that is free to move or a tie-rod cylinder.",),
        limitations=(
            "The modulus of a hose depends on pressure, braid and age; a maker's value holds for its test only.",
        ),
        sources=(GHOLIZADEH, LAME),
        related=("mechanical/F-1203", "mechanical/F-1204"),
        formula=_formula,
    )
)

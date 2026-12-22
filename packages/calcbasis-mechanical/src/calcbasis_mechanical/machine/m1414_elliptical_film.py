"""mechanical/M-1414 — elastohydrodynamic film thickness of a point or elliptical contact."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._contact import (
    APPLICATIONS,
    FULLY_FLOODED,
    LUBRICANT,
    MATERIAL,
    curvature,
    effective_modulus,
    positive,
    radius,
    rp1105,
)

CALC_ID = "mechanical/M-1414"

REGIMES = Source(
    title="Hamrock, B. J.; Dowson, D.: Minimum Film Thickness in Elliptical Contacts for Different Regimes of "
    "Fluid-Film Lubrication (NASA TP-1342)",
    publisher="NASA, 1978",
    license_status="public_domain",
    section="equations 14 to 16",
    url="https://ntrs.nasa.gov/api/citations/19780025504/downloads/19780025504.pdf",
    note="Film between rigid surfaces with constant viscosity. Where it is the thicker one, the load is too light for "
    "the elastohydrodynamic formula.",
)


def _formula(v, ctx):
    across = curvature(CALC_ID, v, "radius_1x") + curvature(CALC_ID, v, "radius_2x")
    side = curvature(CALC_ID, v, "radius_1y") + curvature(CALC_ID, v, "radius_2y")
    if across <= 0.0 or side < -1e-12 * across:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the surfaces do not form a gap that opens to all sides.",
            hint="Check the signs: a hollow radius is negative and must be larger in amount than the one inside it.",
        )
    r = 1.0 / across
    modulus = effective_modulus(v)
    speed = v["dynamic_viscosity"] * 1e-9 * v["mean_speed"] * 1e3 / (modulus * r)
    material = v["pressure_viscosity_coefficient"] * 1e-3 * modulus
    load = v["load"] / (modulus * r * r)
    out = {
        "relative_radius": r,
        "effective_modulus": modulus,
        "speed_parameter": speed,
        "material_parameter": material,
        "load_parameter": load,
    }
    smallest = 3.63 * speed**0.68 * material**0.49 * load**-0.073
    central = 2.69 * speed**0.67 * material**0.53 * load**-0.067
    if side > 1e-9 * across:
        ratio = across / side
        k = ratio ** (2.0 / math.pi)
        smallest *= 1.0 - math.exp(-0.68 * k)
        central *= 1.0 - 0.61 * math.exp(-0.73 * k)
        out["ellipticity"] = k
        rigid = 128.0 * ratio * (1.0 + 2.0 / (3.0 * ratio)) ** -2
        rigid *= (0.13 * math.atan(0.5 * ratio) + 1.68) ** 2 * (speed / load) ** 2
        if rigid > smallest:
            ctx.warn(
                "load_too_light",
                f"The load is too light to flatten the surfaces: the formula for rigid surfaces gives "
                f"{rigid * r * 1e3:.3g} µm, more than the {smallest * r * 1e3:.3g} µm returned here.",
            )
        if k < 1.0:
            ctx.warn(
                "ellipse_along_motion",
                "The contact ellipse is longer in the direction of motion than across it. The formula was fitted for "
                "ellipses with the long axis across the motion.",
            )
    out["min_film_thickness"] = smallest * r * 1e3
    out["central_film_thickness"] = central * r * 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil film thickness of a point contact (Hamrock-Dowson)",
        version="1.0.0",
        summary=(
            "Smallest and central elastohydrodynamic oil film of a point or elliptical contact, such as ball bearings, "
            "crowned rollers and traction drives, from load, speed, viscosity and the radii of the surfaces."
        ),
        keywords=(
            "elastohydrodynamic lubrication",
            "EHL",
            "EHD film thickness",
            "Hamrock Dowson",
            "minimum film thickness",
            "point contact",
            "ball bearing lubrication",
            "oil film",
            "弹流润滑",
            "弹性流体动力润滑",
            "油膜厚度",
            "最小油膜厚度",
            "点接触",
            "球轴承油膜",
        ),
        inputs=(
            positive("load", "Force on the contact.", "N", "F"),
            radius("radius_1x", "Radius of surface 1 in the direction of motion.", "r_1x"),
            radius("radius_1y", "Radius of surface 1 across the direction of motion.", "r_1y"),
            radius("radius_2x", "Radius of surface 2 in the direction of motion.", "r_2x"),
            radius("radius_2y", "Radius of surface 2 across the direction of motion.", "r_2y"),
            *LUBRICANT,
            *MATERIAL,
        ),
        outputs=(
            Output("min_film_thickness", "Smallest film thickness.", "um", "h_min"),
            Output("central_film_thickness", "Film thickness in the middle of the contact.", "um", "h_c"),
            Output("ellipticity", "Axis of the contact ellipse across over along the motion.", "1", "κ"),
            Output("relative_radius", "Relative radius in the direction of motion.", "mm", "R_x", intermediate=True),
            Output("effective_modulus", "Effective modulus of the pair.", "MPa", "E'", intermediate=True),
            Output("speed_parameter", "Dimensionless speed.", "1", "U", intermediate=True),
            Output("material_parameter", "Dimensionless material parameter.", "1", "G", intermediate=True),
            Output("load_parameter", "Dimensionless load.", "1", "W", intermediate=True),
        ),
        formulas=(
            "1/R_x = 1/r_1x + 1/r_2x, 1/R_y = 1/r_1y + 1/r_2y, κ = (R_y/R_x)^(2/π)",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2]",
            "U = η_0·u/(E'·R_x), G = α·E', W = F/(E'·R_x²)",
            "h_min = 3.63·R_x·U^0.68·G^0.49·W^(−0.073)·[1 − exp(−0.68·κ)]",
            "h_c = 2.69·R_x·U^0.67·G^0.53·W^(−0.067)·[1 − 0.61·exp(−0.73·κ)]",
        ),
        assumptions=(
            "Smooth surfaces, enough oil in front of the contact, no heating of the oil in the inlet.",
            "The viscosity rises exponentially with pressure.",
            "With both radii across the motion flat, the ellipse is taken as infinitely long, as in the roller bearing "
            "example of NASA RP-1105.",
        ),
        limitations=(
            "High speed heats the oil in the inlet and too little oil starves the contact; both make the film thinner.",
            "The formula was fitted to 34 numerical solutions with κ from 1 to 8 and the properties of bronze, steel "
            "and silicon nitride with mineral oils. Rubber and plastics follow another law.",
            "Whether the film separates the surfaces depends on their roughness; see mechanical/M-1415.",
        ),
        sources=(
            FULLY_FLOODED,
            rp1105("11.2, 11.3 and 14, equations 37 and 71 to 74", "Its bearing examples are verification cases."),
            APPLICATIONS,
            REGIMES,
        ),
        related=("mechanical/M-1413", "mechanical/M-1415", "mechanical/M-1403"),
        formula=_formula,
    )
)

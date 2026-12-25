"""mechanical/H-3202 — natural convection around bodies."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import _ahtt, positive, scope_error, temperature
from ._convection import FLUID, FLUID_TEMPERATURE, GRAVITY, need_range, prandtl, vertical_plate

CALC_ID = "mechanical/H-3202"


AHTT_BODIES = _ahtt(
    "Sections 8.3 and 8.4, equations 8.13a, 8.33 and 8.34, figure 8.7",
    "Read for the sphere, for the rough equation of Lienhard for any submerged body with a laminar layer, and for the "
    "slenderness up to which an upright cylinder counts as a plate.",
)


def _formula(v, ctx):
    body = v["body"]
    names = {
        "sphere": ("diameter",),
        "vertical_cylinder": ("diameter", "height"),
        "other": ("path_length", "surface_area"),
    }
    if any(v[n] is None for n in names[body]):
        raise CalcError("missing_input", f"{CALC_ID}: {body} needs {' and '.join(names[body])}.", hint="Give them.")
    rise, pr = v["surface_temperature"] - v["fluid_temperature"], prandtl(v)
    if rise == 0.0:
        raise scope_error(CALC_ID, "body and fluid have the same temperature.", "Give two temperatures.")
    beta = v["expansion_coefficient"]
    if beta is None:
        mean = (v["surface_temperature"] + v["fluid_temperature"]) / 2.0 + 273.15
        if mean <= 0.0:
            raise scope_error(CALC_ID, "the mean temperature is absolute zero.", "Check the temperatures.")
        beta = 1.0 / mean
    size = v[{"sphere": "diameter", "vertical_cylinder": "height", "other": "path_length"}[body]] / 1000.0
    kinematic = v["dynamic_viscosity"] / 1000.0 / v["density"]
    grashof = GRAVITY * beta * abs(rise) * size**3 / kinematic**2
    ra = grashof * pr
    if body == "sphere":
        need_range(CALC_ID, "the Rayleigh number", ra, 0.0, 1e12)
        need_range(CALC_ID, "the Prandtl number", pr, 0.5, 1e5)
        nu = 2.0 + 0.589 * ra**0.25 / (1.0 + (0.492 / pr) ** 0.5625) ** (4.0 / 9.0)
        area = math.pi * size**2
    elif body == "vertical_cylinder":
        need_range(CALC_ID, "the Rayleigh number", ra, 1e5, 1e9)
        need_range(CALC_ID, "the Prandtl number", pr, 0.024, 2000.0)
        nu, area = vertical_plate(ra, pr), math.pi * v["diameter"] / 1000.0 * size
        if 2000.0 * size / v["diameter"] >= 0.08 * grashof**0.25:
            ctx.warn("slender", "The cylinder is slender: its curvature raises the coefficient by more than 10 %.")
    else:
        need_range(CALC_ID, "the Rayleigh number", ra, 1e4, 1e9)
        need_range(CALC_ID, "the Prandtl number", pr, 0.5, 1e5)
        nu, area = 0.52 * ra**0.25, v["surface_area"]
        ctx.warn("rough", "The equation for any body is a rough one, good to about 10 % at best.")
    film = nu * v["conductivity"] / size
    return {
        "coefficient": film,
        "heat_flow": film * area * rise,
        "nusselt": nu,
        "rayleigh": ra,
        "area": area,
        "prandtl": pr,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Natural convection on spheres, upright cylinders and other bodies",
        version="1.0.0",
        summary=(
            "Mean surface coefficient and heat of a sphere, of the side of an upright cylinder or of a body of "
            "any smooth shape in still air or liquid, warmer or colder than it."
        ),
        keywords=(
            "natural convection sphere",
            "free convection from a sphere",
            "vertical cylinder natural convection",
            "short cylinder free convection",
            "natural convection arbitrary shape",
            "Yuge sphere correlation",
            "球体自然对流",
            "竖直圆柱自然对流",
            "短圆柱自然对流",
            "任意形状物体自然对流",
            "球罐表面散热系数",
        ),
        inputs=(
            Param(
                "body",
                "Sphere, side of an upright cylinder, or another body around which the fluid flows without leaving the surface.",
                kind="choice",
                choices=("sphere", "vertical_cylinder", "other"),
            ),
            positive("diameter", "Diameter of the sphere or cylinder.", "mm", "D", required=False),
            positive("height", "Height of the cylinder.", "mm", "H", required=False),
            positive(
                "path_length",
                "Other body: way of the fluid along the surface from its lowest to its highest point.",
                "mm",
                "l",
                required=False,
            ),
            positive("surface_area", "Other body: its surface.", "m**2", "A", required=False),
            temperature("surface_temperature", "Temperature of the surface.", "t_w"),
            FLUID_TEMPERATURE,
            *FLUID,
            positive(
                "expansion_coefficient",
                "Coefficient of thermal expansion; that of an ideal gas when left out.",
                "1/K",
                "β",
                required=False,
            ),
        ),
        outputs=(
            Output("coefficient", "Mean surface coefficient of convection.", "W/(m**2*K)", "h"),
            Output("heat_flow", "Heat given off by the surface; negative if it takes up heat.", "W", "Q"),
            Output("nusselt", "Nusselt number.", "1", "Nu"),
            Output("rayleigh", "Rayleigh number.", "1", "Ra"),
            Output("area", "Surface counted.", "m**2", "A_w"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
        ),
        formulas=(
            "Ra = g·β·|t_w − t_f|·l_c³·ρ²·c/(μ·k), Pr = μ·c/k",
            "Nu = h·l_c/k, Q = h·A_w·(t_w − t_f)",
            "Nu = 2 + 0.589·Ra^0.25/[1 + (0.492/Pr)^0.5625]^(4/9), l_c = D (sphere)",
            "Nu = 0.68 + 0.670·Ra^0.25/[1 + (0.492/Pr)^0.5625]^(4/9), l_c = H (vertical_cylinder)",
            "Nu = 0.52·Ra^0.25, l_c = l (other)",
            "A_w = π·D² (sphere), A_w = π·D·H (vertical_cylinder), A_w = A (other)",
        ),
        assumptions=(
            "The fluid is at rest far away and the surface has one temperature.",
            "Give the fluid properties at the mean of both temperatures.",
        ),
        limitations=(
            ("The book gives an error of 5 % for spheres in air and about 10 % for other fluids and for other bodies."),
            "Without expansion_coefficient the fluid is a gas; liquids need the value.",
            "Radiation comes on top: in air it is often as large.",
            (
                "Cylinder: its ends are not counted; for a slender one the book gives a correction in a chart, so the "
                "value here is too low by more than 10 %."
            ),
            (
                "Other bodies: laminar flow that does not leave the surface, Prandtl number not far below 1. A cone: "
                "the way along its side."
            ),
        ),
        sources=(AHTT_BODIES,),
        related=(
            "mechanical/H-3201",
            "mechanical/H-3208",
            "mechanical/H-4008",
            "mechanical/H-9101",
        ),
        formula=_formula,
    )
)

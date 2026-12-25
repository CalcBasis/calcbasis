"""mechanical/H-3201 — natural convection on an inclined plate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import (
    AHTT_NATURAL,
    FLUID,
    FLUID_TEMPERATURE,
    GRAVITY,
    free_plate,
    free_plate_small,
    need_range,
    prandtl,
    vertical_plate,
)

CALC_ID = "mechanical/H-3201"


def _formula(v, ctx):
    length, width, k = v["length"] / 1000.0, v["width"] / 1000.0, v["conductivity"]
    surface, fluid, angle = v["surface_temperature"], v["fluid_temperature"], math.radians(v["tilt"])
    rise, pr = surface - fluid, prandtl(v)
    if rise == 0.0:
        raise scope_error(CALC_ID, "plate and fluid have the same temperature.", "Give two temperatures.")
    need_range(CALC_ID, "the Prandtl number", pr, 0.024, 2000.0)
    beta = v["expansion_coefficient"]
    if beta is None:
        mean = (surface + fluid) / 2.0 + 273.15
        if mean <= 0.0:
            raise scope_error(CALC_ID, "the mean temperature is absolute zero.", "Check the temperatures.")
        beta = 1.0 / mean
    kinematic = v["dynamic_viscosity"] / 1000.0 / v["density"]
    ra = GRAVITY * beta * abs(rise) * length**3 * pr / kinematic**2
    out = {"rayleigh": ra, "prandtl": pr}
    along, off = ra * math.cos(angle), ra * math.sin(angle)
    free = (rise > 0.0) == (v["face"] == "up")
    level = v["tilt"] >= 88.0
    first = second = 0.0
    if not level:
        need_range(CALC_ID, "Ra·cos θ", along, 1e5, 1e11)
        first = out["along_coefficient"] = vertical_plate(along, pr) * k / length
    if free and v["tilt"] > 0.0:
        if off >= 1e7:
            second = free_plate(off, pr) * k / length
        else:
            size = length * width / (2.0 * (length + width))
            small = off * (size / length) ** 3
            if small > 1.0:
                second = free_plate_small(small, pr) * k / size
            elif level:
                need_range(CALC_ID, "the Rayleigh number with area over perimeter", small, 1.0, 1e7)
    elif level:
        need_range(CALC_ID, "the Rayleigh number", ra, 1e6, 1e11 if v["tilt"] >= 89.0 else 1e9)
        second = 0.58 * ra**0.2 * k / length
    if second > 0.0:
        out["off_coefficient"] = second
    h = max(first, second)
    return {**out, "coefficient": h, "heat_flux": h * rise, "heat_flow": h * rise * length * width}


register(
    Calculation(
        id=CALC_ID,
        name="Natural convection on an inclined, vertical or horizontal plate",
        version="1.0.0",
        summary=(
            "Mean coefficient of a warm or cold plate at any tilt, for the face from which the layer rises freely "
            "and for the face on which it is held: solar collectors, roofs, sloping casings, heat sinks."
        ),
        keywords=(
            "natural convection inclined plate",
            "tilted plate free convection",
            "roof underside convection",
            "solar collector cover convection",
            "Rayleigh number inclined surface",
            "倾斜板自然对流",
            "斜面自然对流",
            "屋面自然对流",
            "集热器盖板换热",
            "瑞利数",
        ),
        inputs=(
            positive("length", "Length of the plate along the slope.", "mm", "L"),
            positive("width", "Width of the plate across the slope.", "mm", "w"),
            Param(
                "tilt",
                "Angle of the plate from the vertical: 0 for a wall, 90 for a floor or ceiling.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "face",
                "Whether the face looks up or down; no matter for a vertical plate.",
                kind="choice",
                choices=("up", "down"),
            ),
            temperature("surface_temperature", "Temperature of the plate.", "t_s"),
            FLUID_TEMPERATURE,
            *FLUID,
            positive(
                "expansion_coefficient",
                "Thermal expansion of the fluid; one over the absolute mean temperature, as for a gas, when left out.",
                "1/K",
                "β",
                required=False,
            ),
        ),
        outputs=(
            Output("rayleigh", "Rayleigh number with the length and full gravity.", "1", "Ra"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("along_coefficient", "Coefficient from the flow along the plate.", "W/(m**2*K)", "h_1"),
            Output(
                "off_coefficient",
                (
                    "Coefficient from the flow that leaves the plate, for a face with a free layer, or of a nearly level "
                    "one with a held layer."
                ),
                "W/(m**2*K)",
                "h_2",
            ),
            Output("coefficient", "Coefficient to use.", "W/(m**2*K)", "h"),
            Output("heat_flux", "Heat flux from the plate.", "W/m**2", "q_A"),
            Output("heat_flow", "Heat flow from the face.", "W", "Q"),
        ),
        formulas=(
            "Ra = g·β·|t_s − t_f|·L³·ρ²·Pr/μ², Pr = μ·c/k",
            "h_1 = (k/L)·{0.68 + 0.670·(Ra·cos θ)^(1/4)/[1 + (0.492/Pr)^(9/16)]^(4/9)}",
            (
                "free layer (warm face up, cold face down), Ra·sin θ ≥ 10⁷: h_2 = (k/L)·0.14·(Ra·sin θ)^(1/3)·(1 + "
                "0.0107·Pr)/(1 + 0.01·Pr)"
            ),
            (
                "free layer, Ra·sin θ < 10⁷: L_a = L·w/(2·(L + w)), Ra_a = Ra·sin θ·(L_a/L)³, Nu_1 = "
                "0.560·Ra_a^(1/4)/[1 + (0.492/Pr)^(9/16)]^(4/9), h_2 = (k/L_a)·Nu_1, or (k/L_a)·1.4/ln(1 + 1.4/Nu_1) "
                "for Nu_1 < 10"
            ),
            ("held layer (warm face down, cold face up): h = h_1 for θ < 88°, h_2 = (k/L)·0.58·Ra^(1/5) from 88° on"),
            "free layer: h = max(h_1, h_2)",
            "q_A = h·(t_s − t_f), Q = q_A·L·w",
        ),
        assumptions=("Even temperature of the plate, still fluid around it, properties at the mean temperature.",),
        limitations=(
            "Radiation has to be added: mechanical/H-4008.",
            (
                "Ra·cos θ from 10⁵ to 10¹¹ along the plate; a held layer from 88° on needs Ra from 10⁶ to 10⁹, or "
                "10¹¹ from 89° on."
            ),
            "Walls beside a level plate that stop the flow at its edges lower the coefficient.",
        ),
        sources=(AHTT_NATURAL,),
        related=(
            "mechanical/V-9016",
            "mechanical/H-3208",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)

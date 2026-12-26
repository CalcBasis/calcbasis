"""Nusselt numbers of forced and natural convection and the fluid properties they need.

Units inside: SI, temperatures in °C as declared and in K in the relations. The equations are those of A Heat
Transfer Textbook, chapters 6 to 8; its Darcy friction factor is used throughout.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from calcbasis import Source

from ._common import _ahtt, own, positive, scope_error, temperature

GRAVITY = 9.80665

AHTT_PLATE = _ahtt(
    "Sections 6.5, 6.8 and 6.9, equations 6.58, 6.64, 6.71, 6.102, 6.111, 6.114 to 6.117, examples 6.5 to 6.9",
    "Read for the laminar, transitional and turbulent Nusselt numbers of a flat plate, their blend, and the plate "
    "with an unheated start; the numbers of the examples are used as verification cases.",
)
AHTT_CYLINDER = _ahtt(
    "Section 7.6, equations 7.65 to 7.68, example 7.8",
    "Read for the cylinder in cross flow over the whole range of Reynolds numbers and for the hot wire; the numbers "
    "of the example are used as a verification case.",
)
AHTT_LAMINAR = _ahtt(
    "Sections 7.2, 7.4 and 7.5, equations 7.24, 7.26, 7.28 to 7.30, 7.57 and 7.61 to 7.63, table 7.4, examples 7.2 "
    "and 7.6",
    "Read for laminar flow in tubes with a developing temperature profile and for ducts that are not round; the "
    "numbers of the examples are used as verification cases.",
)
AHTT_TURBULENT = _ahtt(
    "Section 7.3, equations 7.41, 7.42, 7.44 to 7.50, examples 7.3 and 7.4",
    "Read for turbulent flow in smooth and rough tubes and for the correction for the wall temperature; the numbers "
    "of the examples are used as verification cases.",
)
AHTT_METAL = _ahtt(
    "Section 7.3, equations 7.52 to 7.55, example 7.5",
    "Read for liquid metals in tubes; the numbers of the example are used as a verification case.",
)
AHTT_DUCT = _ahtt(
    "Sections 7.4 and 7.5, equations 7.56 to 7.61, examples 7.6 and 7.7",
    "Read for the temperature of a fluid along a duct; the numbers of the examples are used as verification cases.",
)
AHTT_NATURAL = _ahtt(
    "Sections 8.3 and 8.4, equations 8.13, 8.35, 8.37 and 8.38",
    "Read for natural convection on vertical, inclined and horizontal plates and the choice between the equations.",
)
US_ATMOSPHERE = Source(
    title="U.S. Standard Atmosphere, 1976",
    publisher="NOAA, NASA and U.S. Air Force",
    year=1976,
    license_status="public_domain",
    section="Sections 1.3.4, 1.3.10, 1.3.11 and 1.3.13, equations 33a, 50, 51 and 53",
    url="https://ntrs.nasa.gov/citations/19770009539",
    note="Read for the viscosity and the thermal conductivity of air, its molar mass and the ratio of specific heats.",
)
ENERGY = own(
    "Balance of energy of a fluid in a duct",
    "Derived from the balance of energy of a short length of duct; no empirical constant is used.",
)

FLUID = (
    positive("density", "Density of the fluid.", "kg/m**3", "ρ"),
    positive("dynamic_viscosity", "Dynamic viscosity of the fluid.", "mPa*s", "μ"),
    positive("specific_heat", "Specific heat of the fluid at constant pressure.", "J/(kg*K)", "c"),
    positive("conductivity", "Thermal conductivity of the fluid.", "W/(m*K)", "k"),
)
VELOCITY = positive("velocity", "Mean velocity of the fluid.", "m/s", "v")
FLUID_TEMPERATURE = temperature("fluid_temperature", "Temperature of the fluid away from the surface.", "t_f")


def prandtl(v) -> float:
    return v["dynamic_viscosity"] / 1000.0 * v["specific_heat"] / v["conductivity"]


def reynolds(v, length: float) -> float:
    return v["density"] * v["velocity"] * length / (v["dynamic_viscosity"] / 1000.0)


def simpson(function: Callable[[float], float], low: float, high: float, parts: int = 400) -> float:
    step = (high - low) / parts
    inner = sum((4.0 if i % 2 else 2.0) * function(low + i * step) for i in range(1, parts))
    return step / 3.0 * (function(low) + inner + function(high))


def smooth_friction(re: float) -> float:
    """Darcy friction factor of a smooth tube, equation 7.42."""
    return (1.82 * math.log10(re) - 1.64) ** -2


def rough_friction(re: float, roughness: float) -> float:
    """Darcy friction factor of a rough tube, equation 7.50."""
    return (1.8 * math.log10(6.9 / re + (roughness / 3.7) ** 1.11)) ** -2


def gnielinski(re: float, pr: float, friction: float) -> float:
    """Nusselt number of turbulent flow in a smooth tube, equation 7.41."""
    return friction / 8.0 * (re - 1000.0) * pr / (1.0 + 12.7 * math.sqrt(friction / 8.0) * (pr ** (2.0 / 3.0) - 1.0))


def air(kelvin: float, pressure: float) -> dict[str, float]:
    """Properties of dry air at a temperature in K and a pressure in Pa, after the U.S. Standard Atmosphere."""
    gas = 8314.32 / 28.9644
    viscosity = 1.458e-6 * kelvin**1.5 / (kelvin + 110.4)
    conductivity = 2.64638e-3 * kelvin**1.5 / (kelvin + 245.4 * 10.0 ** (-12.0 / kelvin))
    density = pressure / (gas * kelvin)
    heat = 3.5 * gas
    return {
        "density": density,
        "viscosity": viscosity,
        "conductivity": conductivity,
        "specific_heat": heat,
        "kinematic": viscosity / density,
        "prandtl": viscosity * heat / conductivity,
    }


def vertical_plate(ra: float, pr: float) -> float:
    """Mean Nusselt number of a vertical plate, equation 8.13a."""
    return 0.68 + 0.670 * ra**0.25 * (1.0 + (0.492 / pr) ** (9.0 / 16.0)) ** (-4.0 / 9.0)


def vertical_plate_any(ra: float, pr: float) -> float:
    """The same for any Rayleigh number, equation 8.13b."""
    return (0.825 + 0.387 * ra ** (1.0 / 6.0) / (1.0 + (0.492 / pr) ** (9.0 / 16.0)) ** (8.0 / 27.0)) ** 2


def free_plate(ra: float, pr: float) -> float:
    """Horizontal plate whose warm layer can leave, Ra from 1e7 on, equation 8.35."""
    return 0.14 * ra ** (1.0 / 3.0) * (1.0 + 0.0107 * pr) / (1.0 + 0.01 * pr)


def free_plate_small(ra: float, pr: float) -> float:
    """The same for 1 < Ra < 1e7, with area over perimeter as the length, equation 8.37."""
    thin = 0.560 * ra**0.25 / (1.0 + (0.492 / pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)
    return 1.4 / math.log(1.0 + 1.4 / thin) if thin < 10.0 else thin


def need_range(calc_id: str, name: str, value: float, low: float, high: float) -> None:
    if not low <= value <= high:
        raise scope_error(
            calc_id, f"{name} is {value:.4g}, outside {low:g} to {high:g}.", "Check the velocity, size and fluid."
        )


def cylinder_nusselt(re: float, pr: float) -> float:
    """Mean Nusselt number of a cylinder in cross flow, equations 7.65 to 7.67."""
    if re * pr <= 0.2:
        return 1.0 / (0.8237 - math.log(math.sqrt(re * pr)))
    base = 0.62 * math.sqrt(re) * pr ** (1.0 / 3.0) / (1.0 + (0.4 / pr) ** (2.0 / 3.0)) ** 0.25
    if 4e4 < re < 4e5:
        return 0.3 + base * (1.0 + math.sqrt(re / 282000.0))
    return 0.3 + base * (1.0 + (re / 282000.0) ** 0.625) ** 0.8

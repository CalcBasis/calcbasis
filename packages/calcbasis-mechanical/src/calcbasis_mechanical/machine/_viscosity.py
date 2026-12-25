"""Viscosity-temperature line of mineral oils (Walther), shared by M-3103 and M-3306."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

WALTHER = Source(
    title="Viscosity-temperature equation of Walther with the constant 0.7",
    publisher="as given in Seeton, C. J.: Viscosity-temperature correlation for liquids, Tribology Letters 22 (2006)",
    license_status="cite_only",
    section="Equation of Walther and MacCoull",
    url="https://doi.org/10.1007/s11249-006-9071-2",
    note="log log(ν + 0.7) = A − B·log T, ν in mm²/s and T in kelvin. This is the line behind the charts of ASTM D341, "
    "which itself was not read. The constant 0.7 is good above about 2 mm²/s.",
)
CONSTANT = 0.7
KELVIN = 273.15


def double_log(viscosity: float) -> float:
    return math.log10(math.log10(viscosity + CONSTANT))


class WaltherLine:
    """The straight line through two measured kinematic viscosities (°C, mm²/s)."""

    def __init__(self, calc_id: str, first: tuple[float, float], second: tuple[float, float]):
        (t_1, nu_1), (t_2, nu_2) = first, second
        if min(nu_1, nu_2) + CONSTANT <= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: the viscosity equation needs more than {1.0 - CONSTANT:g} mm²/s.",
                hint="Kinematic viscosities are in mm²/s (cSt); oils have about 2 mm²/s or more.",
            )
        if t_1 == t_2 or (t_1 < t_2) != (nu_1 > nu_2):
            raise CalcError(
                "conflicting_inputs",
                f"{calc_id}: {nu_1:g} mm²/s at {t_1:g} °C and {nu_2:g} mm²/s at {t_2:g} °C do not make an oil.",
                hint="Give two different temperatures; the viscosity has to be lower at the higher one.",
            )
        x_1, x_2 = math.log10(t_1 + KELVIN), math.log10(t_2 + KELVIN)
        self.slope = (double_log(nu_1) - double_log(nu_2)) / (x_2 - x_1)
        self.intercept = double_log(nu_1) + self.slope * x_1

    def viscosity(self, temperature: float) -> float:
        level = self.intercept - self.slope * math.log10(temperature + KELVIN)
        # above this level the oil is a solid for all practical purposes
        return 10.0 ** (10.0 ** min(level, 2.0)) - CONSTANT

    def temperature(self, viscosity: float) -> float:
        return 10.0 ** ((self.intercept - double_log(viscosity)) / self.slope) - KELVIN


def grade(name: str, temperature: int, symbol: str) -> Param:
    """Kinematic viscosity at 40 °C or 100 °C from the data sheet of the oil."""
    return Param(
        name,
        f"Kinematic viscosity of the oil at {temperature} °C, from its data sheet.",
        unit="mm**2/s",
        symbol=symbol,
        required=False,
        hard_min=0.5,
        range_reason="the constant 0.7 of the viscosity line does not hold for thinner liquids",
    )

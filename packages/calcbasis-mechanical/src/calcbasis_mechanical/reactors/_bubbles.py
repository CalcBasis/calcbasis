"""Source, inputs and relations shared by the bubble column calculations."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import bisect, positive

GRAVITY = 9.80665  # m/s²
BUBBLE_REVIEW = Source(
    title="Two-phase bubble columns: a comprehensive review, ChemEngineering 2 (2018) no. 2, article 13",
    publisher="G. Besagni, F. Inzoli and T. Ziegenhein, MDPI",
    license_status="open_license",
    section="Sections 2.1, 2.2.6, 2.5 and 2.6.2",
    url="https://www.mdpi.com/2305-7084/2/2/13",
    note="Read for the correlations as this review prints them. Each was put to numbers for air and water and left out "
    "if the print did not give a sensible value.",
)
WIDTH = positive("column_diameter", "Inner diameter of the column.", "m", "d_c")
LIQUID = (
    positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
    positive("liquid_viscosity", "Viscosity of the liquid.", "mPa*s", "μ_L"),
    positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ_L"),
)
GAS_VELOCITY = Param(
    "gas_velocity",
    "Superficial gas velocity: gas flow at the conditions in the column over its empty cross-section.",
    unit="m/s",
    symbol="u_G",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)


class Liquid:
    """Liquid in SI units with the dimensionless groups of a column."""

    def __init__(self, v):
        self.density = v["liquid_density"]
        self.viscosity = v["liquid_viscosity"] / 1000.0
        self.tension = v["surface_tension"] / 1000.0

    def bond(self, d: float) -> float:
        return GRAVITY * d**2 * self.density / self.tension

    def galilei(self, d: float) -> float:
        return GRAVITY * d**3 * (self.density / self.viscosity) ** 2

    def morton(self) -> float:
        return GRAVITY * self.viscosity**4 / (self.density * self.tension**3)


def akita_holdup(liquid: Liquid, u: float, d: float, factor: float = 0.20) -> float:
    """Gas holdup by Akita and Yoshida."""
    group = factor * liquid.bond(d) ** 0.125 * liquid.galilei(d) ** (1.0 / 12.0) * u / math.sqrt(GRAVITY * d)
    return bisect(lambda e: e - group * (1.0 - e) ** 4, 0.0, 1.0)

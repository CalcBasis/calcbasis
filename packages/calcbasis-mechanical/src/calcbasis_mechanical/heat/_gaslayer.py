"""Still gas between two plates: Nusselt numbers for any tilt and the gases used in glazing."""

from __future__ import annotations

import math

from calcbasis import Source

from ._convection import GRAVITY
from .h3403_gas_mixture import GAS_CONSTANT

LBL_GLAZING = Source(
    title="A versatile procedure for calculating heat transfer through windows, LBL-27534",
    publisher="D. K. Arasteh, M. S. Reilly and M. D. Rubin, Lawrence Berkeley Laboratory",
    year=1989,
    license_status="method_cited",
    section="Equations 31, 38, 39 and 42 to 53, table 2, figure 5",
    url="https://www.osti.gov/servlets/purl/5426210",
    note="Read for the Nusselt numbers of gas layers at any tilt, the properties of the gases, the film coefficients "
    "and the balance of the panes. Between 60° and 90° the report interpolates; its equation for 60° seems to be "
    "misprinted, so the equation for tilts up to 60° is used at that end. The density printed for argon does not fit "
    "its molar mass, so all densities come from the gas law.",
)
# molar mass in g/mol; conductivity in W/(m·K), viscosity in Pa·s and Prandtl number at 0 °C, each with its slope per K
GASES = {
    "air": (28.97, (2.41e-2, 7.6e-5), (1.73e-5, 1.0e-7), (0.72, 1.8e-3)),
    "argon": (39.95, (1.62e-2, 5.0e-5), (2.11e-5, 0.6e-7), (0.68, 0.6e-3)),
    "krypton": (83.80, (0.86e-2, 2.8e-5), (2.28e-5, 0.8e-7), (0.66, 0.0)),
}


def pure(name: str, t: float) -> tuple[float, float, float, float]:
    """Density, conductivity, viscosity and Prandtl number at t in °C and 1 atm."""
    mass, *rows = GASES[name]
    return (101.325 * mass / (GAS_CONSTANT * (t + 273.15)), *(a + b * t for a, b in rows))


def filling(name: str, share: float, t: float) -> tuple[float, float, float, float]:
    """The same for a gas with the rest of the space taken by air; mixed as in mechanical/H-3403."""
    if name == "air" or share >= 1.0:
        return pure(name, t)
    rows = [(x, GASES[n][0], pure(n, t)) for x, n in ((share, name), (1.0 - share, "air"))]
    mu = k = 0.0
    for x, m, p in rows:
        part = 0.0
        for y, other, q in rows:
            root = 1.0 + math.sqrt(p[2] / q[2]) * (other / m) ** 0.25
            part += y * root * root / math.sqrt(8.0 * (1.0 + m / other))
        k += x * p[1] / part
        mu += x * p[2] / part
    density = sum(x * p[0] for x, _, p in rows)
    heat = sum(x * m * p[3] * p[1] / p[2] for x, m, p in rows) / sum(x * m for x, m, _ in rows)
    return density, k, mu, mu * heat / k


def rayleigh(gas: tuple[float, float, float, float], kelvin: float, difference: float, gap: float) -> float:
    density, _, viscosity, prandtl = gas
    return GRAVITY * density**2 * abs(difference) * gap**3 / (kelvin * viscosity**2) * prandtl


def upright(ra: float) -> float:
    return (1.0 + (0.0303 * ra**0.402) ** 11) ** (1.0 / 11.0)


def tilted(ra: float, tilt: float) -> float:
    """Tilt in degrees from 0 to 60, warm side below."""
    angle = math.radians(tilt)
    driving = ra * math.cos(angle)
    if driving <= 1708.0:
        return 1.0
    first = 1.44 * (1.0 - 1708.0 / driving) * (1.0 - math.sin(1.8 * angle) ** 1.6 * 1708.0 / driving)
    return 1.0 + first + max((driving / 5830.0) ** (1.0 / 3.0) - 1.0, 0.0)


def nusselt(ra: float, tilt: float) -> float:
    """Tilt in degrees: 0 level with the warm side below, 90 upright, 180 level with the warm side above."""
    if tilt <= 60.0:
        return tilted(ra, tilt)
    if tilt < 90.0:
        low = tilted(ra, 60.0)
        return low + (tilt - 60.0) / 30.0 * (upright(ra) - low)
    return 1.0 + (upright(ra) - 1.0) * math.sin(math.radians(tilt))

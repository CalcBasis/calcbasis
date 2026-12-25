"""Heat pipes: source, inputs and relations shared by the calculations H-9201 to H-9204."""

from __future__ import annotations

import math

from calcbasis import Source

from ._common import own, positive


def handbook(section: str, note: str) -> Source:
    return Source(
        title="Theory and design of variable conductance heat pipes: hydrodynamics and heat transfer (NASA contractor "
        "report)",
        publisher="B. D. Marcus, TRW Systems Group, for NASA Ames Research Center",
        year=1971,
        license_status="method_cited",
        section=section,
        url="https://ntrs.nasa.gov/api/citations/19720016303/downloads/19720016303.pdf",
        note=note,
    )


LATENT = positive("latent_heat", "Latent heat of the working fluid.", "kJ/kg", "λ")
VAPOR_DENSITY = positive("vapor_density", "Density of the saturated vapour.", "kg/m**3", "ρ_v")
VAPOR_VISCOSITY = positive("vapor_viscosity", "Dynamic viscosity of the vapour.", "uPa*s", "μ_v")
SURFACE_TENSION = positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ")
VAPOR_DIAMETER = positive("vapor_diameter", "Diameter of the vapour space.", "mm", "D_v")
WICK_THICKNESS = positive("wick_thickness", "Thickness of the wick on the wall.", "mm", "t_w")

OPEN_GROOVE = own(
    "Laminar flow in a rectangular groove with a free surface",
    "The groove is half of a closed channel of twice its depth, whose series solution is exact; it takes the place of "
    "the shape factor that the report leaves to the reader.",
)


def vapor_reynolds(heat: float, diameter: float, viscosity: float, latent: float) -> float:
    """Reynolds number of the vapour where all of it flows; heat in W, latent heat in J/kg."""
    return 4.0 * heat / (math.pi * diameter * viscosity * latent)


def vapor_loss(heat: float, length: float, radius: float, density: float, viscosity: float, latent: float) -> float:
    """Pressure loss of laminar vapour flow in Pa over an effective length, half of equation 3-19 times L + L_a."""
    return 8.0 * heat * length * viscosity / (math.pi * density * latent * radius**4)

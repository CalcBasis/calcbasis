"""Shared parts of the trickle bed calculations: sources, inputs and dimensionless groups in SI units."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._bubbles import GRAVITY
from ._common import positive

HYDRODYNAMICS = Source(
    title="The effect of prewetting on the residence time distribution and hydrodynamic parameters in trickle bed "
    "reactors (dissertation, 2006)",
    publisher="N. Wales, University of Pretoria",
    license_status="method_cited",
    section="Equations 2.25 to 2.41",
    url="https://repository.up.ac.za/bitstream/2263/27723/1/dissertation.pdf",
    note="Read as page images for the correlations of Ellman, Specchia and Baldi, Holub and Larachi.",
)
WETTING = Source(
    title="The morphology of solid-liquid contacting efficiency in trickle-bed reactors (dissertation, 2006)",
    publisher="A. J. van Houwelingen, University of Pretoria",
    license_status="method_cited",
    section="Equations 2.81 to 2.87",
    url="https://repository.up.ac.za/handle/2263/24277",
    note="Read for the wetting efficiency by Al-Dahhan and Dudukovic and the holdup by Holub. The definition of the "
    "Galilei number was taken from the table of a second dissertation of the same university, because one exponent is "
    "misprinted.",
)
BED_CONSTANTS = Source(
    title="Multiphase flow models in packed beds, Oil & Gas Science and Technology 55 (2000) no. 4",
    publisher="R. G. Carbonell, IFP",
    license_status="method_cited",
    section="Constants A and B",
    url="https://ogst.ifpenergiesnouvelles.fr/articles/ogst/pdf/2000/04/carbonell_v55n4.pdf",
    note="Read as extracted text for the constants 180 and 1.8 of the equation of Ergun by Sáez and Carbonell.",
)
SIZING = Source(
    title="Processes 9 (2021) no. 3, article 479: trickle bed reactor for the hydrogenolysis of glycerol",
    publisher="MDPI",
    license_status="open_license",
    section="Equations 1 to 8",
    url="https://www.mdpi.com/2227-9717/9/3/479",
    note="Read for the groups in the pressure loss by Larachi, for its range of 0.2 to 8.1 MPa and for that of the "
    "wetting efficiency of 0.31 to 5 MPa.",
)
PARTICLE = positive("particle_diameter", "Diameter of the particle, or of the sphere of equal volume.", "mm", "d_p")
VOID = Param(
    "void_fraction",
    "Void share of the bed.",
    unit="1",
    symbol="ε_B",
    hard_min=0.2,
    hard_max=0.8,
)
LIQUID_FLUX = positive("liquid_flux", "Mass flow of the liquid per empty cross-section of the bed.", "kg/(m**2*s)", "L")
GAS_FLUX = positive("gas_flux", "Mass flow of the gas per empty cross-section of the bed.", "kg/(m**2*s)", "G")
LIQUID_DATA = (
    positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
    positive("liquid_viscosity", "Viscosity of the liquid.", "mPa*s", "μ_L"),
)
TENSION = positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ_L")
GAS_DENSITY = positive("gas_density", "Density of the gas at the conditions in the bed.", "kg/m**3", "ρ_G")


def hydraulic(d: float, void: float) -> float:
    """Hydraulic diameter of the bed by Krischer and Kast."""
    return d * (16.0 * void**3 / (9.0 * math.pi * (1.0 - void) ** 2)) ** (1.0 / 3.0)


class Trickle:
    """Groups of the liquid in the bed."""

    def __init__(self, v):
        self.d, self.void = v["particle_diameter"] / 1000.0, v["void_fraction"]
        self.flux, self.density = v["liquid_flux"], v["liquid_density"]
        self.viscosity = v["liquid_viscosity"] / 1000.0
        self.reynolds = self.flux * self.d / self.viscosity
        self.galilei = self.d**3 * self.density**2 * GRAVITY / self.viscosity**2
        # Groups with the void share, as in the equation of Ergun.
        self.bed_reynolds = self.reynolds / (1.0 - self.void)
        self.bed_galilei = self.galilei * (self.void / (1.0 - self.void)) ** 3

    def weber(self, tension: float) -> float:
        return self.flux**2 * self.d / (self.density * tension / 1000.0)

    def martinelli(self, gas_flux: float, gas_density: float) -> float:
        """Gas over liquid."""
        return gas_flux / self.flux * math.sqrt(self.density / gas_density)

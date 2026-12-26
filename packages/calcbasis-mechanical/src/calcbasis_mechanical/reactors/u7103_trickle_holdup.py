"""mechanical/U-7103 — liquid holdup of a trickle bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._bubbles import GRAVITY
from ._common import nonnegative, positive
from ._trickle import (
    BED_CONSTANTS,
    GAS_DENSITY,
    GAS_FLUX,
    HYDRODYNAMICS,
    LIQUID_DATA,
    LIQUID_FLUX,
    PARTICLE,
    TENSION,
    VOID,
    WETTING,
    Trickle,
    hydraulic,
)

CALC_ID = "mechanical/U-7103"


def _formula(v, ctx):
    bed = Trickle(v)
    x = bed.martinelli(v["gas_flux"], v["gas_density"])
    psi = 1.0 + 1000.0 * v["pressure_gradient"] / (bed.density * GRAVITY)
    larachi = 1.0 - 10.0 ** (-1.22 * bed.weber(v["surface_tension"]) ** 0.15 / (x**0.15 * bed.reynolds**0.2))
    size = 6.0 * hydraulic(bed.d, bed.void) / bed.d
    group = (size / bed.reynolds) ** 0.3 / math.sqrt(x)
    ellman = 10.0 ** max(-300.0, 0.001 - 0.42 / group**0.48)
    surface = 6.0 * (1.0 - bed.void) / bed.void
    specchia = 3.86 * bed.reynolds**0.545 * (psi * bed.galilei) ** -0.42 * surface**0.65
    re = bed.bed_reynolds
    holub = ((v["ergun_viscous"] * re + v["ergun_inertial"] * re**2) / (psi * bed.bed_galilei)) ** (1.0 / 3.0)
    values = {
        "saturation_larachi": larachi,
        "saturation_ellman": ellman,
        "saturation_specchia": specchia,
        "saturation_holub": holub,
    }
    if max(values.values()) > 1.0:
        ctx.warn("bed_floods", "A correlation gives more than the void volume and is cut off at 1: no trickling flow.")
        values = {k: min(1.0, b) for k, b in values.items()}
    low, high = min(values.values()) * bed.void, max(values.values()) * bed.void
    out = values | {"lowest_holdup": low, "highest_holdup": high, "bed_galilei": bed.bed_galilei}
    if v["height"] is not None:
        full = v["height"] * bed.density / bed.flux / 60.0
        out |= {"shortest_time": low * full, "longest_time": high * full}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid holdup of a trickle bed",
        version="1.0.0",
        summary=(
            "Share of the voids and of the bed that the liquid fills in a trickle bed, by the correlations of "
            "Ellman, Larachi, Specchia and Baldi, and Holub, with the residence time of the liquid."
        ),
        keywords=(
            "trickle bed liquid holdup",
            "liquid saturation",
            "dynamic holdup",
            "Ellman",
            "Larachi",
            "Specchia Baldi",
            "Holub slit model",
            "滴流床持液量",
            "液体饱和度",
            "动持液量",
            "涓流床",
            "液体停留时间",
        ),
        inputs=(
            PARTICLE,
            VOID,
            LIQUID_FLUX,
            *LIQUID_DATA,
            TENSION,
            GAS_FLUX,
            GAS_DENSITY,
            nonnegative(
                "pressure_gradient",
                "Pressure loss per height, from a measurement or the calculation of the pressure loss.",
                "kPa/m",
                "p_z",
                required=False,
                default=0.0,
                default_reason="slow gas",
            ),
            positive(
                "ergun_viscous",
                "First constant of the equation of Ergun for this bed, for the model of Holub.",
                "1",
                "E_1",
                required=False,
                default=180.0,
                default_reason="value of Sáez and Carbonell for packed beds",
            ),
            positive(
                "ergun_inertial",
                "Second constant of the equation of Ergun for this bed.",
                "1",
                "E_2",
                required=False,
                default=1.8,
                default_reason="value of Sáez and Carbonell for packed beds",
            ),
            positive("height", "Height of the bed, for the residence time.", "m", "H", required=False),
        ),
        outputs=(
            Output("saturation_larachi", "Liquid per void volume by Larachi, total.", "1", "β_L"),
            Output("saturation_ellman", "Liquid per void volume by Ellman, moving part.", "1", "β_E"),
            Output("saturation_specchia", "Liquid per void volume by Specchia and Baldi, moving part.", "1", "β_S"),
            Output("saturation_holub", "Liquid per void volume by Holub.", "1", "β_H"),
            Output("lowest_holdup", "Lowest liquid volume per bed volume of the four.", "1", "ε_1"),
            Output("highest_holdup", "Highest liquid volume per bed volume of the four.", "1", "ε_2"),
            Output("shortest_time", "Residence time of the liquid at the lowest holdup.", "min", "θ_1"),
            Output("longest_time", "Residence time of the liquid at the highest holdup.", "min", "θ_2"),
            Output("bed_galilei", "Galilei number of the bed.", "1", "Ga_B"),
        ),
        formulas=(
            "Larachi: β = 1 − 10^(−γ), γ = 1.22·We_L^0.15/(X_G^0.15·Re_L^0.2)",
            "Ellman: β = 10^(0.001 − 0.42/ξ^0.48), ξ = X_G^(−0.5)·Re_L^(−0.3)·(6·d_h/d_p)^0.3",
            "Specchia: β = 3.86·Re_L^0.545·Ga_L^(−0.42)·[6·(1 − ε_B)/ε_B]^0.65·ψ^(−0.42), ψ = 1 + p_z/(ρ_L·g)",
            ("Holub: β = [(E_1·Re_B + E_2·Re_B²)/(ψ·Ga_B)]^(1/3), Re_B = Re_L/(1 − ε_B), Ga_B = Ga_L·[ε_B/(1 − ε_B)]³"),
            "Re_L = L·d_p/μ_L, Ga_L = d_p³·ρ_L²·g/μ_L², We_L = L²·d_p/(ρ_L·σ_L), X_G = (G/L)·√(ρ_L/ρ_G)",
            "ε = β·ε_B, θ = ε·H·ρ_L/L",
        ),
        assumptions=(
            (
                "Trickling flow of a liquid that does not foam; spheres or particles near to them, so that the "
                "surface per bed volume is 6·(1 − ε_B)/d_p."
            ),
        ),
        limitations=(
            (
                "The liquid inside porous particles is not counted. The part that stays after draining is missing in "
                "the values by Ellman and by Specchia and Baldi."
            ),
            ("The dissertation gives an error of up to 50 % for Ellman, and 22 % on the mean for Specchia and Baldi."),
            "How the bed was wetted before the start changes the holdup markedly.",
        ),
        sources=(
            HYDRODYNAMICS,
            WETTING,
            BED_CONSTANTS,
        ),
        related=(
            "mechanical/U-7102",
            "mechanical/U-7104",
            "mechanical/U-4001",
        ),
        formula=_formula,
    )
)

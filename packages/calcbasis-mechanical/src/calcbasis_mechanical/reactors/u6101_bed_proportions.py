"""mechanical/U-6101 — diameter and height of a catalyst bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..process._common import ERGUN
from ._common import bisect, one_of, own, positive

CALC_ID = "mechanical/U-6101"


def _formula(v, ctx):
    d, e, mu, rho = v["particle_diameter"] / 1000.0, v["void_fraction"], v["viscosity"] / 1000.0, v["density"]

    def bed(diameter):
        area = math.pi * diameter**2 / 4.0
        u, height = v["flow"] / 3600.0 / area, v["volume"] / area
        viscous = 150.0 * mu * (1.0 - e) ** 2 * u / (e**3 * d**2)
        return u, height, (viscous + 1.75 * (1.0 - e) * rho * u**2 / (e**3 * d)) * height / 1000.0

    given = one_of(CALC_ID, v, ("max_pressure_loss", "height_ratio", "bed_diameter"))
    if given == "bed_diameter":
        diameter = v["bed_diameter"]
    elif given == "height_ratio":
        diameter = (4.0 * v["volume"] / (math.pi * v["height_ratio"])) ** (1.0 / 3.0)
    else:
        target = v["max_pressure_loss"]
        diameter = math.exp(bisect(lambda x: target - bed(math.exp(x))[2], -20.0, 20.0))
    u, height, loss = bed(diameter)
    return {
        "diameter": diameter,
        "height": height,
        "ratio": height / diameter,
        "velocity": u,
        "pressure_loss": loss,
        "diameter_ratio": diameter / d,
        "height_particles": height / d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Diameter and height of a catalyst bed from its volume and pressure loss",
        version="1.0.0",
        summary=(
            "Diameter, height and velocity of a fixed bed with a given catalyst volume, from the permitted "
            "pressure loss by the Ergun equation, from the ratio of height to diameter, or for a given diameter."
        ),
        keywords=(
            "catalyst bed diameter",
            "fixed bed sizing",
            "bed height to diameter ratio",
            "allowable pressure drop bed",
            "reactor vessel proportions",
            "固定床直径",
            "床层高度",
            "高径比",
            "床层压降",
            "催化剂装填",
            "反应器直径",
        ),
        inputs=(
            positive("volume", "Volume of the catalyst bed.", "m**3", "V_c"),
            positive("flow", "Volume flow at the mean temperature and pressure in the bed.", "m**3/h", "q"),
            positive(
                "max_pressure_loss",
                "Permitted pressure loss of the bed. Give this, the ratio or the diameter.",
                "kPa",
                "Δ p_max",
                required=False,
            ),
            positive("height_ratio", "Wanted height over diameter of the bed.", "1", "r_h", required=False),
            positive("bed_diameter", "Diameter of the bed.", "m", "D_g", required=False),
            positive(
                "particle_diameter", "Diameter of the particles: six times volume over outer surface.", "mm", "d_p"
            ),
            Param(
                "void_fraction",
                "Void fraction of the bed.",
                unit="1",
                symbol="ε",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
                required=False,
                default=0.4,
                default_reason="spheres poured at random",
            ),
            positive("density", "Density of the fluid.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the fluid.", "mPa*s", "μ"),
        ),
        outputs=(
            Output("diameter", "Diameter of the bed.", "m", "D"),
            Output("height", "Height of the bed.", "m", "H"),
            Output("ratio", "Height over diameter.", "1", "r_r"),
            Output("velocity", "Superficial velocity.", "m/s", "u"),
            Output("pressure_loss", "Pressure loss of the clean bed.", "kPa", "Δ p"),
            Output("diameter_ratio", "Bed diameter over particle diameter.", "1", "r_D"),
            Output("height_particles", "Bed height over particle diameter.", "1", "r_H"),
        ),
        formulas=(
            "u = q/(3600·A), A = π·D²/4, H = V_c/A",
            "Δp/H = 150·μ·(1 − ε)²·u/(ε³·d_p²) + 1.75·(1 − ε)·ρ·u²/(ε³·d_p)",
            "Δp(D) = Δp_max, or D = [4·V_c/(π·r_h)]^(1/3), or D = D_g",
        ),
        assumptions=("Cylindrical bed with flow along its axis; constant density.",),
        limitations=(
            "Dust and broken particles raise the pressure loss with time; leave a margin.",
            ("Few particles across the diameter let the fluid pass along the wall; short beds spread the flow badly."),
            (
                "Gases with a pressure loss above about a tenth of the pressure need a calculation in steps, such as "
                "U-3206."
            ),
        ),
        sources=(
            ERGUN,
            own("Continuity and the volume of a cylinder", "The diameter follows from the pressure loss by bisection."),
        ),
        related=(
            "mechanical/S-6301",
            "mechanical/U-3206",
            "mechanical/U-2205",
        ),
        formula=_formula,
    )
)

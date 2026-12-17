"""mechanical/V-6301 — wind velocity pressure by ASCE 7-16 (chapter 26)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6301"

ASCE7 = Source(
    title="ASCE/SEI 7-16 Minimum Design Loads and Associated Criteria for Buildings and Other Structures, "
    "26.9 to 26.10 (ground elevation factor, exposure coefficient, velocity pressure)",
    license_status="method_cited",
    note="q_z = 0.613·K_z·K_zt·K_d·K_e·V² (N/m², V in m/s); K_z = 2.01·(z/z_g)^(2/α) with z not below 4.6 m; "
    "α and z_g: 7.0 and 365.76 m (exposure B), 9.5 and 274.32 m (C), 11.5 and 213.36 m (D); "
    "K_e = exp(−0.000119·z_e) with the ground elevation z_e in metres. The standard was not read; the formulas, "
    "constants and a worked example (52 m/s, exposure C, 110 m elevation: K_z = 0.865 at 5 m, q = 1202.87 Pa) "
    "were taken from a public worked example by SkyCiv, reproduced in the verification cases.",
)

EXPOSURES = {"B": (7.0, 365.76), "C": (9.5, 274.32), "D": (11.5, 213.36)}
Z_MIN = 4.6


def exposure_coefficient(height: float, exposure: str) -> float:
    alpha, gradient = EXPOSURES[exposure]
    return 2.01 * (max(height, Z_MIN) / gradient) ** (2.0 / alpha)


def _formula(v, ctx):
    k_z = exposure_coefficient(v["height"], v["exposure"])
    k_e = math.exp(-0.000119 * v["ground_elevation"])
    if v["height"] > EXPOSURES[v["exposure"]][1]:
        ctx.warn("above_gradient_height", "The height is above the gradient height z_g of the exposure category.")
    q = 0.613 * k_z * v["topographic_factor"] * v["directionality_factor"] * k_e * v["wind_speed"] ** 2
    return {"velocity_pressure": q, "exposure_coefficient": k_z, "elevation_factor": k_e}


register(
    Calculation(
        id=CALC_ID,
        name="Wind velocity pressure (ASCE 7-16)",
        version="1.0.0",
        summary=(
            "Velocity pressure q_z at a height above ground by ASCE 7-16, from the basic wind speed, the "
            "exposure category, the topographic and directionality factors and the ground elevation."
        ),
        keywords=(
            "ASCE 7 wind",
            "velocity pressure",
            "exposure coefficient Kz",
            "basic wind speed",
            "exposure category",
            "ASCE 7 风载",
            "速度压",
            "风压高度系数",
            "基本风速",
        ),
        inputs=(
            Param(
                "wind_speed",
                "Basic wind speed V (3-second gust at 10 m in exposure C, for the risk category).",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height above ground.", unit="m", symbol="z", hard_min=0.0),
            Param("exposure", "Exposure category.", kind="choice", choices=tuple(EXPOSURES)),
            Param(
                "directionality_factor",
                "Wind directionality factor K_d from the standard's table for the type of structure.",
                unit="1",
                symbol="K_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "topographic_factor",
                "Topographic factor K_zt.",
                unit="1",
                symbol="K_zt",
                default=1.0,
                default_reason="flat terrain without hills, ridges or escarpments",
                hard_min=1.0,
            ),
            Param(
                "ground_elevation",
                "Ground elevation above sea level.",
                unit="m",
                symbol="z_e",
                default=0.0,
                default_reason="sea level, K_e = 1, which the standard permits for all elevations",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("velocity_pressure", "Velocity pressure at the height.", "Pa", "q_z"),
            Output("exposure_coefficient", "Velocity pressure exposure coefficient.", "1", "K_z", intermediate=True),
            Output("elevation_factor", "Ground elevation factor.", "1", "K_e", intermediate=True),
        ),
        formulas=(
            "q_z = 0.613·K_z·K_zt·K_d·K_e·V²",
            "K_z = 2.01·(max(z, 4.6 m)/z_g)^(2/α)",
            "K_e = exp(−0.000119·z_e)",
        ),
        assumptions=("The exposure category applies in the wind direction considered.",),
        limitations=(
            "Gust effect factor, force coefficients and the resulting forces on vessels and stacks are not "
            "included; mechanical/V-6304 sums section forces from a given pressure.",
            "The directionality factor has no default because it depends on the type of structure.",
        ),
        sources=(ASCE7,),
        related=("mechanical/V-6304", "mechanical/V-6306", "mechanical/V-6308", "mechanical/V-6011"),
        formula=_formula,
    )
)

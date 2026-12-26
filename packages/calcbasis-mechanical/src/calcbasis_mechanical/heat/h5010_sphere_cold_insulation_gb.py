"""mechanical/H-5010 — cold insulation of spheres to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error
from ._gb50264 import AIR, CORRECTION_COLD, DEW, HUMIDITY, LAMBDA, MEDIUM, SURFACE_FIXED, dew, gb50264, rounded

CALC_ID = "mechanical/H-5010"


SPHERE = gb50264(
    "Clauses 5.3.15, 5.4.3, 5.5.3, 5.9.1 and 5.9.4",
    "Read for the equation of the thickness on a sphere and for its whole cold loss. The code does not name K in the "
    "clause for spheres; clause 5.3.1 asks for it in all thicknesses of cold insulation except the economic one, so it is "
    "applied here.",
)


def _formula(v, ctx):
    inner, air, cold = v["sphere_diameter"], v["ambient_temperature"], v["medium_temperature"]
    dewy = dew(CALC_ID, v)
    wanted = dewy + v["dew_margin"]
    if wanted >= air:
        raise scope_error(
            CALC_ID,
            "the air is almost saturated.",
            "No thickness keeps the surface dry: dry the air or heat the jacket.",
        )
    if cold >= wanted:
        raise scope_error(CALC_ID, "the medium is not colder than the dew point.", "Nothing can condense.")
    k, surface = v["conductivity"], v["surface_coefficient"]
    length = k / surface * (wanted - cold) / (air - wanted)
    basic = 2.0 * length / (1.0 + math.sqrt(1.0 + 8.0 * length / inner))
    thickness = v["correction"] * basic * 1000.0
    chosen = rounded(thickness)
    outer = inner + 2.0 * chosen / 1000.0
    flux = (cold - air) / (outer * chosen / 1000.0 / (inner * k) + 1.0 / surface)
    return {
        "used_dew_point": dewy,
        "design_surface": wanted,
        "basic_thickness": basic * 1000.0,
        "thickness": thickness,
        "rounded_thickness": chosen,
        "heat_flux": flux,
        "surface_temperature": air + flux / surface,
        "total_loss": math.pi * outer**2 * flux / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of cold insulation on spherical vessels (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of cold insulation on a sphere for a given surface temperature, 0.3 K above the dew point, "
            "with the correction K, and the whole cold loss of the sphere, after GB 50264-2013."
        ),
        keywords=(
            "GB 50264 spherical tank cold insulation",
            "sphere insulation thickness",
            "LNG ethylene sphere insulation",
            "球形容器保冷厚度",
            "球罐保冷厚度",
            "球罐冷损失",
            "球形储罐绝热",
            "GB 50264 5.3.15",
            "乙烯球罐保冷",
        ),
        inputs=(
            positive("sphere_diameter", "Outer diameter of the sphere under the insulation.", "m", "D_0"),
            MEDIUM,
            AIR,
            DEW,
            HUMIDITY,
            LAMBDA,
            SURFACE_FIXED,
            CORRECTION_COLD,
            Param(
                "dew_margin",
                "Margin of the surface above the dew point.",
                unit="delta_degC",
                symbol="ΔT_d",
                hard_min=0.0,
                hard_max=10.0,
                default=0.3,
                default_reason="clause 5.9.1",
            ),
        ),
        outputs=(
            Output("used_dew_point", "Dew point of the air.", "degC", "T_dw"),
            Output("design_surface", "Temperature of the surface for which the thickness holds.", "degC", "T_sd"),
            Output("basic_thickness", "Thickness from the equation, before K.", "mm", "δ_0"),
            Output("thickness", "Thickness needed, with K.", "mm", "δ"),
            Output("rounded_thickness", "Next step of 10 mm.", "mm", "δ_r"),
            Output(
                "heat_flux",
                "Heat flow per outer area with the rounded thickness; negative when heat flows in.",
                "W/m**2",
                "Q",
            ),
            Output(
                "total_loss",
                "Heat flow of the whole sphere with the rounded thickness; negative when heat flows in.",
                "kW",
                "Q_1",
            ),
            Output(
                "surface_temperature", "Temperature of the outer surface with the rounded thickness.", "degC", "T_s"
            ),
        ),
        formulas=(
            "T_sd = T_d + ΔT_d",
            "D_1/D_0·δ_0 = λ/α_s·(T_0 − T_sd)/(T_sd − T_a), δ_0 = (D_1 − D_0)/2",
            "δ = K·δ_0, δ_r = 10 mm·⌈δ/10 mm⌉",
            "Q = (T_0 − T_a)/[D_1·δ_r/(D_0·λ) + 1/α_s], D_1 = D_0 + 2·δ_r",
            "T_s = T_a + Q/α_s, Q_1 = π·D_1²·α_s·(T_s − T_a)",
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            (
                "The air is still and the surface coefficient is the fixed one of the code, on the safe side for a "
                "surface in wind."
            ),
            "Heat flows through the shell of insulation evenly on all sides.",
        ),
        limitations=(
            "The legs, the skirt, nozzles and stairs lead extra heat to the sphere: see mechanical/H-5205.",
            (
                "For stored liquids that boil the total loss sets the boil-off; the code leaves its limit to the "
                "process."
            ),
            "Rain, spray and steam wet the surface whatever its temperature.",
            (
                "Relative humidity above 90 % asks for thicknesses that are often not practical: check the climate "
                "data first."
            ),
        ),
        sources=(SPHERE,),
        related=(
            "mechanical/H-5005",
            "mechanical/H-5011",
            "mechanical/H-1003",
            "mechanical/H-5205",
        ),
        formula=_formula,
    )
)

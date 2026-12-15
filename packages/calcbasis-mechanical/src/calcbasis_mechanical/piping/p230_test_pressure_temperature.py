"""mechanical/P-230 — pressure change of a liquid-filled test section caused by a temperature change."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p231_fill_pressurizing_volume import (
    BULK_MODULUS,
    ELASTIC_MODULUS,
    POISSON,
    RESTRAINT,
    THERMAL_FACTORS,
    WALL_THICKNESS,
    compliance,
    warn_thick,
)
from .p304_darcy_weisbach import DIAMETER

CALC_ID = "mechanical/P-230"

TEST_CORRECTION = Source(
    title="Temperature correction of a hydrostatic test: liquid expansion against liquid compressibility and pipe elasticity",
    license_status="own_derivation",
    note="The same volume balance as mechanical/P-232, applied with a signed temperature change: "
    "Δp_T = (β − k_α·α)·ΔT/(1/K + c·d/(E·e)). A measured pressure change that differs from Δp_T by Δp_x "
    "corresponds to a change of contained liquid volume of ΔV = −V·Δp_x·(1/K + c·d/(E·e)). Relations of this "
    "form are given in pipeline pressure test practice documents, which were not consulted.",
)


def _formula(v, ctx):
    liquid, wall, _ = compliance(v)
    warn_thick(v, ctx)
    k_alpha = THERMAL_FACTORS[v["restraint"]](v["poisson_ratio"])
    net = v["liquid_expansion_coefficient"] - k_alpha * v["pipe_expansion_coefficient"]
    rate = net / (liquid + wall)  # Pa/K
    expected = rate * v["temperature_change"]
    out = {"expected_pressure_change": expected / 1e3, "pressure_change_per_kelvin": rate / 1e3}
    observed = v["observed_pressure_change"]
    if observed is None:
        if v["section_volume"] is not None:
            raise CalcError(
                "missing_input",
                "The section volume is only used together with an observed pressure change.",
                hint="Give observed_pressure_change, or leave section_volume out.",
            )
        return out
    unexplained = observed * 1e3 - expected
    out["unexplained_pressure_change"] = unexplained / 1e3
    band = abs(rate) * v["temperature_uncertainty"]
    out["temperature_uncertainty_band"] = band / 1e3
    if v["section_volume"] is not None:
        out["equivalent_volume_loss"] = -v["section_volume"] * unexplained * (liquid + wall) * 1e3
    if abs(unexplained) > band:
        if unexplained < 0.0:
            ctx.warn(
                "unexplained_pressure_loss",
                f"The pressure fell {-unexplained / 1e3:.0f} kPa more than the temperature change explains, "
                f"which is outside the ±{band / 1e3:.0f} kPa that the temperature uncertainty allows. Look for "
                "a leak, or for trapped air going into solution, before accepting the test.",
            )
        else:
            ctx.warn(
                "unexplained_pressure_gain",
                f"The pressure is {unexplained / 1e3:.0f} kPa higher than the temperature change explains. "
                "Check the temperature measurement, the expansion coefficient used and whether the fill "
                "water had reached ground or ambient temperature.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Test pressure change with temperature",
        version="1.0.0",
        summary=(
            "Pressure change of a liquid-filled, closed test section when its temperature changes during the "
            "hold period, Δp_T = (β − k_α·α)·ΔT/(1/K + c·d/(E·e)). Compares it with the pressure change "
            "observed and expresses the part that temperature does not explain as an equivalent volume of "
            "liquid lost."
        ),
        keywords=(
            "hydrotest temperature correction",
            "pressure test temperature effect",
            "pressure drop during hold period",
            "leak or temperature hydrotest",
            "test pressure change per degree",
            "试压温度修正",
            "稳压期压降",
            "水压试验温度变化",
        ),
        inputs=(
            DIAMETER,
            WALL_THICKNESS,
            Param(
                "temperature_change",
                "Change of the mean temperature of the liquid and pipe over the period, positive for warming.",
                unit="K",
                symbol="ΔT",
                hard_min=-50.0,
                hard_max=50.0,
            ),
            Param(
                "liquid_expansion_coefficient",
                "Volumetric thermal expansion coefficient of the test liquid at test temperature and "
                "pressure. For water it varies strongly: about 0.9e-4 1/K at 10 °C, 2.1e-4 at 20 °C, 3.0e-4 at "
                "30 °C, and zero near 4 °C. No default.",
                unit="1/K",
                symbol="β",
                hard_min=-1.0e-4,
                hard_max=3.0e-3,
            ),
            Param(
                "pipe_expansion_coefficient",
                "Linear thermal expansion coefficient of the pipe material: about 1.2e-5 1/K for carbon steel, "
                "1.7e-5 for austenitic stainless steel (mechanical/P-111). No default.",
                unit="1/K",
                symbol="α",
                hard_min=0.0,
            ),
            BULK_MODULUS,
            ELASTIC_MODULUS,
            RESTRAINT,
            POISSON,
            Param(
                "observed_pressure_change",
                "Pressure change measured over the period, negative for a fall. Optional.",
                unit="kPa",
                symbol="Δp_obs",
                required=False,
            ),
            Param(
                "section_volume",
                "Liquid volume of the test section (mechanical/P-231), to express the unexplained pressure "
                "change as a volume. Optional.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_uncertainty",
                "Uncertainty of the mean temperature change, used to judge whether the unexplained part is "
                "significant.",
                unit="K",
                symbol="u_T",
                default=0.5,
                default_reason="a few surface or ground probes on a long section rarely fix the mean liquid "
                "temperature change more closely; use the real figure for the instruments and section",
                hard_min=0.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("expected_pressure_change", "Pressure change caused by the temperature change.", "kPa", "Δp_T"),
            Output("pressure_change_per_kelvin", "Pressure change per kelvin.", "kPa/K", "dp/dT"),
            Output(
                "unexplained_pressure_change",
                "Observed change minus the change caused by temperature.",
                "kPa",
                "Δp_x",
            ),
            Output(
                "equivalent_volume_loss",
                "Liquid volume whose loss would give the unexplained change; negative for a gain.",
                "L",
                "ΔV_x",
            ),
            Output(
                "temperature_uncertainty_band",
                "Pressure change equal to the temperature uncertainty.",
                "kPa",
                "u_p",
                intermediate=True,
            ),
        ),
        formulas=(
            "Δp_T = (β − k_α·α)·ΔT/(1/K + c·d/(E·e))",
            "Δp_x = Δp_obs − Δp_T",
            "ΔV_x = −V·Δp_x·(1/K + c·d/(E·e))",
            "u_p = |dp/dT|·u_T",
        ),
        assumptions=(
            "The section is completely full of liquid, closed, and at one mean temperature.",
            "Elastic thin-walled pipe; liquid properties constant over the small changes involved.",
            "k_α = 3 for a pipe free to expand, 2·(1 + ν) for an axially restrained pipe; c as in mechanical/P-231.",
        ),
        limitations=(
            "Trapped air makes the section far more compliant and invalidates the result; check the air "
            "content from the pressurizing volume (mechanical/P-231).",
            "The expansion coefficient of water changes several-fold between 5 and 30 °C and also with "
            "pressure; a value for the wrong temperature is the commonest source of error.",
            "Buried or submerged lines take many hours to days to reach the surrounding temperature; "
            "the mean liquid temperature is then hard to measure.",
            "The acceptance criterion for a test comes from the governing code or specification, not from "
            "this calculation.",
        ),
        sources=(TEST_CORRECTION,),
        related=("mechanical/P-232", "mechanical/P-231", "mechanical/P-227"),
        formula=_formula,
    )
)

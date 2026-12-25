"""mechanical/H-1010 — resistance and conductivity from measured heat flux."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FOURIER, fraction, positive, scope_error, temperature

CALC_ID = "mechanical/H-1010"


def _formula(v, ctx):
    rows = v["readings"]

    def resistance(part):
        flux = sum(r["heat_flux"] for r in part) / len(part)
        difference = sum(r["warm_surface"] - r["cold_surface"] for r in part) / len(part)
        return flux, difference

    flux, difference = resistance(rows)
    if flux * difference <= 0.0:
        raise scope_error(
            CALC_ID,
            "the mean heat flux and the mean temperature difference have opposite signs or are zero.",
            "Check the direction of the sensor and which surface is the warm one.",
        )
    r = difference / flux
    u_r = math.sqrt(v["flux_uncertainty"] ** 2 + 2.0 * (v["temperature_uncertainty"] / difference) ** 2)
    out = {"mean_flux": flux, "mean_difference": difference, "resistance": r, "resistance_uncertainty": u_r}
    if v["thickness"] is not None:
        out["conductivity"] = v["thickness"] / 1000.0 / r
        out["conductivity_uncertainty"] = math.hypot(u_r, v["thickness_uncertainty"])
    if v["surface_resistances"] is not None:
        out["transmittance"] = 1.0 / (r + v["surface_resistances"])
    if len(rows) >= 3:
        early_flux, early_difference = resistance(rows[: 2 * len(rows) // 3])
        if early_flux * early_difference > 0.0:
            out["early_resistance"] = early_difference / early_flux
            out["drift"] = r / out["early_resistance"] - 1.0
            if abs(out["drift"]) > 0.05:
                ctx.warn("not_settled", "The last third of the readings moves the resistance by more than 5 %.")
    if abs(difference) < 5.0:
        ctx.warn("small_difference", "The mean temperature difference is below 5 K, so sensor errors weigh heavily.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal resistance and conductivity from heat flux measurements",
        version="1.0.0",
        summary=(
            "Resistance, conductivity and transmittance of a sample or a wall from readings of heat flux and both "
            "surface temperatures, by the average method, with the scatter of the readings and the uncertainty of "
            "the sensors."
        ),
        keywords=(
            "heat flow meter conductivity",
            "measured R-value",
            "in-situ U-value average method",
            "guarded hot plate evaluation",
            "heat flux sensor wall resistance",
            "热流计法",
            "实测热阻",
            "导热系数测量",
            "现场检测传热系数",
            "防护热板法",
        ),
        inputs=(
            Param(
                "readings",
                "Readings of the heat flux from the warm to the cold side and of both surfaces, at even intervals.",
                kind="table",
                fields=(
                    Param("heat_flux", "Heat flux through the sample.", unit="W/m**2", symbol="q_j"),
                    temperature("warm_surface", "Temperature of the warm surface.", "t_1j"),
                    temperature("cold_surface", "Temperature of the cold surface.", "t_2j"),
                ),
                min_rows=1,
                max_rows=200,
            ),
            positive("thickness", "Thickness of the sample, for its conductivity.", "mm", "d", required=False),
            Param(
                "surface_resistances",
                "Sum of the two surface resistances to use for the transmittance, for a wall.",
                unit="m**2*K/W",
                symbol="R_s",
                hard_min=0.0,
                required=False,
            ),
            fraction(
                "flux_uncertainty",
                "Relative uncertainty of the heat flux.",
                "u_q",
                default=0.0,
                default_reason="no allowance for the sensors",
            ),
            Param(
                "temperature_uncertainty",
                "Uncertainty of one surface temperature.",
                unit="delta_degC",
                symbol="u_t",
                hard_min=0.0,
                default=0.0,
                default_reason="no allowance for the sensors",
            ),
            fraction(
                "thickness_uncertainty",
                "Relative uncertainty of the thickness.",
                "u_d",
                default=0.0,
                default_reason="no allowance for the thickness",
            ),
        ),
        outputs=(
            Output("mean_flux", "Mean heat flux.", "W/m**2", "q_A"),
            Output("mean_difference", "Mean difference of the surface temperatures.", "delta_degC", "Δt"),
            Output("resistance", "Thermal resistance between the surfaces.", "m**2*K/W", "R"),
            Output("conductivity", "Thermal conductivity of the sample.", "W/(m*K)", "k"),
            Output("transmittance", "Transmittance with the surface resistances given.", "W/(m**2*K)", "U"),
            Output("early_resistance", "Resistance from the first two thirds of the readings.", "m**2*K/W", "R_e"),
            Output("drift", "Change of the resistance over the last third of the readings.", "1", "x_e"),
            Output("resistance_uncertainty", "Relative uncertainty of the resistance from the sensors.", "1", "u_R"),
            Output("conductivity_uncertainty", "Relative uncertainty of the conductivity.", "1", "u_k"),
        ),
        formulas=(
            "q_A = Σ q_j/n, Δt = Σ (t_1j − t_2j)/n",
            "R = Δt/q_A, k = d/R, U = 1/(R + R_s)",
            "R_e: R from the first two thirds of the readings, x_e = R/R_e − 1",
            "u_R = √(u_q² + 2·(u_t/Δt)²), u_k = √(u_R² + u_d²)",
        ),
        assumptions=(
            "Heat flows straight through the sample.",
            (
                "The heat stored in the sample at the end is the same as at the start, or small beside the heat that "
                "passed."
            ),
        ),
        limitations=(
            "Readings on a wall outdoors have to cover whole days, with a steady indoor temperature.",
            "The uncertainties of the sensors are taken as independent; heat lost at the edges is not covered.",
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)

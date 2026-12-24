"""mechanical/Q-6004 — fan pressure and power at altitude and temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ATMOSPHERIC_PRESSURE,
    IDEAL_GAS,
    KELVIN,
    PSYCHROLIB,
    R_GAS,
    SIMILARITY,
    altitude_input,
    scope_error,
    site_pressure,
)

CALC_ID = "mechanical/Q-6004"


def _formula(v, ctx):
    site = site_pressure(CALC_ID, v, ctx)
    absolute = site + v["inlet_gauge_pressure"] / 1000.0
    if absolute <= 0.0:
        raise scope_error(CALC_ID, "the pressure at the inlet is below vacuum.", "Check the gauge pressure.")
    kelvin = v["gas_temperature"] + KELVIN
    rho = absolute * v["molar_mass"] / (R_GAS * kelvin)
    ratio = rho / v["catalogue_density"]
    out = {
        "catalogue_pressure": v["needed_pressure"] / ratio,
        "density": rho,
        "density_ratio": ratio,
        "site_pressure": site,
    }
    if v["catalogue_power"] is not None:
        out["power"] = v["catalogue_power"] * ratio
    if v["start_temperature"] is not None:
        cold = kelvin / (v["start_temperature"] + KELVIN)
        out["cold_density"] = rho * cold
        out["cold_pressure"] = v["needed_pressure"] * cold
        if "power" in out:
            out["cold_power"] = out["power"] * cold
        if cold > 1.2:
            ctx.warn(
                "cold_start",
                f"Cold gas needs {cold:.3g} times the power. Size the motor for it, or start with a closed damper or "
                "at reduced speed.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fan pressure and power at altitude and temperature",
        version="1.0.0",
        summary="Density of the air at the fan from altitude, temperature and duct pressure, the pressure to look up in a catalogue for standard air, and the shaft power hot and at a cold start.",
        keywords=(
            "fan altitude correction",
            "fan temperature correction",
            "air density fan",
            "hot gas fan cold start",
            "catalogue fan pressure",
            "风机海拔修正",
            "风机温度修正",
            "冷态起动",
            "引风机选型",
            "标准空气",
        ),
        inputs=(
            Param(
                "needed_pressure",
                "Pressure that the fan must give in the real gas.",
                unit="Pa",
                symbol="p_F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gas_temperature",
                "Temperature of the gas at the fan inlet.",
                unit="degC",
                symbol="t",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            altitude_input("Altitude of the site, to estimate the atmospheric pressure."),
            ATMOSPHERIC_PRESSURE,
            Param(
                "inlet_gauge_pressure",
                "Static gauge pressure at the fan inlet, negative under suction.",
                unit="Pa",
                symbol="p_g",
                required=False,
                default=0.0,
                default_reason="fan near atmospheric pressure",
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas.",
                unit="g/mol",
                symbol="M",
                required=False,
                default=28.9647,
                default_reason="dry air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "catalogue_density",
                "Density for which the catalogue holds.",
                unit="kg/m**3",
                symbol="ρ_0",
                required=False,
                default=1.2,
                default_reason="common standard air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "catalogue_power",
                "Shaft power read in the catalogue at the pressure to look up.",
                unit="kW",
                symbol="P_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Lowest temperature of the gas at a start.",
                unit="degC",
                symbol="t_c",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "catalogue_pressure", "Pressure to look up for standard air at the same flow and speed.", "Pa", "p_0"
            ),
            Output("density", "Density of the gas at the fan.", "kg/m**3", "ρ"),
            Output("density_ratio", "Density over that of the catalogue.", "1", "r_ρ"),
            Output("site_pressure", "Atmospheric pressure used.", "kPa", "p_s"),
            Output("power", "Shaft power in operation.", "kW", "P"),
            Output("cold_density", "Density at the start.", "kg/m**3", "ρ_c"),
            Output("cold_power", "Shaft power at the start with the same damper setting.", "kW", "P_c"),
            Output("cold_pressure", "Pressure of the fan at the start.", "Pa", "p_c"),
        ),
        formulas=(
            "p_s = p_a or 101.325·(1 − 2.25577·10⁻⁵·Z)^5.2559",
            "ρ = (p_s + p_g)·M/(8.314463·(t + 273.15))",
            "p_0 = p_F·ρ_0/ρ, r_ρ = ρ/ρ_0",
            "P = P_0·ρ/ρ_0",
            "ρ_c = ρ·(t + 273.15)/(t_c + 273.15), P_c = P·ρ_c/ρ, p_c = p_F·ρ_c/ρ",
        ),
        assumptions=(
            "Ideal gas.",
            "At the same speed and damper setting a fan moves the same volume at any density.",
        ),
        limitations=(
            "Humidity lowers the density by up to about 1 to 3 % in warm air; give the molar mass of the humid gas when it counts.",
            "The strength of the impeller at temperature must be checked by the maker.",
        ),
        sources=(
            SIMILARITY,
            IDEAL_GAS,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/Q-6001",
            "mechanical/Q-6011",
            "mechanical/D-1001",
        ),
        formula=_formula,
    )
)

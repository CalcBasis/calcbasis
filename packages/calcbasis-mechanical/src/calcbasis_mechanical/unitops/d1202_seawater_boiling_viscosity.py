"""mechanical/D-1202 — viscosity and boiling point rise of seawater."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    IF97,
    WATERTAP_SEAWATER,
    bisect,
    boiling_temperature,
    one_of,
    scope_error,
    vapor_pressure,
)
from .d1201_seawater_properties import conductivity, density, lowering, specific_heat

CALC_ID = "mechanical/D-1202"


def viscosity(t: float, s: float) -> float:
    """mPa·s at t in °C and salinity s in kg/kg."""
    water = 4.2844e-5 + 1.0 / (0.157 * (t + 64.993) ** 2 - 91.296)
    a = 1.541 + 1.998e-2 * t - 9.52e-5 * t**2
    b = 7.974 - 7.561e-2 * t + 4.724e-4 * t**2
    return 1000.0 * water * (1.0 + a * s + b * s**2)


def boiling_rise(t: float, s: float) -> float:
    a = 17.95 + 2.823e-1 * t - 4.584e-4 * t**2
    b = 6.56 + 5.267e-2 * t + 1.536e-4 * t**2
    return a * s**2 + b * s


def osmotic_pressure(t: float, s: float) -> float:
    """MPa."""
    phi = 8.9453e-1 + 4.1561e-4 * t - 4.6262e-6 * t**2 + 2.2211e-11 * t**4
    phi += s * (-1.1445e-1 - 1.4783e-3 * t - 1.3526e-8 * t**3)
    phi += s**2 * (7.0132 + 5.696e-2 * t - 2.8624e-4 * t**2)
    molality = s / (1.0 - s) / 0.0314038218  # mol of sea salt per kg of water
    return phi * molality * density(t, 0.0) * 8.314463 * (t + 273.15) / 1e6


def _formula(v, ctx):
    s = v["salinity"]
    if one_of(CALC_ID, v, ("temperature", "boiling_pressure")) == "boiling_pressure":
        pure = boiling_temperature(CALC_ID, v["boiling_pressure"])
        if pure > 180.0:
            raise scope_error(CALC_ID, "at this pressure seawater boils above 180 °C.", "The equations end there.")
        t = bisect(lambda x: x - boiling_rise(x, s) - pure, pure, pure + 20.0)
    else:
        t = v["temperature"]
    mu, rho = viscosity(t, s), density(t, s)
    rise = boiling_rise(t, s)
    return {
        "boiling_point_rise": rise,
        "seawater_temperature": t,
        "pure_water_temperature": t - rise,
        "viscosity": mu,
        "kinematic_viscosity": 1000.0 * mu / rho,
        "prandtl_number": specific_heat(t, s) * mu / 1000.0 / conductivity(t, s),
        "osmotic_pressure": osmotic_pressure(t, s),
        "vapor_pressure": vapor_pressure(t) * lowering(s),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity and boiling point rise of seawater",
        version="1.0.0",
        summary=(
            "Dynamic and kinematic viscosity, boiling point rise, osmotic pressure and Prandtl number of seawater "
            "and its brine, at a temperature or at the pressure where it boils."
        ),
        keywords=(
            "seawater viscosity",
            "boiling point elevation of seawater",
            "boiling point rise",
            "osmotic pressure of seawater",
            "Prandtl number of seawater",
            "brine",
            "desalination",
            "海水粘度",
            "海水沸点升高",
            "海水渗透压",
            "海水普朗特数",
            "浓盐水沸点",
        ),
        inputs=(
            Param(
                "salinity",
                "Salt over the mass of the water with its salt, for instance 0.035 or 35 g/kg.",
                symbol="S",
                hard_min=0.0,
                hard_max=0.12,
            ),
            Param(
                "temperature",
                "Temperature of the seawater. Give this or the pressure.",
                unit="degC",
                symbol="t",
                hard_min=0.01,
                hard_max=180.0,
                required=False,
            ),
            Param(
                "boiling_pressure",
                "Absolute pressure at which the seawater boils.",
                unit="kPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("boiling_point_rise", "Boiling point rise.", "delta_degC", "Δt_b"),
            Output(
                "seawater_temperature",
                "Temperature of the seawater, at which it boils if a pressure is given.",
                "degC",
                "t_1",
            ),
            Output(
                "pure_water_temperature", "Temperature at which pure water has the same vapour pressure.", "degC", "t_s"
            ),
            Output("viscosity", "Dynamic viscosity.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Kinematic viscosity.", "mm**2/s", "ν"),
            Output("prandtl_number", "Prandtl number.", "1", "Pr"),
            Output("osmotic_pressure", "Osmotic pressure.", "MPa", "π_o"),
            Output("vapor_pressure", "Vapour pressure.", "kPa", "p_v"),
        ),
        formulas=(
            "μ = μ_w·(1 + A·S + B·S²), μ_w = 1000·{4.2844·10⁻⁵ + [0.157·(t + 64.993)² − 91.296]⁻¹}",
            "A = 1.541 + 1.998·10⁻²·t − 9.52·10⁻⁵·t², B = 7.974 − 7.561·10⁻²·t + 4.724·10⁻⁴·t²",
            "Δt_b = (17.95 + 0.2823·t − 4.584·10⁻⁴·t²)·S² + (6.56 + 5.267·10⁻²·t + 1.536·10⁻⁴·t²)·S",
            "t_s = t − Δt_b, or t = t_s(p) + Δt_b",
            "ν = 1000·μ/ρ, Pr = c_p·μ/(1000·λ)",
            "π_o = φ(t, S)·S/[(1 − S)·M_s]·ρ_w·R·T/10⁶ (equation 49 of the paper for φ), p_v from mechanical/D-1201",
        ),
        assumptions=(("The salt has the composition of standard seawater with a mean molar mass of 31.4 g/mol."),),
        limitations=(
            ("Not for solutions of one salt; see mechanical/D-1206 for sodium chloride."),
            ("The static head in an evaporator raises the boiling temperature further; see mechanical/D-1205."),
        ),
        sources=(
            WATERTAP_SEAWATER,
            IF97,
        ),
        related=(
            "mechanical/D-1201",
            "mechanical/D-1204",
            "mechanical/D-1205",
            "mechanical/D-2202",
        ),
        formula=_formula,
    )
)

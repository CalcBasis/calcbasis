"""mechanical/D-1201 — density, specific heat, conductivity, enthalpy and vapour pressure of seawater."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PSYCHROLIB, WATERTAP_SEAWATER, vapor_pressure

CALC_ID = "mechanical/D-1201"


def density(t: float, s: float) -> float:
    """kg/m³ at t in °C and salinity s in kg/kg."""
    water = 999.9 + 2.034e-2 * t - 6.162e-3 * t**2 + 2.261e-5 * t**3 - 4.657e-8 * t**4
    return water + s * (802.0 - 2.001 * t + 1.677e-2 * t**2 - 3.060e-5 * t**3 - 1.613e-5 * s * t**2)


def specific_heat(t: float, s: float) -> float:
    """J/(kg·K)."""
    k = (t + 273.15 - 0.00025 * 273.15) / (1.0 - 0.00025)  # temperature scale of 1968
    g = 1000.0 * s
    a = 5.328 - 9.76e-2 * g + 4.04e-4 * g**2
    b = -6.913e-3 + 7.351e-4 * g - 3.15e-6 * g**2
    c = 9.6e-6 - 1.927e-6 * g + 8.23e-9 * g**2
    d = 2.5e-9 + 1.666e-9 * g - 7.125e-12 * g**2
    return 1000.0 * (a + b * k + c * k**2 + d * k**3)


def conductivity(t: float, s: float) -> float:
    """W/(m·K)."""
    k = (t + 273.15 - 0.00025 * 273.15) / (1.0 - 0.00025)
    g = 1000.0 * s
    exponent = 0.434 * (2.3 - (343.5 + 0.037 * g) / k) * (1.0 - k / (647.0 + 0.03 * g)) ** (1.0 / 3.0)
    return 1e-3 * (240.0 + 0.0002 * g) * 10.0**exponent


def enthalpy(t: float, s: float) -> float:
    """kJ/kg above pure water at 0 °C, near atmospheric pressure."""
    water = 141.355 + 4202.07 * t - 0.535 * t**2 + 0.004 * t**3
    salt = -2.34825e4 + 3.15183e5 * s + 2.80269e6 * s**2 - 1.44606e7 * s**3 + 7.82607e3 * t - 4.41733e1 * t**2
    salt += 2.1394e-1 * t**3 - 1.99108e4 * s * t + 2.77846e4 * s**2 * t + 9.72801e1 * s * t**2
    return (water - s * salt) / 1000.0


def lowering(s: float) -> float:
    """Vapour pressure of seawater over that of pure water."""
    g = 1000.0 * s
    return math.exp(-4.5818e-4 * g - 2.0443e-6 * g**2)


def vapor_heat(t: float, s: float) -> float:
    """Latent heat in kJ/kg."""
    water = 2.501e6 - 2.369e3 * t + 2.678e-1 * t**2 - 8.103e-3 * t**3 - 2.079e-5 * t**4
    return water * (1.0 - s) / 1000.0


def _formula(v, ctx):
    t, s = v["temperature"], v["salinity"]
    rho = density(t, s)
    out = {
        "density": rho,
        "salt_concentration": rho * s,
        "specific_heat": specific_heat(t, s),
        "thermal_conductivity": conductivity(t, s),
        "vapor_pressure": vapor_pressure(t) * lowering(s),
        "latent_heat": vapor_heat(t, s),
    }
    if 10.0 <= t <= 120.0:
        out["enthalpy"] = enthalpy(t, s)
    else:
        ctx.warn("no_enthalpy", "The enthalpy is only fitted from 10 to 120 °C, so it is left out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Properties of seawater: density, specific heat, conductivity, enthalpy",
        version="1.0.0",
        summary=(
            "Density, specific heat, thermal conductivity, enthalpy, vapour pressure and latent heat of seawater "
            "and its brine from the temperature and the salinity."
        ),
        keywords=(
            "seawater properties",
            "density of seawater",
            "specific heat of seawater",
            "enthalpy of seawater",
            "brine properties",
            "desalination",
            "海水密度",
            "海水比热",
            "海水导热系数",
            "海水焓",
            "海水物性",
            "浓盐水",
        ),
        inputs=(
            Param(
                "temperature", "Temperature of the seawater.", unit="degC", symbol="t", hard_min=0.01, hard_max=180.0
            ),
            Param(
                "salinity",
                "Salt over the mass of the water with its salt, for instance 0.035 or 35 g/kg.",
                symbol="S",
                hard_min=0.0,
                hard_max=0.12,
            ),
        ),
        outputs=(
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("specific_heat", "Specific heat.", "J/(kg*K)", "c_p"),
            Output("thermal_conductivity", "Thermal conductivity.", "W/(m*K)", "λ"),
            Output("enthalpy", "Enthalpy above pure water at 0 °C, from 10 to 120 °C.", "kJ/kg", "h"),
            Output("vapor_pressure", "Vapour pressure.", "kPa", "p_v"),
            Output(
                "latent_heat", "Heat to evaporate water from the seawater, per kg of seawater boiled off.", "kJ/kg", "r"
            ),
            Output("salt_concentration", "Salt per volume.", "kg/m**3", "c"),
        ),
        formulas=(
            "ρ = 999.9 + 2.034·10⁻²·t − 6.162·10⁻³·t² + 2.261·10⁻⁵·t³ − 4.657·10⁻⁸·t⁴ + S·(802.0 − 2.001·t + 1.677·10⁻²·t² − 3.060·10⁻⁵·t³ − 1.613·10⁻⁵·S·t²)",
            "c_p = 1000·(A + B·T + C·T² + D·T³), T in K, A to D quadratic in S (equation 9 of the paper)",
            "log₁₀(1000·λ) = log₁₀(240 + 0.2·S) + 0.434·[2.3 − (343.5 + 37·S)/T]·[1 − T/(647 + 30·S)]^(1/3)",
            "h = h_w(t) − S·Δh(t, S) (equations 25 and 26 of the second paper)",
            "p_v = p_s(t)·exp(−0.45818·S − 2.0443·S²)",
            "r = (2501 − 2.369·t + 2.678·10⁻⁴·t² − 8.103·10⁻⁶·t³ − 2.079·10⁻⁸·t⁴)·(1 − S), c = ρ·S",
        ),
        assumptions=(
            (
                "The salt has the composition of standard seawater. Below 100 °C the pressure is near "
                "atmospheric, above it is the vapour pressure."
            ),
        ),
        limitations=(
            (
                "Not for lake brines or solutions of one salt, whose mix of ions is another; see "
                "mechanical/D-1206 for sodium chloride."
            ),
            (
                "The papers give deviations of about 0.1 % for the density and 0.3 % for the specific heat, and "
                "about 3 % for the conductivity."
            ),
            (
                "The pressure has little effect up to 12 MPa, except on the enthalpy, where about 1 kJ/kg per MPa "
                "has to be added."
            ),
        ),
        sources=(
            WATERTAP_SEAWATER,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1202",
            "mechanical/D-1206",
            "mechanical/D-2202",
        ),
        formula=_formula,
    )
)

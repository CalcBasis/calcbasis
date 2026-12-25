"""mechanical/H-3401 — viscosity and conductivity of water and steam."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p123_steam_properties import (
    B23,
    IF97,
    P_MAX,
    P_SAT_MAX,
    P_SAT_MIN,
    T_23,
    T_MAX,
    region1,
    region2,
    saturation_pressure,
    saturation_temperature,
)
from ._common import positive, scope_error, temperature

CALC_ID = "mechanical/H-3401"


VISCOSITY = Source(
    title="IAPWS R12-08, Release on the IAPWS Formulation 2008 for the Viscosity of Ordinary Water Substance",
    publisher="International Association for the Properties of Water and Steam",
    year=2008,
    license_status="method_cited",
    section="Equations 10 to 12, tables 1, 2 and 4, section 3",
    url="https://iapws.org/technical-guidance/release/viscosity.download",
    note="Read for the correlation without critical enhancement, as recommended for industrial use; the check values of "
    "table 4 are reproduced.",
)
CONDUCTIVITY = Source(
    title="IAPWS R15-11, Release on the IAPWS Formulation 2011 for the Thermal Conductivity of Ordinary Water Substance",
    publisher="International Association for the Properties of Water and Steam",
    year=2011,
    license_status="method_cited",
    section="Equations 15 to 25, tables 1 to 3 and 6 to 8",
    url="https://iapws.org/technical-guidance/release/ThCond.download",
    note="Read for the correlation in its industrial form with IAPWS-IF97; the check values of tables 7 and 8 are used "
    "as verification cases.",
)
T_STAR, RHO_STAR, P_STAR, GAS = 647.096, 322.0, 22.064, 461.51805
H_0 = (1.67752, 2.20462, 0.6366564, -0.241605)
H_1 = (
    (0, 0, 5.20094e-1),
    (1, 0, 8.50895e-2),
    (2, 0, -1.08374),
    (3, 0, -2.89555e-1),
    (0, 1, 2.22531e-1),
    (1, 1, 9.99115e-1),
    (2, 1, 1.88797),
    (3, 1, 1.26613),
    (5, 1, 1.20573e-1),
    (0, 2, -2.81378e-1),
    (1, 2, -9.06851e-1),
    (2, 2, -7.72479e-1),
    (3, 2, -4.89837e-1),
    (4, 2, -2.57040e-1),
    (0, 3, 1.61913e-1),
    (1, 3, 2.57399e-1),
    (0, 4, -3.25372e-2),
    (3, 4, 6.98452e-2),
    (4, 5, 8.72102e-3),
    (3, 6, -4.35673e-3),
    (5, 6, -5.93264e-4),
)
L_0 = (2.443221e-3, 1.323095e-2, 6.770357e-3, -3.454586e-3, 4.096266e-4)
L_1 = (
    (1.60397357, -0.646013523, 0.111443906, 0.102997357, -0.0504123634, 0.00609859258),
    (2.33771842, -2.78843778, 1.53616167, -0.463045512, 0.0832827019, -0.00719201245),
    (2.19650529, -4.54580785, 3.55777244, -1.40944978, 0.275418278, -0.0205938816),
    (-1.21051378, 1.60812989, -0.621178141, 0.0716373224, 0.0, 0.0),
    (-2.7203370, 4.57586331, -3.18369245, 1.1168348, -0.19268305, 0.012913842),
)
RANGES = (0.310559006, 0.776397516, 1.242236025, 1.863354037)
ZETA_R = (
    (6.53786807199516, -5.61149954923348, 3.39624167361325, -2.27492629730878, 10.2631854662709, 1.97815050331519),
    (6.52717759281799, -6.30816983387575, 8.08379285492595, -9.82240510197603, 12.1358413791395, -5.54349664571295),
    (5.35500529896124, -3.96415689925446, 8.91990208918795, -12.0338729505790, 9.19494865194302, -2.16866274479712),
    (1.55225959906681, 0.464621290821181, 8.93237374861479, -11.0321960061126, 6.16780999933360, -0.965458722086812),
    (1.11999926419994, 0.595748562571649, 9.88952565078920, -10.3255051147040, 4.66861294457414, -0.503243546373828),
)


def viscosity(temp: float, density: float) -> float:
    """Dynamic viscosity in µPa·s from K and kg/m³."""
    tau, delta = temp / T_STAR, density / RHO_STAR
    thin = 100.0 * math.sqrt(tau) / sum(h / tau**i for i, h in enumerate(H_0))
    return thin * math.exp(delta * sum(h * (1.0 / tau - 1.0) ** i * (delta - 1.0) ** j for i, j, h in H_1))


def conductivity(temp: float, density: float, cp: float, cv: float, slope: float) -> float:
    """Thermal conductivity in mW/(m·K); cp and cv in J/(kg·K), slope (∂ρ/∂p)_T in kg/(m³·MPa)."""
    tau, delta = temp / T_STAR, density / RHO_STAR
    thin = math.sqrt(tau) / sum(x / tau**i for i, x in enumerate(L_0))
    dense = math.exp(
        delta
        * sum(
            (1.0 / tau - 1.0) ** i * sum(x * (delta - 1.0) ** j for j, x in enumerate(row)) for i, row in enumerate(L_1)
        )
    )
    row = ZETA_R[sum(delta > limit for limit in RANGES)]
    reference = 1.0 / sum(a * delta**i for i, a in enumerate(row))
    excess = delta * (slope * P_STAR / RHO_STAR - reference * 1.5 / tau)
    extra = 0.0
    if excess > 0.0:
        y = 0.13 * (excess / 0.06) ** (0.630 / 1.239) / 0.40
        if y >= 1.2e-7:
            ratio = cv / cp
            z = (1.0 - ratio) * math.atan(y) + ratio * y + math.expm1(-1.0 / (1.0 / y + y * y / (3.0 * delta**2)))
            extra = 177.8514 * delta * cp / GAS * tau / viscosity(temp, density) * 2.0 / (math.pi * y) * z
    return thin * dense + extra


def _state(v) -> tuple[float, float, bool]:
    """Temperature in K, pressure in MPa, and whether it is liquid."""
    t, p = v["temperature"], v["pressure"]
    if v["state"] == "single_phase":
        if t is None or p is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: give temperature and pressure.", hint="Or choose a saturated state."
            )
        temp = t + 273.15
        if not (273.15 <= temp <= T_MAX and p <= P_MAX):
            raise scope_error(CALC_ID, "the state lies outside 0 to 800 °C and 100 MPa.", "Check the inputs.")
        if temp <= T_23:
            return temp, p, p >= saturation_pressure(temp)
        if p > B23[0] + B23[1] * temp + B23[2] * temp**2:
            raise scope_error(
                CALC_ID,
                "the state lies near or above the critical point, in region 3 of IAPWS-IF97.",
                "Use a property program there.",
            )
        return temp, p, False
    if (t is None) == (p is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a saturated state needs either temperature or pressure.", hint="Not both."
        )
    if t is not None and not 273.16 <= t + 273.15 <= T_23 or p is not None and not P_SAT_MIN <= p <= P_SAT_MAX:
        raise scope_error(CALC_ID, "saturated states are covered from 0.01 to 350 °C.", "Check the inputs.")
    liquid = v["state"] == "boiling_water"
    return (
        (t + 273.15, saturation_pressure(t + 273.15), liquid)
        if t is not None
        else (saturation_temperature(p), p, liquid)
    )


def _formula(v, ctx):
    temp, p, liquid = _state(v)
    region = region1 if liquid else region2
    here = region(temp, p)
    volume, cp = here["v"], 1000.0 * here["cp"]
    dt, dp = 0.02, 1e-4 * p if not liquid else 0.01
    low = max(p - dp, p / 2.0)
    by_temperature = (region(temp + dt, p)["v"] - region(temp - dt, p)["v"]) / (2.0 * dt)
    by_pressure = (region(temp, p + dp)["v"] - region(temp, low)["v"]) / (p + dp - low)
    density = 1.0 / volume
    cv = cp + temp * by_temperature**2 / by_pressure * 1e6
    mu = viscosity(temp, density) * 1e-6
    k = conductivity(temp, density, cp, cv, -by_pressure * density**2) * 1e-3
    return {
        "dynamic_viscosity": 1000.0 * mu,
        "kinematic_viscosity": 1e6 * mu / density,
        "conductivity": k,
        "density": density,
        "specific_heat": cp,
        "prandtl": mu * cp / k,
        "expansion": by_temperature / volume,
        "diffusivity": 1e6 * k / (density * cp),
        "state_temperature": temp - 273.15,
        "state_pressure": p,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity, thermal conductivity and Prandtl number of water and steam",
        version="1.0.0",
        summary=(
            "Dynamic and kinematic viscosity, thermal conductivity, density, specific heat, Prandtl number and "
            "thermal expansion of water and steam from temperature and pressure, or of boiling water and "
            "saturated steam, after the IAPWS releases of 2008 and 2011."
        ),
        keywords=(
            "water viscosity",
            "water thermal conductivity",
            "steam viscosity",
            "steam thermal conductivity",
            "Prandtl number water",
            "IAPWS transport properties",
            "水的粘度",
            "水的导热系数",
            "水蒸气粘度",
            "水蒸气导热系数",
            "水的普朗特数",
            "水物性",
        ),
        inputs=(
            Param(
                "state",
                "Water or steam at a temperature and pressure, boiling water, or saturated steam.",
                kind="choice",
                choices=("single_phase", "boiling_water", "saturated_steam"),
                default="single_phase",
                default_reason="water or steam away from boiling",
            ),
            temperature(
                "temperature",
                "Temperature; for boiling water or saturated steam give this or the pressure.",
                "t",
                required=False,
            ),
            positive("pressure", "Absolute pressure.", "MPa", "p", required=False),
        ),
        outputs=(
            Output("dynamic_viscosity", "Dynamic viscosity.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Kinematic viscosity.", "mm**2/s", "ν"),
            Output("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("specific_heat", "Specific heat at constant pressure.", "J/(kg*K)", "c"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("expansion", "Coefficient of thermal expansion.", "1/K", "β"),
            Output("diffusivity", "Thermal diffusivity.", "mm**2/s", "a"),
            Output("state_temperature", "Temperature of this state.", "degC", "t_x"),
            Output("state_pressure", "Absolute pressure of this state.", "MPa", "p_x"),
        ),
        formulas=(
            "τ = T/647.096 K, δ = ρ/322 kg/m³, T = t + 273.15 K; ρ, c, c_v, (∂ρ/∂p)_T from IAPWS-IF97",
            "μ = 100·√τ/(Σ H_i/τ^i)·exp(δ·Σ Σ H_ij·(1/τ − 1)^i·(δ − 1)^j) µPa·s",
            "k = (√τ/(Σ L_k/τ^k)·exp(δ·Σ Σ L_ij·(1/τ − 1)^i·(δ − 1)^j) + k_2) mW/(m·K)",
            "k_2 = 177.8514·δ·(c/R)·τ/μ·Z(y), y = ξ/0.4 nm, ξ = 0.13 nm·(Δχ/0.06)^(0.63/1.239)",
            "Z(y) = 2/(π·y)·((1 − 1/κ)·arctan(y) + y/κ − 1 + exp(−1/(1/y + y²/(3·δ²)))), κ = c/c_v",
            "Δχ = δ·(ζ(T, δ) − ζ(970.644 K, δ)·1.5/τ) ≥ 0, ζ = (∂δ/∂(p/22.064 MPa))_T",
            "ν = μ/ρ, a = k/(ρ·c), Pr = μ·c/k, β = −(∂ρ/∂T)_p/ρ",
        ),
        assumptions=(
            (
                "Pure water in equilibrium; the coefficients H, L and those of ζ at 970.644 K are taken from the "
                "releases."
            ),
        ),
        limitations=(
            ("Range: 0 to 800 °C and up to 100 MPa, without region 3 of IAPWS-IF97 near and above the critical point."),
            "The critical enhancement of the viscosity is left out, as the release permits for industrial use.",
            "Seawater, brine and glycol mixtures need their own data.",
        ),
        sources=(
            VISCOSITY,
            CONDUCTIVITY,
            IF97,
        ),
        related=(
            "mechanical/P-123",
            "mechanical/H-3402",
            "mechanical/H-3106",
            "mechanical/H-3101",
        ),
        formula=_formula,
    )
)

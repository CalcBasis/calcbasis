"""mechanical/P-122 — density, viscosity and vapour pressure of liquid water from 0 to 150 °C."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-122"

KELL_1975 = Source(
    title='G. S. Kell, "Density, thermal expansivity, and compressibility of liquid water from 0° to 150°C: '
    "correlations and tables for atmospheric pressure and saturation reviewed and expressed on 1968 temperature "
    'scale", Journal of Chemical and Engineering Data, vol. 20, no. 1, pp. 97–105',
    year=1975,
    license_status="method_cited",
    note="Density at 1 atm as a rational function of temperature. The coefficients were entered from the form "
    "in common use and checked against reference densities at 4, 20, 25 and 100 °C, not against the paper.",
)
KESTIN_1978 = Source(
    title='J. Kestin, M. Sokolov, W. A. Wakeham, "Viscosity of liquid water in the range −8 °C to 150 °C", '
    "Journal of Physical and Chemical Reference Data, vol. 7, no. 3, pp. 941–948",
    year=1978,
    license_status="method_cited",
    note="Viscosity relative to its value at 20 °C. The coefficients were entered from the form in common use "
    "and checked against reference viscosities at 0, 25, 50 and 100 °C, not against the paper.",
)
IAPWS_IF97 = Source(
    title="IAPWS Industrial Formulation 1997 for the Thermodynamic Properties of Water and Steam (IAPWS-IF97), "
    "saturation-pressure equation of region 4",
    publisher="International Association for the Properties of Water and Steam",
    year=2007,
    url="http://www.iapws.org/relguide/IF97-Rev.html",
    license_status="method_cited",
    note="The implementation reproduces the release's own computer-program verification values at 300 K, "
    "500 K and 600 K.",
)

# Kell (1975), density at 1 atm in kg/m³, t in °C
KELL_NUM = (999.83952, 16.945176, -7.9870401e-3, -46.170461e-6, 105.56302e-9, -280.54253e-12)
KELL_DEN = 16.879850e-3

# Kestin, Sokolov, Wakeham (1978): log10(μ/μ20) = (20 − t)/(t + 96) · Σ a_i (20 − t)^i
KESTIN = (1.2378, -1.303e-3, 3.06e-6, 2.55e-8)
MU_20 = 1.002  # mPa·s, viscosity of water at 20 °C used by that correlation

# IAPWS-IF97 region 4, coefficients n1..n10
IF97_N = (
    0.11670521452767e4,
    -0.72421316703206e6,
    -0.17073846940092e2,
    0.12020824702470e5,
    -0.32325550322333e7,
    0.14915108613530e2,
    -0.48232657361591e4,
    0.40511340542057e6,
    -0.23855557567849,
    0.65017534844798e3,
)
ATM = 101.325  # kPa


def density(t: float) -> float:
    """Density of liquid water at 1 atm in kg/m³; t in °C."""
    a = KELL_NUM
    return (a[0] + t * (a[1] + t * (a[2] + t * (a[3] + t * (a[4] + t * a[5]))))) / (1.0 + KELL_DEN * t)


def viscosity(t: float) -> float:
    """Dynamic viscosity of liquid water in mPa·s; t in °C."""
    x = 20.0 - t
    return MU_20 * 10.0 ** (x / (t + 96.0) * (KESTIN[0] + x * (KESTIN[1] + x * (KESTIN[2] + x * KESTIN[3]))))


def vapour_pressure(t: float) -> float:
    """Saturation pressure of water in kPa; t in °C (IAPWS-IF97 region 4)."""
    n = IF97_N
    kelvin = t + 273.15
    theta = kelvin + n[8] / (kelvin - n[9])
    a = theta**2 + n[0] * theta + n[1]
    b = n[2] * theta**2 + n[3] * theta + n[4]
    c = n[5] * theta**2 + n[6] * theta + n[7]
    return (2.0 * c / (-b + math.sqrt(b**2 - 4.0 * a * c))) ** 4 * 1000.0  # MPa → kPa


def _formula(v, ctx):
    t = v["temperature"]
    rho, mu, pv = density(t), viscosity(t), vapour_pressure(t)
    if pv > ATM:
        ctx.warn(
            "above_boiling_point",
            f"At {t:g} °C the vapour pressure is {pv:.1f} kPa, above atmospheric pressure. Water is liquid only "
            "if the line pressure is higher than that. The density is the correlation's 1 atm value, which "
            "differs from the density at saturation pressure by less than 0.1 % up to 150 °C.",
        )
    return {
        "density": rho,
        "dynamic_viscosity": mu,
        "kinematic_viscosity": mu / rho * 1000.0,  # mPa·s / (kg/m³) → mm²/s
        "vapour_pressure": pv,
        "specific_weight": rho * 9.80665,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Water properties: density, viscosity and vapour pressure (0 to 150 °C)",
        version="1.0.0",
        summary=(
            "Properties of liquid water needed for pipe flow and pump calculations as a function of "
            "temperature from 0 to 150 °C: density (Kell 1975), dynamic and kinematic viscosity (Kestin, "
            "Sokolov and Wakeham 1978) and vapour pressure (IAPWS-IF97 saturation equation). Density and "
            "viscosity are for pressures near atmospheric or saturation."
        ),
        keywords=(
            "water density",
            "water viscosity",
            "vapour pressure of water",
            "vapor pressure",
            "kinematic viscosity",
            "IAPWS-IF97",
            "saturation pressure",
            "NPSH input",
            "水的密度",
            "水的粘度",
            "饱和蒸气压",
            "运动粘度",
        ),
        inputs=(
            Param(
                "temperature",
                "Water temperature.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=150.0,
                range_reason="the density and viscosity correlations are fitted to liquid water from 0 to 150 °C.",
            ),
        ),
        outputs=(
            Output("density", "Density of liquid water.", "kg/m**3", "ρ"),
            Output("dynamic_viscosity", "Dynamic viscosity.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Kinematic viscosity, μ/ρ.", "mm**2/s", "ν"),
            Output("vapour_pressure", "Saturation (vapour) pressure, absolute.", "kPa", "p_v"),
            Output("specific_weight", "ρ·g with standard gravity.", "N/m**3", intermediate=True),
        ),
        formulas=(
            "ρ = (a0 + a1·t + a2·t² + a3·t³ + a4·t⁴ + a5·t⁵) / (1 + b·t)",
            "log10(μ/μ20) = (20 − t)/(t + 96) · (1.2378 − 1.303e-3·(20 − t) + 3.06e-6·(20 − t)² + 2.55e-8·(20 − t)³)",
            "ν = μ/ρ",
            "p_v = (2·C / (−B + √(B² − 4·A·C)))⁴ MPa, with A, B, C quadratic in ϑ = T + n9/(T − n10)",
        ),
        assumptions=(
            "Pure, air-free liquid water (not sea water, brine or glycol mixtures).",
            "Pressure near atmospheric or saturation. Density rises by about 0.05 % per 10 bar.",
        ),
        limitations=(
            "0 to 150 °C only. Outside it, and for steam, use a full IAPWS-IF97 implementation.",
            "No pressure dependence of density or viscosity.",
            "Stated accuracy of the underlying correlations: density within about 0.01 %, viscosity within "
            "about 0.3 %, vapour pressure within about 0.03 %. Dissolved solids change all three.",
        ),
        sources=(KELL_1975, KESTIN_1978, IAPWS_IF97),
        related=("mechanical/P-106",),
        formula=_formula,
    )
)

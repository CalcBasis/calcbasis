"""mechanical/P-403 — gas viscosity: Sutherland's law or the Lee-Gonzalez-Eakin correlation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import T0, TEMPERATURE

CALC_ID = "mechanical/P-403"
METHODS = ("sutherland", "lee_gonzalez_eakin")
LGE_T_MIN, LGE_T_MAX = (100.0 - 32.0) / 1.8, (340.0 - 32.0) / 1.8  # °C

SUTHERLAND = Source(
    title="Sutherland's law for the viscosity of a dilute gas, as used in the U.S. Standard Atmosphere 1976",
    license_status="public_domain",
    note="μ = μ_0·(T/T_0)^1.5·(T_0 + S)/(T + S). The U.S. Standard Atmosphere 1976 (NOAA/NASA/USAF) writes it "
    "for air as μ = β·T^1.5/(T + S) with β = 1.458e-6 kg/(s·m·K^0.5) and S = 110.4 K, which gives "
    "1.7894e-5 Pa·s at 288.15 K and 1.4216e-5 Pa·s at 216.65 K.",
    url="https://ntrs.nasa.gov/citations/19770009539",
)
LGE = Source(
    title="Lee, A.L., Gonzalez, M.H. and Eakin, B.E., The Viscosity of Natural Gases, Journal of Petroleum "
    "Technology 18(8), 1966 (SPE-1340-PA)",
    license_status="method_cited",
    note="μ = 1e-4·K·exp(X·ρ^Y) cP with K = (9.379 + 0.01607·M)·T^1.5/(209.2 + 19.26·M + T), X = 3.448 + "
    "986.4/T + 0.01009·M, Y = 2.447 − 0.2224·X, T in °R and ρ in g/cm³. The paper was not read; the constants "
    "were taken from memory and agree with course notes (NTNU, Whitson, eq. 3.65). The original paper prints "
    "rounded constants (9.4, 0.02, 209, 19, 3.5, 986, 0.01, 2.4, 0.2); the set used here is the later, "
    "widely used one. Data range 100 to 340 °F and 100 to 8000 psia; about 3 % standard deviation.",
    url="https://www.ipt.ntnu.no/~curtis/courses/PVT-Flow/2017-TPG4145/e-notes/Gas-PVT/Eq-6.pdf",
)


def sutherland(temp_k: float, mu_ref: float, t_ref_k: float, s: float) -> float:
    return mu_ref * (temp_k / t_ref_k) ** 1.5 * (t_ref_k + s) / (temp_k + s)


def lee_gonzalez_eakin(temp_k: float, molar_mass: float, density: float) -> float:
    """Viscosity in mPa·s (cP) for temperature in K, molar mass in g/mol and density in kg/m³."""
    t_r = temp_k * 1.8
    k = (9.379 + 0.01607 * molar_mass) * t_r**1.5 / (209.2 + 19.26 * molar_mass + t_r)
    x = 3.448 + 986.4 / t_r + 0.01009 * molar_mass
    y = 2.447 - 0.2224 * x
    return 1.0e-4 * k * math.exp(x * (density * 1.0e-3) ** y)


def _need(v, names, method):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: method {method} needs {', '.join(missing)}.",
            hint="sutherland needs reference_viscosity, reference_temperature and sutherland_constant; "
            "lee_gonzalez_eakin needs molar_mass and density.",
        )


def _formula(v, ctx):
    method, temp_k, rho = v["method"], v["temperature"] + T0, v["density"]
    if method == "sutherland":
        _need(v, ("reference_viscosity", "reference_temperature", "sutherland_constant"), method)
        mu = sutherland(temp_k, v["reference_viscosity"], v["reference_temperature"] + T0, v["sutherland_constant"])
        ratio = temp_k / (v["reference_temperature"] + T0)
        if ratio > 3.0 or ratio < 1.0 / 3.0:
            ctx.warn(
                "far_from_reference",
                f"The temperature is {ratio:.2f} times the reference temperature (absolute). Sutherland's law "
                "with one constant drifts over such a span; use a reference point nearer the temperature.",
            )
    else:
        _need(v, ("molar_mass", "density"), method)
        mu = lee_gonzalez_eakin(temp_k, v["molar_mass"], rho)
        if not LGE_T_MIN <= v["temperature"] <= LGE_T_MAX:
            ctx.warn(
                "outside_data_range",
                f"{v['temperature']:g} °C is outside the 38 to 171 °C (100 to 340 °F) range of the data behind "
                "the Lee-Gonzalez-Eakin correlation. Treat the result as an extrapolation.",
            )
        if rho > 500.0:
            ctx.warn(
                "dense_gas",
                f"Density {rho:g} kg/m³ is high for a gas; the correlation loses accuracy for dense, rich "
                "gases (errors of 20 % are reported near 1500 kg/m³).",
            )
    out = {"dynamic_viscosity": mu}
    if rho is not None:
        out["kinematic_viscosity"] = mu * 1.0e-3 / rho * 1.0e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas viscosity (Sutherland, Lee-Gonzalez-Eakin)",
        version="1.0.0",
        summary=(
            "Dynamic viscosity of a gas at a temperature: Sutherland's law from a known reference point for "
            "any low-pressure gas, or the Lee-Gonzalez-Eakin correlation for natural gas at pressure, from "
            "molar mass and density."
        ),
        keywords=(
            "gas viscosity",
            "Sutherland law",
            "Lee Gonzalez Eakin",
            "natural gas viscosity",
            "air viscosity temperature",
            "气体粘度",
            "天然气粘度",
            "萨瑟兰公式",
        ),
        inputs=(
            TEMPERATURE,
            Param(
                "method",
                "sutherland: any gas at low pressure, from one known viscosity and the Sutherland constant. "
                "lee_gonzalez_eakin: hydrocarbon natural gas at pressure, from molar mass and density. No "
                "default.",
                kind="choice",
                choices=METHODS,
            ),
            Param(
                "reference_viscosity",
                "Sutherland: known dynamic viscosity of the gas at the reference temperature (air: 0.017894 "
                "mPa·s at 15 °C, U.S. Standard Atmosphere 1976).",
                unit="mPa*s",
                symbol="μ_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_temperature",
                "Sutherland: temperature at which the reference viscosity holds.",
                unit="degC",
                symbol="T_0",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "sutherland_constant",
                "Sutherland constant of the gas (air: 110.4 K, U.S. Standard Atmosphere 1976). Take it from "
                "the same source as the reference viscosity. No default.",
                unit="K",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Lee-Gonzalez-Eakin: molar mass of the gas (28.96 times the gas gravity).",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=16.0,
                soft_max=50.0,
                range_reason="the correlation was fitted to natural gases, methane and heavier.",
            ),
            Param(
                "density",
                "Gas density at flowing conditions (mechanical/P-401 with Z from mechanical/P-402). Needed for "
                "lee_gonzalez_eakin; with sutherland it is optional and only gives the kinematic viscosity.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("dynamic_viscosity", "Dynamic viscosity of the gas.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Dynamic viscosity over density, when a density is given.", "mm**2/s", "ν"),
        ),
        formulas=(
            "μ = μ_0·(T/T_0)^1.5·(T_0 + S)/(T + S)",
            "μ = 10⁻⁴·K·exp(X·ρ^Y)  (mPa·s; T in °R, ρ in g/cm³)",
            "K = (9.379 + 0.01607·M)·T^1.5/(209.2 + 19.26·M + T)",
            "X = 3.448 + 986.4/T + 0.01009·M;  Y = 2.447 − 0.2224·X",
            "ν = μ/ρ",
        ),
        assumptions=(
            "Sutherland: dilute gas, viscosity independent of pressure (good to a few MPa for most gases).",
            "Lee-Gonzalez-Eakin: sweet hydrocarbon gas mixture; the effect of pressure enters through density.",
        ),
        limitations=(
            "Sutherland's law does not show the rise of viscosity at high pressure.",
            "Lee-Gonzalez-Eakin was fitted to natural gases with little carbon dioxide and nitrogen, 38 to "
            "171 °C and 0.7 to 55 MPa; it is not for air, steam, hydrogen or refrigerants.",
            "No table of Sutherland constants is included; the reference point and constant are inputs.",
        ),
        sources=(SUTHERLAND, LGE),
        related=("mechanical/P-401", "mechanical/P-402", "mechanical/P-301"),
        formula=_formula,
    )
)

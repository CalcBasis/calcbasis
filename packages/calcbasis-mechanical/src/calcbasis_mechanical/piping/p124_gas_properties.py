"""mechanical/P-124 — properties of air and common gases at low pressure (ideal gas, Sutherland viscosity)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p401_gas_density_flow import PRESSURE_ABS, T0, TEMPERATURE, R

CALC_ID = "mechanical/P-124"

# gas: (molar mass g/mol, k = cp/cv near 20 °C, reference viscosity Pa·s, reference temperature K, Sutherland K)
GASES = {
    "air": (28.9647, 1.400, 1.716e-5, 273.0, 111.0),
    "nitrogen": (28.0134, 1.400, 1.663e-5, 273.0, 107.0),
    "oxygen": (31.9988, 1.395, 1.919e-5, 273.0, 139.0),
    "argon": (39.948, 1.667, 2.125e-5, 273.0, 114.0),
    "carbon_dioxide": (44.0095, 1.289, 1.370e-5, 273.0, 222.0),
    "carbon_monoxide": (28.0101, 1.400, 1.657e-5, 273.0, 136.0),
    "hydrogen": (2.01588, 1.405, 8.411e-6, 273.0, 97.0),
}
T_SOFT_MIN, T_SOFT_MAX, P_SOFT_MAX = -100.0, 1200.0, 2000.0

SUTHERLAND_TABLE = Source(
    title="Sutherland-law viscosity parameters of common gases (after F.M. White, Viscous Fluid Flow)",
    license_status="method_cited",
    note="Reference viscosity at 273 K and Sutherland constant for air, argon, carbon dioxide, carbon monoxide, "
    "nitrogen, oxygen and hydrogen. White's book was not read; the seven rows were taken from the table "
    "reproduced in the COMSOL CFD Module documentation and are arranged here in our own layout. As a check, "
    "the air row gives 1.790e-5 Pa·s at 288.15 K against 1.7894e-5 Pa·s in the U.S. Standard Atmosphere 1976.",
    url="https://doc.comsol.com/6.3/doc/com.comsol.help.cfd/cfd_ug_fluidflow_high_mach.08.43.html",
)
IDEAL_GAS = Source(
    title="Ideal gas relations and standard atomic weights",
    license_status="public_domain",
    note="ρ = p·M/(R·T), c_p = k·R/(M·(k − 1)), c = √(k·R·T/M), with R = 8.314462618 J/(mol·K). Molar masses "
    "from standard atomic weights (dry air 28.9647 g/mol). The ratios of specific heats are typical "
    "room-temperature values quoted from memory, not from a cited table; they fall as temperature rises "
    "(carbon dioxide most of all), and the calculation holds them constant.",
)


def sutherland_viscosity(gas: str, temp_k: float) -> float:
    _, _, mu0, t0, s = GASES[gas]
    return mu0 * (temp_k / t0) ** 1.5 * (t0 + s) / (temp_k + s)


def _formula(v, ctx):
    gas, p, temp = v["gas"], v["pressure"] * 1e3, v["temperature"]
    molar, k, _, _, _ = GASES[gas]
    temp_k = temp + T0
    rs = R / (molar * 1e-3)
    rho = p / (rs * temp_k)
    mu = sutherland_viscosity(gas, temp_k)
    if p / 1e3 > P_SOFT_MAX:
        ctx.warn(
            "ideal_gas_at_pressure",
            f"At {p / 1e3:g} kPa the ideal gas density can be several percent off (much more for carbon "
            "dioxide), and viscosity starts to rise with pressure. Use a compressibility factor "
            "(mechanical/P-401, P-402) for accurate work.",
        )
    if not T_SOFT_MIN <= temp <= T_SOFT_MAX:
        ctx.warn(
            "outside_sutherland_range",
            f"{temp:g} °C is outside the −100 to 1200 °C span over which a one-constant Sutherland fit is "
            "normally trusted to a few percent.",
        )
    if temp > 200.0:
        ctx.warn(
            "constant_heat_capacity_ratio",
            f"The ratio of specific heats is the room-temperature value {k:g} and is not corrected for "
            f"temperature. At {temp:g} °C the real specific heat is higher and the ratio lower (for air about "
            "+7 % and 1.37 at 500 °C, +18 % and 1.32 at 1000 °C; more for carbon dioxide), so specific_heat, "
            "heat_capacity_ratio and speed_of_sound are approximate. Density and viscosity are not affected.",
        )
    if gas == "carbon_dioxide" and temp < -56.6 and p > 101.0e3 * 10.0 ** ((temp + 78.5) / 31.0):
        ctx.warn(
            "below_sublimation_point",
            f"At {temp:g} °C and {p / 1e3:g} kPa carbon dioxide is a solid (dry ice), not a gas: it sublimes at "
            "−78.5 °C at atmospheric pressure. The gas properties returned do not describe a real state.",
        )
    return {
        "density": rho,
        "dynamic_viscosity": mu * 1e3,
        "kinematic_viscosity": mu / rho * 1e6,
        "heat_capacity_ratio": k,
        "molar_mass": molar,
        "specific_heat": k * rs / (k - 1.0) / 1e3,
        "speed_of_sound": math.sqrt(k * rs * temp_k),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Properties of air and common gases at low pressure",
        version="1.1.0",
        summary=(
            "Density, dynamic and kinematic viscosity, ratio of specific heats, specific heat and speed of "
            "sound of air, nitrogen, oxygen, argon, carbon dioxide, carbon monoxide or hydrogen at a pressure "
            "and temperature, from the ideal gas law and Sutherland's viscosity law."
        ),
        keywords=(
            "air properties",
            "gas density viscosity",
            "nitrogen properties",
            "Sutherland viscosity air",
            "compressed air density",
            "空气物性",
            "气体密度 粘度",
            "氮气 氧气 二氧化碳 物性",
        ),
        inputs=(
            Param(
                "gas",
                "The gas. Dry gas; no default.",
                kind="choice",
                choices=tuple(GASES),
            ),
            PRESSURE_ABS,
            TEMPERATURE,
        ),
        outputs=(
            Output("density", "Ideal gas density.", "kg/m**3", "ρ"),
            Output("dynamic_viscosity", "Dynamic viscosity (independent of pressure in this model).", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Dynamic viscosity over density.", "mm**2/s", "ν"),
            Output("heat_capacity_ratio", "Typical ratio of specific heats near room temperature.", "1", "k"),
            Output("molar_mass", "Molar mass.", "g/mol", "M"),
            Output("specific_heat", "Specific heat at constant pressure implied by k.", "kJ/(kg*K)", "c_p"),
            Output("speed_of_sound", "Speed of sound.", "m/s", "c"),
        ),
        formulas=(
            "ρ = p·M/(R·T)",
            "μ = μ_0·(T/T_0)^1.5·(T_0 + S)/(T + S)",
            "ν = μ/ρ",
            "c_p = k·R/(M·(k − 1))",
            "c = √(k·R·T/M)",
        ),
        assumptions=(
            "Ideal, dry gas (Z = 1); viscosity depends on temperature only.",
            "Constant ratio of specific heats, the room-temperature value.",
        ),
        limitations=(
            "Above about 2 MPa, near condensation, or for carbon dioxide at even moderate pressure, use a "
            "real-gas method (mechanical/P-402 for hydrocarbons, P-123 for steam).",
            "Humid air, natural gas and other mixtures are not covered; use mechanical/P-401 and P-403 with "
            "their molar mass.",
            "At high temperature the true k is lower than the value held here, so c_p and the speed of sound "
            "drift (several percent for carbon dioxide above 200 °C).",
        ),
        sources=(SUTHERLAND_TABLE, IDEAL_GAS),
        related=("mechanical/P-401", "mechanical/P-403", "mechanical/P-404", "mechanical/P-122"),
        formula=_formula,
    )
)

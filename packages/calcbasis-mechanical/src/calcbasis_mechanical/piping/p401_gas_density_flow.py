"""mechanical/P-401 — gas density and conversion between actual, standard and mass flow."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-401"
R = 8.314462618  # J/(mol·K), exact since the 2019 SI
M_AIR = 28.9647  # g/mol, dry air
T0 = 273.15

# Reference ("standard" or "normal") conditions: (temperature in °C, absolute pressure in kPa).
REFERENCES = {
    "normal_0C_101.325kPa": (0.0, 101.325),
    "standard_15C_101.325kPa": (15.0, 101.325),
    "standard_20C_101.325kPa": (20.0, 101.325),
    "standard_60F_14.696psia": ((60.0 - 32.0) / 1.8, 101.325),
    "standard_60F_14.73psia": ((60.0 - 32.0) / 1.8, 14.73 * 6.894757293168),
}

GAS_LAW = Source(
    title="Real gas equation of state, p·V = Z·n·R·T",
    license_status="public_domain",
    note="ρ = p·M/(Z·R·T) with R = 8.314462618 J/(mol·K) (exact, 2019 SI). Flow at reference conditions follows "
    "from conservation of mass. Elementary thermodynamics.",
)

PRESSURE_ABS = Param(
    "pressure",
    "Absolute pressure of the gas at flowing conditions (gauge pressure plus atmospheric pressure).",
    unit="kPa",
    symbol="p",
    hard_min=0.0,
    hard_min_exclusive=True,
)
TEMPERATURE = Param(
    "temperature",
    "Gas temperature at flowing conditions.",
    unit="degC",
    symbol="T",
    hard_min=-273.15,
    hard_min_exclusive=True,
)
MOLAR_MASS = Param(
    "molar_mass",
    "Molar mass of the gas (air 28.96, nitrogen 28.01, methane 16.04, steam 18.02, hydrogen 2.016, carbon "
    "dioxide 44.01 g/mol). No default.",
    unit="g/mol",
    symbol="M",
    hard_min=0.0,
    hard_min_exclusive=True,
)
COMPRESSIBILITY = Param(
    "compressibility_factor",
    "Compressibility factor Z at flowing conditions.",
    symbol="Z",
    default=1.0,
    default_reason="ideal gas; within about 2 % for air and nitrogen up to 2 MPa at ambient temperature, but "
    "natural gas, carbon dioxide and steam near saturation need a real Z",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_min=0.2,
    soft_max=1.5,
    range_reason="Z of common gases lies between about 0.2 and 1.5; check the value.",
)
HEAT_CAPACITY_RATIO = Param(
    "heat_capacity_ratio",
    "Ratio of specific heats k = cp/cv (isentropic exponent) at flowing conditions: about 1.40 for air, "
    "nitrogen and hydrogen, 1.31 for methane, 1.30 for steam and carbon dioxide. No default.",
    symbol="k",
    hard_min=1.0,
    hard_min_exclusive=True,
    soft_max=1.67,
    range_reason="1.67 is the value of a monatomic ideal gas, the highest that occurs.",
)


def gas_constant_term(z: float, temp_c: float, molar_mass: float) -> float:
    """Z·R·T/M in J/kg, equal to p/ρ."""
    return z * R * (temp_c + T0) / (molar_mass * 1.0e-3)


def _formula(v, ctx):
    p, temp, mm, z = v["pressure"] * 1e3, v["temperature"], v["molar_mass"], v["compressibility_factor"]
    rho = p / gas_constant_term(z, temp, mm)
    out = {"density": rho, "specific_gravity": mm / M_AIR}
    flows = [v["actual_flow"], v["standard_flow"], v["mass_flow"]]
    given = sum(x is not None for x in flows)
    if given > 1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give at most one of actual_flow, standard_flow and mass_flow; {given} were given.",
            hint="The other two are calculated.",
        )
    reference = v["reference_conditions"]
    if reference is None:
        if v["standard_flow"] is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: standard_flow needs reference_conditions; 'standard' means different temperatures "
                "in different industries and countries.",
                hint="Choose the reference the flow figure was stated at, for example normal_0C_101.325kPa.",
            )
        mass = None
        if v["actual_flow"] is not None:
            mass = rho * v["actual_flow"] / 3600.0
        elif v["mass_flow"] is not None:
            mass = v["mass_flow"]
        if mass is not None:
            out["mass_flow"] = mass
            out["actual_flow"] = mass / rho * 3600.0
        return out
    ref_temp, ref_p = REFERENCES[reference]
    rho_ref = ref_p * 1e3 / gas_constant_term(v["reference_compressibility_factor"], ref_temp, mm)
    out["reference_density"] = rho_ref
    if given == 1:
        if v["actual_flow"] is not None:
            mass = rho * v["actual_flow"] / 3600.0
        elif v["standard_flow"] is not None:
            mass = rho_ref * v["standard_flow"] / 3600.0
        else:
            mass = v["mass_flow"]
        out["mass_flow"] = mass
        out["actual_flow"] = mass / rho * 3600.0
        out["standard_flow"] = mass / rho_ref * 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas density and flow at actual, standard and normal conditions",
        version="1.0.0",
        summary=(
            "Density of a gas from the real gas law, ρ = p·M/(Z·R·T), and conversion of a gas flow between "
            "actual volume flow at line conditions, volume flow at a stated reference condition (normal or "
            "standard cubic metres) and mass flow. The reference condition must be chosen; there is no default."
        ),
        keywords=(
            "gas density",
            "Nm3/h to m3/h",
            "standard cubic metres",
            "scfm to acfm",
            "normal flow to actual flow",
            "ideal gas law density",
            "气体密度",
            "标方换算",
            "标准状态流量",
            "工况流量",
        ),
        inputs=(
            PRESSURE_ABS,
            TEMPERATURE,
            MOLAR_MASS,
            COMPRESSIBILITY,
            Param(
                "reference_conditions",
                "Reference temperature and absolute pressure of the standard or normal volume. Needed for "
                "standard_flow. No default: 'normal' is 0 °C in Europe, 'standard' is 15 °C, 20 °C or 60 °F "
                "depending on the industry, and the difference is up to 7 %.",
                kind="choice",
                choices=tuple(REFERENCES),
                required=False,
            ),
            Param(
                "actual_flow",
                "Volume flow at line pressure and temperature. Give at most one of the three flows.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "standard_flow",
                "Volume flow at the reference conditions (Nm³/h or Sm³/h).",
                unit="m**3/h",
                symbol="Q_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_flow",
                "Mass flow.",
                unit="kg/s",
                symbol="ṁ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_compressibility_factor",
                "Compressibility factor at the reference conditions.",
                symbol="Z_n",
                default=1.0,
                default_reason="at atmospheric pressure Z is within 0.5 % of 1 for the common gases",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.9,
                soft_max=1.01,
                range_reason="near atmospheric pressure Z is close to 1; check the value.",
            ),
        ),
        outputs=(
            Output("density", "Gas density at line conditions.", "kg/m**3", "ρ"),
            Output("actual_flow", "Volume flow at line conditions, when a flow is given.", "m**3/h", "Q"),
            Output("standard_flow", "Volume flow at the reference conditions, when a flow is given.", "m**3/h", "Q_n"),
            Output("mass_flow", "Mass flow, when a flow is given.", "kg/s", "ṁ"),
            Output("reference_density", "Gas density at the reference conditions.", "kg/m**3", "ρ_n"),
            Output("specific_gravity", "Molar mass relative to dry air (28.9647 g/mol).", "1", intermediate=True),
        ),
        formulas=(
            "ρ = p·M/(Z·R·T)",
            "ρ_n = p_n·M/(Z_n·R·T_n)",
            "ṁ = ρ·Q = ρ_n·Q_n",
            "Q = Q_n·(p_n/p)·(T/T_n)·(Z/Z_n)",
        ),
        assumptions=(
            "A single-phase gas of known molar mass; for a mixture use the mole-fraction average.",
            "Pressures are absolute and temperatures are converted to kelvin.",
        ),
        limitations=(
            "Z is an input; the calculation does not estimate it.",
            "Wet gas: the reference volume is for the dry or wet basis the molar mass refers to.",
        ),
        sources=(GAS_LAW,),
        related=("mechanical/P-404", "mechanical/P-405", "mechanical/P-302"),
        formula=_formula,
    )
)

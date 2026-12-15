"""mechanical/P-410 — flow in low-pressure gas distribution piping (Spitzglass, IGT)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER, LENGTH
from .p401_gas_density_flow import COMPRESSIBILITY, REFERENCES, T0, TEMPERATURE, R

CALC_ID = "mechanical/P-410"

M_AIR = 28.9647e-3  # kg/mol

# Spitzglass (low pressure), base SI: Q = C·(T_b/p_b)·d^2.5·E·√(2·(p_1 − p_2)·(p_b + 1210)/(L·S·T·Z·(1 + a/d + b·d)))
SPITZ_C, SPITZ_A, SPITZ_B, SPITZ_P = 125.1060, 0.09144, 150.0 / 127.0, 1210.0
# IGT distribution equation, base SI: Q = C·(T_b/p_b)·E·((p_1² − p_2²)/(T·L·Z))^(5/9)·d^(8/3)/(S^(4/9)·μ^(1/9))
IGT_C = 24.62412451461407

SOURCE = Source(
    title="Spitzglass (low pressure) and IGT distribution equations for gas piping",
    license_status="method_cited",
    note="Both formulas as given in the gas pipeline literature (Menon, Gas Pipeline Hydraulics; Mohitpour et "
    "al., Pipeline Design and Construction; Coelho and Pinho, J. Braz. Soc. Mech. Sci. Eng. 29 (2007) 262-273). "
    "The base-SI forms and constants (Spitzglass 125.1060 with the diameter term 1 + 0.09144/d + 1.1811·d and "
    "the reference-pressure term p_b + 1210 Pa; IGT 24.6241 with powers 5/9, 8/3, 4/9 and 1/9) are those worked "
    "out in the open-source fluids library (MIT licence, C. Bell), and results were compared with it. The "
    "original publications were not read. The Pole formula and the NFPA 54 sizing equations are not included.",
    url="https://fluids.readthedocs.io/fluids.compressible.html",
)


def _flow(eq, d, length, p1, p2, sg, temp, z, eff, tb, pb, mu):
    if eq == "spitzglass_low":
        k = 1.0 + SPITZ_A / d + SPITZ_B * d
        return (
            SPITZ_C
            * tb
            / pb
            * d**2.5
            * eff
            * math.sqrt(2.0 * (p1 - p2) * (pb + SPITZ_P) / (length * sg * temp * z * k))
        )
    return (
        IGT_C
        * tb
        / pb
        * eff
        * ((p1**2 - p2**2) / (temp * length * z)) ** (5.0 / 9.0)
        * d ** (8.0 / 3.0)
        / (sg ** (4.0 / 9.0) * mu ** (1.0 / 9.0))
    )


def _outlet(eq, d, length, p1, q, sg, temp, z, eff, tb, pb, mu):
    if eq == "spitzglass_low":
        k = 1.0 + SPITZ_A / d + SPITZ_B * d
        dp = (q / (SPITZ_C * tb / pb * d**2.5 * eff)) ** 2 * length * sg * temp * z * k / (2.0 * (pb + SPITZ_P))
        return p1 - dp
    x = (q * sg ** (4.0 / 9.0) * mu ** (1.0 / 9.0) / (IGT_C * tb / pb * eff * d ** (8.0 / 3.0))) ** (9.0 / 5.0)
    rest = p1**2 - x * temp * length * z
    return math.sqrt(rest) if rest > 0.0 else -1.0


def _formula(v, ctx):
    eq = v["equation"]
    d = v["inside_diameter"] * 1e-3
    length = v["length"]
    p1 = v["inlet_pressure"] * 1e3
    sg, z, eff = v["specific_gravity"], v["compressibility_factor"], v["efficiency"]
    temp = v["temperature"] + T0
    ref_temp, ref_p = REFERENCES[v["reference_conditions"]]
    tb, pb = ref_temp + T0, ref_p * 1e3
    mu = None
    if eq == "igt":
        if v["dynamic_viscosity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the IGT equation needs the gas dynamic_viscosity.",
                hint="Natural gas is about 0.011 mPa·s.",
            )
        mu = v["dynamic_viscosity"] * 1e-3
    q, p2 = v["standard_flow"], v["outlet_pressure"]
    if (q is None) == (p2 is None):
        raise CalcError(
            "missing_input" if q is None else "invalid_value",
            f"{CALC_ID}: give either standard_flow (to get the outlet pressure) or outlet_pressure (to get the "
            "flow), " + ("neither was given." if q is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )
    if q is not None:
        q /= 3600.0
        p2 = _outlet(eq, d, length, p1, q, sg, temp, z, eff, tb, pb, mu)
        if p2 <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the calculated outlet pressure is not positive. No "
                "result is returned.",
                hint="Lower the flow, raise the inlet pressure or use a larger pipe.",
            )
    else:
        p2 *= 1e3
        if p2 >= p1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet pressure ({p2 / 1e3:g} kPa) must be below the inlet pressure ({p1 / 1e3:g} kPa).",
                hint="Both are absolute pressures.",
            )
        q = _flow(eq, d, length, p1, p2, sg, temp, z, eff, tb, pb, mu)
    drop = p1 - p2
    if eq == "spitzglass_low" and drop > 0.1 * p1:
        ctx.warn(
            "drop_too_large_for_low_pressure",
            f"The pressure drop ({drop / 1e3:.2f} kPa) is more than 10 % of the inlet pressure; the low-pressure "
            "Spitzglass form treats the gas as incompressible. Use IGT or mechanical/P-409.",
        )
    rho_b = pb * sg * M_AIR / (R * tb)
    mass = q * rho_b
    v2 = mass * z * R * temp / (sg * M_AIR * p2 * math.pi / 4.0 * d**2)
    return {
        "standard_flow": q * 3600.0,
        "outlet_pressure": p2 / 1e3,
        "pressure_drop": drop / 1e3,
        "mass_flow": mass,
        "outlet_velocity": v2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Low-pressure gas distribution flow: Spitzglass and IGT",
        version="1.0.0",
        summary=(
            "Flow at base conditions or outlet pressure of gas in distribution and building piping by the "
            "low-pressure Spitzglass formula or the IGT distribution equation. Give the flow to get the outlet "
            "pressure, or the outlet pressure to get the flow. The equation and base conditions must be chosen."
        ),
        keywords=(
            "Spitzglass equation",
            "IGT equation",
            "low pressure gas piping",
            "gas distribution main sizing",
            "natural gas service line",
            "低压燃气管",
            "燃气管道流量",
            "Spitzglass 公式",
        ),
        inputs=(
            Param(
                "equation",
                "spitzglass_low (low pressure, pressure drop small against the absolute pressure) or igt "
                "(distribution mains, uses p_1² − p_2² and the viscosity). No default.",
                kind="choice",
                choices=("spitzglass_low", "igt"),
            ),
            DIAMETER,
            LENGTH,
            Param(
                "inlet_pressure",
                "Absolute pressure at the inlet.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the outlet. Give this to get the flow.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "standard_flow",
                "Volume flow at the base conditions. Give this to get the outlet pressure.",
                unit="m**3/h",
                symbol="Q_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_conditions",
                "Base temperature and absolute pressure the flow is stated at. No default.",
                kind="choice",
                choices=tuple(REFERENCES),
            ),
            Param(
                "specific_gravity",
                "Gas specific gravity relative to air; about 0.6 for natural gas, 1.5 to 2 for LPG. No default.",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            COMPRESSIBILITY,
            Param(
                "efficiency",
                "Efficiency factor E multiplying the flow.",
                symbol="E",
                default=1.0,
                default_reason="the equation as published, without derating",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.2,
            ),
            Param(
                "dynamic_viscosity",
                "Gas viscosity; only for IGT (natural gas is about 0.011 mPa·s). No default.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("standard_flow", "Volume flow at the base conditions, calculated or as given.", "m**3/h", "Q_n"),
            Output("outlet_pressure", "Absolute outlet pressure, calculated or as given.", "kPa", "p_2"),
            Output("pressure_drop", "p_1 − p_2.", "kPa", "Δp"),
            Output("mass_flow", "Mass flow.", "kg/s", "ṁ", intermediate=True),
            Output("outlet_velocity", "Gas velocity at the outlet.", "m/s", "v_2", intermediate=True),
        ),
        formulas=(
            "Spitzglass: Q_n = 125.106·(T_b/p_b)·E·d^2.5·√(2·(p_1 − p_2)·(p_b + 1210)/(L·S·T·Z·(1 + 0.09144/d + 1.1811·d)))",
            "IGT: Q_n = 24.6241·(T_b/p_b)·E·((p_1² − p_2²)/(T·L·Z))^(5/9)·d^(8/3)/(S^(4/9)·μ^(1/9))",
        ),
        assumptions=(
            "Base-SI form: Q_n in m³/s, pressures in Pa, T in K, L and d in m, μ in Pa·s.",
            "Steady isothermal flow in a horizontal line of constant bore; T and Z are averages along the line.",
        ),
        limitations=(
            "The low-pressure Spitzglass form is for drops that are small against the absolute pressure "
            "(a warning above 10 %).",
            "No elevation term; in tall buildings the buoyancy of natural gas changes the pressure with height.",
            "Not the sizing tables or equations of NFPA 54 / IFGC, which set allowed drops and diversity.",
        ),
        sources=(SOURCE,),
        related=("mechanical/P-409", "mechanical/P-405", "mechanical/P-401"),
        formula=_formula,
    )
)

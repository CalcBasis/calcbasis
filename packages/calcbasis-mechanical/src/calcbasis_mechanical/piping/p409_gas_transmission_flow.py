"""mechanical/P-409 — flow in a long gas transmission line (general flow equation, Weymouth, Panhandle A and B)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, friction_factor
from .p304_darcy_weisbach import DIAMETER, LENGTH, warn_rough
from .p401_gas_density_flow import COMPRESSIBILITY, REFERENCES, T0, TEMPERATURE, R

CALC_ID = "mechanical/P-409"

M_AIR = 28.9647e-3  # kg/mol, molar mass of dry air used to turn specific gravity into molar mass

# Q = C·E·(T_b/p_b)^a·[(p_1² − p_2²)/(L·S^b·T·Z)]^c·d^e in base SI units (m³/s, Pa, K, m).
# name: (C, a, b, c, e)
EMPIRICAL = {
    "weymouth": (137.3295809942512, 1.0, 1.0, 0.5, 2.667),
    "panhandle_a": (158.0205328706957, 1.0788, 0.8539, 0.5394, 2.6182),
    "panhandle_b": (152.8811634298055, 1.02, 0.961, 0.51, 2.53),
}
GENERAL_C = math.pi / 4.0 * math.sqrt(R / M_AIR)  # 13.307

GENERAL = Source(
    title="General (fundamental) flow equation for steady isothermal gas flow in a pipeline",
    license_status="own_derivation",
    note="The isothermal momentum equation integrated along a horizontal line with the kinetic-energy term "
    "left out: Q_n = (π/4)·√(R/M_air)·E·(T_b/p_b)·[(p_1² − p_2²)·d⁵/(f·L·S·T·Z)]^0.5, with the gas molar mass "
    "taken as S x 28.9647 g/mol and the Darcy friction factor from mechanical/P-303.",
)
EMPIRICAL_SOURCE = Source(
    title="Weymouth, Panhandle A and Panhandle B pipeline flow formulas",
    license_status="method_cited",
    note="Exponents as given in the gas pipeline literature (GPSA Engineering Data Book; Menon, Gas Pipeline "
    "Hydraulics; Coelho and Pinho, 2007). The leading constants are those of the base-SI forms worked out in "
    "the open-source fluids library (MIT licence) from Coelho and Pinho's metric constants; results were "
    "compared with that library. The original publications were not consulted.",
    url="https://fluids.readthedocs.io/fluids.compressible.html",
)


def _flow(equation, d, length, dp2, sg, temp, z, eff, tb, pb, f=None):
    """Volume flow at base conditions, m³/s."""
    if equation == "general":
        return GENERAL_C * eff * (tb / pb) * math.sqrt(dp2 * d**5 / (f * length * sg * temp * z))
    c, a, b, power, e = EMPIRICAL[equation]
    return c * eff * (tb / pb) ** a * (dp2 / (length * sg**b * temp * z)) ** power * d**e


def _dp2(equation, d, length, q, sg, temp, z, eff, tb, pb, f=None):
    """p_1² − p_2² in Pa² for a base flow q in m³/s."""
    if equation == "general":
        return (q / (GENERAL_C * eff * (tb / pb))) ** 2 * f * length * sg * temp * z / d**5
    c, a, b, power, e = EMPIRICAL[equation]
    return length * sg**b * temp * z * (q / (c * eff * (tb / pb) ** a * d**e)) ** (1.0 / power)


class _Quiet:
    def warn(self, *args, **kwargs) -> None:
        pass


def _formula(v, ctx):
    equation = v["equation"]
    d = v["inside_diameter"] * 1e-3
    length = v["length"]
    p1 = v["inlet_pressure"] * 1e3
    sg, z, eff = v["specific_gravity"], v["compressibility_factor"], v["efficiency"]
    temp = v["temperature"] + T0
    ref_temp, ref_p = REFERENCES[v["reference_conditions"]]
    tb, pb = ref_temp + T0, ref_p * 1e3
    rho_b = pb * sg * M_AIR / (R * tb)  # base density with Z_b = 1
    area = math.pi / 4.0 * d**2
    q, p2 = v["standard_flow"], v["outlet_pressure"]
    if (q is None) == (p2 is None):
        raise CalcError(
            "missing_input" if q is None else "invalid_value",
            f"{CALC_ID}: give either standard_flow (to get the outlet pressure) or outlet_pressure (to get the "
            "flow), " + ("neither was given." if q is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )
    general = equation == "general"
    rr = mu = None
    if general:
        if v["roughness"] is None or v["dynamic_viscosity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the general flow equation needs roughness and dynamic_viscosity for the friction factor.",
                hint="Give both, or choose weymouth, panhandle_a or panhandle_b, which carry their own friction law.",
            )
        rr = v["roughness"] / v["inside_diameter"]
        mu = v["dynamic_viscosity"] * 1e-3

    def reynolds(flow: float) -> float:
        return 4.0 * flow * rho_b / (math.pi * d * mu)

    f = None
    if q is not None:
        q /= 3600.0
        if general:
            f = friction_factor(reynolds(q), rr, v["method"], ctx)
        dp2 = _dp2(equation, d, length, q, sg, temp, z, eff, tb, pb, f)
        if dp2 >= p1**2:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: this line cannot carry {q * 3600.0:g} m³/h from an "
                f"inlet pressure of {p1 / 1e3:g} kPa; the calculated outlet pressure would fall below zero. No "
                "result is returned.",
                hint="Lower the flow, raise the inlet pressure, shorten the line or use a larger pipe.",
            )
        p2 = math.sqrt(p1**2 - dp2)
    else:
        p2 *= 1e3
        if p2 >= p1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet pressure ({p2 / 1e3:g} kPa) must be below the inlet pressure "
                f"({p1 / 1e3:g} kPa).",
                hint="Both are absolute pressures.",
            )
        dp2 = p1**2 - p2**2
        if general:
            quiet = _Quiet()
            f = friction_factor(1.0e8, rr, v["method"], quiet) if rr > 0.0 else 0.012
            q = 0.0
            for _ in range(200):
                new_q = _flow(equation, d, length, dp2, sg, temp, z, eff, tb, pb, f)
                f = friction_factor(reynolds(new_q), rr, v["method"], quiet)
                if abs(new_q - q) <= 1e-12 * new_q:
                    q = new_q
                    break
                q = new_q
            f = friction_factor(reynolds(q), rr, v["method"], ctx)
            q = _flow(equation, d, length, dp2, sg, temp, z, eff, tb, pb, f)
        else:
            q = _flow(equation, d, length, dp2, sg, temp, z, eff, tb, pb)
    if general:
        warn_rough(rr, ctx)
    else:
        # Darcy friction factor the general equation (with E = 1) would need for the same flow
        f = (_flow("general", d, length, dp2, sg, temp, z, 1.0, tb, pb, 1.0) / q) ** 2
    mass = q * rho_b
    v2 = mass * z * R * temp / (sg * M_AIR * p2 * area)
    if length / d < 1000.0:
        ctx.warn(
            "short_line",
            f"The line is only {length / d:.0f} diameters long. These equations leave out the kinetic-energy "
            "term, which matters in short lines; mechanical/P-405 includes it.",
        )
    out = {
        "standard_flow": q * 3600.0,
        "outlet_pressure": p2 / 1e3,
        "pressure_drop": (p1 - p2) / 1e3,
        "mass_flow": mass,
        "average_pressure": 2.0 / 3.0 * (p1 + p2 - p1 * p2 / (p1 + p2)) / 1e3,
        "outlet_velocity": v2,
        "friction_factor": f,
        "transmission_factor": 2.0 / math.sqrt(f),
    }
    if general:
        out["reynolds_number"] = reynolds(q)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas transmission line flow: general equation, Weymouth and Panhandle",
        version="1.0.0",
        summary=(
            "Flow at base conditions or outlet pressure of a long gas pipeline from "
            "Q_n = C·E·(T_b/p_b)^a·[(p_1² − p_2²)/(L·S^b·T·Z)]^c·d^e, with the constants of the Weymouth, "
            "Panhandle A or Panhandle B formula, or from the general flow equation with a calculated Darcy "
            "friction factor. Give the flow to get the outlet pressure, or the outlet pressure to get the flow. "
            "The equation and the base conditions must be chosen; there are no defaults for them."
        ),
        keywords=(
            "Weymouth equation",
            "Panhandle A",
            "Panhandle B",
            "general flow equation gas pipeline",
            "natural gas pipeline capacity",
            "transmission factor",
            "长输气管流量",
            "输气管道通过能力",
        ),
        inputs=(
            Param(
                "equation",
                "Flow equation: general (friction factor calculated from Reynolds number and roughness), "
                "weymouth, panhandle_a or panhandle_b (each with its own built-in friction law). No default: "
                "the formulas differ by 10 % and more.",
                kind="choice",
                choices=("general", *EMPIRICAL),
            ),
            DIAMETER,
            LENGTH,
            Param(
                "inlet_pressure",
                "Absolute pressure at the line inlet.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the line outlet. Give this to get the flow.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "standard_flow",
                "Volume flow at the base (reference) conditions. Give this to get the outlet pressure.",
                unit="m**3/h",
                symbol="Q_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_conditions",
                "Base temperature and absolute pressure the flow is stated at. No default: 0 °C, 15 °C, 20 °C "
                "and 60 °F are all in use.",
                kind="choice",
                choices=tuple(REFERENCES),
            ),
            Param(
                "specific_gravity",
                "Gas specific gravity relative to air (molar mass over 28.9647 g/mol); about 0.55 to 0.70 for "
                "pipeline natural gas. No default.",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.5,
                soft_max=1.0,
                range_reason="the Weymouth and Panhandle formulas were fitted to natural gas, with a specific "
                "gravity of roughly 0.55 to 0.75.",
            ),
            TEMPERATURE,
            COMPRESSIBILITY,
            Param(
                "efficiency",
                "Pipeline efficiency factor E multiplying the flow; 1 for the equation as published, about "
                "0.90 to 0.95 for operating lines.",
                symbol="E",
                default=1.0,
                default_reason="the equation as published, without derating; operating lines are commonly "
                "taken at 0.90 to 0.95, and the Panhandle formulas are normally used with E below 1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.2,
            ),
            Param(
                "roughness",
                "Absolute roughness of the pipe wall; only for the general equation. No default (mechanical/P-106).",
                unit="mm",
                symbol="ε",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "dynamic_viscosity",
                "Gas viscosity; only for the general equation (natural gas is about 0.011 mPa·s). No default.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            METHOD_PARAM,
        ),
        outputs=(
            Output("standard_flow", "Volume flow at the base conditions, calculated or as given.", "m**3/h", "Q_n"),
            Output("outlet_pressure", "Absolute outlet pressure, calculated or as given.", "kPa", "p_2"),
            Output("pressure_drop", "p_1 − p_2.", "kPa", "Δp"),
            Output("mass_flow", "Mass flow.", "kg/s", "ṁ"),
            Output(
                "average_pressure",
                "Average pressure along the line, 2/3·(p_1 + p_2 − p_1·p_2/(p_1 + p_2)), the pressure at which "
                "the average Z should be taken.",
                "kPa",
            ),
            Output("outlet_velocity", "Gas velocity at the outlet, the highest in the line.", "m/s", "v_2"),
            Output(
                "friction_factor",
                "Darcy friction factor: calculated for the general equation; for the other formulas the value "
                "the general equation would need to give the same flow (it includes the effect of E).",
                "1",
                "f",
                intermediate=True,
            ),
            Output("transmission_factor", "Transmission factor 2/√f.", "1", "F", intermediate=True),
            Output("reynolds_number", "Reynolds number (general equation only).", "1", "Re", intermediate=True),
        ),
        formulas=(
            "Q_n = C·E·(T_b/p_b)^a·((p_1² − p_2²)/(L·S^b·T·Z))^c·d^e",
            "general: Q_n = (π/4)·√(R/M_air)·E·(T_b/p_b)·((p_1² − p_2²)·d⁵/(f·L·S·T·Z))^0.5",
            "Weymouth: C = 137.33, a = 1, b = 1, c = 0.5, e = 2.667",
            "Panhandle A: C = 158.02, a = 1.0788, b = 0.8539, c = 0.5394, e = 2.6182",
            "Panhandle B: C = 152.88, a = 1.02, b = 0.961, c = 0.51, e = 2.53",
            "F = 2/√f",
        ),
        assumptions=(
            "Steady isothermal flow in a horizontal line of constant bore; T and Z are averages along the line.",
            "Base-SI form: Q_n in m³/s, pressures in Pa, temperatures in K, L and d in m. Z at base conditions is 1.",
            "The kinetic-energy term is neglected, which is appropriate for lines thousands of diameters long.",
        ),
        limitations=(
            "No elevation term; lines with large altitude changes need the elevation correction.",
            "Weymouth suits fully rough flow in smaller, shorter lines and is conservative for large ones; "
            "Panhandle A suits partially turbulent flow and Panhandle B fully turbulent flow in large, long "
            "lines. Outside natural gas at pipeline conditions they are extrapolations; use the general equation.",
            "The average Z depends on the average pressure, which depends on the result; iterate by hand if Z "
            "is far from 1.",
        ),
        sources=(GENERAL, EMPIRICAL_SOURCE, COLEBROOK),
        related=("mechanical/P-405", "mechanical/P-401", "mechanical/P-303", "mechanical/P-430"),
        formula=_formula,
    )
)

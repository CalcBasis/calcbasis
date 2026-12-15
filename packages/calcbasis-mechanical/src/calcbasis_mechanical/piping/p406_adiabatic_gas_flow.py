"""mechanical/P-406 — adiabatic compressible flow of a gas in a pipe with friction (Fanno flow)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, friction_factor
from .p304_darcy_weisbach import DIAMETER, LENGTH, ROUGHNESS, VISCOSITY, warn_rough
from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, TEMPERATURE, gas_constant_term

CALC_ID = "mechanical/P-406"

FANNO = Source(
    title="Adiabatic flow of a perfect gas with friction in a constant-area duct (Fanno flow)",
    license_status="public_domain",
    note="f·L*/d = (1 − Ma²)/(k·Ma²) + ((k + 1)/(2k))·ln((k + 1)·Ma²/(2 + (k − 1)·Ma²)), with the pressure and "
    "temperature ratios that follow from continuity and constant stagnation enthalpy. Standard result in "
    "compressible flow texts (Shapiro 1953 and later). The table values used in the validation cases are the "
    "usual k = 1.4 Fanno-line values, quoted from general knowledge and reproduced by the formula.",
)


class _Quiet:
    def warn(self, *args, **kwargs) -> None:
        pass


def fanno_parameter(mach: float, k: float) -> float:
    """f·L*/d from Mach number mach to the sonic point."""
    m2 = mach * mach
    return (1.0 - m2) / (k * m2) + (k + 1.0) / (2.0 * k) * math.log((k + 1.0) * m2 / (2.0 + (k - 1.0) * m2))


def mach_from_parameter(value: float, k: float) -> float:
    """Subsonic Mach number whose Fanno parameter is value (>= 0)."""
    low, high = 1.0e-9, 1.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if fanno_parameter(mid, k) > value:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def outlet_state(mach_1: float, resistance: float, k: float) -> tuple[float, float, float]:
    """Outlet Mach number, p_2/p_1 and T_2/T_1 for inlet Mach mach_1 and resistance f·L/d + ΣK."""
    mach_2 = mach_from_parameter(fanno_parameter(mach_1, k) - resistance, k)
    temp_ratio = (2.0 + (k - 1.0) * mach_1**2) / (2.0 + (k - 1.0) * mach_2**2)
    return mach_2, mach_1 / mach_2 * math.sqrt(temp_ratio), temp_ratio


def choking_inlet_mach(resistance: float, k: float) -> float:
    return mach_from_parameter(resistance, k)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    area = math.pi / 4.0 * d**2
    rr = v["roughness"] / v["inside_diameter"]
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["heat_capacity_ratio"]
    a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])  # Z·R·T_1/M
    p1 = v["inlet_pressure"] * 1e3
    sonic_1 = math.sqrt(k * a)
    length_term, k_sum = v["length"] / d, v["fittings_k"]
    mass, p2_given = v["mass_flow"], v["outlet_pressure"]
    if (mass is None) == (p2_given is None):
        raise CalcError(
            "missing_input" if mass is None else "invalid_value",
            f"{CALC_ID}: give either mass_flow (to get the outlet pressure) or outlet_pressure (to get the "
            "flow), " + ("neither was given." if mass is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )

    def flux_of(mach: float) -> float:
        return p1 * mach * sonic_1 / a

    choked = False
    if mass is not None:
        flux = mass / area
        mach_1 = flux * a / (p1 * sonic_1)
        re = flux * d / mu
        f = friction_factor(re, rr, v["method"], ctx)
        resistance = f * length_term + k_sum
        limit = choking_inlet_mach(resistance, k)
        if mach_1 >= limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: this pipe cannot pass {mass:g} kg/s from "
                f"{p1 / 1e3:g} kPa; the inlet Mach number would be {mach_1:.3f}, above the choking value "
                f"{limit:.3f} for this length. No result is returned.",
                hint="Lower the flow, raise the inlet pressure or use a larger pipe. Give outlet_pressure "
                "instead to get the flow the pipe does pass.",
            )
    else:
        p2_given *= 1e3
        if p2_given >= p1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet pressure ({p2_given / 1e3:g} kPa) must be below the inlet pressure "
                f"({p1 / 1e3:g} kPa).",
                hint="Both are absolute pressures.",
            )
        quiet = _Quiet()
        f = friction_factor(1.0e8, rr, v["method"], quiet) if rr > 0.0 else 0.015
        mach_1 = 0.0
        for _ in range(100):
            resistance = f * length_term + k_sum
            limit = choking_inlet_mach(resistance, k)
            if outlet_state(limit * (1.0 - 1e-12), resistance, k)[1] * p1 >= p2_given:
                new_mach, choked = limit, True
            else:
                choked = False
                low, high = 1.0e-9, limit
                for _ in range(200):
                    mid = 0.5 * (low + high)
                    if outlet_state(mid, resistance, k)[1] * p1 > p2_given:
                        low = mid
                    else:
                        high = mid
                new_mach = 0.5 * (low + high)
            f = friction_factor(flux_of(new_mach) * d / mu, rr, v["method"], quiet)
            if abs(new_mach - mach_1) <= 1e-12 * new_mach:
                mach_1 = new_mach
                break
            mach_1 = new_mach
        flux = flux_of(mach_1)
        re = flux * d / mu
        f = friction_factor(re, rr, v["method"], ctx)
        resistance = f * length_term + k_sum
        mass = flux * area
        if choked:
            mach_1 = choking_inlet_mach(resistance, k) * (1.0 - 1e-12)
            ctx.warn(
                "choked_flow",
                "The flow is choked: the gas reaches Mach 1 at the pipe end, where the pressure stays above the "
                "given outlet pressure. The flow shown is the maximum and does not rise if the outlet pressure "
                "falls further.",
            )
    warn_rough(rr, ctx)
    mach_2, p_ratio, t_ratio = outlet_state(mach_1, resistance, k)
    t1 = v["temperature"] + 273.15
    p2 = p1 * p_ratio
    v1 = mach_1 * sonic_1
    if mach_2 < 0.3 and (p1 - p2) / p1 < 0.1:
        ctx.warn(
            "small_pressure_drop",
            f"The pressure drop is {(p1 - p2) / p1:.1%} of the inlet pressure and the Mach number stays below "
            "0.3. The incompressible Darcy-Weisbach calculation with the inlet density gives nearly the same "
            "result.",
        )
    return {
        "outlet_pressure": p2 / 1e3,
        "pressure_drop": (p1 - p2) / 1e3,
        "mass_flow": mass,
        "outlet_temperature": t1 * t_ratio - 273.15,
        "inlet_mach": mach_1,
        "outlet_mach": mach_2,
        "inlet_velocity": v1,
        "outlet_velocity": mach_2 * sonic_1 * math.sqrt(t_ratio),
        "choked": 1.0 if choked else 0.0,
        "reynolds_number": re,
        "friction_factor": f,
        "resistance": resistance,
        "choking_resistance": fanno_parameter(mach_1, k),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic compressible gas flow in a pipe (Fanno flow)",
        version="1.0.0",
        summary=(
            "Pressure drop or mass flow of a gas in an insulated or short pipe, where the gas cools as it "
            "accelerates: Fanno-line relations for a perfect gas with friction. Give the mass flow to get the "
            "outlet pressure, temperature and Mach number, or the outlet pressure to get the flow; choking at "
            "the pipe end is detected."
        ),
        keywords=(
            "Fanno flow",
            "adiabatic gas flow",
            "compressible pipe flow choking",
            "gas discharge line",
            "vent line capacity",
            "绝热管流",
            "范诺流",
            "气体管道壅塞",
            "放空管",
        ),
        inputs=(
            DIAMETER,
            LENGTH,
            ROUGHNESS,
            Param(
                "inlet_pressure",
                "Absolute static pressure at the pipe inlet, inside the pipe.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            VISCOSITY,
            Param(
                "mass_flow",
                "Mass flow of gas. Give this to get the outlet pressure.",
                unit="kg/s",
                symbol="ṁ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the pipe outlet (back pressure). Give this to get the flow.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fittings_k",
                "Sum of the resistance coefficients K of fittings and valves, referred to this bore.",
                symbol="ΣK",
                default=0.0,
                default_reason="straight pipe without fittings",
                hard_min=0.0,
            ),
            COMPRESSIBILITY,
            METHOD_PARAM,
        ),
        outputs=(
            Output("outlet_pressure", "Absolute static pressure at the pipe end.", "kPa", "p_2"),
            Output("pressure_drop", "p_1 − p_2.", "kPa", "Δp"),
            Output("mass_flow", "Mass flow, calculated or as given.", "kg/s", "ṁ"),
            Output("outlet_temperature", "Static temperature at the pipe end.", "degC", "T_2"),
            Output("outlet_mach", "Mach number at the pipe end; 1 means choked.", "1", "Ma_2"),
            Output("inlet_mach", "Mach number at the inlet.", "1", "Ma_1"),
            Output("choked", "1 if the flow is choked at the pipe end, 0 otherwise.", "1"),
            Output("outlet_velocity", "Velocity at the pipe end.", "m/s", "v_2"),
            Output("inlet_velocity", "Velocity at the inlet.", "m/s", "v_1", intermediate=True),
            Output("reynolds_number", "Reynolds number (constant along the line).", "1", "Re", intermediate=True),
            Output("friction_factor", "Darcy friction factor.", "1", "f", intermediate=True),
            Output("resistance", "f·L/d + ΣK of the line.", "1", intermediate=True),
            Output(
                "choking_resistance",
                "Resistance f·L*/d that would bring the inlet flow to Mach 1.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "Ma_1 = (m/A)*sqrt(Z*R*T_1/(k*M))/p_1",
            "F(Ma) = (1 - Ma^2)/(k*Ma^2) + (k + 1)/(2*k)*ln((k + 1)*Ma^2/(2 + (k - 1)*Ma^2))",
            "f*L/d + SumK = F(Ma_1) - F(Ma_2)",
            "T_2/T_1 = (2 + (k - 1)*Ma_1^2)/(2 + (k - 1)*Ma_2^2)",
            "p_2/p_1 = (Ma_1/Ma_2)*sqrt(T_2/T_1)",
        ),
        assumptions=(
            "Perfect gas with constant k and Z, no heat exchange with the surroundings, constant bore.",
            "Subsonic flow; the friction factor is constant along the line because the Reynolds number is.",
            "Inlet pressure and temperature are static values inside the pipe, after any entrance loss.",
        ),
        limitations=(
            "Long uninsulated lines exchange heat and lie nearer the isothermal case (mechanical/P-405); the "
            "two differ by a few percent at most below Mach 0.3.",
            "Fitting losses are added to f·L/d as if spread along the pipe.",
            "Not for two-phase flow, condensing vapours, or gases far from ideal behaviour.",
        ),
        sources=(FANNO, COLEBROOK),
        related=("mechanical/P-405", "mechanical/P-404", "mechanical/P-408", "mechanical/P-401"),
        formula=_formula,
    )
)

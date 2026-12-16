"""mechanical/P-915 — reaction force of a relief valve discharging gas or vapour to atmosphere."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p401_gas_density_flow import HEAT_CAPACITY_RATIO, MOLAR_MASS
from .p901_relief_valve_gas import MASS_FLOW

CALC_ID = "mechanical/P-915"
R = 8.314462618  # J/(mol·K)

MOMENTUM = Source(
    title="Momentum balance on the discharge: F = W·v_e + (p_e − p_atm)·A, with the exit state from adiabatic "
    "ideal-gas flow",
    license_status="own_derivation",
    note="If the exit is sonic, T_e = 2·T_0/(k + 1), v_e = √(2·k·R·T_0/((k + 1)·M)) and p_e = (W/A)·√(R·T_e/(k·M)). "
    "If that pressure is below atmospheric the exit is subsonic at atmospheric pressure and the velocity "
    "follows from continuity and the energy equation. In the sonic case this is the open-discharge formula of "
    "API 520 Part II, F = 129·W·√(k·T/((k + 1)·M)) + 0.1·A·P in SI units (129 = √(2R)), which was quoted from "
    "memory and not read. ASME B31.1 Nonmandatory Appendix II, which applies a dynamic load factor, was not "
    "read either.",
)


def _formula(v, ctx):
    k = v["heat_capacity_ratio"]
    rs = R / (v["molar_mass"] * 1e-3)
    t0 = v["relieving_temperature"] + 273.15
    area = math.pi / 4.0 * (v["exit_diameter"] * 1e-3) ** 2
    flow = v["mass_flow"] / 3600.0
    flux = flow / area
    p_atm = v["atmospheric_pressure"] * 1e3
    t_sonic = 2.0 * t0 / (k + 1.0)
    v_sonic = math.sqrt(k * rs * t_sonic)
    p_sonic = flux * math.sqrt(rs * t_sonic / k)
    if p_sonic >= p_atm:
        velocity, p_exit, mach = v_sonic, p_sonic, 1.0
    else:
        a = flux * (k - 1.0) / (2.0 * k)
        velocity = (-p_atm + math.sqrt(p_atm**2 + 4.0 * a * flux * rs * t0)) / (2.0 * a)
        t_exit = t0 - velocity**2 * (k - 1.0) / (2.0 * k * rs)
        p_exit, mach = p_atm, velocity / math.sqrt(k * rs * t_exit)
        ctx.warn(
            "subsonic_exit",
            f"The flow leaves the pipe below sonic velocity (Mach {mach:.2f}) at atmospheric pressure; there is "
            "no pressure term.",
        )
    momentum = flow * velocity
    pressure = (p_exit - p_atm) * area
    force = momentum + pressure
    return {
        "reaction_force": force / 1e3,
        "design_force": force * v["dynamic_load_factor"] / 1e3,
        "exit_velocity": velocity,
        "exit_pressure": (p_exit - p_atm) / 1e3,
        "exit_mach_number": mach,
        "momentum_force": momentum / 1e3,
        "pressure_force": pressure / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve reaction force (gas, open discharge)",
        version="1.0.0",
        summary=(
            "Reaction force on a relief valve or its tailpipe discharging gas or vapour to atmosphere: "
            "momentum W·v_e plus the pressure term (p_e − p_atm)·A at the exit, with sonic or subsonic exit "
            "conditions worked out from the flow, and a design force with a dynamic load factor."
        ),
        keywords=(
            "relief valve reaction force",
            "PSV discharge thrust",
            "safety valve reaction load",
            "open discharge reaction force",
            "tailpipe thrust",
            "安全阀排放反力",
            "泄放反作用力",
            "排放管推力",
        ),
        inputs=(
            MASS_FLOW,
            Param(
                "relieving_temperature",
                "Stagnation temperature of the gas at the valve inlet while relieving.",
                unit="degC",
                symbol="T_0",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            Param(
                "exit_diameter",
                "Inside diameter at the point of discharge to atmosphere: the tailpipe end, or the valve outlet "
                "if there is no tailpipe.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dynamic_load_factor",
                "Factor on the steady force for the sudden opening of the valve.",
                symbol="DLF",
                default=2.0,
                default_reason="the upper bound for a suddenly applied load on an elastic system; a lower value "
                "needs the opening time and the natural period of the installation",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "atmospheric_pressure",
                "Absolute pressure of the surroundings.",
                unit="kPa",
                symbol="p_atm",
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=50.0,
                hard_max=110.0,
            ),
        ),
        outputs=(
            Output("reaction_force", "Steady reaction force, opposite to the discharge direction.", "kN", "F"),
            Output("design_force", "Reaction force times the dynamic load factor.", "kN", "F_d"),
            Output("exit_velocity", "Gas velocity at the exit.", "m/s", "v_e"),
            Output(
                "exit_pressure",
                "Static pressure at the exit plane as gauge pressure, p_e − p_atm (p_e in the formulas is absolute).",
                "kPa",
                "p_e − p_atm",
            ),
            Output("exit_mach_number", "Mach number at the exit.", "1", "Ma_e"),
            Output("momentum_force", "Momentum part W·v_e.", "kN", "F_m", intermediate=True),
            Output("pressure_force", "Pressure part (p_e − p_atm)·A.", "kN", "F_p", intermediate=True),
        ),
        formulas=(
            "F = W·v_e + (p_e − p_atm)·A",
            "Sonic exit: v_e = √(2·k·R·T_0/((k + 1)·M)),   p_e = (W/A)·√(2·R·T_0/(k·(k + 1)·M))",
            "Subsonic exit (p_e = p_atm): v_e from W/A = p_atm·M·v_e/(R·T_e), T_e = T_0 − v_e²·(k − 1)·M/(2·k·R)",
            "F_d = DLF·F",
        ),
        assumptions=(
            "Ideal gas, adiabatic flow with no heat loss between the valve inlet and the exit.",
            "The discharge is a single jet to atmosphere, steady at the given flow.",
            "The force acts along the axis of the exit, opposite to the flow.",
        ),
        limitations=(
            "Gas and vapour only. Liquid and two-phase discharges need their own momentum calculation.",
            "For a closed discharge system (flare header) there is no steady unbalanced force of this kind; "
            "transient forces during opening need a dynamic analysis.",
            "Use the rated capacity of the valve rather than the required rate for the mechanical design.",
            "Does not check the bending stress in the inlet nozzle or the support design.",
        ),
        sources=(MOMENTUM,),
        related=("mechanical/P-901", "mechanical/P-913", "mechanical/P-404", "mechanical/P-505"),
        formula=_formula,
    )
)

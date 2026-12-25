"""mechanical/Q-9002 — first sizing of a radial inflow turbine."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_RATIO, KELVIN, R_GAS, RADIAL_TURBINE, isentropic_exponent, one_of, scope_error

CALC_ID = "mechanical/Q-9002"


def _formula(v, ctx):
    high, low = v["inlet_pressure"], v["outlet_pressure"]
    if low >= high:
        raise CalcError("invalid_value", f"{CALC_ID}: the pressure must fall.", hint="Give both as absolute pressures.")
    kappa = isentropic_exponent(v["heat_capacity_ratio"])
    gas = 1000.0 * R_GAS / v["molar_mass"]  # J/(kg·K)
    heat = gas / kappa
    total = v["inlet_temperature"] + KELVIN
    ideal = heat * total * (1.0 - (low / high) ** kappa)
    spout = math.sqrt(2.0 * ideal)
    tip = v["velocity_ratio"] * spout
    work = v["efficiency"] * ideal
    outlet = total - work / heat
    flow = v["mass_flow"] * gas * outlet / (1000.0 * low)
    if one_of(CALC_ID, v, ("specific_speed", "speed")) == "specific_speed":
        omega = v["specific_speed"] * ideal**0.75 / math.sqrt(flow)
    else:
        omega = v["speed"] * math.pi / 30.0
    shape = omega * math.sqrt(flow) / ideal**0.75
    diameter = 2.0 * tip / omega
    load = work / tip**2
    out = {
        "power": v["mass_flow"] * work / 1000.0,
        "rotor_diameter": 1000.0 * diameter,
        "rotor_speed": omega * 30.0 / math.pi,
        "dimensionless_speed": shape,
        "tip_speed": tip,
        "spouting_velocity": spout,
        "ideal_work": ideal / 1000.0,
        "work": work / 1000.0,
        "work_coefficient": load,
        "outlet_temperature": outlet - KELVIN,
        "outlet_flow": flow,
    }
    if load > 1.0:
        ctx.warn("overloaded", "The gas must enter the rotor faster than the tip runs: raise the velocity ratio.")
    if v["nozzle_angle"] is not None:
        angle = math.radians(v["nozzle_angle"])
        swirl = load * tip
        velocity = swirl / math.sin(angle)
        static = total - velocity**2 / (2.0 * heat)
        if static <= total * (low / high) ** kappa:
            raise scope_error(
                CALC_ID, "the nozzles would need more than the whole pressure drop.", "Raise velocity_ratio."
            )
        density = 1000.0 * high * (static / total) ** (1.0 / kappa) / (gas * static)
        mach = velocity / math.sqrt(v["heat_capacity_ratio"] * gas * static)
        out |= {
            "inlet_swirl": swirl,
            "inlet_velocity": velocity,
            "inlet_mach": mach,
            "blade_height": 1000.0 * v["mass_flow"] / (density * math.pi * diameter * swirl / math.tan(angle)),
        }
        if mach > 1.0:
            ctx.warn(
                "supersonic", "The flow enters the rotor above the speed of sound: the nozzles need a special shape."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="First sizing of a radial inflow turbine",
        version="1.0.0",
        summary="Tip speed, rotor diameter, speed and power of a radial inflow turbine from the velocity ratio, the specific speed or the speed, and the efficiency, with the flow at the rotor inlet and the blade height for a nozzle angle.",
        keywords=(
            "radial inflow turbine",
            "turboexpander sizing",
            "velocity ratio",
            "spouting velocity",
            "specific speed",
            "rotor diameter",
            "向心透平",
            "透平膨胀机设计",
            "速比",
            "喷射速度",
            "比转速",
            "叶轮直径",
        ),
        inputs=(
            Param("mass_flow", "Mass flow of the gas.", unit="kg/s", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "inlet_pressure",
                "Total pressure at the inlet, absolute.",
                unit="kPa",
                symbol="p_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Total temperature at the inlet.",
                unit="degC",
                symbol="t_0",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Static pressure at the outlet, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            HEAT_RATIO,
            Param(
                "efficiency",
                "Efficiency from total to static state.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "velocity_ratio",
                "Tip speed over the spouting velocity. Radial blades work best near 0.7.",
                symbol="ν",
                hard_min=0.2,
                hard_max=1.2,
            ),
            Param(
                "specific_speed",
                "Specific speed without dimension, ω·√Q/Δh^0.75, with the flow at the outlet. Give this or speed.",
                symbol="ω_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "speed",
                "Speed. Give this or specific_speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nozzle_angle",
                "Angle of the flow at the rotor inlet, from the radial direction.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=30.0,
                hard_max=85.0,
            ),
        ),
        outputs=(
            Output("power", "Power of the rotor.", "kW", "P"),
            Output("rotor_diameter", "Tip diameter of the rotor.", "mm", "D"),
            Output("rotor_speed", "Speed.", "rpm", "N"),
            Output("dimensionless_speed", "Specific speed.", "1", "Ω_s"),
            Output("tip_speed", "Tip speed.", "m/s", "u"),
            Output("spouting_velocity", "Velocity that the ideal expansion would give.", "m/s", "c_0"),
            Output("ideal_work", "Ideal work.", "kJ/kg", "Δh"),
            Output("work", "Real work.", "kJ/kg", "w"),
            Output("work_coefficient", "Work over the square of the tip speed.", "1", "λ"),
            Output("outlet_temperature", "Temperature at the outlet.", "degC", "t_2"),
            Output("outlet_flow", "Volume flow at the outlet.", "m**3/s", "Q_2"),
            Output("inlet_swirl", "Tangential velocity at the rotor inlet.", "m/s", "c_u"),
            Output("inlet_velocity", "Velocity at the rotor inlet.", "m/s", "c_1"),
            Output("inlet_mach", "Mach number at the rotor inlet.", "1", "Ma_1"),
            Output("blade_height", "Blade height at the rotor inlet, without loss in the nozzles.", "mm", "b_1"),
        ),
        formulas=(
            "Δh = c_p·T_0·[1 − (p_2/p_0)^((k − 1)/k)], c_0 = √(2·Δh), u = ν·c_0",
            "w = η·Δh, λ = w/u² = η/(2·ν²), c_u = λ·u",
            "ω = ω_s·Δh^0.75/√Q_2, D = 2·u/ω",
            "b_1 = m/(ρ_1·π·D·c_u/tan α), c_1 = c_u/sin α",
        ),
        assumptions=(
            "The gas is ideal with constant specific heats.",
            "The gas leaves the rotor without swirl.",
            "The outlet flow is taken at the static outlet pressure and the outlet temperature of the work, without the leaving velocity.",
        ),
        limitations=(
            "The efficiency is an input: check it against tests or the maker for the specific speed found.",
            "Strength of the rotor, critical speed and bearings limit the speed and need their own checks.",
            "Condensing or near critical gas needs real gas data.",
        ),
        sources=(RADIAL_TURBINE,),
        related=(
            "mechanical/Q-9001",
            "mechanical/Q-1006",
            "mechanical/Q-7101",
        ),
        formula=_formula,
    )
)

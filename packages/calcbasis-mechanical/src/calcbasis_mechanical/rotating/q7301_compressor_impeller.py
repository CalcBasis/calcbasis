"""mechanical/Q-7301 — impeller of a centrifugal compressor: work, pressure and width."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EULER, HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, scope_error

CALC_ID = "mechanical/Q-7301"


def _formula(v, ctx):
    k, gas = v["heat_capacity_ratio"], 1000.0 * R_GAS / v["molar_mass"]  # J/(kg·K)
    heat = gas * k / (k - 1.0)
    tip = math.pi * v["diameter"] / 1000.0 * v["speed"] / 60.0
    radial = v["flow_ratio"] * tip
    swirl = v["slip_factor"] * tip - radial / math.tan(math.radians(v["blade_angle"]))
    if swirl <= 0.0:
        raise scope_error(CALC_ID, "the impeller does no work.", "Lower flow_ratio or take steeper blades.")
    start = v["inlet_temperature"] + KELVIN
    sound = math.sqrt(k * gas * start)
    if tip > 3.0 * sound:
        raise scope_error(
            CALC_ID, "the tip speed is more than three times the speed of sound.", "Check diameter and speed."
        )
    work = tip * swirl
    behind = start + work / heat
    ratio = (1.0 + v["efficiency"] * work / (heat * start)) ** (k / (k - 1.0))
    speed2 = radial**2 + swirl**2
    static = behind - speed2 / (2.0 * heat)
    pressure = ratio * v["inlet_pressure"] * (static / behind) ** (k / (k - 1.0))
    density = 1000.0 * pressure / (gas * static)
    mass = v["mass_flow"] / 3600.0
    out = {
        "tip_speed": tip,
        "swirl_velocity": swirl,
        "work": work / 1000.0,
        "power": mass * work / 1000.0,
        "outlet_total_temperature": behind - KELVIN,
        "total_pressure_ratio": ratio,
        "static_pressure": pressure,
        "outlet_mach": math.sqrt(speed2 / (k * gas * static)),
        "machine_mach": tip / sound,
        "reaction": 1.0 - (speed2 - v["inlet_velocity"] ** 2) / (2.0 * work),
        "outlet_width": 1000.0 * mass / (math.pi * v["diameter"] / 1000.0 * v["blockage"] * density * radial),
        "flow_angle": math.degrees(math.atan2(radial, swirl)),
    }
    if out["outlet_mach"] > 1.0:
        ctx.warn("supersonic", "The gas leaves the impeller faster than sound: the diffuser must be made for it.")
    if out["outlet_width"] > 0.2 * v["diameter"]:
        ctx.warn("wide_impeller", "The outlet is wider than a fifth of the diameter: use more speed or a larger wheel.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impeller of a centrifugal compressor: work, pressure and width",
        version="1.0.0",
        summary="Work, total and static pressure behind the impeller of a centrifugal compressor from its tip speed, blade angle, slip factor and efficiency, with the Mach numbers, the degree of reaction, the power and the outlet width.",
        keywords=(
            "centrifugal compressor impeller",
            "Euler work gas",
            "slip factor",
            "impeller outlet width",
            "degree of reaction",
            "离心压缩机叶轮",
            "欧拉功",
            "滑移系数",
            "出口宽度",
            "反动度",
        ),
        inputs=(
            Param("mass_flow", "Mass flow.", unit="kg/hour", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "blade_angle",
                "Angle of the blades at the outlet against the direction of the circumference; 90° is radial.",
                unit="deg",
                symbol="β_2",
                hard_min=10.0,
                hard_max=90.0,
            ),
            Param(
                "slip_factor",
                "Slip factor: swirl velocity plus c_m2/tan β_2, over the tip speed.",
                symbol="σ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "flow_ratio",
                "Radial velocity at the outlet over the tip speed.",
                symbol="φ_2",
                hard_min=0.02,
                hard_max=1.0,
            ),
            Param(
                "inlet_pressure",
                "Absolute total pressure at the inlet.",
                unit="kPa",
                symbol="p_01",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Total temperature at the inlet.",
                unit="degC",
                symbol="t_01",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_velocity",
                "Velocity at the inlet, without swirl.",
                unit="m/s",
                symbol="c_1",
                required=False,
                default=0.0,
                default_reason="neglected, only the reaction uses it",
                hard_min=0.0,
            ),
            HEAT_RATIO,
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "efficiency",
                "Isentropic efficiency of the impeller, total to total.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "blockage",
                "Share of the outlet section that the blades leave free.",
                symbol="τ",
                required=False,
                default=1.0,
                default_reason="thin blades",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("tip_speed", "Tip speed.", "m/s", "u_2"),
            Output("swirl_velocity", "Swirl velocity of the gas at the outlet.", "m/s", "c_u2"),
            Output("work", "Work of the impeller.", "kJ/kg", "w"),
            Output("power", "Power given to the gas.", "kW", "P"),
            Output("outlet_total_temperature", "Total temperature behind the impeller.", "degC", "t_02"),
            Output("total_pressure_ratio", "Ratio of the total pressures.", "1", "Π"),
            Output("static_pressure", "Static pressure at the outlet.", "kPa", "p_2"),
            Output("outlet_mach", "Mach number of the gas at the outlet.", "1", "M_2"),
            Output("machine_mach", "Tip speed over the speed of sound at the inlet.", "1", "M_u"),
            Output("reaction", "Static share of the work.", "1", "r"),
            Output("outlet_width", "Width of the impeller at the outlet.", "mm", "b_2"),
            Output("flow_angle", "Angle of the absolute velocity against the circumference.", "deg", "α_2"),
        ),
        formulas=(
            "c_m2 = φ_2·u_2, c_u2 = σ·u_2 − c_m2/tan β_2, w = u_2·c_u2",
            "T_02 = T_01 + w/c_p, Π = [1 + η·w/(c_p·T_01)]^[k/(k − 1)]",
            "T_2 = T_02 − c_2²/(2·c_p), p_2 = p_02·(T_2/T_02)^[k/(k − 1)]",
            "b_2 = m/(π·D_2·τ·ρ_2·c_m2), r = 1 − (c_2² − c_1²)/(2·w)",
        ),
        assumptions=(
            "The gas is ideal with a constant ratio of specific heats and enters without swirl.",
            "The velocity is even over the outlet section.",
            "The slip factor is defined with the tip speed, so slip is (1 − σ)·u_2.",
        ),
        limitations=(
            "Slip factor and efficiency come from tests or from a method of your choice.",
            "Losses in the diffuser and the volute follow behind the impeller.",
            "Stress limits the tip speed; ask for the limit of the material.",
        ),
        sources=(
            EULER,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-7303",
            "mechanical/Q-1006",
            "mechanical/Q-7001",
        ),
        formula=_formula,
    )
)

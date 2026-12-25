"""mechanical/Q-7304 — stage of an axial compressor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EULER, HEAT_RATIO, KELVIN, NASA_SP36, R_GAS, scope_error

CALC_ID = "mechanical/Q-7304"


def _formula(v, ctx):
    k, gas, axial = v["heat_capacity_ratio"], 1000.0 * R_GAS / v["molar_mass"], v["axial_velocity"]
    heat, start = gas * k / (k - 1.0), v["total_temperature"] + KELVIN
    blade = math.pi * v["diameter"] / 1000.0 * v["speed"] / 60.0
    if blade > 3.0 * math.sqrt(k * gas * start):
        raise scope_error(
            CALC_ID, "the blades move at more than three times the speed of sound.", "Check diameter and speed."
        )
    before = axial * math.tan(math.radians(v["inlet_angle"]))
    behind = blade - axial * math.tan(math.radians(v["relative_outlet_angle"]))
    turn = behind - before
    if turn <= 0.0:
        raise scope_error(CALC_ID, "the rotor does no work on the gas.", "Lower the relative outlet angle.")
    static = start - (axial**2 + before**2) / (2.0 * heat)
    if static <= 0.0:
        raise scope_error(
            CALC_ID, "the velocity before the rotor is impossible at this temperature.", "Lower axial_velocity."
        )
    enter, leave = math.hypot(axial, blade - before), math.hypot(axial, blade - behind)  # relative to the rotor
    first, second = math.hypot(axial, before), math.hypot(axial, behind)
    work = blade * turn
    out = {
        "blade_speed": blade,
        "work": work / 1000.0,
        "pressure_ratio": (1.0 + v["efficiency"] * work / (heat * start)) ** (k / (k - 1.0)),
        "temperature_rise": work / heat,
        "flow_coefficient": axial / blade,
        "work_coefficient": work / blade**2,
        "reaction": 1.0 - (before + behind) / (2.0 * blade),
        "rotor_diffusion": 1.0 - leave / enter + turn / (2.0 * v["rotor_solidity"] * enter),
        "stator_diffusion": 1.0 - first / second + turn / (2.0 * v["stator_solidity"] * second),
        "rotor_velocity_ratio": leave / enter,
        "relative_inlet_angle": math.degrees(math.atan2(blade - before, axial)),
        "outlet_angle": math.degrees(math.atan2(behind, axial)),
        "relative_mach": enter / math.sqrt(k * gas * static),
    }
    for part in ("rotor", "stator"):
        if out[f"{part}_diffusion"] > v["limit"]:
            ctx.warn(
                f"{part}_overloaded", f"The {part} is loaded beyond the limit: use more or longer blades, or less work."
            )
    if out["relative_mach"] > 0.8:
        ctx.warn(
            "high_mach", "The relative flow is close to or above the speed of sound: such blades need their own data."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stage of an axial compressor",
        version="1.0.0",
        summary="Velocity triangles of an axial compressor stage at one radius with work, pressure ratio, flow and work coefficient, degree of reaction, and the diffusion factors of rotor and stator as a check of the blade loading.",
        keywords=(
            "axial compressor stage",
            "diffusion factor",
            "degree of reaction",
            "solidity",
            "velocity triangles",
            "轴流压气机",
            "扩散因子",
            "反动度",
            "稠度",
            "速度三角形",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter at the radius that is looked at.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "axial_velocity",
                "Axial velocity, the same before and behind the rotor.",
                unit="m/s",
                symbol="c_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_angle",
                "Angle of the flow before the rotor against the axis, positive with the rotation.",
                unit="deg",
                symbol="α_1",
                required=False,
                default=0.0,
                default_reason="no guide vanes",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "relative_outlet_angle",
                "Angle of the relative velocity behind the rotor against the axis, positive against the rotation.",
                unit="deg",
                symbol="β_2",
                hard_min=-60.0,
                hard_max=80.0,
            ),
            Param(
                "rotor_solidity", "Chord over spacing of the rotor blades.", symbol="σ_r", hard_min=0.2, hard_max=4.0
            ),
            Param(
                "stator_solidity", "Chord over spacing of the stator blades.", symbol="σ_s", hard_min=0.2, hard_max=4.0
            ),
            Param(
                "total_temperature",
                "Total temperature before the stage.",
                unit="degC",
                symbol="t_01",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "efficiency",
                "Isentropic efficiency of the stage, total to total.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "limit",
                "Diffusion factor that is allowed.",
                symbol="D_z",
                required=False,
                default=0.6,
                default_reason="loading limit of the blades tested in NASA SP-36",
                hard_min=0.1,
                hard_max=0.8,
            ),
        ),
        outputs=(
            Output("blade_speed", "Velocity of the blades.", "m/s", "u"),
            Output("work", "Work of the stage.", "kJ/kg", "w"),
            Output("pressure_ratio", "Ratio of the total pressures.", "1", "Π"),
            Output("temperature_rise", "Rise of the total temperature.", "K", "ΔT_0"),
            Output("flow_coefficient", "Axial velocity over blade speed.", "1", "φ"),
            Output("work_coefficient", "Work over the square of the blade speed.", "1", "ψ"),
            Output("reaction", "Degree of reaction for equal axial velocity.", "1", "r"),
            Output("rotor_diffusion", "Diffusion factor of the rotor.", "1", "D_r"),
            Output(
                "stator_diffusion",
                "Diffusion factor of the stator, which turns the flow back to the angle before the rotor.",
                "1",
                "D_s",
            ),
            Output("rotor_velocity_ratio", "Relative velocity behind the rotor over that before it.", "1", "w_2/w_1"),
            Output("relative_inlet_angle", "Angle of the relative velocity before the rotor.", "deg", "β_1"),
            Output("outlet_angle", "Angle of the flow behind the rotor.", "deg", "α_2"),
            Output("relative_mach", "Mach number of the relative flow before the rotor.", "1", "M_w1"),
        ),
        formulas=(
            "c_u1 = c_a·tan α_1, c_u2 = u − c_a·tan β_2, w = u·(c_u2 − c_u1)",
            "Π = [1 + η·w/(c_p·T_01)]^[k/(k − 1)]",
            "r = 1 − (c_u1 + c_u2)/(2·u)",
            "D_r = 1 − w_2/w_1 + (c_u2 − c_u1)/(2·σ_r·w_1)",
            "D_s = 1 − c_1/c_2 + (c_u2 − c_u1)/(2·σ_s·c_2)",
        ),
        assumptions=(
            "The streamline keeps its radius, and the axial velocity stays constant through the stage.",
            "The gas is ideal, and the stator turns the flow back to the angle before the rotor.",
        ),
        limitations=(
            "Near the casing of a rotor the limit is lower: SP-36 names about 0.35 for some rotor tips.",
            "The factor holds near the angle of least loss, not close to stall.",
            "Check hub, mean diameter and tip one by one.",
        ),
        sources=(
            NASA_SP36,
            EULER,
        ),
        related=(
            "mechanical/Q-7301",
            "mechanical/Q-3002",
            "mechanical/Q-6205",
            "mechanical/Q-1001",
        ),
        formula=_formula,
    )
)

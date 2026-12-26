"""mechanical/Z-5311 — torque and power of powered rollers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LOAD_BALANCE, POWER, G, scope_error

CALC_ID = "mechanical/Z-5311"


def _formula(v, ctx):
    slope, mass, speed = math.radians(v["slope"]), v["load_mass"], v["speed"]
    force = mass * G * (v["resistance"] * math.cos(slope) + math.sin(slope))
    if force < 0.0:
        raise scope_error(
            CALC_ID, "the loads run down by themselves on this slope.", "Size a brake instead of a drive."
        )
    arm = v["roller_diameter"] / 2000.0 / (v["motors"] * v["efficiency"])
    power = speed / (v["motors"] * v["efficiency"])
    out = {
        "steady_force": force,
        "steady_torque": force * arm,
        "roller_speed": 60000.0 * speed / (math.pi * v["roller_diameter"]),
        "steady_power": force * power,
    }
    needed = force
    if v["start_time"] is not None:
        gain = speed / v["start_time"]
        needed += mass * gain
        start = force + (mass + v["rotating_mass"]) * gain
        out.update(start_force=start, start_torque=start * arm, peak_power=start * power)
    out["needed_friction"] = needed / (mass * G * math.cos(slope))
    if v["friction"] is not None and v["friction"] < out["needed_friction"]:
        ctx.warn("rollers_slip", "The rollers slip below the loads: start more slowly or raise the friction.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torque and power of powered rollers",
        version="1.0.0",
        summary="Force, torque per roller, speed and power to move and start unit loads on motor driven rollers, with the friction the load needs to follow them.",
        keywords=(
            "motor driven roller",
            "MDR torque",
            "24 V roller",
            "live roller conveyor power",
            "driven roller",
            "电动滚筒",
            "电辊",
            "动力辊道",
            "滚筒转矩",
            "直流滚筒",
        ),
        inputs=(
            Param(
                "load_mass",
                "Mass of the loads on this zone.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance", "Rolling resistance: friction force over weight.", symbol="f", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "slope",
                "Slope, positive uphill.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-45.0,
                hard_max=45.0,
            ),
            Param("speed", "Speed of the loads.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "start_time",
                "Time to reach this speed; left out, no start is checked.",
                unit="s",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotating_mass",
                "Moment of inertia of all rollers of the zone over the square of their radius.",
                unit="kg",
                symbol="m_r",
                required=False,
                default=0.0,
                default_reason="rollers not counted",
                hard_min=0.0,
            ),
            Param(
                "roller_diameter",
                "Outer diameter of the rollers.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motors",
                "Number of motor rollers that share the load.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one motor roller per zone",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "efficiency",
                "Efficiency from the motor to the surface, with the belts to the other rollers.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "friction",
                "Friction factor between load and rollers, for a check.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("steady_force", "Force at steady speed.", "N", "F"),
            Output("start_force", "Force while starting.", "N", "F_a"),
            Output("steady_torque", "Torque per motor roller at steady speed.", "N*m", "M"),
            Output("start_torque", "Torque per motor roller while starting.", "N*m", "M_a"),
            Output("roller_speed", "Speed of the rollers.", "rpm", "n"),
            Output("steady_power", "Power per motor at steady speed.", "W", "P"),
            Output("peak_power", "Power per motor at the end of the start.", "W", "P_a"),
            Output(
                "needed_friction",
                "Friction factor that the loads need to follow, if all rollers below them are driven.",
                "1",
                "μ_n",
            ),
        ),
        formulas=(
            "F = m·g·(f·cos β + sin β), F_a = F + (m + m_r)·v/t_a",
            "M = F·d/(2·z·η), M_a = F_a·d/(2·z·η)",
            "n = 60·v/(π·d), P = F·v/(z·η), P_a = F_a·v/(z·η)",
            "μ_n = (F/g + m·v/(g·t_a))/(m·cos β)",
        ),
        assumptions=(
            "All motor rollers of the zone share the force evenly.",
            "The speed rises evenly during the start.",
        ),
        limitations=(
            "If loads run up against a stop while the rollers turn, the force rises to the friction of the rollers under them.",
            "The resistance and the efficiency are inputs without suggested values: take them from the maker or measure them.",
        ),
        sources=(
            LOAD_BALANCE,
            POWER,
        ),
        related=(
            "mechanical/Z-5301",
            "mechanical/Z-5304",
            "mechanical/Z-5408",
        ),
        formula=_formula,
    )
)

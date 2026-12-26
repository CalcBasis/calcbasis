"""mechanical/Y-4009 — feed axis: thrust, screw torque and motor inertia."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DRIVE, GRAVITY, scope_error

CALC_ID = "mechanical/Y-4009"


def _formula(v, ctx):
    slope, mass, ratio, accel = math.radians(v["incline"]), v["mass"], v["gear_ratio"], v["acceleration"]
    lead = v["lead"] / 1000.0
    weight = mass * GRAVITY * (math.sin(slope) + v["friction"] * math.cos(slope))
    steady = v["feed_force"] + weight - v["counterbalance"]
    if steady < 0.0:
        raise scope_error(
            CALC_ID, "the counterbalance lifts more than the load.", "Lower it; the screw would have to brake."
        )
    peak = steady + mass * accel

    def torque(thrust: float) -> float:
        return (thrust * lead / (2.0 * math.pi * v["efficiency"]) + v["idle_torque"]) / ratio

    screw, motor = v["screw_inertia"] * 1.0e-4, (v["motor_inertia"] or 0.0) * 1.0e-4
    rpm = 1000.0 * v["speed"] / v["lead"] * ratio
    load = (mass * (lead / (2.0 * math.pi)) ** 2 + screw) / ratio**2
    out = {
        "steady_thrust": steady,
        "peak_thrust": peak,
        "steady_torque": torque(steady),
        "peak_torque": torque(peak) + (screw / ratio**2 + motor) * 2.0 * math.pi * accel / lead * ratio,
        "motor_speed": rpm,
        "power": torque(steady) * rpm * math.pi / 30.0 / 1000.0,
        "load_inertia": load * 1.0e4,
    }
    if v["motor_inertia"] is not None:
        out["inertia_ratio"] = load / motor
    elif accel > 0.0:
        ctx.warn("motor_inertia_missing", "The peak torque leaves out the inertia of the motor itself.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Feed axis: thrust, screw torque and motor inertia",
        version="1.0.0",
        summary="Thrust of a machine slide in steady feed and in acceleration, the torque at the motor through screw and gear, motor speed, power and the ratio of the inertias.",
        keywords=(
            "feed drive",
            "ball screw torque",
            "servo axis",
            "inertia ratio",
            "进给轴",
            "丝杠扭矩",
            "惯量比",
            "伺服轴推力",
        ),
        inputs=(
            Param("mass", "Mass of slide and load.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param("friction", "Friction coefficient of the guides.", symbol="μ", hard_min=0.0, hard_max=1.0),
            Param(
                "feed_force",
                "Cutting force against the feed.",
                unit="N",
                symbol="F_f",
                required=False,
                default=0.0,
                default_reason="no cut",
                hard_min=0.0,
            ),
            Param(
                "incline",
                "Angle of the axis to the horizontal; 90° for a vertical axis moving up.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="horizontal axis",
                hard_max=90.0,
                hard_min=0.0,
            ),
            Param(
                "counterbalance",
                "Force of a counterweight or cylinder that carries the load.",
                unit="N",
                symbol="F_g",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param("lead", "Lead of the screw.", unit="mm", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "efficiency",
                "Efficiency of the screw.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "idle_torque",
                "Friction torque of preloaded nut, bearings and seals, at the screw.",
                unit="N*m",
                symbol="M_0",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "gear_ratio",
                "Turns of the motor per turn of the screw.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="direct coupling",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the slide.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "acceleration",
                "Acceleration of the slide.",
                unit="m/s**2",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="steady feed only",
                hard_min=0.0,
            ),
            Param(
                "screw_inertia",
                "Moment of inertia of screw and coupling, at the screw.",
                unit="kg*cm**2",
                symbol="J_s",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "motor_inertia",
                "Moment of inertia of the motor.",
                unit="kg*cm**2",
                symbol="J_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("steady_thrust", "Thrust in steady feed.", "N", "F_1"),
            Output("peak_thrust", "Thrust while accelerating.", "N", "F_2"),
            Output("steady_torque", "Torque of the motor in steady feed.", "N*m", "M_1"),
            Output("peak_torque", "Torque of the motor while accelerating.", "N*m", "M_2"),
            Output("motor_speed", "Speed of the motor.", "rpm", "n_m"),
            Output("power", "Power of the motor in steady feed.", "kW", "P"),
            Output("load_inertia", "Inertia of slide and screw, at the motor.", "kg*cm**2", "J_L"),
            Output("inertia_ratio", "Load inertia over motor inertia.", "1", "λ"),
        ),
        formulas=(
            "F_1 = F_f + m·g·(sin β + μ·cos β) − F_g, F_2 = F_1 + m·a",
            "M_1 = (F_1·l/(2·π·η) + M_0)/i",
            "M_2 = (F_2·l/(2·π·η) + M_0)/i + (J_s/i² + J_m)·2·π·a·i/l",
            "J_L = (m·(l/(2·π))² + J_s)/i², λ = J_L/J_m",
            "n_m = v·i/l",
        ),
        assumptions=(
            "The slide moves against the cutting force and, on a sloping axis, upwards.",
            "The efficiency of the screw applies to thrust from friction, weight, cut and acceleration alike.",
            "Losses of a gear or belt are left out.",
        ),
        limitations=(
            "Check the critical speed and buckling of a long screw as well.",
            "The motor must also give the average torque of the whole working cycle: see mechanical/M-7305.",
        ),
        sources=(DRIVE,),
        related=(
            "mechanical/M-7305",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)

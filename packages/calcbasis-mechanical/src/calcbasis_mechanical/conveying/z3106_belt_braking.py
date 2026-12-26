"""mechanical/Z-3106 — braking force, torque and heat of a belt conveyor brake."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, belt_code

CALC_ID = "mechanical/Z-3106"


def _formula(v, ctx):
    speed, time, force = v["speed"], v["stopping_time"], v["drive_force"]
    braking = v["moving_mass"] * speed / time / 1000.0 - force
    if braking <= 0.0:
        ctx.warn("stops_sooner", "The belt stops sooner by itself; the time and distance below are not reached.")
        braking = 0.0
    distance = speed * time / 2.0
    at_brake = v["efficiency"] * braking
    return {
        "braking_force": braking,
        "brake_torque": v["safety_factor"] * 1000.0 * at_brake * speed * 30.0 / (math.pi * v["brake_speed"]),
        "deceleration": speed / time,
        "stopping_distance": distance,
        "brake_energy": at_brake * distance,
        "holding_force": max(0.0, -force),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Braking force, torque and heat of a belt conveyor brake",
        version="1.0.0",
        summary="Force at the belt, torque of a brake on the drive pulley or on the motor shaft and the heat per stop for a wanted stopping time, uphill, level and downhill.",
        keywords=(
            "conveyor brake torque",
            "braking force",
            "downhill conveyor brake",
            "stopping time",
            "brake heat",
            "制动力",
            "制动器力矩",
            "下运输送机制动",
            "制动时间",
            "制动热量",
        ),
        inputs=(
            Param(
                "moving_mass",
                "All moving masses reduced to the belt, from mechanical/Z-3101.",
                unit="kg",
                symbol="m_eq",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the belt.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stopping_time", "Stopping time wanted.", unit="s", symbol="t_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "drive_force",
                "Force for steady running with this load, negative if the belt drives the motor.",
                unit="kN",
                symbol="T_E",
            ),
            Param(
                "brake_speed",
                "Speed of the shaft with the brake.",
                unit="rpm",
                symbol="n_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency between the drive pulley and the brake, 1 for a brake on the drive pulley.",
                symbol="η_1",
                required=False,
                default=1.0,
                default_reason="losses not counted as help",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "safety_factor",
                "Reserve of the brake torque.",
                symbol="S_B",
                required=False,
                default=1.0,
                default_reason="no reserve",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output(
                "braking_force",
                "Force of the brake, referred to the belt; 0 if the belt stops soon enough by itself.",
                "kN",
                "F_b",
            ),
            Output("brake_torque", "Torque of the brake with the reserve.", "N*m", "M_B"),
            Output("deceleration", "Deceleration.", "m/s**2", "b"),
            Output("stopping_distance", "Belt travel to standstill.", "m", "s_b"),
            Output("brake_energy", "Heat in the brake per stop.", "kJ", "W_B"),
            Output(
                "holding_force",
                "Force to hold the belt after the stop, without help from friction in the drive; for a belt that would run on downhill.",
                "kN",
                "F_h",
            ),
        ),
        formulas=(
            "F_b = m_eq·V/t_b − T_E ≥ 0",
            "M_B = S_B·η_1·F_b·V·60/(2π·n_b)",
            "b = V/t_b, s_b = V·t_b/2, W_B = η_1·F_b·s_b, F_h = max(0, −T_E)",
        ),
        assumptions=("The brake torque is constant, and the resistance is that of steady running.",),
        limitations=(
            "For a brake on the motor shaft only part of the force goes through the belt; the rest stops the drive itself.",
            "Check with mechanical/Z-3103 that the material stays in place and with mechanical/Z-3001 that the pulley does not slip.",
        ),
        sources=(
            belt_code(
                "Clauses 8.11.4 and 8.11.5, equations 57 to 60",
                "Read for the braking force of uphill, level and downhill belts.",
            ),
            MOTION,
        ),
        related=(
            "mechanical/Z-3101",
            "mechanical/Z-3103",
            "mechanical/Z-3104",
            "mechanical/Z-3107",
            "mechanical/M-7206",
        ),
        formula=_formula,
    )
)

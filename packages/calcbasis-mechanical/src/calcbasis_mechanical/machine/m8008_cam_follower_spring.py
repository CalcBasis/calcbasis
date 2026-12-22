"""mechanical/M-8008 — return spring of a cam follower and speed at which it lifts off."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._cam import ANGLE, BALANCE, DIRECTION, FORCES, LAW, LIFT, MOTION, SPEED, closing_force, mass_of, stroke_of
from ._motion import RPM

CALC_ID = "mechanical/M-8008"


def _formula(v, ctx):
    stroke, mass, closing = stroke_of(v), mass_of(v), closing_force(v)
    omega = v["speed"] * RPM
    # mass in kg and lift in mm give 1e-3 N per (rad/s)²
    unit = mass * 1e-3

    def force(state, _=0.0):
        return closing(state[0]) + unit * state[2] * omega**2

    low, at = stroke.highest(lambda state, x: -force(state))
    high, top = stroke.highest(force)
    need, _ = stroke.highest(lambda state, _: v["reserve_force"] - force(state))
    result = {
        "smallest_force": -low,
        "smallest_force_position": at * v["cam_angle"],
        "largest_force": high,
        "largest_force_position": top * v["cam_angle"],
        "needed_preload": max(v["preload"] + need, 0.0),
        "effective_mass": mass,
        "closed_force": closing(v["lift"]),
    }
    # lift-off at the first speed at which the inertia takes away the closing force: largest ratio of -s'' to it
    static, _ = stroke.highest(lambda state, _: -closing(state[0]))
    if static < 0.0:
        ratio, _ = stroke.highest(lambda state, _: -state[2] / closing(state[0]))
        if ratio > 0.0:
            result["lift_off_speed"] = math.sqrt(1.0 / (unit * ratio)) / RPM
            result["speed_utilization"] = 100.0 * v["speed"] / result["lift_off_speed"]
    if low >= 0.0:
        ctx.warn(
            "lifts_off",
            "The follower loses contact with the cam and hits it again. Use more preload or a stiffer spring.",
        )
    elif -low < v["reserve_force"] * (1.0 - 1e-9):
        ctx.warn("small_reserve", f"The smallest force of {-low:.4g} N is below the wanted {v['reserve_force']:g} N.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cam follower spring and lift-off speed",
        version="1.0.0",
        summary=(
            "Force between cam and follower over a stroke with spring, load and inertia, the preload that keeps contact and the "
            "speed at which the follower lifts off."
        ),
        keywords=(
            "follower jump",
            "cam float",
            "valve float",
            "return spring",
            "lift-off speed",
            "凸轮弹簧",
            "从动件飞脱",
            "回位弹簧",
            "凸轮脱离",
            "气门飘",
        ),
        inputs=(
            LAW,
            LIFT,
            ANGLE,
            SPEED,
            *FORCES,
            Param(
                "reserve_force",
                "Smallest force that is wanted between cam and follower.",
                unit="N",
                symbol="F_R",
                default=0.0,
                default_reason="contact just kept",
                hard_min=0.0,
            ),
            DIRECTION,
        ),
        outputs=(
            Output("smallest_force", "Smallest force on the cam; negative means lift-off.", "N", "F_min"),
            Output("smallest_force_position", "Cam angle at which it occurs.", "deg", "φ_1"),
            Output("largest_force", "Largest force on the cam.", "N", "F_max"),
            Output("largest_force_position", "Cam angle at which it occurs.", "deg", "φ_2"),
            Output("lift_off_speed", "Speed of the cam at which contact is lost.", "rpm", "n_a"),
            Output("speed_utilization", "Speed over the lift-off speed.", "percent", "U"),
            Output("needed_preload", "Preload that keeps the wanted force at this speed.", "N", "F_0req"),
            Output("closed_force", "Spring and load at full lift, without inertia.", "N", "F_h"),
            Output("effective_mass", "Moving mass with a third of the spring.", "kg", "m_e"),
        ),
        formulas=(
            "F(φ) = F_0 + c·s + F_x + m_e·a, a = s''·ω², s'' = d²s/dφ²",
            "m_e = m + m_s/3, ω = π·n/30, F_h = F_0 + c·h + F_x",
            "F_min = min F(φ), F_max = max F(φ)",
            "F_0req = max(F_R − c·s − F_x − m_e·a) over the stroke, not below 0",
            "n_a = (30/π)·min √((F_0 + c·s + F_x)/(m_e·|s''|)) where s'' < 0",
        ),
        assumptions=(
            "Stiff parts. The third of the spring mass holds as long as the spring itself does not vibrate.",
            "Rise and return with the same law and angle have the same forces.",
        ),
        limitations=(
            "Elastic valve gears lift off earlier. A usual reserve is a lift-off speed well above the highest speed.",
            "The force acts along the line of motion; mechanical/M-8007 gives the force square to the cam.",
        ),
        sources=(BALANCE, MOTION),
        related=("mechanical/M-8001", "mechanical/M-8007", "mechanical/M-8009", "mechanical/M-5101"),
        formula=_formula,
    )
)

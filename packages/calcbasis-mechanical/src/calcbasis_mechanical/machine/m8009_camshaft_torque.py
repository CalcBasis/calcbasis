"""mechanical/M-8009 — torque that a cam needs on its shaft."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._cam import (
    ANGLE,
    BALANCE,
    DIRECTION,
    FORCES,
    LAW,
    LIFT,
    MOTION,
    POSITION,
    SPEED,
    closing_force,
    mass_of,
    position_of,
    stroke_of,
)
from ._motion import RPM, efficiency

CALC_ID = "mechanical/M-8009"


def _formula(v, ctx):
    x = position_of(CALC_ID, v)
    stroke, closing = stroke_of(v), closing_force(v)
    omega, eta = v["speed"] * RPM, v["efficiency"]
    unit = mass_of(v) * 1e-3 * omega**2

    def force(state):
        return closing(state[0]) + unit * state[2]

    def torque(state, _=0.0):
        value = force(state) * state[1] / 1000.0
        return value / eta if value > 0.0 else value * eta

    here = stroke.at(x)
    high, top = stroke.highest(torque)
    low, bottom = stroke.highest(lambda state, _: -torque(state))
    least, _ = stroke.highest(lambda state, _: -force(state))
    if least > 0.0:
        ctx.warn(
            "lifts_off",
            "The follower loses contact in this stroke, see mechanical/M-8008. The torque holds only with contact.",
        )
    sign = -1.0 if stroke.falling else 1.0
    lift = v["lift"]
    work = sign * ((v["preload"] + v["load"]) * lift + v["spring_rate"] * lift**2 / 2.0) / 1000.0
    return {
        "torque": torque(here),
        "follower_force": force(here),
        "largest_torque": high,
        "largest_torque_position": top * v["cam_angle"],
        "smallest_torque": -low,
        "smallest_torque_position": bottom * v["cam_angle"],
        "stroke_work": work,
        "mean_torque": work / stroke.angle,
        "peak_power": max(high, 0.0) * omega / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Camshaft torque",
        version="1.0.0",
        summary=(
            "Torque on a camshaft from spring, load and inertia of the follower at a position and its largest and smallest value "
            "over the stroke."
        ),
        keywords=(
            "cam torque",
            "cam drive power",
            "camshaft torque",
            "凸轮轴扭矩",
            "凸轮驱动力矩",
            "凸轮轴力矩",
        ),
        inputs=(LAW, LIFT, ANGLE, POSITION, SPEED, *FORCES, efficiency(text="Efficiency of cam and guide."), DIRECTION),
        outputs=(
            Output("torque", "Torque at this position; negative when the follower drives the cam.", "N*m", "T"),
            Output("follower_force", "Force along the follower at this position.", "N", "F"),
            Output("largest_torque", "Largest torque in the stroke.", "N*m", "T_max"),
            Output("largest_torque_position", "Cam angle at which it occurs.", "deg", "φ_1"),
            Output("smallest_torque", "Smallest torque in the stroke.", "N*m", "T_min"),
            Output("smallest_torque_position", "Cam angle at which it occurs.", "deg", "φ_2"),
            Output("stroke_work", "Work against spring and load in the stroke.", "J", "W"),
            Output("mean_torque", "Mean torque in the stroke without losses.", "N*m", "T_m"),
            Output("peak_power", "Largest power of the camshaft.", "kW", "P_max"),
        ),
        formulas=(
            "F = F_0 + c·s + F_x + m_e·s''·ω², m_e = m + m_s/3, ω = π·n/30",
            "T_0 = F·s', s' = ds/dφ, s'' = d²s/dφ²",
            "T = T_0/η if T_0 > 0, else T = T_0·η",
            "W = (F_0 + F_x)·h + c·h²/2, with a minus sign in the return",
            "T_m = W/β, P_max = T_max·ω",
        ),
        assumptions=("The follower stays on the cam, and speed is constant.",),
        limitations=(
            "For several cams on one shaft add the torques at the same shaft position.",
            "The torque changes its sign in every turn, so gears in the drive can rattle.",
        ),
        sources=(BALANCE, MOTION),
        related=("mechanical/M-8008", "mechanical/M-8001", "mechanical/M-7309"),
        formula=_formula,
    )
)

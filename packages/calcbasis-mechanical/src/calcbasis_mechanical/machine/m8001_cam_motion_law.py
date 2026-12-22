"""mechanical/M-8001 — motion of a cam follower: lift, speed, acceleration and jerk."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._cam import ANGLE, DIRECTION, LAW, LIFT, MOTION, SPEED, STEPS, position_of, stroke_of
from ._motion import RPM

CALC_ID = "mechanical/M-8001"


def _formula(v, ctx):
    x = position_of(CALC_ID, v)
    stroke = stroke_of(v)
    omega = v["speed"] * RPM
    lift, s1, s2, s3 = stroke.at(x)
    h, b = v["lift"], stroke.angle
    speed, _ = stroke.highest(lambda state, _: abs(state[1]))
    push, _ = stroke.highest(lambda state, _: abs(state[2]))
    result = {
        "displacement": lift,
        "velocity": s1 * omega / 1000.0,
        "acceleration": s2 * omega**2 / 1000.0,
        "largest_velocity": speed * omega / 1000.0,
        "largest_acceleration": push * omega**2 / 1000.0,
        "velocity_factor": speed * b / h,
        "acceleration_factor": push * b**2 / h,
        "stroke_time": b / omega,
        "velocity_ratio": s1,
        "acceleration_ratio": s2,
    }
    if v["motion_law"] in STEPS:
        if v["motion_law"] == "constant_velocity":
            ctx.warn(
                "shock", "The speed jumps at both ends, so the follower hits the cam. Use this law for slow cams only."
            )
        else:
            ctx.warn(
                "acceleration_step",
                "The acceleration jumps, which excites vibration. Prefer a smooth law for fast cams.",
            )
    else:
        jerk, _ = stroke.highest(lambda state, _: abs(state[3]))
        result.update(
            jerk=s3 * omega**3 / 1000.0,
            largest_jerk=jerk * omega**3 / 1000.0,
            jerk_factor=jerk * b**3 / h,
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cam follower motion laws",
        version="1.0.0",
        summary=(
            "Lift, speed, acceleration and jerk of a cam follower for eight motion laws, with the characteristic factors that "
            "make the laws comparable."
        ),
        keywords=(
            "cam motion law",
            "cycloidal motion",
            "modified sine",
            "modified trapezoid",
            "3-4-5 polynomial",
            "simple harmonic motion cam",
            "凸轮运动规律",
            "从动件运动规律",
            "摆线运动",
            "修正正弦",
            "修正梯形",
        ),
        inputs=(
            LAW,
            LIFT,
            ANGLE,
            Param(
                "position",
                "Cam angle from the start of the stroke at which the values are wanted.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=360.0,
            ),
            SPEED,
            DIRECTION,
        ),
        outputs=(
            Output("displacement", "Lift at this position.", "mm", "s"),
            Output("velocity", "Speed of the follower, positive away from the cam.", "m/s", "v"),
            Output("acceleration", "Acceleration of the follower.", "m/s**2", "a"),
            Output("jerk", "Jerk of the follower.", "m/s**3", "j"),
            Output("largest_velocity", "Largest speed in the stroke.", "m/s", "v_max"),
            Output("largest_acceleration", "Largest acceleration in the stroke.", "m/s**2", "a_max"),
            Output("largest_jerk", "Largest jerk in the stroke.", "m/s**3", "j_max"),
            Output("velocity_factor", "Largest speed over the mean speed.", "1", "C_v"),
            Output("acceleration_factor", "Largest acceleration without dimensions.", "1", "C_a"),
            Output("jerk_factor", "Largest jerk without dimensions.", "1", "C_j"),
            Output("stroke_time", "Time for the stroke.", "s", "t"),
            Output("velocity_ratio", "Lift per angle of the cam in radians, first derivative.", "mm", "s_1"),
            Output("acceleration_ratio", "Second derivative of the lift by the angle in radians.", "mm", "s_2"),
        ),
        formulas=(
            "x = φ/β, s = h·f(x), v = h·f'(x)·ω/β, a = h·f''(x)·ω²/β², j = h·f'''(x)·ω³/β³",
            "constant velocity: f = x; harmonic: f = (1 − cos(π·x))/2",
            "parabolic: f = 2·x² for x ≤ 1/2, then f = 1 − 2·(1 − x)²",
            "cycloidal: f = x − sin(2·π·x)/(2·π)",
            "3-4-5: f = 10·x³ − 15·x⁴ + 6·x⁵; 4-5-6-7: f = 35·x⁴ − 84·x⁵ + 70·x⁶ − 20·x⁷",
            "modified trapezoid: f'' = C_a·sin(4·π·x) up to 1/8, C_a up to 3/8, then cosine",
            "modified sine: f'' = C_a·sin(4·π·x) up to 1/8, then C_a·cos(4·π·(x − 1/8)/3)",
            "C_a = 8·π/(2 + π) for the modified trapezoid, C_a = 4·π²/(4 + π) for the modified sine",
            "v_max = C_v·h·ω/β, a_max = C_a·h·ω²/β², j_max = C_j·h·ω³/β³, t = β/ω, ω = π·n/30",
            "return: s = h·(1 − f), with the other sign for v, a and j",
        ),
        assumptions=("The follower keeps contact and is stiff, and the cam turns at constant speed.",),
        limitations=("Values just at a step of the acceleration are those on the side before it.",),
        sources=(MOTION,),
        related=("mechanical/M-8003", "mechanical/M-8005", "mechanical/M-8008"),
        formula=_formula,
    )
)

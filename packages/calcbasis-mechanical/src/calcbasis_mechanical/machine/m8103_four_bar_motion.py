"""mechanical/M-8103 — four-bar linkage: velocities, accelerations and torque ratio."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._linkage import ASSEMBLY, CRANK_ANGLE, FOUR_BAR, FOUR_BARS, POINT, bars, solve
from ._motion import RPM

CALC_ID = "mechanical/M-8103"


def _formula(v, ctx):
    a, b, c, _ = bars(v)
    phi, theta, psi = solve(CALC_ID, v)
    sine = math.sin(theta - psi)
    if abs(sine) < 1e-6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: coupler and output arm lie in one line; the speeds are not determined here.",
            hint="Choose another crank angle.",
        )
    omega, epsilon = v["speed"] * RPM, v["crank_acceleration"]
    w3 = a * omega * math.sin(psi - phi) / (b * sine)
    w4 = a * omega * math.sin(theta - phi) / (c * sine)
    e3 = (
        c * w4**2
        - a * epsilon * math.sin(phi - psi)
        - a * omega**2 * math.cos(phi - psi)
        - b * w3**2 * math.cos(theta - psi)
    ) / (b * sine)
    e4 = (
        c * w4**2 * math.cos(psi - theta)
        - a * epsilon * math.sin(phi - theta)
        - a * omega**2 * math.cos(phi - theta)
        - b * w3**2
    ) / (c * sine)
    ratio = a * math.sin(theta - phi) / (c * sine)
    result = {
        "speed_ratio": ratio,
        "coupler_speed": w3,
        "output_speed": w4,
        "coupler_acceleration": e3,
        "output_acceleration": e4,
        "pin_velocity": c * abs(w4) / 1000.0,
    }
    if v["point_distance"] is not None:
        p, at = v["point_distance"], theta + math.radians(v["point_angle"])
        vx = -a * omega * math.sin(phi) - p * w3 * math.sin(at)
        vy = a * omega * math.cos(phi) + p * w3 * math.cos(at)
        ax = -a * (epsilon * math.sin(phi) + omega**2 * math.cos(phi)) - p * (e3 * math.sin(at) + w3**2 * math.cos(at))
        ay = a * (epsilon * math.cos(phi) - omega**2 * math.sin(phi)) + p * (e3 * math.cos(at) - w3**2 * math.sin(at))
        result["point_velocity"], result["point_acceleration"] = (
            math.hypot(vx, vy) / 1000.0,
            math.hypot(ax, ay) / 1000.0,
        )
    if v["output_torque"] is not None:
        result["crank_torque"] = v["output_torque"] * ratio
    acute = math.degrees(math.asin(min(1.0, abs(sine))))
    if acute < 40.0:
        ctx.warn(
            "small_transmission_angle", f"The transmission angle is {acute:.3g}° here. Forces in the pins grow quickly."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Four-bar linkage: speeds, accelerations and torque",
        version="1.0.0",
        summary="Angular speeds and accelerations of coupler and output arm, motion of a coupler point and torque at the crank.",
        keywords=(
            "four-bar velocity",
            "four-bar acceleration",
            "mechanical advantage linkage",
            "coupler point velocity",
            "四杆机构速度",
            "四杆机构加速度",
        ),
        inputs=(
            *FOUR_BARS,
            CRANK_ANGLE,
            ASSEMBLY,
            Param("speed", "Speed of the crank, positive counter-clockwise.", unit="rpm", symbol="n"),
            Param(
                "crank_acceleration",
                "Angular acceleration of the crank.",
                unit="rad/s**2",
                symbol="ε_1",
                default=0.0,
                default_reason="the crank turns at constant speed",
            ),
            *POINT,
            Param(
                "output_torque", "Torque that the output arm has to deliver.", unit="N*m", symbol="T_3", required=False
            ),
        ),
        outputs=(
            Output("speed_ratio", "Speed of the output arm over speed of the crank.", "1", "i"),
            Output("coupler_speed", "Angular speed of the coupler.", "rad/s", "ω_2"),
            Output("output_speed", "Angular speed of the output arm.", "rad/s", "ω_3"),
            Output("coupler_acceleration", "Angular acceleration of the coupler.", "rad/s**2", "ε_2"),
            Output("output_acceleration", "Angular acceleration of the output arm.", "rad/s**2", "ε_3"),
            Output("pin_velocity", "Speed of the pin between coupler and output arm.", "m/s", "v_B"),
            Output("point_velocity", "Speed of the coupler point.", "m/s", "v_P"),
            Output("point_acceleration", "Acceleration of the coupler point.", "m/s**2", "a_P"),
            Output("crank_torque", "Torque at the crank, without friction and inertia.", "N*m", "T_1"),
        ),
        formulas=(
            "θ, ψ: angles of coupler and output arm as in M-8102, ω_1 = π·n/30",
            "ω_2 = ω_1·a·sin(ψ − φ)/(b·sin(θ − ψ)), ω_3 = ω_1·a·sin(θ − φ)/(c·sin(θ − ψ)), i = ω_3/ω_1",
            "A_2 = c·ω_3² − a·ε_1·sin(φ − ψ) − a·ω_1²·cos(φ − ψ) − b·ω_2²·cos(θ − ψ)",
            "A_3 = c·ω_3²·cos(ψ − θ) − a·ε_1·sin(φ − θ) − a·ω_1²·cos(φ − θ) − b·ω_2²",
            "ε_2 = A_2/(b·sin(θ − ψ)), ε_3 = A_3/(c·sin(θ − ψ)), v_B = c·|ω_3|",
            "v_P, a_P: first and second derivative of a·(cos φ, sin φ) + p·(cos(θ + δ), sin(θ + δ))",
            "T_1 = T_3·i",
        ),
        assumptions=("Rigid bars in one plane and pins without play or friction.",),
        limitations=(
            "The torque leaves out the inertia of the bars, which can matter more than the load at high speed.",
        ),
        sources=(FOUR_BAR,),
        related=("mechanical/M-8102", "mechanical/M-8104"),
        formula=_formula,
    )
)

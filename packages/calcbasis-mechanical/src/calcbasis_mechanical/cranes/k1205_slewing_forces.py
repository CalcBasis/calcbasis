"""mechanical/K-1205 — forces on the load of a slewing crane (IS 807)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, INDIAN, STATICS, is807, positive

CALC_ID = "mechanical/K-1205"


def _formula(v, ctx):
    mass, radius = v["load_mass"], v["radius"]
    speed = 2.0 * math.pi * v["slewing_speed"] / 60.0 * radius
    outward = mass * speed**2 / radius
    beta = 0.006 * math.sqrt(60.0 * speed)
    weight = mass * GRAVITY
    simple = beta * weight
    acceleration = speed / v["start_time"]
    tangential = mass * acceleration
    side = max(simple, tangential)
    if acceleration > 0.6 * (1.0 + 1e-9):
        ctx.warn("fast_start", "The jib head accelerates faster than 0.6 m/s², the upper value of IS 807.")
    return {
        "side_force": side,
        "outward_force": outward,
        "resultant": math.hypot(side, outward),
        "head_speed": speed,
        "force_factor": beta,
        "factor_force": simple,
        "acceleration": acceleration,
        "start_force": tangential,
        "slewing_moment": side * radius,
        "outward_angle": math.degrees(math.atan(outward / weight)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Forces from slewing on the load of a crane",
        version="1.0.0",
        summary="Side force when a crane starts to slew or stops, and outward force while it turns, both on the load at the jib head, by IS 807.",
        keywords=(
            "slewing crane inertia force",
            "centrifugal force crane load",
            "jib head acceleration",
            "slewing acceleration time 5 to 10 s",
            "tower crane slewing moment",
            "IS 807",
            "起重机回转惯性力",
            "回转离心力",
            "臂架头部 切向力",
        ),
        inputs=(
            positive(
                "load_mass",
                "Hook load, with the mass of the jib referred to the jib head if you want to count it.",
                "t",
                "m",
            ),
            positive("radius", "Slewing radius of the load.", "m", "R"),
            positive("slewing_speed", "Slewing speed in turns per minute.", "rpm", "n"),
            positive(
                "start_time",
                "Time to reach full slewing speed, usually 5 to 10 s.",
                "s",
                "t_a",
                required=False,
                default=5.0,
                default_reason="shortest usual time of IS 807",
            ),
        ),
        outputs=(
            Output("side_force", "Side force at the jib head, the larger of both ways.", "kN", "H"),
            Output("outward_force", "Outward force at full speed.", "kN", "F"),
            Output("resultant", "Both forces together.", "kN", "F_r"),
            Output("head_speed", "Speed of the jib head.", "m/s", "V"),
            Output("force_factor", "Side force over weight, by the simple rule.", "1", "β"),
            Output("factor_force", "Side force by the simple rule.", "kN", "H_1"),
            Output("acceleration", "Acceleration of the jib head.", "m/s**2", "a"),
            Output("start_force", "Side force from the start time.", "kN", "H_2"),
            Output("slewing_moment", "Moment of the side force about the slewing axis.", "kN*m", "M_z"),
            Output("outward_angle", "Angle of the rope to the outside at full speed.", "deg", "θ"),
        ),
        formulas=(
            "V = 2π·n·R",
            "β = 0.006·√V with V in m/min, H_1 = β·m·g",
            "a = V/t_a, H_2 = m·a, H = max(H_1, H_2)",
            "F = m·V²/R, F_r = √(H² + F²)",
            "M_z = H·R, θ = arctan(F/(m·g))",
        ),
        assumptions=(
            "The load acts at the end point of the jib.",
            "The resultant counts full speed and the end of the start at the same time.",
        ),
        limitations=(
            INDIAN,
            "Forces on the jib, the counterweight and the machinery are not included. Refer their mass to the jib head or calculate them separately.",
            "A load that swings after a fast start gives larger forces than shown here.",
            "Wind on the load and on the jib comes on top.",
        ),
        sources=(
            is807(
                "6.1.3.1 to 6.1.3.3", "Factor for slewing, outward force, and usual values for the start of slewing."
            ),
            STATICS,
        ),
        related=(
            "mechanical/K-1201",
            "mechanical/K-1401",
            "mechanical/K-7002",
        ),
        formula=_formula,
    )
)

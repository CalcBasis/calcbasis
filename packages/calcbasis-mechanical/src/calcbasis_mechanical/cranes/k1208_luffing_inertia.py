"""mechanical/K-1208 — inertia forces of a luffing boom."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DYNAMICS, GRAVITY, INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-1208"


def _formula(v, ctx):
    long, mass, load = v["boom_length"], v["boom_mass"], v["load_mass"]
    middle = v["boom_centre"] if v["boom_centre"] is not None else long / 2.0
    angle = math.radians(v["boom_angle"])
    pull = v["head_speed"] / v["time"]
    if not 0.1 <= pull <= 0.6:
        ctx.warn("unusual_acceleration", "IS 807 gives 0.1 to 0.6 m/s² at the boom head for a normal crane.")
    rate = pull / long
    boom = mass * (middle**2 + long**2 / 12.0)
    level = v["load_path"] == "level"
    hung = load * long**2 * (math.sin(angle) ** 2 if level else 1.0)
    still = mass * middle * GRAVITY * math.cos(angle)
    if not level:
        still += load * long * GRAVITY * math.cos(angle)
    moment = (boom + hung) * rate
    return {
        "acceleration": pull,
        "angular_acceleration": rate,
        "boom_inertia": boom,
        "load_inertia": hung,
        "boom_moment": boom * rate,
        "load_moment": hung * rate,
        "moment": moment,
        "static_moment": still,
        "ratio": 100.0 * moment / still,
        "head_force": moment / long,
        "load_push": load * pull * math.sin(angle),
        "load_lift": 0.0 if level else load * pull * math.cos(angle),
        "inward_force": load * v["head_speed"] ** 2 / long,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Inertia forces of a luffing boom",
        version="1.0.0",
        summary="Moment at the boom foot and forces at the head when a crane starts or stops luffing, for a load that follows the head or moves level, with the acceleration range of IS 807.",
        keywords=(
            "luffing inertia force boom crane",
            "boom luffing acceleration moment",
            "level luffing load inertia",
            "变幅惯性力",
            "臂架 变幅 起制动 惯性力矩",
            "俯仰变幅 水平变幅 惯性载荷",
        ),
        inputs=(
            Param(
                "load_path",
                "Path of the load while the boom luffs: with_head (it rises and falls with the boom head) or level (it stays at one height).",
                kind="choice",
                choices=("with_head", "level"),
                default="with_head",
                default_reason="no level luffing gear",
            ),
            positive("boom_length", "Boom from foot to head.", "m", "L"),
            positive("boom_mass", "Mass of the boom.", "t", "m_b"),
            positive(
                "boom_centre",
                "Centre of the boom mass from the foot. Empty: the middle of the boom.",
                "m",
                "r_b",
                required=False,
            ),
            optional_zero("load_mass", "Load with hook block, hung at the head.", "t", "m_Q", "no load"),
            Param(
                "boom_angle",
                "Angle of the boom above the horizontal.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=89.9,
            ),
            positive("head_speed", "Speed of the boom head on its arc.", "m/s", "v"),
            positive("time", "Time to reach this speed or to stop from it.", "s", "t"),
        ),
        outputs=(
            Output("acceleration", "Acceleration of the boom head on its arc.", "m/s**2", "a"),
            Output("angular_acceleration", "Angular acceleration of the boom.", "rad/s**2", "ε"),
            Output("boom_inertia", "Moment of inertia of the boom about its foot.", "t*m**2", "J_b"),
            Output("load_inertia", "Moment of inertia of the load, seen from the boom foot.", "t*m**2", "J_Q"),
            Output("boom_moment", "Moment at the foot that speeds up the boom.", "kN*m", "M_b"),
            Output("load_moment", "Moment at the foot that speeds up the load.", "kN*m", "M_Q"),
            Output("moment", "Both together.", "kN*m", "M"),
            Output("static_moment", "Moment of the weights at rest that the luffing gear holds.", "kN*m", "M_s"),
            Output("ratio", "Moment of inertia forces over the moment at rest.", "percent", "κ"),
            Output("head_force", "Force across the boom at its head that gives the same moment.", "kN", "F_h"),
            Output("load_push", "Horizontal inertia force of the load.", "kN", "H_Q"),
            Output("load_lift", "Vertical inertia force of the load.", "kN", "V_Q"),
            Output("inward_force", "Force along the boom that keeps the load on the arc at full speed.", "kN", "F_c"),
        ),
        formulas=(
            "a = v/t, ε = a/L",
            "J_b = m_b·(r_b² + L²/12)",
            "J_Q = m_Q·L² (with the head); J_Q = m_Q·L²·sin²φ (level)",
            "M_b = J_b·ε, M_Q = J_Q·ε, M = M_b + M_Q, F_h = M/L",
            "M_s = (m_b·r_b + m_Q·L)·g·cos φ (with the head); M_s = m_b·r_b·g·cos φ (level)",
            "κ = M/M_s",
            "H_Q = m_Q·a·sin φ; V_Q = m_Q·a·cos φ (with the head), 0 (level); F_c = m_Q·v²/L",
        ),
        assumptions=(
            "The speed grows evenly, and boom and drive are stiff.",
            "The boom mass is spread along its length like a slender rod.",
            "The load keeps up with the boom head and does not swing.",
        ),
        limitations=(
            INDIAN,
            "A load on a long rope swings, and its force can reach twice the value here. See the page for load swing.",
            "Drums, motors and gears of the luffing drive have inertia of their own. Add it at the drive.",
            "IS 807 prints a factor for level luffing that is ten times the one for travelling. This page does not use it, because it gives forces near the full weight.",
            "The level path has no speed terms. Close to the lowest boom angle the gear can add some force.",
        ),
        sources=(
            is807("clause 6.1.3.2", "Acceleration of 0.1 to 0.6 m/s² at the jib head in a time of 5 to 10 s."),
            DYNAMICS,
        ),
        related=("mechanical/K-1204", "mechanical/K-1206", "mechanical/K-4206", "mechanical/K-4207"),
        formula=_formula,
    )
)

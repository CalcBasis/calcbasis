"""mechanical/K-4308 — force to turn a jib crane by hand."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4308"


def _formula(v, ctx):
    load, arm = v["load_mass"], v["jib_mass"]
    radius, center = v["radius"], v["jib_center"]
    hang = GRAVITY * (load * radius + arm * center)  # kN·m
    side = hang / v["bearing_distance"]
    down = GRAVITY * (load + arm + v["column_mass"])
    rub = v["friction"] * (down * v["thrust_diameter"] + 2.0 * side * v["journal_diameter"]) / 2000.0
    lean = hang * math.sin(math.radians(v["tilt"]))
    inertia = load * radius**2 + 4.0 / 3.0 * arm * center**2
    start = inertia * v["hook_speed"] / (radius * v["start_time"])
    lever = v["push_radius"] if v["push_radius"] is not None else radius
    if lean > rub:
        ctx.warn("jib_drifts", "The jib turns by itself to its lowest place. Set the column upright or add a brake.")
    total = rub + lean + start
    result = {
        "side_force": side,
        "vertical_force": down,
        "friction_torque": rub,
        "tilt_torque": lean,
        "start_torque": start,
        "steady_push": (rub + lean) * 1000.0 / lever,
        "start_push": total * 1000.0 / lever,
        "largest_tilt": math.degrees(math.asin(min(1.0, rub / hang))),
    }
    if v["push_limit"] is not None and result["start_push"] > v["push_limit"]:
        ctx.warn("push_too_hard", "Turning needs more force than you allow. Use a motor or roller bearings.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hand force to turn a jib crane",
        version="1.0.0",
        summary="Friction in the bearings of a jib crane, the torque from a leaning column and from starting, and the push at the load that turns the jib by hand.",
        keywords=(
            "jib crane slewing resistance",
            "manual jib crane push force",
            "jib crane drifts by itself",
            "悬臂吊 回转阻力",
            "悬臂起重机 手动 推力",
            "悬臂吊 立柱倾斜 自转",
        ),
        inputs=(
            positive("load_mass", "Mass of load and hoist.", "t", "m_Q"),
            positive("radius", "Radius of the load.", "m", "R"),
            optional_zero("jib_mass", "Mass of the jib.", "t", "m_a", "left out"),
            optional_zero("jib_center", "Its center from the turning axis.", "m", "x_a", "on the axis"),
            optional_zero("column_mass", "Mass of the column if it turns too.", "t", "m_c", "column stands still"),
            positive("bearing_distance", "Height between the lower and the upper bearing.", "m", "h"),
            positive("journal_diameter", "Diameter on which the side bearings rub or roll.", "mm", "d_r"),
            positive("thrust_diameter", "Mean diameter of the thrust bearing.", "mm", "d_a"),
            Param(
                "friction",
                "Friction number of the bearings at these diameters.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "tilt",
                "Lean of the turning axis.",
                unit="deg",
                symbol="γ",
                default=0.0,
                default_reason="axis upright",
                hard_min=0.0,
                hard_max=10.0,
            ),
            optional_zero("hook_speed", "Speed of the load along its circle.", "m/s", "v", "very slow start"),
            positive("start_time", "Time to reach this speed.", "s", "t_a", default=3.0, default_reason="gentle start"),
            positive("push_radius", "Radius at which you push. Empty: at the load.", "m", "R_p", required=False),
            positive("push_limit", "Largest push that you allow.", "N", "F_l", required=False),
        ),
        outputs=(
            Output("side_force", "Side force at each bearing.", "kN", "H"),
            Output("vertical_force", "Weight on the thrust bearing.", "kN", "V"),
            Output("friction_torque", "Torque of friction.", "kN*m", "M_f"),
            Output("tilt_torque", "Largest torque from the lean.", "kN*m", "M_t"),
            Output("start_torque", "Torque to speed up.", "kN*m", "M_a"),
            Output("steady_push", "Push to keep it moving, at the worst place.", "N", "F_1"),
            Output("start_push", "Push to start it there.", "N", "F_2"),
            Output("largest_tilt", "Lean from which the jib turns by itself.", "deg", "γ_1"),
        ),
        formulas=(
            "M = g·(m_Q·R + m_a·x_a), H = M/h, V = g·(m_Q + m_a + m_c)",
            "M_f = μ·(V·d_a/2 + 2·H·d_r/2)",
            "M_t = M·sin γ, sin γ_1 = M_f/M",
            "M_a = (m_Q·R² + 4/3·m_a·x_a²)·v/(R·t_a)",
            "F_1 = (M_f + M_t)/R_p, F_2 = (M_f + M_t + M_a)/R_p",
        ),
        assumptions=(
            "All bearings have the same friction number. The jib is an even bar that starts at the axis.",
            "The lean works fully when the jib stands across the direction of the lean.",
        ),
        limitations=(
            "The column bends under the load, which adds to the lean. Add the slope of the column at its head.",
            "Friction at rest can be larger than in motion. Old grease in the cold makes it larger still.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4306", "mechanical/K-4301", "mechanical/K-4305", "mechanical/K-1206"),
        formula=_formula,
    )
)

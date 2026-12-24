"""mechanical/K-4208 — forces in a double-lever jib."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4208"


def _formula(v, ctx):
    boom, front, rear, tie = v["boom_length"], v["front_length"], v["rear_length"], v["tie_length"]
    cx, cy = -v["tie_back"], v["tie_height"]
    angle = math.radians(v["boom_angle"])
    ax, ay = boom * math.cos(angle), boom * math.sin(angle)
    dx, dy = ax - cx, ay - cy
    gap = math.hypot(dx, dy)
    along = (gap * gap + tie * tie - rear * rear) / (2.0 * gap)
    rest = tie * tie - along * along
    if rest <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: tie and jib do not meet at this boom angle.",
            hint="Check the length and the fixed point of the tie, or take another boom angle.",
        )
    up = math.sqrt(rest)
    bx, by = cx + (along * dx - up * dy) / gap, cy + (along * dy + up * dx) / gap
    way = math.atan2(by - ay, bx - ax) - math.radians(v["jib_angle"])
    ux, uy = math.cos(way), math.sin(way)
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    side = v["side_force"]
    own = v["jib_mass"] * GRAVITY
    # Moment about the joint A, positive when it tips the head down.
    tip = load * front * ux + side * front * uy + own * v["jib_center"] * ux
    tx, ty = (cx - bx) / tie, (cy - by) / tie
    lever = (bx - ax) * ty - (by - ay) * tx
    pull = tip / lever
    push_x, push_y = side + pull * tx, -load - own + pull * ty
    trunk = v["boom_mass"] * GRAVITY
    hold = -(ax * push_y - ay * push_x) + trunk * v["boom_center"] * math.cos(angle)
    result = {
        "head_radius": ax + front * ux,
        "head_height": ay + front * uy,
        "jib_slope": math.degrees(math.atan2(uy, ux)),
        "total_pull": pull,
        "tie_force": pull - v["rope_pull"],
        "joint_force": math.hypot(push_x, push_y),
        "boom_axial": -(push_x * math.cos(angle) + push_y * math.sin(angle)),
        "jib_moment": tip,
        "foot_moment": hold,
    }
    if v["drive_lever"] is not None:
        result["drive_force"] = hold / v["drive_lever"]
    if result["tie_force"] < 0.0:
        ctx.warn("tie_compressed", "The tie bar is pressed. It then needs a buckling check.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Double-lever jib: forces in boom, jib and tie",
        version="1.0.0",
        summary="Forces in the tie bar, at the joint and along the boom of a level-luffing crane at one boom angle, with the moment about the boom foot and the force of the luffing drive.",
        keywords=(
            "double lever jib forces",
            "level luffing crane tie bar force",
            "portal crane boom jib joint force",
            "四连杆 组合臂架 内力",
            "象鼻梁 大拉杆 受力",
            "门座起重机 臂架 变幅 齿条力",
        ),
        inputs=(
            positive("boom_length", "Length of the boom from its foot to the joint with the jib.", "m", "L"),
            positive("front_length", "Length of the jib from this joint to its head.", "m", "f"),
            positive("rear_length", "Length from this joint back to the tie bar.", "m", "r"),
            Param(
                "jib_angle",
                "Angle between front and rear arm of the jib, on the upper side.",
                unit="deg",
                symbol="γ",
                default=180.0,
                default_reason="straight jib",
                hard_min=90.0,
                hard_max=270.0,
            ),
            positive("tie_length", "Length of the tie bar.", "m", "l"),
            Param("tie_back", "Fixed end of the tie bar behind the boom foot.", unit="m", symbol="x_C"),
            Param("tie_height", "Its height above the boom foot.", unit="m", symbol="y_C"),
            Param("boom_angle", "Boom angle above the ground.", unit="deg", symbol="θ", hard_min=0.0, hard_max=100.0),
            positive("load_mass", "Mass of load and hook block or grab.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "side_force",
                "Horizontal force at the head from a swinging load, outward.",
                unit="kN",
                symbol="F_s",
                default=0.0,
                default_reason="load hangs straight down",
            ),
            optional_zero("jib_mass", "Mass of the jib.", "t", "m_j", "left out"),
            Param(
                "jib_center",
                "Its center from the joint, along the front arm. Negative: behind the joint.",
                unit="m",
                symbol="s_j",
                default=0.0,
                default_reason="at the joint",
            ),
            optional_zero("boom_mass", "Mass of the boom.", "t", "m_b", "left out"),
            optional_zero("boom_center", "Its center from the boom foot, along the boom.", "m", "s_b", "at the foot"),
            optional_zero(
                "rope_pull",
                "Pull of the hoist ropes that run from the head over the rear end of the jib and along the tie bar.",
                "kN",
                "S",
                "ropes left out",
            ),
            positive("drive_lever", "Lever of the luffing drive about the boom foot.", "m", "a_z", required=False),
        ),
        outputs=(
            Output("head_radius", "Radius of the head from the boom foot.", "m", "R"),
            Output("head_height", "Height of the head above the boom foot.", "m", "H"),
            Output("jib_slope", "Slope of the front arm. Negative: it points down.", "deg", "δ"),
            Output("total_pull", "Pull of tie bar and ropes together.", "kN", "Z"),
            Output("tie_force", "Force in the tie bar. Positive: tension.", "kN", "F_l"),
            Output("joint_force", "Force in the joint between boom and jib.", "kN", "F_A"),
            Output("boom_axial", "Compression along the boom from this force.", "kN", "N"),
            Output("jib_moment", "Bending moment of the jib at the joint.", "kN*m", "M_A"),
            Output(
                "foot_moment",
                "Moment about the boom foot that the drive must hold. Positive: boom wants down.",
                "kN*m",
                "M_O",
            ),
            Output("drive_force", "Force of the luffing drive.", "kN", "F_z"),
        ),
        formulas=(
            "A = L·(cos θ, sin θ), |B − A| = r, |B − C| = l, C = (−x_C, y_C)",
            "M_A = (φ·m_Q·g·f + m_j·g·s_j)·cos δ + F_s·f·sin δ",
            "Z = M_A/a_B, a_B: distance from A to the line B to C, F_l = Z − S",
            "F_A = |F_s·e_x − (φ·m_Q + m_j)·g·e_y + Z·u|, u = (C − B)/l",
            "M_O = −A × F_A + m_b·g·s_b·cos θ, F_z = M_O/a_z",
        ),
        assumptions=(
            "All forces lie in one plane, and the tie bar has no weight.",
            "The ropes bend over a sheave at the rear end of the jib, so tie bar and ropes share one pull.",
        ),
        limitations=(
            "Counterweight of the boom, wind and forces from luffing are left out of the moment.",
            "Run several boom angles. The drive force can change its sign on the way.",
            "Forces across the plane, such as from slewing, need their own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4207", "mechanical/K-6102", "mechanical/K-1205", "mechanical/K-4001"),
        formula=_formula,
    )
)

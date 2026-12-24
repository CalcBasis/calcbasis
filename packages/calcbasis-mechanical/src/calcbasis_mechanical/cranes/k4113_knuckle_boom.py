"""mechanical/K-4113 — joint moments and cylinder forces of a folding boom crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4113"


def _arm(name, near, far, angle):
    """Length and lever of a cylinder between two pins seen from the joint."""
    turn = math.radians(angle)
    size = math.sqrt(near**2 + far**2 - 2.0 * near * far * math.cos(turn))
    lever = near * far * math.sin(turn) / size
    if lever <= 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the {name} cylinder has no lever about its joint.",
            hint="The angle between the two pins must lie between 0 and 180 degrees.",
        )
    return lever


def _formula(v, ctx):
    inner, outer = v["inner_length"], v["outer_length"]
    c1, c2 = math.cos(math.radians(v["inner_angle"])), math.cos(math.radians(v["outer_angle"]))
    load = v["load_mass"] * v["load_factor"]
    elbow = GRAVITY * c2 * (load * outer + v["outer_mass"] * v["outer_center"])
    foot = elbow + GRAVITY * c1 * ((load + v["outer_mass"]) * inner + v["inner_mass"] * v["inner_center"])
    reach = inner * c1 + outer * c2
    result = {
        "reach": reach,
        "head_height": inner * math.sin(math.radians(v["inner_angle"]))
        + outer * math.sin(math.radians(v["outer_angle"])),
        "elbow_moment": elbow,
        "foot_moment": foot,
        "load_moment": load * GRAVITY * reach,
    }
    for tail, moment, near, far, angle, bore in (
        ("inner", foot, v["inner_near"], v["inner_far"], v["inner_pin_angle"], v["inner_bore"]),
        ("outer", elbow, v["outer_near"], v["outer_far"], v["outer_pin_angle"], v["outer_bore"]),
    ):
        lever = _arm(tail, near / 1000.0, far / 1000.0, angle)
        force = moment / lever
        result[f"{tail}_lever"] = lever * 1000.0
        result[f"{tail}_force"] = force
        if bore is not None:
            result[f"{tail}_pressure"] = abs(force) * 1000.0 / (math.pi * bore**2 / 4.0)
    return result


_PIN = dict(hard_min=0.0, hard_min_exclusive=True, hard_max=180.0)

register(
    Calculation(
        id=CALC_ID,
        name="Folding boom crane: moments and cylinder forces",
        version="1.0.0",
        summary="Moments at the foot joint and the elbow of a truck mounted folding boom crane for one position, and the force and pressure of the inner and outer boom cylinders.",
        keywords=(
            "knuckle boom crane cylinder force",
            "loader crane moments",
            "folding boom truck crane",
            "articulated crane joint moment",
            "随车起重机 折臂 液压缸力",
            "折臂吊 力矩 内臂 外臂",
            "随车吊 变幅缸 折叠缸 压力",
        ),
        inputs=(
            positive("load_mass", "Mass of load and hook.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("inner_length", "Length of the inner boom from the foot joint to the elbow.", "m", "L_1"),
            Param(
                "inner_angle",
                "Its angle above the horizontal.",
                unit="deg",
                symbol="θ_1",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            optional_zero("inner_mass", "Its mass, with the outer cylinder.", "t", "m_1", "left out"),
            optional_zero("inner_center", "Its center from the foot joint.", "m", "s_1", "at the joint"),
            positive(
                "outer_length", "Length of the outer boom with extensions, from the elbow to the hook.", "m", "L_2"
            ),
            Param(
                "outer_angle",
                "Its angle above the horizontal. Negative: it points down.",
                unit="deg",
                symbol="θ_2",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            optional_zero("outer_mass", "Its mass with extensions.", "t", "m_2", "left out"),
            optional_zero("outer_center", "Its center from the elbow.", "m", "s_2", "at the elbow"),
            positive(
                "inner_near", "Inner cylinder: distance of its pin on the column from the foot joint.", "mm", "a_1"
            ),
            positive("inner_far", "Distance of its pin on the inner boom from the foot joint.", "mm", "b_1"),
            Param(
                "inner_pin_angle",
                "Angle between these two lines at the joint, in this position.",
                unit="deg",
                symbol="ψ_1",
                **_PIN,
            ),
            positive(
                "outer_near", "Outer cylinder: distance of its pin on the inner boom from the elbow.", "mm", "a_2"
            ),
            positive("outer_far", "Distance of its pin on the outer boom from the elbow.", "mm", "b_2"),
            Param(
                "outer_pin_angle",
                "Angle between these two lines at the elbow, in this position.",
                unit="deg",
                symbol="ψ_2",
                **_PIN,
            ),
            positive("inner_bore", "Bore of the inner cylinder.", "mm", "D_1", required=False),
            positive("outer_bore", "Bore of the outer cylinder.", "mm", "D_2", required=False),
        ),
        outputs=(
            Output("reach", "Reach from the foot joint.", "m", "R"),
            Output("head_height", "Height of the hook point above the foot joint.", "m", "H"),
            Output("elbow_moment", "Moment at the elbow.", "kN*m", "M_2"),
            Output("foot_moment", "Moment at the foot joint and in the column.", "kN*m", "M_1"),
            Output("load_moment", "Part of it from the load.", "kN*m", "M_Q"),
            Output("inner_lever", "Lever of the inner cylinder.", "mm", "r_1"),
            Output(
                "inner_force",
                "Force of the inner cylinder. Negative: it changes from push to pull or back.",
                "kN",
                "F_1",
            ),
            Output("inner_pressure", "Pressure on its full bore.", "MPa", "p_1"),
            Output("outer_lever", "Lever of the outer cylinder.", "mm", "r_2"),
            Output("outer_force", "Force of the outer cylinder.", "kN", "F_2"),
            Output("outer_pressure", "Pressure on its full bore.", "MPa", "p_2"),
        ),
        formulas=(
            "R = L_1·cos θ_1 + L_2·cos θ_2, H = L_1·sin θ_1 + L_2·sin θ_2",
            "M_2 = g·cos θ_2·(φ·m_Q·L_2 + m_2·s_2)",
            "M_1 = M_2 + g·cos θ_1·[(φ·m_Q + m_2)·L_1 + m_1·s_1], M_Q = φ·m_Q·g·R",
            "r = a·b·sin ψ/√(a² + b² − 2·a·b·cos ψ), F = M/r",
            "p = 4·F/(π·D²)",
        ),
        assumptions=(
            "Each cylinder acts straight between two pins, without extra links.",
            "All parts lie in one upright plane. Friction in the joints is left out.",
        ),
        limitations=(
            "Many cranes move the elbow with a linkage. Its lever then differs from this one.",
            "A cylinder that works on its rod side has a smaller area, so its pressure is higher than shown.",
            "Stability of the truck, slewing and side loads need their own checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4109", "mechanical/K-4101", "mechanical/K-7003", "mechanical/K-6001"),
        formula=_formula,
    )
)

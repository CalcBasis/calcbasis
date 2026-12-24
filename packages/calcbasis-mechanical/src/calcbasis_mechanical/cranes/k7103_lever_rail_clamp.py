"""mechanical/K-7103 — rail clamp with spring and levers."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7103"


def _formula(v, ctx):
    ratio = v["spring_arm"] / v["jaw_arm"]
    spring = v["spring_force"] - v["spring_rate"] * v["jaw_wear"] * ratio
    if spring <= 0.0:
        ctx.warn("spring_empty", "With this wear the spring has no force left, so the clamp does not hold.")
        spring = 0.0
    jaw = spring * ratio * v["efficiency"]
    hold = 2.0 * v["friction"] * jaw
    result = {
        "left_spring": spring,
        "jaw_force": jaw,
        "clamp_hold": hold,
        "total_hold": hold * v["clamps"],
        "pin_load": spring + jaw,
        "lever_moment": spring * v["spring_arm"] / 1000.0,
    }
    if v["storm_force"] is not None:
        need = v["storm_force"] * v["safety"] / v["clamps"]
        result["holding_safety"] = result["total_hold"] / v["storm_force"]
        result["needed_jaw_force"] = need / (2.0 * v["friction"])
        result["needed_spring_force"] = need / (2.0 * v["friction"] * v["efficiency"] * ratio)
        result["needed_spring_force"] += v["spring_rate"] * v["jaw_wear"] * ratio
        if result["holding_safety"] < v["safety"]:
            ctx.warn("does_not_hold", "The clamps do not hold the crane with the asked safety.")
    if v["jaw_area"] is not None:
        result["jaw_pressure"] = jaw * 10.0 / v["jaw_area"]
    if v["lever_modulus"] is not None:
        result["lever_stress"] = result["lever_moment"] * 1000.0 / v["lever_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Spring rail clamp with levers: jaw and holding force",
        version="1.0.0",
        summary="Jaw force and holding force of spring rail clamps on a parked crane, the spring force that the storm asks for, what jaw wear costs, and the loads on pin and levers.",
        keywords=(
            "rail clamp spring lever jaw force",
            "crane rail brake clamping force wear",
            "storm brake rail clamp holding",
            "夹轨器 夹紧力 弹簧",
            "弹簧式 夹轨器 杠杆",
            "夹轨器 钳口 磨损",
        ),
        inputs=(
            positive("spring_force", "Force of the spring with new jaws, clamp closed.", "kN", "S_0"),
            positive("spring_arm", "Spring to the pin of the lever.", "mm", "a"),
            positive("jaw_arm", "Jaw to the pin of the lever.", "mm", "b"),
            Param(
                "efficiency",
                "Part of the force that friction in the pins leaves.",
                symbol="η",
                default=1.0,
                default_reason="no friction in the pins",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "friction",
                "Friction between jaw and rail.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("clamps", "Number of clamps.", None, "n", whole=True),
            optional_zero("spring_rate", "Rate of the spring.", "kN/mm", "c", "spring force stays the same"),
            optional_zero("jaw_wear", "Wear of each jaw and side wear of the rail together.", "mm", "e", "new jaws"),
            positive("storm_force", "Force along the rail that the clamps must hold.", "kN", "F_s", required=False),
            positive("safety", "Safety that you ask for.", None, "ν", default=1.0, default_reason="none asked"),
            positive("jaw_area", "Area of one jaw on the rail.", "cm**2", "A_j", required=False),
            positive("lever_modulus", "Section modulus of a lever at its pin.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("left_spring", "Spring force that is left with this wear.", "kN", "S"),
            Output("jaw_force", "Force of each jaw on the rail.", "kN", "N"),
            Output("clamp_hold", "Holding force of one clamp.", "kN", "H_1"),
            Output("total_hold", "Holding force of all clamps.", "kN", "H"),
            Output("holding_safety", "Holding force over storm force.", "1", "ν_H"),
            Output("needed_jaw_force", "Jaw force that is needed.", "kN", "N_req"),
            Output("needed_spring_force", "Spring force with new jaws that is needed.", "kN", "S_req"),
            Output("pin_load", "Load on the pin of each lever.", "kN", "R"),
            Output("lever_moment", "Moment in the lever at its pin.", "kN*m", "M"),
            Output("lever_stress", "Bending stress there.", "MPa", "σ"),
            Output("jaw_pressure", "Pressure between jaw and rail.", "MPa", "p"),
        ),
        formulas=(
            "S = S_0 − c·e·a/b, N = S·η·a/b",
            "H_1 = 2·μ·N, H = n·H_1, ν_H = H/F_s",
            "N_req = ν·F_s/(2·μ·n), S_req = N_req·b/(η·a) + c·e·a/b",
            "R = S + N, M = S·a, σ = M/W, p = N/A_j",
        ),
        assumptions=(
            "Two levers turn on pins between spring and jaws, and one spring pushes the upper ends apart.",
            "Each lever end moves by the wear times the lever ratio, and c is the force that the spring loses for this movement of each lever.",
        ),
        limitations=(
            "Wet, icy or oily rails hold much less. Take the friction from your code or from a pull test.",
            "Wedge clamps, which close more as the crane moves, work in another way.",
            "The jaws only hold on a rail head that is not worn to a taper.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7101", "mechanical/K-7105", "mechanical/K-7106", "mechanical/K-1401"),
        formula=_formula,
    )
)

"""mechanical/Y-4204 — strap clamp: stud tension, torque and force on the work."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CARR_LANE, STATICS, need, one_of

CALC_ID = "mechanical/Y-4204"


def _formula(v, ctx):
    share = v["heel_distance"] / (v["heel_distance"] + v["work_distance"])
    lever = v["nut_factor"] * v["stud_diameter"] / 1000.0
    one_of(CALC_ID, v, ("work_force", "torque"))
    tension = v["work_force"] / share if v["work_force"] is not None else v["torque"] / lever
    out = {
        "clamping_force": tension * share,
        "stud_tension": tension,
        "heel_load": tension * (1.0 - share),
        "tightening_torque": tension * lever,
        "force_ratio": share,
    }
    if share < 0.5:
        ctx.warn("stud_near_heel", "The stud stands nearer to the heel than to the work: most of its force is wasted.")
    if v["stress_area"] is not None:
        out["stud_stress"] = tension / v["stress_area"]
        if v["allowed_stress"] is not None:
            out["stress_use"] = out["stud_stress"] / v["allowed_stress"]
            if out["stress_use"] > 1.0:
                ctx.warn("stud_overloaded", "The stress in the stud is above the allowed one: take a larger stud.")
    elif v["allowed_stress"] is not None:
        need(CALC_ID, v, ("stress_area",), "the check of the stud")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strap clamp: stud tension, torque and force on the work",
        version="1.0.0",
        summary="Force of a strap clamp on the work, tension and stress of its stud, load on the heel and tightening torque from the positions of stud, heel and work.",
        keywords=(
            "strap clamp",
            "toe clamp",
            "clamp stud torque",
            "lever ratio",
            "压板",
            "螺栓拧紧力矩",
            "杠杆比",
            "夹紧力",
        ),
        inputs=(
            Param(
                "work_force",
                "Force wanted on the work.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque",
                "Tightening torque, if it is known instead.",
                unit="N*m",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heel_distance",
                "Distance from stud to heel support.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_distance",
                "Distance from stud to the point that presses on the work.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stud_diameter",
                "Nominal diameter of the stud.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress_area",
                "Stress area of the stud thread.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nut_factor",
                "Nut factor: torque over tension times diameter.",
                symbol="K",
                required=False,
                default=0.2,
                default_reason="clean dry steel thread",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Stress allowed in the stud.",
                unit="MPa",
                symbol="σ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("clamping_force", "Force on the work.", "N", "F"),
            Output("stud_tension", "Tension in the stud.", "N", "F_s"),
            Output("heel_load", "Load on the heel support.", "N", "F_h"),
            Output("tightening_torque", "Tightening torque.", "N*m", "T"),
            Output("force_ratio", "Force on the work over the tension of the stud.", "1", "r"),
            Output("stud_stress", "Stress in the stud.", "MPa", "σ"),
            Output("stress_use", "Stress over the allowed one.", "1", "u_σ"),
        ),
        formulas=(
            "F = F_s·a/(a + b), F_h = F_s − F",
            "T = K·F_s·d",
            "σ = F_s/A_s",
        ),
        assumptions=(
            "The strap is level and rests on two points, heel and work.",
            "The stud pulls square to the strap.",
        ),
        limitations=(
            "The nut factor scatters by a quarter or more between dry and oiled threads.",
            "Bending of the strap is not checked.",
        ),
        sources=(
            CARR_LANE,
            STATICS,
        ),
        related=(
            "mechanical/Y-4203",
            "mechanical/M-8110",
        ),
        formula=_formula,
    )
)

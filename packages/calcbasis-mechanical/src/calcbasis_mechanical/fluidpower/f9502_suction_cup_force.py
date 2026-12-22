"""mechanical/F-9502 — holding force and safety of vacuum suction cups."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._oil import positive
from ._vacuum import (
    ACCELERATION,
    CUP_COUNT,
    FRICTION,
    LOAD_CASE,
    MASS,
    SCHMALZ_CUP,
    SCHMALZ_FORCE,
    VACUUM,
    cup_area,
    load_without_safety,
)

CALC_ID = "mechanical/F-9502"


def _formula(v, ctx):
    one = 10.0 * cup_area(v["cup_diameter"]) * v["vacuum"]
    total = one * v["cup_count"]
    load = load_without_safety(CALC_ID, v)
    safety, need = total / load, v["required_safety_factor"]
    if safety < need:
        ctx.warn(
            "vacuum_safety_low",
            f"The safety factor is {safety:.2f}, below the required {need:g}. Use more or larger cups, a deeper vacuum "
            "or a gentler movement.",
        )
    return {
        "holding_force": total,
        "force_per_cup": one,
        "safety_factor": safety,
        "load_force": load,
        "largest_mass": v["mass"] * safety / need,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum suction cup holding force and safety",
        version="1.0.0",
        summary=(
            "Holding force F = z·A·p_u of vacuum suction cups and its safety against the load when a part is lifted, "
            "moved sideways or held at an upright face, with the acceleration of the gripper and the friction "
            "between cup and part."
        ),
        keywords=(
            "suction cup force",
            "vacuum gripper",
            "holding force",
            "vacuum lifting",
            "suction pad",
            "safety factor",
            "pick and place",
            "真空吸盘吸力",
            "吸盘吸力",
            "真空吊具",
            "吸附力",
            "吸盘能吸多重",
            "安全系数",
        ),
        inputs=(
            positive("cup_diameter", "Effective diameter of a cup, the inside of its sealing lip.", "mm", "d"),
            CUP_COUNT,
            VACUUM,
            LOAD_CASE,
            MASS,
            ACCELERATION,
            FRICTION,
            Param(
                "required_safety_factor",
                "Safety factor wanted: 1.5 for smooth, dense parts, 2 or more for oily, rough or porous ones and for "
                "parts that are swung.",
                symbol="S_req",
                required=False,
                default=2.0,
                default_reason="value Schmalz recommends; 1.5 is the least for smooth, dense parts",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("holding_force", "Holding force of all cups.", "N", "F"),
            Output("force_per_cup", "Holding force of one cup.", "N", "F_1"),
            Output("safety_factor", "Holding force over the load.", "1", "S"),
            Output("largest_mass", "Largest mass with the required safety.", "kg", "m_max"),
            Output("load_force", "Force the cups have to hold, without safety.", "N", "F_L", intermediate=True),
        ),
        formulas=(
            "F_1 = π·d²/4·p_u, F = z·F_1",
            "F_L = m·(g + a) lifting a level part",
            "F_L = m·(g + a/μ) moving a level part sideways",
            "F_L = m·(g + a)/μ at an upright face",
            "S = F/F_L",
            "m_max = m·S/S_req",
        ),
        assumptions=("Every cup seals and carries the same share of the load.", "g = 9.81 m/s²."),
        limitations=(
            "Cups shrink or grow under load; the maker's force for the type replaces the area when it is lower.",
            "Porous parts leak: the vacuum reached has to be measured in a test.",
            "Lifting devices over people are subject to safety rules of their own.",
        ),
        sources=(SCHMALZ_FORCE, SCHMALZ_CUP),
        related=("mechanical/F-9503", "mechanical/F-9504"),
        formula=_formula,
    )
)

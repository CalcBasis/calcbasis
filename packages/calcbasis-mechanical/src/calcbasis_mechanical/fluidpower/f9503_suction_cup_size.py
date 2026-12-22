"""mechanical/F-9503 — diameter of vacuum suction cups for a load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._vacuum import (
    ACCELERATION,
    CUP_COUNT,
    FRICTION,
    LOAD_CASE,
    MASS,
    SCHMALZ_CUP,
    SCHMALZ_FORCE,
    VACUUM,
    load_without_safety,
)

CALC_ID = "mechanical/F-9503"


def _formula(v, ctx):
    total = load_without_safety(CALC_ID, v) * v["safety_factor"]
    one = total / v["cup_count"]
    area = one / (10.0 * v["vacuum"])
    return {
        "cup_diameter": math.sqrt(400.0 * area / math.pi),
        "holding_force": total,
        "force_per_cup": one,
        "cup_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum suction cup diameter for a load",
        version="1.0.0",
        summary=(
            "Theoretical holding force a vacuum gripper needs for a part that is lifted, moved sideways or held at an "
            "upright face, and the diameter of each suction cup for a number of cups and a vacuum."
        ),
        keywords=(
            "suction cup diameter",
            "suction cup selection",
            "vacuum gripper sizing",
            "number of suction cups",
            "vacuum handling",
            "sheet handling",
            "suction pad size",
            "真空吸盘选型",
            "吸盘直径",
            "吸盘数量",
            "真空搬运",
            "吸盘选多大",
        ),
        inputs=(
            LOAD_CASE,
            MASS,
            ACCELERATION,
            CUP_COUNT,
            VACUUM,
            FRICTION,
            Param(
                "safety_factor",
                "Safety factor: 1.5 for smooth, dense parts, 2 or more for oily, rough or porous ones and for parts "
                "that are swung.",
                symbol="S",
                required=False,
                default=2.0,
                default_reason="value Schmalz recommends; 1.5 is the least for smooth, dense parts",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("cup_diameter", "Smallest effective diameter of each cup.", "mm", "d"),
            Output("holding_force", "Theoretical holding force of all cups, with safety.", "N", "F"),
            Output("force_per_cup", "Theoretical holding force of one cup.", "N", "F_1"),
            Output("cup_area", "Effective area of one cup.", "cm**2", "A_1", intermediate=True),
        ),
        formulas=(
            "F = m·(g + a)·S lifting a level part",
            "F = m·(g + a/μ)·S moving a level part sideways",
            "F = m·(g + a)·S/μ at an upright face",
            "F_1 = F/z, A_1 = F_1/p_u",
            "d = √(4·A_1/π)",
        ),
        assumptions=("Every cup seals and carries the same share of the load.", "g = 9.81 m/s²."),
        limitations=(
            "Take the worst load case of the whole movement, also the emergency stop.",
            "The maker's force for a cup type can be lower than area times vacuum; compare force_per_cup with it.",
            "A thin sheet bends between the cups and may need more of them than the force asks for.",
        ),
        sources=(SCHMALZ_FORCE, SCHMALZ_CUP),
        related=("mechanical/F-9502", "mechanical/F-9504"),
        formula=_formula,
    )
)

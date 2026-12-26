"""mechanical/Z-6504 — belt tension and plies of a bucket elevator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BUCKET_LOAD, BUCKET_MASS, BUCKET_SPACING, DISCHARGE, ELEVATOR_LIFT, PICK_UP, G, elevator_code

CALC_ID = "mechanical/Z-6504"


# slack side tension over the force of the drive
GRIP_FACTOR = {
    ("bare", "screw"): 0.97,
    ("lagged", "screw"): 0.80,
    ("bare", "gravity"): 0.64,
    ("lagged", "gravity"): 0.50,
}


def _formula(v, ctx):
    lift, pull = v["lift"], G / 1000.0
    drive = v["bucket_load"] / v["spacing"] * (lift + PICK_UP[v["discharge"]]) * pull
    weights = (v["belt_line_mass"] + v["bucket_mass"] / v["spacing"]) * lift * pull + drive
    grip = (1.0 + GRIP_FACTOR[v["pulley"], v["take_up"]]) * drive
    highest = max(weights, grip)
    out = {
        "belt_tension": highest,
        "weight_tension": weights,
        "grip_tension": grip,
        "effective_tension": drive,
        "take_up_tension": highest - weights,
    }
    if v["belt_width"] is not None:
        out["tension_per_width"] = 1000.0 * highest / v["belt_width"]
        if v["ply_strength"] is not None:
            out["plies"] = math.ceil(out["tension_per_width"] / v["ply_strength"] - 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt tension and plies of a bucket elevator",
        version="1.0.0",
        summary="Largest belt tension of a bucket elevator from the hanging weights and from the grip of the head pulley after the Indian code, the pull of the take-up and the number of plies.",
        keywords=(
            "bucket elevator belt tension",
            "elevator belt plies",
            "head pulley slip",
            "take-up",
            "斗式提升机带拉力",
            "提升带",
            "带层数",
            "头轮打滑",
            "胶带斗提",
        ),
        inputs=(
            ELEVATOR_LIFT,
            DISCHARGE,
            Param(
                "belt_line_mass",
                "Mass of the belt per metre.",
                unit="kg/m",
                symbol="m_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            BUCKET_MASS,
            BUCKET_LOAD,
            BUCKET_SPACING,
            Param("pulley", "Surface of the head pulley.", kind="choice", choices=("bare", "lagged")),
            Param("take_up", "Take-up with a screw or with a weight.", kind="choice", choices=("screw", "gravity")),
            Param(
                "belt_width",
                "Width of the belt, for the plies.",
                unit="mm",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ply_strength",
                "Working tension of one ply per width.",
                unit="kN/m",
                symbol="k_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("belt_tension", "Largest tension, the higher of both cases.", "kN", "T_m"),
            Output("weight_tension", "Tension from belt, buckets, material and pick-up.", "kN", "T_A"),
            Output("grip_tension", "Tension that the head pulley needs to drive without slip.", "kN", "T_B"),
            Output("effective_tension", "Force of the drive.", "kN", "T_e"),
            Output(
                "take_up_tension",
                "Tension per run that the take-up must add at the boot; 0 if the weights are enough.",
                "kN",
                "T_0",
            ),
            Output("plies", "Least number of plies.", "1", "z"),
            Output("tension_per_width", "Largest tension per width.", "kN/m", "k_B"),
        ),
        formulas=(
            "T_e = W·g·(H + H_0)/S",
            "T_A = (m_B + m_b/S)·g·H + T_e, T_B = (1 + K)·T_e",
            "T_m = max(T_A, T_B), T_0 = T_m − T_A, z = T_m/(B·k_z)",
        ),
        assumptions=(
            "The elevator is vertical and all buckets of the rising run are filled.",
            "The factor K of the code belongs to half a turn of contact on the head pulley.",
        ),
        limitations=(
            "The bolts of the buckets weaken the belt: use the working tension for a punched belt.",
            "The number of plies must also fit the projection of the bucket and the pulley diameter; see tables 3 and 5 of the code.",
        ),
        sources=(
            elevator_code(
                "Clause 6.2.2, equations A and B",
                "Read for both tensions and the factor K. The formulas are printed without g although the result is given in newtons; g is added here.",
            ),
        ),
        related=(
            "mechanical/Z-6501",
            "mechanical/Z-6503",
            "mechanical/Z-6505",
            "mechanical/Z-3001",
        ),
        formula=_formula,
    )
)

"""mechanical/Y-5510 — number of stands in roll forming."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EDGE_PATH, many

CALC_ID = "mechanical/Y-5510"


def _formula(v, ctx):
    turn = math.radians(v["bend_angle"])
    sine = math.sin(turn) if v["bend_angle"] <= 90.0 else 2.0 - math.sin(turn)
    rise = v["leg_length"] * sine
    length = rise / math.tan(math.radians(v["forming_angle"]))
    needed = many(CALC_ID, length / v["stand_distance"], "stands")
    steps = v["stands"] or needed
    path = v["leg_length"] * turn / steps / v["stand_distance"]
    strain = 100.0 * path**2 / (math.sqrt(1.0 + path**2) + 1.0)
    if steps < needed:
        ctx.warn("too_few_stands", "The edge climbs more steeply than the forming angle: it may stretch and wave.")
    if v["yield_strain"] is not None and strain > v["yield_strain"] * (1.0 + 1e-9):
        ctx.warn("edge_yields", "The edge is stretched past its yield strain between two stands: add stands.")
    return {
        "edge_rise": rise,
        "forming_length": length,
        "needed_stands": needed,
        "step_angle": v["bend_angle"] / steps,
        "edge_strain": strain,
        "actual_angle": math.degrees(math.atan(rise / (steps * v["stand_distance"]))),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Number of stands in roll forming",
        version="1.0.0",
        summary="Length and number of stands to fold a leg in roll forming from the forming angle of its edge, and the mean stretch of the edge between two stands.",
        keywords=(
            "roll forming",
            "number of passes",
            "forming angle",
            "flower pattern",
            "edge strain",
            "辊压成形",
            "冷弯",
            "道次",
            "变形角",
            "边缘应变",
        ),
        inputs=(
            Param(
                "leg_length",
                "Length of the leg that is folded.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_angle",
                "Bend angle of the leg.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param(
                "stand_distance",
                "Distance between two stands.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "forming_angle",
                "Angle at which the edge climbs along the machine.",
                unit="deg",
                symbol="φ",
                required=False,
                default=1.25,
                default_reason="common target between 1° and 1.5°",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "stands",
                "Number of forming steps, to check a machine.",
                symbol="N",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=200,
            ),
            Param(
                "yield_strain",
                "Yield strain of the strip.",
                unit="percent",
                symbol="ε_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("edge_rise", "Height that the edge climbs.", "mm", "H"),
            Output("forming_length", "Length for the forming angle.", "mm", "L"),
            Output("needed_stands", "Forming steps for this length.", "1", "N_x"),
            Output("step_angle", "Mean bend angle per step.", "deg", "Δθ"),
            Output("edge_strain", "Mean stretch of the edge between two stands.", "percent", "ε_e"),
            Output("actual_angle", "Forming angle with the steps used.", "deg", "φ_u"),
        ),
        formulas=(
            "H = a·sin θ up to 90°, a·(2 − sin θ) above",
            "L = H/tan φ, N_x = ⌈L/d⌉",
            "Δθ = θ/N",
            "ε_e = √(1 + (a·Δθ/d)²) − 1",
        ),
        assumptions=(
            "The leg turns about the bend line, and the bend line runs level.",
            "The bend angle grows by equal steps.",
        ),
        limitations=(
            "The real strip bends mostly just before each stand, so its edge is stretched more than the mean shown.",
            "Radii, several bends at once, thickness and strength call for more stands; add guide and straightening stands.",
        ),
        sources=(EDGE_PATH,),
        related=(
            "mechanical/Y-5101",
            "mechanical/Y-5105",
            "mechanical/Y-5511",
        ),
        formula=_formula,
    )
)

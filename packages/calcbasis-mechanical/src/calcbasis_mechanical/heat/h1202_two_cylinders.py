"""mechanical/H-1202 — heat flow between two long cylinders."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._shapes import AHTT_SHAPE

CALC_ID = "mechanical/H-1202"


def _formula(v, ctx):
    a, b, s = v["first_diameter"], v["second_diameter"], v["axis_distance"]
    inside = v["arrangement"] == "inside"
    gap = (b - a) / 2.0 - s if inside else s - (a + b) / 2.0
    if gap <= 1e-9 * max(a, b):
        raise scope_error(CALC_ID, "the cylinders touch or cut each other.", "Check the diameters and the distance.")
    # arcosh(1 + y) with y worked out from the gap, so that small gaps keep their digits
    if inside:
        y = 2.0 * gap * ((b - a) / 2.0 + s) / (a * b)
    else:
        y = 2.0 * gap * (s + (a + b) / 2.0) / (a * b)
    shape = 2.0 * math.pi / math.log1p(y + math.sqrt(y * (y + 2.0)))
    out = {
        "heat_per_length": v["conductivity"] * shape * (v["first_temperature"] - v["second_temperature"]),
        "shape_factor": shape,
        "resistance": 1.0 / (v["conductivity"] * shape),
        "gap": gap,
    }
    if inside:
        out["offset_ratio"] = shape * math.log(b / a) / (2.0 * math.pi)
        if out["offset_ratio"] > 1.1:
            ctx.warn("off_centre", "The offset raises the heat flow by more than 10 %: centre the pipe with spacers.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two long cylinders, one in the other or side by side: heat flow",
        version="1.0.0",
        summary=(
            "Steady heat flow per length between a pipe and an eccentric shell around it, or between two parallel "
            "pipes in a large solid, with the loss or gain by the offset."
        ),
        keywords=(
            "eccentric cylinders conduction",
            "eccentric insulation heat loss",
            "pipe not centred in its casing",
            "two parallel pipes in soil",
            "heat exchange between buried pipes",
            "shape factor two cylinders",
            "偏心圆管导热",
            "偏心保温热损失",
            "两根平行埋管换热",
            "供回水管之间传热",
            "管道偏心",
        ),
        inputs=(
            Param(
                "arrangement",
                "One cylinder inside the other, or both side by side in a large solid.",
                kind="choice",
                choices=("inside", "side_by_side"),
            ),
            positive(
                "first_diameter",
                "Diameter of the first cylinder; inside: outer diameter of the inner one.",
                "mm",
                "D_1",
            ),
            positive(
                "second_diameter",
                "Diameter of the second cylinder; inside: inner diameter of the outer one.",
                "mm",
                "D_2",
            ),
            Param("axis_distance", "Distance between the two axes.", unit="mm", symbol="s", hard_min=0.0),
            temperature("first_temperature", "Temperature of the surface of the first cylinder.", "t_1"),
            temperature("second_temperature", "Temperature of the surface of the second cylinder.", "t_2"),
            positive("conductivity", "Thermal conductivity of the material between them.", "W/(m*K)", "k"),
        ),
        outputs=(
            Output("heat_per_length", "Heat flow from the first to the second cylinder per length.", "W/m", "q_L"),
            Output("shape_factor", "Shape factor per length.", "1", "S_L"),
            Output("resistance", "Thermal resistance times length.", "m*K/W", "R_L"),
            Output("gap", "Smallest distance between the surfaces.", "mm", "g"),
            Output("offset_ratio", "Heat flow over that of the centred cylinder (inside).", "1", "φ"),
        ),
        formulas=(
            "q_L = k·S_L·(t_1 − t_2), R_L = 1/(k·S_L)",
            "S_L = 2·π/arcosh[(D_1² + D_2² − 4·s²)/(2·D_1·D_2)] (inside)",
            "S_L = 2·π/arcosh[(4·s² − D_1² − D_2²)/(2·D_1·D_2)] (side_by_side)",
            "φ = S_L·ln(D_2/D_1)/(2·π)",
            "g = (D_2 − D_1)/2 − s (inside), g = s − (D_1 + D_2)/2 (side_by_side)",
        ),
        assumptions=(
            "Both cylinders are long and each has one temperature on its surface.",
            "The material between them is uniform and still.",
        ),
        limitations=(
            (
                "Side by side: no heat goes to the surroundings. Two pipes near the surface of the ground lose heat "
                "to it as well."
            ),
            "Air in the gap also moves and radiates: use an effective conductivity.",
        ),
        sources=(AHTT_SHAPE,),
        related=(
            "mechanical/H-1002",
            "mechanical/P-812",
            "mechanical/H-1201",
        ),
        formula=_formula,
    )
)

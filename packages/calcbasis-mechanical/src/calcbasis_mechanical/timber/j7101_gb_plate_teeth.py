"""mechanical/J-7101 — truss plate: capacity of the teeth (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, PLATE_FORCE, gb50005, missing

CALC_ID = "mechanical/J-7101"


def _formula(v, ctx):
    factor = 1.0
    if v["heel"] == "yes":
        if v["angle"] is None:
            raise missing(CALC_ID, "the heel joint needs angle.", "Give the angle between the chords.")
        factor = min(max(0.85 - 0.05 * (12.0 * math.tan(math.radians(v["angle"])) - 2.0), 0.65), 0.85)
    strength = v["tooth_strength"] * factor
    capacity = strength * v["plate_area"] / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The plate is too small.")
    return {
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "heel_factor": factor,
        "required_area": 1000.0 * v["force"] / strength,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss plate: capacity of the teeth (GB 50005)",
        version="1.0.0",
        summary="Capacity of the teeth of a punched metal plate on one member of a light truss, with the factor for the heel joint.",
        keywords=(
            "teeth",
            "heel joint",
            "板齿承载力",
            "端节点",
            "轻型木桁架",
            "truss plate",
            "punched metal plate",
            "nail plate",
            "齿板连接",
            "齿板",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            PLATE_FORCE,
            Param(
                "plate_area",
                "Contact area of the plate on the member, less the strips at the end and along the edge, counted like the strength for one plate or for the pair.",
                unit="mm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tooth_strength",
                "Design strength of the teeth per area for the directions of force, grain and plate.",
                unit="MPa",
                symbol="n_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heel",
                "yes: the joint at the support, where the chords meet.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="another joint",
            ),
            Param(
                "angle",
                "Angle between the top and the bottom chord. Needed at the heel.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("capacity", "Design capacity of the teeth.", "kN", "N_r"),
            Output("heel_factor", "Factor for the moment in the heel joint.", "1", "k_h"),
            Output("required_area", "Contact area that the force needs.", "mm**2", "A_n"),
        ),
        formulas=(
            "N_r = n_r·k_h·A",
            "heel: k_h = 0.85 - 0.05·(12·tan α - 2), 0.65 ≤ k_h ≤ 0.85; else k_h = 1",
        ),
        assumptions=(
            "Strips without credit: at the end of the member 12 mm or half the length of a tooth, along its edge 6 mm or a quarter of that length, whichever is larger.",
            "Away from the heel the factor is 1, since the standard names it only for the heel.",
        ),
        limitations=(
            GB_SCOPE,
            "The strengths belong to the product. Take them from its maker or from tests to Annex M, for one plate or for the pair, and count the area and the width in the same way.",
            "The plates sit in pairs on both faces, in dry timber.",
        ),
        sources=(gb50005("6.3.5", "Equations 6.3.5-1 and 6.3.5-2."),),
        related=(
            "mechanical/J-7102",
            "mechanical/J-7103",
            "mechanical/J-7104",
        ),
        formula=_formula,
    )
)

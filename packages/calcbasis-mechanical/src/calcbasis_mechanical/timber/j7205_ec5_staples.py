"""mechanical/J-7205 — staples in timber (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GRAIN_ANGLE, RHO_K, en1995, on_line, scope_error

CALC_ID = "mechanical/J-7205"


def _formula(v, ctx):
    diameter = math.sqrt(v["leg_width"] * v["leg_thickness"])
    if v["crown_width"] < 6.0 * diameter * (1.0 - 1e-9) or v["penetration"] < 14.0 * diameter * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "the crown needs 6 and the penetration 14 leg diameters.", "Choose a wider or longer staple."
        )
    turn = math.radians(v["angle"])
    least = ((10.0 if v["crown_angle"] >= 30.0 else 15.0) + 5.0 * math.cos(turn)) * diameter
    spacing = least if v["spacing"] is None else v["spacing"]
    if spacing < least * (1.0 - 1e-9):
        ctx.warn("too_close", "The staples stand closer than Table 8.3 allows.")
    exponent = on_line(spacing / diameter, (7.0, 10.0, 14.0), (0.7, 0.85, 1.0))
    return {
        "diameter": diameter,
        "yield_moment": 240.0 * diameter**2.6,
        "embedment_strength": 0.082 * v["density"] * diameter**-0.3,
        "legs": 2.0 if v["crown_angle"] > 30.0 else 1.4,
        "effective_number": v["staples_in_row"] ** exponent,
        "min_spacing": least,
        "min_row_spacing": 15.0 * diameter,
        "min_loaded_end": (15.0 + 5.0 * math.cos(turn)) * diameter,
        "min_loaded_edge": (15.0 + 5.0 * math.sin(turn)) * diameter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Staples in timber (Eurocode 5)",
        version="1.0.0",
        summary="Equivalent diameter, yield moment, embedment and spacing of staples, and the factor for the direction of the crown.",
        keywords=(
            "staple",
            "crown",
            "sheathing",
            "U形钉",
            "骑马钉",
            "钉枪",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "leg_width",
                "Width of the wire of a leg.",
                unit="mm",
                symbol="b_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leg_thickness",
                "Thickness of the wire of a leg. The same as the width for round wire.",
                unit="mm",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("crown_width", "Width of the crown.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "penetration",
                "Length of the legs in the member at the point.",
                unit="mm",
                symbol="t_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RHO_K,
            Param(
                "crown_angle",
                "Angle between the crown and the grain below it.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            GRAIN_ANGLE,
            Param(
                "staples_in_row",
                "Staples in one row along the grain.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one staple",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spacing",
                "Distance of the staples in the row. Without it the least spacing counts.",
                unit="mm",
                symbol="a_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("diameter", "Equivalent diameter of a leg.", "mm", "d"),
            Output("yield_moment", "Characteristic yield moment of one leg.", "N*mm", "M_y"),
            Output("embedment_strength", "Characteristic embedment strength of the timber.", "MPa", "f_h"),
            Output("legs", "Number of nails that one staple stands for, with the factor for the crown.", "1", "k"),
            Output("effective_number", "Effective number of staples in the row.", "1", "n_ef"),
            Output("min_spacing", "Least spacing along the grain.", "mm", "a_1u"),
            Output("min_row_spacing", "Least spacing of rows.", "mm", "a_2"),
            Output("min_loaded_end", "Least distance to a loaded end.", "mm", "a_3t"),
            Output("min_loaded_edge", "Least distance to a loaded edge.", "mm", "a_4t"),
        ),
        formulas=(
            "d = √(b_1·b_2)",
            "M_y = 240·d^2.6, f_h = 0.082·ρ_k·d^-0.3",
            "k = 2 for θ > 30°, 1.4 for θ ≤ 30°",
            "a_1 = (10 + 5·cos α)·d for θ ≥ 30°, (15 + 5·cos α)·d below",
            "a_2 = 15·d, a_3t = (15 + 5·cos α)·d, a_4t = (15 + 5·sin α)·d, unloaded end 15·d, unloaded edge 10·d",
        ),
        assumptions=(
            "The wire has a tensile strength of at least 800 MPa.",
            "The holes are not predrilled.",
        ),
        limitations=(
            EC5_SCOPE,
            "At least two staples are needed in a joint.",
            "For boards take the embedment strength from mechanical/J-7203.",
        ),
        sources=(en1995("8.4, Table 8.3", "Equation 8.29 and the rules for staples."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7203",
        ),
        formula=_formula,
    )
)

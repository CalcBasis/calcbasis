"""mechanical/J-7103 — truss plate: shear and combined shear and tension (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, PLATE_FORCE, gb50005, missing

CALC_ID = "mechanical/J-7103"


def _formula(v, ctx):
    share = v["angle"] / 90.0
    first, second = v["shear_strength_1"], 0.0
    if share > 0.0:
        if v["tensile_strength_1"] is None:
            raise missing(CALC_ID, "an angle above 0 needs tensile_strength_1.", "Take it from the data of the plate.")
        first += share * (v["tensile_strength_1"] - first)
    if v["length_2"] > 0.0:
        if v["tensile_strength_2"] is None or v["shear_strength_2"] is None:
            raise missing(
                CALC_ID, "length_2 needs both strengths of the second line.", "Take them from the plate data."
            )
        second = v["tensile_strength_2"] + share * (v["shear_strength_2"] - v["tensile_strength_2"])
    capacity = (first * v["length_1"] + second * v["length_2"]) / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The steel of the plate is too weak.")
    return {
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "strength_1": first,
        "strength_2": second,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss plate: shear and combined shear and tension (GB 50005)",
        version="1.0.0",
        summary="Capacity of the steel of a punched metal plate in shear along a joint line, or in shear and tension along two lines around a web.",
        keywords=(
            "shear",
            "combined shear and tension",
            "web",
            "齿板抗剪",
            "剪-拉复合",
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
                "angle",
                "Angle between the axes of the two members. 0 for pure shear along the first line.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
                required=False,
                default=0.0,
                default_reason="pure shear",
            ),
            Param(
                "length_1",
                "Length of plate along the first joint line, the edge of the chord.",
                unit="mm",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength_1",
                "Design shear strength of the plate per width along the first line.",
                unit="N/mm",
                symbol="V_r1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength_1",
                "Design tensile strength per width across the first line. Needed at an angle.",
                unit="N/mm",
                symbol="T_r1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_2",
                "Length of plate along the second line, at right angles to the first.",
                unit="mm",
                symbol="l_2",
                required=False,
                default=0.0,
                default_reason="one joint line",
                hard_min=0.0,
            ),
            Param(
                "shear_strength_2",
                "Design shear strength per width along the second line. Needed with length_2.",
                unit="N/mm",
                symbol="V_r2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength_2",
                "Design tensile strength per width across the second line. Needed with length_2.",
                unit="N/mm",
                symbol="T_r2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("capacity", "Design capacity of the plate.", "kN", "C_r"),
            Output("strength_1", "Strength along the first line.", "N/mm", "C_r1"),
            Output("strength_2", "Strength along the second line, 0 without one.", "N/mm", "C_r2"),
        ),
        formulas=(
            "C_r = C_r1·l_1 + C_r2·l_2",
            "C_r1 = V_r1 + θ/90°·(T_r1 - V_r1)",
            "C_r2 = T_r2 + θ/90°·(V_r2 - T_r2)",
            "pure shear: V_r = V_r1·l_1",
        ),
        assumptions=("The strengths follow the direction of each line in relation to the main axis of the plate.",),
        limitations=(
            GB_SCOPE,
            "The strengths belong to the product. Take them from its maker or from tests to Annex M, for one plate or for the pair, and count the area and the width in the same way.",
            "The plates sit in pairs on both faces, in dry timber.",
        ),
        sources=(gb50005("6.3.8, 6.3.9", "Equations 6.3.8 and 6.3.9-1 to 6.3.9-3."),),
        related=(
            "mechanical/J-7101",
            "mechanical/J-7102",
        ),
        formula=_formula,
    )
)

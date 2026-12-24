"""mechanical/R-3406 — Weight and void ratio of a hollow slab (JGJ/T 268)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._voided import SCOPE_VOIDED, jgj268

CALC_ID = "mechanical/R-3406"


def _formula(v, ctx):
    area = v["panel_length"] * v["panel_width"]
    volume = area * v["thickness"] / 1000.0
    if v["body"] == "tube":
        if v["body_width"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a tube has body_height as its diameter and body_length.",
                hint="Leave body_width out.",
            )
        one = math.pi * (v["body_height"] / 1000.0) ** 2 / 4.0 * v["body_length"] / 1000.0
    else:
        if v["body_width"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a box needs body_width.", hint="Enter all three sides in mm.")
        one = v["body_height"] * v["body_length"] * v["body_width"] / 1e9
    if v["body_height"] >= v["thickness"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the body is as high as the slab.", hint="All sizes are in mm.")
    void = v["bodies"] * one
    if void > 0.75 * volume:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bodies fill {100.0 * void / volume:.3g} % of the panel.",
            hint="Check the number and the size of the bodies.",
        )
    solid = volume * v["unit_weight"]
    weight = (volume - void) * v["unit_weight"] + v["bodies"] * v["body_weight"]
    return {
        "weight": weight,
        "weight_per_area": weight / area,
        "equal_thickness": weight / solid * v["thickness"],
        "void_ratio": 100.0 * void / volume,
        "void_volume": void,
        "concrete_volume": volume - void,
        "saving": 100.0 * (1.0 - weight / solid),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weight and void ratio of a hollow slab (JGJ/T 268)",
        version="1.0.0",
        summary="Weight of one panel of a hollow slab with its void bodies, the thickness of a solid slab of the same weight, and the part of the volume that is void, to JGJ/T 268.",
        keywords=(
            "hollow floor",
            "self weight",
            "void ratio",
            "equivalent thickness",
            "void former",
            "voided slab",
            "空心楼盖",
            "折实厚度",
            "空心率",
            "空心板自重",
            "填充体体积",
            "JGJ/T 268",
        ),
        inputs=(
            positive("panel_length", "Length of the panel between the lines of the columns.", "m", "l_x"),
            positive("panel_width", "Width of the panel.", "m", "l_y"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            Param("body", "Shape of the void bodies.", kind="choice", choices=("tube", "box")),
            positive("body_height", "Diameter of a tube, or height of a box.", "mm", "D"),
            positive("body_length", "Length of one body.", "mm", "l_b"),
            positive("body_width", "Width of one box.", "mm", "w_b", False),
            Param("bodies", "Number of bodies in the panel.", whole=True, unit="1", symbol="n", hard_min=1),
            zero("body_weight", "Weight of one body.", "kN", "G_1", "light foam bodies"),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("weight", "Weight of the panel.", "kN", "G"),
            Output("weight_per_area", "Weight per area.", "kPa", "g"),
            Output("equal_thickness", "Thickness of a solid slab of the same weight.", "mm", "h_con"),
            Output("void_ratio", "Part of the volume that is void.", "percent", "ρ_void"),
            Output("void_volume", "Volume of the bodies.", "m**3", "V_fil"),
            Output("concrete_volume", "Volume of the concrete.", "m**3", "V_c"),
            Output("saving", "Weight saved against a solid slab.", "percent", "k_s"),
        ),
        formulas=(
            "G = (V_u − V_fil)·γ + n·G_1, V_u = l_x·l_y·h",
            "h_con = G/(V_u·γ)·h",
            "ρ_void = V_fil/V_u",
            "V_fil = n·π·D²/4·l_b (tubes) or n·D·l_b·w_b (boxes)",
        ),
        assumptions=("Beams on the lines of the columns are not part of the panel.",),
        limitations=(
            SCOPE_VOIDED,
            "Take the weight of the bodies from the maker.",
            "Solid zones at the columns are counted through the number of bodies.",
        ),
        sources=(jgj268("B.0.1 to B.0.3", "Weight, equal thickness and void ratio."),),
        related=(
            "mechanical/R-3401",
            "mechanical/R-3403",
        ),
        formula=_formula,
    )
)

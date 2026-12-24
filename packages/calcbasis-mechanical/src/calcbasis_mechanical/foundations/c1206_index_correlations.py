"""mechanical/C-1206 — Compression index, friction angle and strength of clay from index tests."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec5, is8009, positive

CALC_ID = "mechanical/C-1206"
SCOPE = "Correlations and rules of soil mechanics that are not tied to one code. Regional codes may set other values."
# middle line of Figure 74 of GEC 5, read from the figure: plasticity index in percent and drained friction angle in degrees
_CURVE = (
    (5.0, 34.5),
    (10.0, 33.1),
    (20.0, 30.4),
    (30.0, 28.5),
    (40.0, 26.9),
    (50.0, 25.2),
    (60.0, 24.1),
    (70.0, 23.4),
    (80.0, 22.9),
    (90.0, 22.1),
    (100.0, 21.2),
)


def _formula(v, ctx):
    result = {}
    liquid, water, void, ip = v["liquid_limit"], v["water_content"], v["void_ratio"], v["plasticity_index"]
    estimates = []
    if liquid is not None:
        if liquid > 10.0:
            result["index_undisturbed"] = 0.009 * (liquid - 10.0)
            result["index_remoulded"] = 0.007 * (liquid - 7.0)
            estimates.append(result["index_undisturbed"])
        else:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a liquid limit of 10 % or less is not a clay.",
                hint="Check the liquid limit; clays start near 20 %.",
            )
    if void is not None:
        if void <= 0.27:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formula with the void ratio starts above 0.27.",
                hint="Such a dense soil is hardly compressible.",
            )
        result["index_void_ratio"] = 0.30 * (void - 0.27)
        estimates.append(result["index_void_ratio"])
    if water is not None:
        result["index_water_content"] = 0.01 * water
        estimates.append(result["index_water_content"])
    if ip is not None:
        if not _CURVE[0][0] <= ip <= _CURVE[-1][0]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the friction angle curve covers plasticity indices of 5 to 100 %.",
                hint="Test the friction angle of this soil.",
            )
        for (x1, y1), (x2, y2) in zip(_CURVE, _CURVE[1:], strict=False):
            if x1 <= ip <= x2:
                angle = y1 + (y2 - y1) * (ip - x1) / (x2 - x1)
        sine, ocr = math.sin(math.radians(angle)), v["overconsolidation_ratio"]
        result["friction_angle"] = angle
        result["strength_ratio"] = sine / 2.0 * ocr**0.8
        result["pressure_at_rest"] = (1.0 - sine) * ocr**sine
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give at least one of liquid_limit, water_content, void_ratio and plasticity_index.",
            hint="Each one opens its own formulas.",
        )
    if estimates:
        result["largest_index"] = max(estimates)
        result["recompression_index"] = 0.2 * max(estimates)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compression index, friction angle and strength of clay from index tests",
        version="1.0.0",
        summary="First estimates for clay from its liquid limit, water content, void ratio and plasticity index: compression index, drained friction angle, undrained strength ratio and earth pressure at rest.",
        keywords=(
            "compression index correlation",
            "liquid limit",
            "plasticity index",
            "drained friction angle",
            "undrained strength ratio",
            "SHANSEP",
            "earth pressure at rest",
            "经验公式",
            "压缩指数估算",
            "液限",
            "塑性指数",
            "有效内摩擦角",
            "静止侧压力系数",
            "超固结比",
        ),
        inputs=(
            positive("liquid_limit", "Liquid limit.", "percent", "w_L", False),
            positive("water_content", "Natural water content.", "percent", "w_n", False),
            positive("void_ratio", "Void ratio in the ground.", "1", "e_0", False),
            positive("plasticity_index", "Plasticity index.", "percent", "I_p", False),
            Param(
                "overconsolidation_ratio",
                "Overconsolidation ratio.",
                unit="1",
                symbol="OCR",
                default=1.0,
                default_reason="normally consolidated clay, the weakest state",
                hard_min=1.0,
                hard_max=30.0,
            ),
        ),
        outputs=(
            Output(
                "index_undisturbed",
                "Compression index from the liquid limit, undisturbed clay of low to medium sensitivity.",
                "1",
                "C_c1",
            ),
            Output("index_remoulded", "The same for remoulded clay.", "1", "C_c2"),
            Output("index_void_ratio", "Compression index from the void ratio.", "1", "C_c3"),
            Output(
                "index_water_content",
                "Compression index from the water content, found for clay in Chicago.",
                "1",
                "C_c4",
            ),
            Output("largest_index", "Largest of the estimates for undisturbed clay.", "1", "C_c"),
            Output(
                "recompression_index",
                "Recompression index as 20 % of it, the upper end of the usual range.",
                "1",
                "C_r",
            ),
            Output("friction_angle", "Drained friction angle, middle of the data.", "deg", "φ"),
            Output(
                "strength_ratio", "Undrained strength over the vertical effective stress, simple shear.", "1", "s_r"
            ),
            Output("pressure_at_rest", "Coefficient of earth pressure at rest.", "1", "K_0"),
        ),
        formulas=(
            "C_c1 = 0.009·(w_L − 10), C_c2 = 0.007·(w_L − 7)",
            "C_c3 = 0.30·(e_0 − 0.27), C_c4 = 0.01·w_n",
            "C_c = max(C_c1, C_c3, C_c4), C_r = 0.2·C_c",
            "φ: middle line of the figure for I_p",
            "s_r = sin φ/2·OCR^0.8",
            "K_0 = (1 − sin φ)·OCR^(sin φ)",
        ),
        assumptions=(
            "The limits and the water content enter as numbers in percent.",
            "The friction angle is read from the figure to about 0.5 degrees, with straight lines between the points.",
        ),
        limitations=(
            SCOPE,
            "For first estimates only. Settle the design values with oedometer and triaxial tests.",
            "Single soils lie up to about 5 degrees above or below the friction angle line.",
            "Sensitive, organic and structured clays do not follow these formulas.",
            "The strength ratio does not hold for fissured or varved clay.",
        ),
        sources=(
            gec5("5.4.2.5, Table 26, Figure 74, Equations 35, 36, 69 and 70", "Correlations for clay."),
            is8009("9.2.2.2, equations 7 and 8", "Compression index from the liquid limit and the void ratio."),
        ),
        related=(
            "mechanical/C-1107",
            "mechanical/C-1102",
            "mechanical/C-3105",
        ),
        formula=_formula,
    )
)

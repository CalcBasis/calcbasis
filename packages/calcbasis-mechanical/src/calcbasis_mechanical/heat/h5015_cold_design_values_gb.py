"""mechanical/H-5015 — design values of cold insulation to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import scope_error, temperature
from ._gb50264 import DEW, FIXED_COEFFICIENT, HUMIDITY, dew, gb50264

CALC_ID = "mechanical/H-5015"


VALUES = gb50264(
    "Clause 5.9 with table 5.9.8, clause 5.3.1",
    "Read for the correction K of six materials, the surface 0.3 °C above the dew point, the surface coefficients and the "
    "limits of the temperature between two layers.",
)
RANGES = {"foam_glass": (1.1, 1.2), "polyisocyanurate": (1.2, 1.35)}


def _formula(v, ctx):
    low, high = RANGES.get(v["material"], (1.2, 1.4))
    out = {"lowest_correction": low, "highest_correction": high}
    if v["purpose"] == "thickness":
        dewy = dew(CALC_ID, v)
        out["correction"] = low + v["severity"] * (high - low)
        out["surface_coefficient"] = FIXED_COEFFICIENT
        out["used_dew_point"], out["design_surface"] = dewy, dewy + 0.3
        if dewy + 0.3 >= v["ambient_temperature"]:
            ctx.warn("saturated", "The air is almost saturated: no thickness keeps the surface dry.")
    else:
        root = math.sqrt(v["wind_speed"])
        out["correction"] = 1.0
        out["surface_coefficient"] = 7.0 + 3.5 * root if v["arrangement"] == "row" else 11.63 + 7.0 * root
    lower, upper = v["outer_lower_limit"], v["outer_upper_limit"]
    if lower is not None:
        if lower > 0.0:
            raise scope_error(CALC_ID, "outer_lower_limit is above 0 °C.", "Give the lower limit of a cold material.")
        out["lowest_interface"] = 0.9 * lower
    if upper is not None:
        if upper <= 0.0:
            raise scope_error(CALC_ID, "outer_upper_limit is not above 0 °C.", "Give the upper limit of the material.")
        out["highest_interface"] = 0.9 * upper
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design values and correction factor for cold insulation (GB 50264)",
        version="1.0.0",
        summary=(
            "Correction K of the thickness for the insulating material, temperature of the surface, surface "
            "coefficient and limits of the temperature between two layers for the design of cold insulation after "
            "GB 50264-2013."
        ),
        keywords=(
            "GB 50264 cold insulation correction factor",
            "design temperature cold insulation",
            "cold insulation K factor foam glass",
            "保冷厚度修正系数",
            "保冷计算参数",
            "保冷 环境温度 取值",
            "泡沫玻璃 修正系数",
            "聚氨酯 保冷修正系数",
            "GB 50264 5.9",
            "保冷层外表面温度",
        ),
        inputs=(
            Param(
                "material",
                "Insulating material.",
                kind="choice",
                choices=("polystyrene", "polyurethane", "polyisocyanurate", "rubber_foam", "phenolic", "foam_glass"),
            ),
            Param(
                "purpose",
                "thickness: against condensation and for the permitted cold loss; economic: economic thickness.",
                kind="choice",
                choices=("thickness", "economic"),
            ),
            Param(
                "severity",
                "Place in the range of K: 0 for dry air and a tight vapour barrier, 1 for damp air and long service.",
                unit="1",
                symbol="x_K",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="upper end, on the safe side",
            ),
            temperature(
                "ambient_temperature",
                "Temperature of the air: the summer design value for air conditioning, the yearly mean for the economic thickness.",
                "T_a",
            ),
            DEW,
            HUMIDITY,
            Param(
                "wind_speed",
                "Mean speed of the wind over the years, for the economic thickness.",
                unit="m/s",
                symbol="W",
                hard_min=0.0,
                hard_max=60.0,
                default=0.0,
                default_reason="indoors",
            ),
            Param(
                "arrangement",
                "Pipes side by side or a single one, for the economic thickness.",
                kind="choice",
                choices=("row", "single"),
                default="row",
                default_reason="pipes on a rack",
            ),
            temperature(
                "outer_lower_limit",
                "Lowest recommended temperature of the outer material of two layers.",
                "T_2l",
                required=False,
            ),
            temperature(
                "outer_upper_limit",
                "Highest recommended temperature of the outer material, for lines that are flushed hot.",
                "T_2u",
                required=False,
            ),
        ),
        outputs=(
            Output("lowest_correction", "Lower end of the range of K.", "1", "K_a"),
            Output("highest_correction", "Upper end of the range of K.", "1", "K_b"),
            Output("correction", "Correction K to be used.", "1", "K"),
            Output("surface_coefficient", "Surface coefficient.", "W/(m**2*K)", "α_s"),
            Output("used_dew_point", "Dew point of the air.", "degC", "T_dw"),
            Output("design_surface", "Temperature of the surface against condensation.", "degC", "T_sd"),
            Output("lowest_interface", "Lowest temperature between two layers.", "degC", "T_1l"),
            Output("highest_interface", "Highest temperature between two layers in hot flushing.", "degC", "T_1u"),
        ),
        formulas=(
            "K_a = 1.1, K_b = 1.2 for foam glass",
            "K_a = 1.2, K_b = 1.35 for polyisocyanurate",
            "K_a = 1.2, K_b = 1.4 for polystyrene, polyurethane, rubber foam and phenolic foam",
            "thickness: K = K_a + x_K·(K_b − K_a), α_s = 8.141, T_sd = T_d + 0.3 K",
            "economic: K = 1, α_s = 7 + 3.5·√W (row), 11.63 + 7·√W (single)",
            "T_1l = 0.9·T_2l, T_1u = 0.9·T_2u",
        ),
        assumptions=("The place in the range of K is a choice of the designer; the code gives only the ends.",),
        limitations=(
            "The medium counts with its lowest operating temperature.",
            (
                "Take the dew point from the summer design temperature of the air and the mean humidity of the "
                "warmest month."
            ),
            (
                "K covers ageing, moisture and the scatter of climate and material data, not faults in the vapour "
                "barrier."
            ),
        ),
        sources=(VALUES,),
        related=(
            "mechanical/H-5005",
            "mechanical/H-5006",
            "mechanical/H-5003",
            "mechanical/H-5010",
            "mechanical/H-5013",
        ),
        formula=_formula,
    )
)

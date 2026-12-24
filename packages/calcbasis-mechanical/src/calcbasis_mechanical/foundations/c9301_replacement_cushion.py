"""mechanical/C-9301 — Soil replacement cushion below a footing (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50025, jgj79, not_negative, positive
from ._treated import SCOPE

CALC_ID = "mechanical/C-9301"
_ANGLES = {"sand_gravel": (20.0, 30.0), "clay_or_fly_ash": (6.0, 23.0), "lime_soil": (28.0, 28.0)}


def _angle(material, ratio):
    low, high = _ANGLES[material]
    return low + (high - low) * (min(max(ratio, 0.25), 0.5) - 0.25) / 0.25


def _formula(v, ctx):
    b, length, z, d = v["width"], v["length"], v["thickness"], v["depth"]
    if length is not None and length < b:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: length is below width.", hint="width is the shorter side of the base."
        )
    ratio = z / b
    if v["spread_angle"] is not None:
        used = wide = v["spread_angle"]
    else:
        wide = _angle(v["material"], ratio)
        used = 0.0 if ratio < 0.25 and v["material"] != "lime_soil" else wide
    spread = 2.0 * z * math.tan(math.radians(used))
    added = max(v["pressure"] - v["soil_pressure_base"], 0.0) * b / (b + spread)
    if length is not None:
        added *= length / (length + spread)
    mean_weight = v["soil_pressure_layer"] / (d + z)
    capacity = v["layer_capacity"] + v["depth_factor"] * mean_weight * max(d + z - 0.5, 0.0)
    total = added + v["soil_pressure_layer"]
    use = 100.0 * total / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "layer_overloaded",
            f"The soil below the cushion gets {total:.4g} kPa and may carry {capacity:.4g} kPa. Make the cushion thicker or the footing wider.",
        )
    if not 0.5 <= z <= 3.0:
        ctx.warn("thickness", "The standard recommends a thickness of 0.5 m to 3.0 m (4.1.4).")
    side = 2.0 * z * math.tan(math.radians(wide))
    result = {
        "utilization": use,
        "added_pressure": added,
        "total_pressure": total,
        "corrected_capacity": capacity,
        "used_angle": used,
        "bottom_width": b + side,
        "top_width": b + 0.6,
    }
    if length is not None:
        result["bottom_length"] = length + side
        result["top_length"] = length + 0.6
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soil replacement cushion below a footing (JGJ 79)",
        version="1.0.0",
        summary="Thickness check and width of a compacted cushion that replaces soft soil below a footing: the pressure spread to the soil below it against the capacity of that soil, to JGJ 79-2012, 4.2.2 and 4.2.3.",
        keywords=(
            "soil replacement",
            "replacement cushion",
            "gravel cushion",
            "compacted fill",
            "load spread angle",
            "ground improvement",
            "lime soil",
            "换填垫层",
            "砂石垫层",
            "灰土垫层",
            "压力扩散角",
            "垫层厚度",
            "垫层宽度",
            "地基处理",
            "软弱下卧层",
            "JGJ 79",
        ),
        inputs=(
            positive("pressure", "Mean pressure below the footing, characteristic combination.", "kPa", "p_k"),
            positive("width", "Width of the footing, the shorter side.", "m", "b"),
            positive("length", "Length of a rectangular footing. Leave it out for a strip.", "m", "l", False),
            not_negative("depth", "Depth of the footing below the ground.", "m", "d"),
            positive("thickness", "Thickness of the cushion below the footing.", "m", "z"),
            Param(
                "material",
                "Material of the cushion. sand_gravel also stands for crushed stone and slag.",
                kind="choice",
                choices=("sand_gravel", "clay_or_fly_ash", "lime_soil"),
                default="sand_gravel",
                default_reason="the usual material",
            ),
            Param(
                "spread_angle",
                "Angle of the load spread, when tests or local rules give one. It replaces the table.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=45.0,
            ),
            not_negative(
                "soil_pressure_base", "Pressure of the soil's own weight at the level of the footing.", "kPa", "p_c"
            ),
            positive(
                "soil_pressure_layer",
                "Pressure of the own weight of the soil at the bottom of the cushion.",
                "kPa",
                "p_cz",
            ),
            positive(
                "layer_capacity",
                "Characteristic bearing capacity of the soil below the cushion, without correction.",
                "kPa",
                "f_ak",
            ),
            positive(
                "depth_factor",
                "Factor of the depth on this capacity.",
                "1",
                "η_d",
                default=1.0,
                default_reason="the factor for treated ground (3.0.4)",
            ),
        ),
        outputs=(
            Output("utilization", "Pressure on the soil below the cushion over its capacity.", "percent", "η"),
            Output("added_pressure", "Pressure from the footing at the bottom of the cushion.", "kPa", "p_z"),
            Output("total_pressure", "Added pressure with the own weight.", "kPa", "p_t"),
            Output(
                "corrected_capacity", "Capacity of the soil below the cushion, corrected for the depth.", "kPa", "f_az"
            ),
            Output("used_angle", "Angle of the load spread used for the pressure.", "deg", "θ_u"),
            Output("bottom_width", "Least width of the cushion at its bottom.", "m", "b_1"),
            Output(
                "top_width",
                "Least width of the cushion at its top, 300 mm more than the footing on each side.",
                "m",
                "b_2",
            ),
            Output("bottom_length", "Least length of the cushion at its bottom.", "m", "l_1"),
            Output("top_length", "Least length of the cushion at its top.", "m", "l_2"),
        ),
        formulas=(
            "strip: p_z = b·(p_k − p_c)/(b + 2·z·tan θ_u)",
            "rectangle: p_z = b·l·(p_k − p_c)/((b + 2·z·tan θ_u)·(l + 2·z·tan θ_u))",
            "f_az = f_ak + η_d·p_cz/(d + z)·(d + z − 0.5 m)",
            "p_t = p_z + p_cz ≤ f_az, η = p_t/f_az",
            "b_1 = b + 2·z·tan θ, l_1 = l + 2·z·tan θ",
            "b_2 = b + 0.6 m, l_2 = l + 0.6 m",
        ),
        assumptions=(
            "The angle θ comes from Table 4.2.2 by material and z/b, in a straight line between 0.25 and 0.50.",
            "Below z/b = 0.25 the pressure does not spread, except in lime soil with 28°. The width then still uses the angle for 0.25 (4.2.3).",
        ),
        limitations=(
            SCOPE,
            "The bearing capacity of the cushion itself comes from load tests (4.2.5).",
            "In collapsible loess, GB 50025-2018, 6.2.5, gives at most 180 kPa for a soil cushion and 250 kPa for a lime soil cushion without tests, and permeable materials such as sand and gravel are not allowed there.",
            "Compaction: at least 0.97 for sand, gravel and clay, 0.95 for lime soil and fly ash, from the light compaction test (4.2.4).",
            "The sides of the pit need their own slope or support.",
        ),
        sources=(
            jgj79(
                "4.1.4, 4.2.2, 4.2.3, 3.0.4", "Pressure below the cushion, spread angle, width and depth correction."
            ),
            gb50025("6.2.1, 6.2.5", "Cushions in collapsible loess."),
        ),
        related=(
            "mechanical/C-2105",
            "mechanical/C-2101",
            "mechanical/C-1308",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)

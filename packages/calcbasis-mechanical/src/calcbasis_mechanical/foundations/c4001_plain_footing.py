"""mechanical/C-4001 — height of a footing without reinforcement (GB 50007, 8.1.1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive

CALC_ID = "mechanical/C-4001"

# Height for one unit of overhang, for a mean pressure up to 100, 200 and 300 kPa.
SLOPES = {
    "concrete": (1.0, 1.0, 1.25),
    "rubble_concrete": (1.0, 1.25, 1.5),
    "brick": (1.5, 1.5, 1.5),
    "rubble_masonry": (1.25, 1.5, None),
    "lime_soil": (1.25, 1.5, None),
    "lime_sand_rubble": (1.5, 2.0, None),
}


def _formula(v, ctx):
    pk, b, b0 = v["mean_pressure"], v["width"], v["top_width"]
    if b0 >= b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall or column foot is as wide as the footing.",
            hint="width is the width at the base, top_width the width of what stands on the footing.",
        )
    material = v["material"]
    slope = SLOPES[material][0 if pk <= 100.0 else 1 if pk <= 200.0 else 2]
    if slope is None or (pk > 300.0 and material != "concrete"):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the code gives no slope for {material} at {pk:g} kPa.",
            hint="Use concrete, a wider footing, or a reinforced footing (mechanical/C-4005).",
        )
    if pk > 300.0:
        ctx.warn(
            "shear_check_needed",
            "Above 300 kPa a concrete footing also needs a shear check at the face of the wall or column.",
        )
    overhang = (b - b0) / 2.0
    needed = overhang * slope
    result = {
        "required_height": needed,
        "overhang": overhang,
        "height_per_overhang": slope,
        "spread_angle": math.degrees(math.atan(1.0 / slope)),
    }
    h = v["height"]
    if h is not None:
        result["utilization"] = 100.0 * needed / h
        result["maximum_width"] = b0 + 2.0 * h / slope
        if needed > h * (1.0 + 1e-9):
            ctx.warn("too_low", f"The footing is {h:g} m high and needs {needed:.4g} m, or reinforcement.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Height of a footing without reinforcement (GB 50007)",
        version="1.0.0",
        summary=(
            "Height that a footing of plain concrete, brick, rubble or lime soil needs so that the load spreads without "
            "reinforcement, and the largest width for a given height, to GB 50007-2011, 8.1.1."
        ),
        keywords=(
            "plain concrete footing",
            "unreinforced footing",
            "brick footing",
            "step width to height ratio",
            "无筋扩展基础",
            "刚性基础",
            "台阶宽高比",
            "素混凝土基础",
            "砖基础",
            "GB 50007",
        ),
        inputs=(
            Param(
                "material",
                "Material of the footing. rubble_concrete: concrete with rubble. brick: with cement mortar. lime_soil: lime "
                "and soil 3:7 or 2:8. lime_sand_rubble: lime, sand and aggregate 1:2:4 to 1:3:6.",
                kind="choice",
                choices=tuple(SLOPES),
            ),
            positive("mean_pressure", "Mean pressure under the base, characteristic combination.", "kPa", "p_k"),
            positive("width", "Width of the footing at the base.", "m", "b"),
            positive("top_width", "Width of the wall or column foot on top of the footing.", "m", "b_0"),
            positive("height", "Height of the footing, to check it.", "m", "H", False),
        ),
        outputs=(
            Output("required_height", "Height that is needed.", "m", "H_0"),
            Output("overhang", "Overhang on each side.", "m", "b_2"),
            Output("height_per_overhang", "Height for each metre of overhang.", "1", "1/tan α"),
            Output("spread_angle", "Angle from the vertical at which the load may spread.", "deg", "α"),
            Output("utilization", "Needed over given height.", "percent", "η"),
            Output("maximum_width", "Largest width that the given height allows.", "m", "b_max"),
        ),
        formulas=(
            "H_0 = b_2/tan α, b_2 = (b − b_0)/2",
            "tan α: allowed overhang over height, by material and p_k",
            "η = H_0/H, b_max = b_0 + 2·H·tan α",
        ),
        assumptions=(
            "The wall stands in the middle of the footing.",
            "Materials reach the least quality of the code: concrete C15, brick MU10 and mortar M5.",
        ),
        limitations=(
            SCOPE,
            "For concrete above 300 kPa the slope for 200 to 300 kPa counts and a shear check is needed as well.",
            "Each step of a rubble masonry footing should not stick out more than 200 mm.",
            "On rock, and where different materials lie on each other, the local pressure needs a check too.",
        ),
        sources=(
            gb50007(
                "8.1.1, expression (8.1.1), Table 8.1.1 with notes",
                "Height of the footing and allowed slopes by material and pressure.",
            ),
        ),
        related=("mechanical/C-2008", "mechanical/C-2104", "mechanical/C-4005"),
        formula=_formula,
    )
)

"""mechanical/C-8402 — Mill foundation: ground pressure with the push of the grinding balls (GB 50040)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import base_pressure, gb50040, positive, statics, zero

CALC_ID = "mechanical/C-8402"
SCOPE = "Follows GB 50040-2020, 8.2.7."


def _formula(v, ctx):
    push = 0.15 * v["media_weight"]
    moment = push * v["bearing_height"] + v["other_moment"]
    weight = v["weight"]
    b, length = v["base_width"], v["base_length"]
    base = base_pressure(weight, moment, b, length, CALC_ID)
    result = {
        "horizontal_push": push,
        "moment": moment,
        "mean_pressure": base["mean"],
        "largest_pressure": base["max"],
        "smallest_pressure": base["min"],
        "eccentricity": base["e"],
        "overturning_safety": weight * b / (2.0 * moment),
    }
    if base["contact"] < b * (1.0 - 1e-9):
        ctx.warn(
            "base_lifts", f"The base lifts on one side. Only {base['contact']:.4g} m of {b:.4g} m stay in contact."
        )
    limit = v["allowed_pressure"]
    if limit is not None:
        use = 100.0 * max(base["mean"] / limit, base["max"] / (1.2 * limit))
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The ground pressure is {use:.4g} % of the allowed one.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Mill foundation: ground pressure with the push of the grinding balls (GB 50040)",
        version="1.0.1",
        summary="Ground pressure below the foundation of a horizontal mill, with the overturning moment from the grinding media that are lifted on one side, to GB 50040-2020, 8.2.7.",
        keywords=(
            "钢球 推力 基础",
            "球磨机推力",
            "balls of a mill push on its foundation",
            "mill foundation",
            "ball mill",
            "rod mill",
            "tube mill",
            "grinding media",
            "overturning moment",
            "ground pressure",
            "horizontal mill",
            "磨机基础",
            "球磨机",
            "棒磨机",
            "管磨机",
            "碾磨体",
            "倾覆力矩",
            "基底压力",
            "卧式磨机",
            "GB 50040",
        ),
        inputs=(
            positive("media_weight", "Weight of all grinding media in the mill.", "kN", "W_r"),
            positive("bearing_height", "Height of the centre of the end bearings above the base.", "m", "h_r"),
            positive("weight", "Weight of mill, filling, foundation and soil on it.", "kN", "G_k"),
            positive("base_width", "Width of the base at right angles to the axis of the mill.", "m", "b"),
            positive("base_length", "Length of the base along the axis of the mill.", "m", "l"),
            zero(
                "other_moment",
                "Further moment about the axis of the mill, in the same sense.",
                "kN*m",
                "M_0",
                "no other moment",
            ),
            positive(
                "allowed_pressure",
                "Bearing capacity of the ground, reduced for the dynamic load. The largest pressure may be 1.2 times as high.",
                "kPa",
                "α_f·f_a",
                False,
            ),
        ),
        outputs=(
            Output("horizontal_push", "Equivalent horizontal push of the grinding media.", "kN", "P_x"),
            Output("moment", "Overturning moment at the base.", "kN*m", "M_k"),
            Output("mean_pressure", "Mean ground pressure.", "kPa", "p_k"),
            Output("largest_pressure", "Largest ground pressure.", "kPa", "p_max"),
            Output("smallest_pressure", "Smallest ground pressure.", "kPa", "p_min"),
            Output("eccentricity", "Distance of the resultant from the centre.", "m", "e"),
            Output("overturning_safety", "Weight times half the width over the moment.", "1", "F_o"),
            Output(
                "utilization",
                "Pressure over bearing capacity, the larger of the checks of the mean and of the largest pressure.",
                "percent",
                "η",
            ),
        ),
        formulas=(
            "P_x = 0.15·W_r",
            "M_k = P_x·h_r + M_0",
            "p_max, p_min = G_k/(b·l) ± 6·M_k/(l·b²) as long as e = M_k/G_k ≤ b/6",
            "p_max = 2·G_k/(3·l·(b/2 − e)) if e > b/6",
            "η = max(p_k/f, p_max/(1.2·f)), f = α_f·f_a",
        ),
        assumptions=(
            "The push acts at the centre of the end bearings, at right angles to the axis of the mill.",
            "The weight acts at the centre of the base and the ground pressure is linear.",
        ),
        limitations=(
            SCOPE,
            "Low and medium speed mills on a block or on walls need no check of the vibration if nothing sensitive stands near (8.2.4).",
            "The gear force of the pinion is not part of the 15 %; enter its moment as other_moment.",
            "If auxiliary machines make the foundation longer on one side, the pressure below the mill must not exceed the mean (8.2.2).",
        ),
        sources=(
            gb50040("8.2.7 and Figure 8.2.7", "Moment from the grinding media, 15 % of their weight."),
            statics,
        ),
        related=(
            "mechanical/C-8401",
            "mechanical/C-8110",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)

"""mechanical/X-1201 — boiling and equilibrium curve of two components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import bisect, fraction, own, positive, value_error

CALC_ID = "mechanical/X-1201"


RAOULT = own(
    "Raoult's law",
    "Derived from equal partial pressures of each component over an ideal liquid and in an ideal vapour.",
)


def _formula(v, ctx):
    light, heavy = antoine(CALC_ID, v, suffix="1"), antoine(CALC_ID, v, suffix="2")
    pressure = v["pressure"]
    low, high = light.temperature(pressure), heavy.temperature(pressure)
    if not low < high:
        raise value_error(CALC_ID, "component 1 must boil below component 2.", "Exchange the components.")

    def boiling(x):
        def surplus(t):
            return x * light.pressure(t) + (1.0 - x) * heavy.pressure(t) - pressure

        t = bisect(surplus, low, high, 100)
        return t, x * light.pressure(t) / pressure

    def ratio(t):
        return light.pressure(t) / heavy.pressure(t)

    t, y = boiling(v["liquid_fraction"])
    mean = math.sqrt(ratio(low) * ratio(high))
    points = [boiling(i / 10.0) for i in range(1, 10)]
    errors = [
        abs(mean * x / (1.0 + (mean - 1.0) * x) - points[i][1]) for i, x in enumerate(k / 10.0 for k in range(1, 10))
    ]
    out = {
        "temperature": t,
        "vapor_fraction": y,
        "relative_volatility": ratio(t),
        "boiling_point_1": low,
        "boiling_point_2": high,
        "volatility_top": ratio(low),
        "volatility_bottom": ratio(high),
        "mean_volatility": mean,
        "mean_error": max(errors),
    }
    for i, (boil, vapor) in enumerate(points, 1):
        out[f"temperature_{i}"], out[f"vapor_{i}"] = boil, vapor
    if max(errors) > 0.02:
        ctx.warn("volatility_varies", "The mean volatility misses y by more than 0.02: use the equilibrium data.")
    if pressure > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Boiling curve, x-y data and relative volatility of a binary mixture (Raoult)",
        version="1.0.0",
        summary=(
            "Boiling temperature and vapour composition of an ideal mixture of two liquids at a pressure for a "
            "given composition and in steps of a tenth, with the relative volatility at both ends and its mean "
            "for the shortcut methods."
        ),
        keywords=(
            "t-x-y diagram data",
            "x-y diagram data",
            "relative volatility from vapour pressures",
            "average relative volatility",
            "boiling curve of a binary mixture",
            "Raoult law binary equilibrium",
            "ideal solution vapour liquid equilibrium",
            "相对挥发度",
            "平均相对挥发度",
            "t-x-y 数据",
            "x-y 平衡数据",
            "二元理想溶液平衡",
            "拉乌尔定律二元",
            "沸点组成图",
        ),
        inputs=(
            *constants("1", " of the light component"),
            *constants("2", " of the heavy component"),
            *BASIS,
            positive("pressure", "Absolute pressure.", "kPa", "P", default=101.325, default_reason="normal atmosphere"),
            fraction("liquid_fraction", "Mole fraction of the light component in the liquid.", "x"),
        ),
        outputs=(
            Output("temperature", "Boiling temperature of this liquid.", "degC", "t"),
            Output("vapor_fraction", "Mole fraction of the light component in the vapour.", "1", "y"),
            Output("relative_volatility", "Relative volatility at this composition.", "1", "α"),
            Output("boiling_point_1", "Boiling point of the light component.", "degC", "t_1"),
            Output("boiling_point_2", "Boiling point of the heavy component.", "degC", "t_2"),
            Output("volatility_top", "Relative volatility at the boiling point of the light component.", "1", "α_1"),
            Output("volatility_bottom", "Relative volatility at the boiling point of the heavy component.", "1", "α_2"),
            Output("mean_volatility", "Geometric mean of the last two.", "1", "α_m"),
            Output("mean_error", "Largest error of y when the mean replaces the true equilibrium.", "1", "e_y"),
            *(
                Output(f"temperature_{i}", f"Boiling temperature for x = 0.{i}.", "degC", f"t_x{i}")
                for i in range(1, 10)
            ),
            *(Output(f"vapor_{i}", f"Vapour composition for x = 0.{i}.", "1", f"y_x{i}") for i in range(1, 10)),
        ),
        formulas=(
            "log p_i = A_i − B_i/(T + C_i)",
            "x·p_1(t) + (1 − x)·p_2(t) = P, solved for t",
            "y = x·p_1(t)/P, α = p_1(t)/p_2(t)",
            "α_m = (α_1·α_2)^(1/2)",
            "y ≈ α_m·x/[1 + (α_m − 1)·x]",
        ),
        assumptions=(
            "Ideal liquid (Raoult) and ideal vapour: similar substances at a pressure of a few bar.",
            "The heavy component has the lower vapour pressure over the whole range.",
        ),
        limitations=(
            (
                "For mixtures that are not ideal, such as alcohols with water, take activity coefficients: "
                "mechanical/X-1203 and mechanical/X-1401."
            ),
            ("When the relative volatility changes much between both ends, a method with a constant value misleads."),
        ),
        sources=(
            RAOULT,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1401",
            "mechanical/X-1203",
            "mechanical/S-4011",
            "mechanical/S-4012",
        ),
        formula=_formula,
    )
)

"""mechanical/C-4304 — Column footing on rock: splitting force and bars (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._codes import SCOPE_EN, en1992
from ._gb import positive

CALC_ID = "mechanical/C-4304"
SCOPE = SCOPE_EN


def _formula(v, ctx):
    load, column, b, height = v["load"], v["column_width"], v["base_width"], v["footing_height"]
    if column > b * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column is wider than the footing.",
            hint="Both widths are in m and in the same direction.",
        )
    h = min(b, height)
    force = max(0.25 * (1.0 - column / h) * load, 0.0)
    area = force * 1000.0 / v["steel_strength"]
    result = {"splitting_force": force, "steel_area": area, "steel_per_height": area / h, "spread_height": h}
    length = v["base_length"]
    if length is not None:
        pressure = load / (b * length) / 1000.0
        result["ground_pressure"] = pressure
        if pressure <= v["pressure_limit"] * (1.0 + 1e-9):
            ctx.warn(
                "not_required",
                f"The ground pressure of {pressure:.4g} MPa is not above {v['pressure_limit']:.4g} MPa. The code asks for these bars only above it.",
            )
    if force == 0.0:
        ctx.warn(
            "no_splitting",
            "The column is as wide as the height that spreads the load. No splitting force arises in this direction.",
        )
    bar, count = v["bar_diameter"], None
    if bar is not None:
        if bar < 8.0 * (1.0 - 1e-9):
            ctx.warn("thin_bars", "The code asks for bars of at least 8 mm.")
        count = math.ceil(area / (math.pi * bar**2 / 4.0) - 1e-9)
        result["bar_count"] = float(count)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column footing on rock: splitting force and bars (EN 1992-1-1)",
        version="1.0.0",
        summary="Splitting force in a footing on rock, or on other very stiff ground, from the column load, and the bars across it, to EN 1992-1-1, 9.8.4.",
        keywords=(
            "岩石上的基础 被柱子劈开",
            "基础劈裂",
            "footing on rock split",
            "footing on rock",
            "splitting",
            "splitting reinforcement",
            "column footing",
            "ground pressure",
            "Eurocode 2",
            "EC2",
            "rock foundation",
            "transverse tension",
            "岩石地基",
            "劈裂力",
            "劈裂配筋",
            "柱下独立基础",
            "岩石上基础",
            "欧标",
            "EN 1992-1-1",
        ),
        inputs=(
            positive("load", "Design load of the column (ultimate limit state).", "kN", "N_Ed"),
            positive("column_width", "Width of the column in the direction that is checked.", "m", "c"),
            positive("base_width", "Width of the footing in this direction.", "m", "b"),
            positive("footing_height", "Height of the footing.", "m", "H"),
            positive("steel_strength", "Design yield strength of the bars.", "MPa", "f_yd"),
            positive(
                "base_length",
                "Length of the footing in the other direction. It gives the ground pressure.",
                "m",
                "l",
                False,
            ),
            positive(
                "pressure_limit",
                "Ground pressure above which the code asks for splitting bars.",
                "MPa",
                "q_2",
                default=5.0,
                default_reason="value that EN 1992-1-1, 9.8.4 recommends",
            ),
            positive(
                "bar_diameter",
                "Diameter of the bars, to count them (cut areas, both legs of a tie count).",
                "mm",
                "φ",
                False,
            ),
        ),
        outputs=(
            Output("splitting_force", "Splitting force.", "kN", "F_s"),
            Output("steel_area", "Area of steel across the splitting plane.", "mm**2", "A_s"),
            Output("steel_per_height", "The same per metre of height.", "mm**2/m", "a_s"),
            Output("spread_height", "Height over which the bars are spread.", "m", "h"),
            Output("bar_count", "Number of bars across the plane.", "1", "n"),
            Output("ground_pressure", "Mean ground pressure.", "MPa", "q"),
        ),
        formulas=(
            "h = min(b, H)",
            "F_s = 0.25·(1 − c/h)·N_Ed",
            "A_s = F_s/f_yd, a_s = A_s/h",
            "n = 4·A_s/(π·φ²), rounded up",
            "q = N_Ed/(b·l)",
        ),
        assumptions=(
            "The column stands in the middle of the footing.",
            "The rock carries the load on the whole base or, for a high footing, on a width equal to its height.",
        ),
        limitations=(
            SCOPE,
            "Check both directions, each with its own widths.",
            "The bars are ties or rings with full anchorage on both sides of the plane.",
            "This does not replace the checks of bending, shear and of the rock itself.",
            "The weight of the footing is not in the load; it hardly splits.",
        ),
        sources=(en1992("9.8.4", "Splitting force, smallest bar and pressure limit."),),
        related=(
            "mechanical/C-4301",
            "mechanical/C-2306",
        ),
        formula=_formula,
    )
)

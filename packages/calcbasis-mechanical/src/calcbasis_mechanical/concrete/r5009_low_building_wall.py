"""mechanical/R-5009 — Walls of low buildings with few bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-5009"


def _formula(v, ctx):
    if v["building_height"] > 10.0 or v["storeys"] > 3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only for buildings up to 10 m and up to three storeys.",
            hint="Higher buildings need 0.20 % or more, see mechanical/R-5105.",
        )
    b, d = v["thickness"], v["bar_diameter"]
    layers = v["layers"]
    needed = 0.0015 * b
    area = layers * math.pi * d**2 / 4.0
    largest = min(area / needed, 300.0)
    spacing = v["spacing"] if v["spacing"] is not None else math.floor(largest / 10.0 + 1e-9) * 10.0
    if spacing <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: bars of {d:g} mm would need a spacing below 10 mm in a wall of {b:g} mm.",
            hint="Use thicker bars or two layers.",
        )
    result = {
        "least_thickness": 120.0,
        "needed_steel": 1000.0 * needed,
        "largest_spacing": largest,
        "used_spacing": spacing,
        "steel": 1000.0 * area / spacing,
        "bar_ratio": 100.0 * area / (b * spacing),
        "utilization": 100.0 * spacing / largest,
        "ordinary_steel": 2.0 * b,
        "mass": 2.0 * area / spacing * 7850.0 / 1000.0,
    }
    if b < 120.0:
        ctx.warn("too_thin", "The wall is thinner than 120 mm.")
    if spacing > largest * (1.0 + 1e-9):
        ctx.warn("bars_too_far_apart", "The bars are too few or too far apart.")
    if d < 8.0:
        ctx.warn("thin_bars", "The code advises bars of at least 8 mm in walls (9.4.4).")
    if b > 160.0 and layers < 2:
        ctx.warn("one_layer", "A wall above 160 mm should have two layers of bars (9.4.2).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Walls of low buildings with few bars (GB/T 50010)",
        version="1.0.1",
        summary="Least thickness and spread bars of the concrete walls of a building up to 10 m high and up to three storeys, to GB/T 50010, 9.4.5.",
        keywords=(
            "low-rise wall",
            "thin wall",
            "minimum reinforcement",
            "house",
            "distributed bars",
            "低层房屋墙",
            "多层剪力墙",
            "墙最小配筋率",
            "分布钢筋",
            "120mm厚墙",
            "低层住宅",
        ),
        inputs=(
            positive("building_height", "Height of the building.", "m", "H"),
            Param("storeys", "Number of storeys.", whole=True, unit="1", symbol="n_s", hard_min=1),
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("bar_diameter", "Diameter of the bars.", "mm", "d"),
            Param(
                "layers",
                "Number of layers of bars.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=1,
                default_reason="a thin wall",
            ),
            positive(
                "spacing",
                "Spacing of the bars in both directions. Left out: the largest one, rounded down to 10 mm.",
                "mm",
                "s",
                False,
            ),
        ),
        outputs=(
            Output("least_thickness", "Least thickness of the wall.", "mm", "b_min"),
            Output("needed_steel", "Bars needed for each metre, in each direction, all layers.", "mm**2/m", "a_min"),
            Output("largest_spacing", "Largest spacing of these bars.", "mm", "s_max"),
            Output("used_spacing", "Spacing that is used.", "mm", "s_1"),
            Output("steel", "Bars at this spacing for each metre.", "mm**2/m", "a_s"),
            Output("bar_ratio", "Ratio of the bars.", "percent", "ρ"),
            Output("utilization", "Spacing over the largest spacing.", "percent", "η"),
            Output(
                "ordinary_steel",
                "For comparison: bars that a wall of a higher building needs, with 0.20 %.",
                "mm**2/m",
                "a_2",
            ),
            Output("mass", "Mass of the bars of both directions for each square metre of the wall.", "kg/m**2", "m"),
        ),
        formulas=(
            "H ≤ 10 m and at most 3 storeys: b_min = 120 mm, ρ_min = 0.15 % in both directions",
            "a_min = ρ_min·b_w",
            "s_max = min(n·π·d²/(4·a_min), 300 mm)",
            "a_s = n·π·d²/(4·s_1), ρ = a_s/b_w, η = s_1/s_max",
            "a_2 = 0.0020·b_w, m = 2·7850 kg/m³·a_s",
        ),
        assumptions=("The same bars stand in both directions.",),
        limitations=(
            SCOPE,
            "The strength of the wall and the bars at its ends are separate checks.",
            "Large openings and warm or drying walls need more bars.",
        ),
        sources=(
            gb50010("9.4.5", "Walls of low buildings."),
            gb50010("9.4.2 and 9.4.4", "Layers, diameter and spacing of the bars."),
            gb50010("8.5.1", "Usual least bars."),
        ),
        related=(
            "mechanical/R-5105",
            "mechanical/R-5007",
        ),
        formula=_formula,
    )
)

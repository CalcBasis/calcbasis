"""mechanical/R-5105 — Thickness and spread bars of a concrete wall (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    gb50010,
    gb50011,
    gb55008,
    jgj3,
)
from ._wall import (
    SCOPE_WALL,
    SHORT,
    WALL_GRADE,
    ZONE,
)

CALC_ID = "mechanical/R-5105"


def _formula(v, ctx):
    grade, bottom, straight = v["seismic_grade"], v["zone"] == "bottom", v["straight"] == "yes"
    b, strict = v["thickness"], v["seismic_grade"] in ("one", "two")
    quake = grade != "none"
    least = 160.0
    if quake and v["shaft_partition"] == "no":
        if strict:
            least = (220.0 if straight else 200.0) if bottom else (180.0 if straight else 160.0)
        elif straight and bottom:
            least = 180.0
        if v["short_wall"] == "yes":
            least = max(least, 200.0 if bottom else 180.0)
    result = {}
    if v["free_height"] is not None:
        if strict:
            part = (12.0 if straight else 16.0) if bottom else (16.0 if straight else 20.0)
        elif quake:
            part = (16.0 if straight else 20.0) if bottom else (20.0 if straight else 25.0)
        else:
            part = 25.0
        result["guide_thickness"] = v["free_height"] * 1000.0 / part
        if b < result["guide_thickness"] * (1.0 - 1e-9):
            ctx.warn(
                "slender_wall",
                "The wall is thinner than the usual share of its height. Check it with mechanical/R-5007.",
            )
    transfer = v["building"] == "transfer" and bottom and quake
    ratio = (
        0.0025
        if grade in ("one", "two", "three") or v["building"] == "frame_wall" or v["special_place"] == "yes"
        else 0.0020
    )
    ratio = 0.0030 if transfer else ratio
    apart = 200.0 if transfer or v["special_place"] == "yes" else 300.0
    layers = 2.0 if b <= 400.0 else 3.0 if b <= 700.0 else 4.0
    used = v["layers"] if v["layers"] is not None else layers
    d = v["bar_diameter"]
    area = used * math.pi * d**2 / 4.0
    spacing = min(area / (ratio * b), apart)
    chosen = v["spacing"] if v["spacing"] is not None else spacing
    result.update(
        {
            "least_thickness": least,
            "least_ratio": 100.0 * ratio,
            "least_layers": layers,
            "largest_spacing": spacing,
            "bar_ratio": 100.0 * area / (b * chosen),
            "steel_per_metre": 1000.0 * area / chosen,
            "largest_diameter": b / 10.0,
        }
    )
    if v["short_wall"] == "yes" and quake:
        result["short_wall_ratio"] = (1.2 if strict else 1.0) - (0.0 if bottom else 0.2)
    if b < least:
        ctx.warn("too_thin", "The wall is thinner than the least thickness.")
    if chosen > spacing * (1.0 + 1e-9):
        ctx.warn("bars_too_far_apart", "The spread bars are too few or too far apart.")
    if d < 8.0 or d > b / 10.0:
        ctx.warn("bar_diameter", "The bars must be at least 8 mm and at most a tenth of the thickness (7.2.18).")
    if used < layers:
        ctx.warn("too_few_layers", "A wall this thick needs more layers of bars (7.2.3).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Thickness and spread bars of a concrete wall (JGJ 3)",
        version="1.0.0",
        summary="Least thickness of a concrete shear wall, and the ratio, spacing, diameter and layers of its vertical and horizontal spread bars, to JGJ 3, 7.2.1 to 7.2.3 and 7.2.17 to 7.2.19, and GB 55008.",
        keywords=(
            "minimum wall thickness",
            "distributed reinforcement",
            "minimum reinforcement ratio",
            "shear wall",
            "剪力墙厚度",
            "分布钢筋",
            "最小配筋率",
            "墙身配筋",
            "竖向分布筋",
            "水平分布筋",
            "JGJ 3",
        ),
        inputs=(
            WALL_GRADE,
            ZONE,
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive(
                "free_height",
                "Height of the storey, or the clear length between walls that cross this one if that is less.",
                "m",
                "h_n",
                False,
            ),
            Param(
                "straight",
                "yes: a free wall with a plain rectangular section, without a flange or a column at its ends.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most walls meet others at their ends",
            ),
            SHORT,
            Param(
                "shaft_partition",
                "yes: a wall inside a shaft that only divides lifts or ducts.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a wall that carries the building",
            ),
            Param(
                "building",
                "wall: walls alone. frame_wall: a tall building of frames or flat slabs with walls, or with a tube. transfer: some walls stand on columns.",
                kind="choice",
                choices=("wall", "frame_wall", "transfer"),
                default="wall",
                default_reason="a building with walls alone",
            ),
            Param(
                "special_place",
                "yes: top storey, stair or lift walls of a long building, or end walls.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="any other wall",
            ),
            positive("bar_diameter", "Diameter of the spread bars.", "mm", "d"),
            positive("layers", "Number of layers of bars. Left out: the least number.", "1", "n", False),
            positive("spacing", "Spacing of the bars. Left out: the largest one.", "mm", "s", False),
        ),
        outputs=(
            Output("least_thickness", "Least thickness by grade and zone.", "mm", "b_min"),
            Output("guide_thickness", "Usual thickness for this height. Only with free_height.", "mm", "b_g"),
            Output("least_ratio", "Least ratio of the vertical and of the horizontal bars.", "percent", "ρ_min"),
            Output("bar_ratio", "Ratio of the bars at the given or largest spacing.", "percent", "ρ"),
            Output("largest_spacing", "Largest spacing of these bars.", "mm", "s_max"),
            Output("steel_per_metre", "Bars of all layers for each metre.", "mm**2/m", "a_s"),
            Output("least_layers", "Least number of layers.", "1", "n_min"),
            Output("largest_diameter", "Largest diameter of the bars.", "mm", "d_max"),
            Output(
                "short_wall_ratio",
                "Least ratio of all vertical bars together. Only for a short wall.",
                "percent",
                "ρ_a",
            ),
        ),
        formulas=(
            "b_min for grades one and two: 200 mm in the bottom zone, 160 mm above; straight walls 220 and 180 mm",
            "b_min for three and four and without an earthquake: 160 mm; straight walls in the bottom zone 180 mm; short walls at least 200 and 180 mm",
            "b_g = h_n/16 and h_n/20 for grades one and two, h_n/20 and h_n/25 for three and four; straight walls h_n/12, h_n/16 and h_n/16, h_n/20; without an earthquake h_n/25",
            "ρ_min = 0.25 % for grades one to three, tall frame_wall buildings and special places, else 0.20 %; walls of transfer buildings in the bottom zone 0.30 %",
            "s_max = min(n·π·d²/(4·ρ_min·b_w), 300 mm), 200 mm in special places and with ρ_min = 0.30 %",
            "ρ = n·π·d²/(4·b_w·s), a_s = n·π·d²/(4·s)",
            "n_min = 2 up to 400 mm, 3 up to 700 mm, else 4; d_max = b_w/10",
            "short walls: ρ_a = 1.2 % for one and two, 1.0 % for three and four, above the bottom zone 0.2 % less",
        ),
        assumptions=("The same bars stand at the same spacing in every layer.",),
        limitations=(
            SCOPE_WALL,
            "Low buildings up to 10 m and three storeys may use 0.15 % (GB 55008, 4.4.7). This is not in the result.",
            "The usual thickness is a guide (GB/T 50011, 6.4.1). The stability check of mechanical/R-5007 decides.",
        ),
        sources=(
            jgj3("7.2.1 to 7.2.3, 7.2.18, 7.2.19", "Thickness, layers, spacing and diameter."),
            gb55008("4.4.7", "Least ratio of the spread bars."),
            gb50011("6.4.1", "Thickness over the height of the storey."),
            gb50010("9.4.1", "Thickness of walls without an earthquake."),
        ),
        related=(
            "mechanical/R-5007",
            "mechanical/R-5003",
            "mechanical/R-5104",
        ),
        formula=_formula,
    )
)

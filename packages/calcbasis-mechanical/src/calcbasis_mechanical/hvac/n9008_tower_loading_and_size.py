"""mechanical/N-9008 — loading factor and size of a cooling tower."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EGG_TOWER_SIZING

CALC_ID = "mechanical/N-9008"


def _formula(v, ctx):
    area = v["water_flow"] / v["loading_factor"]
    height = v["characteristic"] * v["loading_factor"] / v["transfer_coefficient"]
    cells = v["cells"]
    cell = area / cells
    length = math.sqrt(v["length_to_width"] * cell)
    if height > 20.0:
        ctx.warn(
            "tall_fill", "The fill would be over 20 m high. Check the loading factor and the mass transfer coefficient."
        )
    return {
        "base_area": area,
        "cell_area": cell,
        "fill_height": height,
        "fill_volume": area * height,
        "cell_length": length,
        "cell_width": cell / length,
        "cell_water": v["water_flow"] / cells,
        "specific_volume": area * height / v["water_flow"],
        "transfer_units": v["characteristic"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling tower size from the loading factor: base area, fill height and fill volume",
        version="1.0.0",
        summary=(
            "Base area, fill height and fill volume of a counterflow cooling tower from the loading factor, the "
            "tower characteristic and the volumetric mass transfer coefficient of the fill, with the area and the "
            "water flow of one cell."
        ),
        keywords=(
            "cooling tower loading factor",
            "water loading of a tower",
            "tower base area",
            "fill height",
            "fill volume",
            "mass transfer coefficient of fill",
            "淋水密度",
            "冷却塔塔体尺寸",
            "填料高度",
            "填料体积",
            "底面积",
            "容积散质系数",
        ),
        inputs=(
            Param(
                "water_flow",
                "Mass flow of water through the tower.",
                unit="kg/s",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading_factor",
                "Loading factor: water flow per unit of base area. A hard duty, with a large range or a close approach, needs a small one.",
                unit="kg/(s*m**2)",
                symbol="ℓ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "characteristic",
                "Tower characteristic KaV/L of the duty.",
                unit="1",
                symbol="M_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "transfer_coefficient",
                "Volumetric mass transfer coefficient Ka of the fill. The report back-calculates about 0.45 kg/(s·m³), which is 100 lb/(h·ft³), from the loading factors of its figures.",
                unit="kg/(s*m**3)",
                symbol="Ka",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                default=0.445,
                default_reason="the 100 lb/(h·ft³) the report recommends",
            ),
            Param(
                "cells",
                "Number of cells the tower is split into.",
                symbol="N",
                hard_min=1.0,
                hard_max=40.0,
                whole=True,
                default=1,
                default_reason="one cell",
            ),
            Param(
                "length_to_width",
                "Length over width of the base of one cell, to report the sides.",
                unit="1",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                default=1.0,
                default_reason="a square cell",
            ),
        ),
        outputs=(
            Output("base_area", "Base area of the whole tower.", "m**2", "B"),
            Output("cell_area", "Base area of one cell.", "m**2", "B_1"),
            Output("fill_height", "Height of the fill.", "m", "Z"),
            Output("fill_volume", "Volume of the fill of the whole tower.", "m**3", "V"),
            Output("cell_length", "Longer side of one cell.", "m", "a"),
            Output("cell_width", "Shorter side of one cell.", "m", "b"),
            Output("cell_water", "Water flow of one cell.", "kg/s", "L_1"),
            Output("specific_volume", "Fill volume per unit of water flow.", "m**3/(kg/s)", "v_L"),
            Output("transfer_units", "Transfer units of the fill: the characteristic again, for a check.", "1", "NTU"),
        ),
        formulas=(
            "B = L/ℓ",
            "Z = (KaV/L)·ℓ/Ka",
            "V = B·Z",
            "B_1 = B/N, a = √(r·B_1), b = B_1/a",
        ),
        assumptions=(
            "The water is spread evenly over the base, so every part of the fill is loaded the same.",
            "The volumetric mass transfer coefficient of the fill does not change with the loading.",
            "The cells are alike and share the water evenly.",
        ),
        limitations=(
            (
                "The loading factors of the report go with its recommended value of the mass transfer coefficient, "
                "and both come from older fills. Modern fills carry more water per unit of area; where the maker "
                "gives data, use theirs."
            ),
            (
                "The fill height is the height of the fill, not the height of the tower: the distribution, the drift "
                "eliminators, the basin and the fan deck come on top."
            ),
            (
                "Nothing here checks the air side. The pressure drop of the fill and the fan that has to move the air "
                "are a separate question."
            ),
            "The split into cells is only geometry; it says nothing about how the tower is run at part load.",
        ),
        sources=(EGG_TOWER_SIZING,),
        related=(
            "mechanical/N-9002",
            "mechanical/N-9004",
            "mechanical/N-9006",
            "mechanical/N-9009",
        ),
        formula=_formula,
    )
)

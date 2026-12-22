"""mechanical/S-4106 — least wetting rate of a packed column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EPA_ABSORBER, positive

CALC_ID = "mechanical/S-4106"

SQUARE_FOOT = 0.09290304
WETTING = {"random_packing": 1.3 * SQUARE_FOOT, "large_rings_or_grid": 0.85 * SQUARE_FOOT}


def _formula(v, ctx):
    rate = WETTING[v["packing_type"]]
    least = rate * v["packing_area"]
    area = math.pi / 4.0 * v["column_diameter"] ** 2
    load = v["liquid_flow"] / area
    if load < least:
        ctx.warn("poor_wetting", "Part of the packing stays dry: recirculate liquid or choose a smaller diameter.")
    return {
        "wetting_ratio": load / least,
        "liquid_load": load,
        "minimum_load": least,
        "minimum_flow": least * area,
        "maximum_diameter": math.sqrt(4.0 * v["liquid_flow"] / (math.pi * least)),
        "wetting_rate": load / v["packing_area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Least liquid flow to wet a packed column",
        version="1.0.0",
        summary=(
            "Whether the liquid in a packed column or scrubber wets the whole packing. Compares the liquid load "
            "with the least one for the surface of the packing and gives the flow or the diameter at which they "
            "are equal."
        ),
        keywords=(
            "minimum wetting rate",
            "packing wetting",
            "liquid load packed column",
            "irrigation rate scrubber",
            "dry packing",
            "最小润湿率",
            "填料润湿",
            "喷淋密度",
            "最小喷淋密度",
            "填料塔液体负荷",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow onto the packing.", "m**3/h", "Q_l"),
            positive("column_diameter", "Inside diameter of the column.", "m", "D"),
            positive("packing_area", "Surface of the packing per volume, from the maker.", "m**2/m**3", "a"),
            Param(
                "packing_type",
                "random_packing: most packings; large_rings_or_grid: rings above 75 mm and structured grid.",
                kind="choice",
                choices=("random_packing", "large_rings_or_grid"),
                required=False,
                default="random_packing",
                default_reason="the more demanding of the two",
            ),
        ),
        outputs=(
            Output("wetting_ratio", "Liquid load over the least one; at least 1 is needed.", "1", "x_w"),
            Output("liquid_load", "Liquid flow per cross-section.", "m/h", "B"),
            Output("minimum_load", "Least liquid load for this packing.", "m/h", "B_min"),
            Output("minimum_flow", "Least liquid flow for this column.", "m**3/h", "Q_min"),
            Output("maximum_diameter", "Largest diameter that this flow wets.", "m", "D_max"),
            Output("wetting_rate", "Liquid flow per wetted edge of the packing.", "m**2/h", "W"),
        ),
        formulas=(
            "B = 4·Q_l/(π·D²), W = B/a",
            "W_min = 1.3 ft²/h = 0.1208 m²/h, or 0.85 ft²/h = 0.0790 m²/h for large rings and grid",
            "B_min = W_min·a, x_w = B/B_min",
            "Q_min = B_min·π·D²/4",
            "D_max = √[4·Q_l/(π·B_min)]",
        ),
        assumptions=(("Water-like liquid, spread evenly over the top of the packing."),),
        limitations=(
            ("Plastics that water does not wet need more liquid."),
            ("A distributor with too few points leaves dry zones whatever the flow."),
        ),
        sources=(EPA_ABSORBER,),
        related=(
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)

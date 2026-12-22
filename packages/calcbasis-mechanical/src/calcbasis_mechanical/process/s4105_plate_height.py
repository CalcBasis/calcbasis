"""mechanical/S-4105 — height equivalent to a theoretical plate."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import MECHANICS, PLATE_HEIGHT, positive

CALC_ID = "mechanical/S-4105"


def _stage_factor(ratio):
    """Transfer units of the gas in one ideal stage."""
    if abs(ratio - 1.0) < 1e-9:
        return 1.0
    return math.log(ratio) / (ratio - 1.0)


def _formula(v, ctx):
    ratio = v["equilibrium_slope"] * v["gas_flow"] / v["liquid_flow"]
    factor = _stage_factor(ratio)
    films = v["gas_film_height"] is not None and v["liquid_film_height"] is not None
    given = [films, v["overall_height"] is not None, v["measured_plate_height"] is not None]
    if sum(given) != 1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give both film heights, or the overall height, or a measured plate height, and only one.",
            hint="Use gas_film_height with liquid_film_height, or overall_height, or measured_plate_height.",
        )
    if films:
        unit = v["gas_film_height"] + ratio * v["liquid_film_height"]
    elif v["overall_height"] is not None:
        unit = v["overall_height"]
    else:
        unit = v["measured_plate_height"] / factor
    plate = unit * factor
    out = {
        "plate_height": plate,
        "slope_ratio": ratio,
        "stage_units": factor,
        "gas_unit_height": unit,
        "liquid_unit_height": unit / ratio,
    }
    if v["stages"] is not None:
        out["transfer_units"] = v["stages"] * factor
        out["bed_height"] = v["stages"] * plate * v["height_margin"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Height equivalent to a theoretical plate (HETP)",
        version="1.0.0",
        summary=(
            "Height of packing that does the work of one ideal stage, from the heights of the transfer units and "
            "the slopes of the operating and equilibrium lines. With the height of the bed."
        ),
        keywords=(
            "HETP",
            "height equivalent to a theoretical plate",
            "HETP from HTU",
            "packing efficiency",
            "packed bed height distillation",
            "transfer units per stage",
            "等板高度",
            "理论板当量高度",
            "填料效率",
            "填料精馏塔填料高度",
            "传质单元高度换算",
        ),
        inputs=(
            positive(
                "equilibrium_slope",
                "Slope m of the equilibrium line: change of the mole fraction in the gas over that in the liquid.",
                "1",
                "m",
            ),
            positive("gas_flow", "Molar flow of the gas or vapour in this section.", "kmol/h", "G"),
            positive("liquid_flow", "Molar flow of the liquid in this section.", "kmol/h", "L"),
            positive("gas_film_height", "Height of a transfer unit for the gas film.", "m", "H_G", required=False),
            positive(
                "liquid_film_height", "Height of a transfer unit for the liquid film.", "m", "H_L", required=False
            ),
            positive(
                "overall_height",
                "Overall height of a transfer unit, based on the gas. Use it instead of the two films.",
                "m",
                "H_O",
                required=False,
            ),
            positive(
                "measured_plate_height",
                "Measured plate height at these flows, to turn it into transfer units.",
                "m",
                "H_P",
                required=False,
            ),
            positive("stages", "Ideal stages that the bed must do, for its height.", "1", "N", required=False),
            positive(
                "height_margin",
                "Factor on the height of the bed for uneven flow.",
                "1",
                "f_h",
                required=False,
                default=1.0,
                default_reason="no allowance",
            ),
        ),
        outputs=(
            Output("plate_height", "Height of packing for one ideal stage.", "m", "H_E"),
            Output("slope_ratio", "Slope of the equilibrium line over that of the operating line.", "1", "λ"),
            Output("stage_units", "Transfer units of the gas in one ideal stage.", "1", "n_1"),
            Output("gas_unit_height", "Overall height of a transfer unit, based on the gas.", "m", "H_OG"),
            Output("liquid_unit_height", "Overall height of a transfer unit, based on the liquid.", "m", "H_OL"),
            Output("transfer_units", "Overall transfer units of the gas in the bed.", "1", "N_OG"),
            Output("bed_height", "Height of the bed.", "m", "H_b"),
        ),
        formulas=(
            "λ = m·G/L",
            "n_1 = ln λ/(λ − 1), 1 at λ = 1",
            "H_OG = H_G + λ·H_L, or H_O, or H_P/n_1",
            "H_OL = H_OG/λ",
            "H_E = H_OG·n_1",
            "N_OG = N·n_1, H_b = f_h·N·H_E",
        ),
        assumptions=(
            ("Both lines are straight over the stage, and both flows are constant."),
            ("Gas and liquid are spread evenly over the packing."),
        ),
        limitations=(
            (
                "The heights of the transfer units come from tests or from the maker of the packing; this "
                "calculation does not estimate them."
            ),
            ("Where λ changes along the column, calculate each section by itself."),
            ("Poor distribution of the liquid raises the plate height, see mechanical/S-4109."),
        ),
        sources=(
            PLATE_HEIGHT,
            MECHANICS,
        ),
        related=(
            "mechanical/S-4107",
            "mechanical/S-4108",
            "mechanical/S-4102",
            "mechanical/S-4109",
        ),
        formula=_formula,
    )
)

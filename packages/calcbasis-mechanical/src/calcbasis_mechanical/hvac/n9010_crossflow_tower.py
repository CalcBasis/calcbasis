"""mechanical/N-9010 — cross flow cooling tower by a two dimensional difference."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    PRESSURE,
    WATER_HEAT,
    air_pressure,
    own,
    saturated_enthalpy,
    saturation_from_enthalpy,
    scope_error,
)

CALC_ID = "mechanical/N-9010"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    hot, wet = v["hot_water_temperature"], v["wet_bulb"]
    ratio, merkel = v["water_air_ratio"], v["merkel"]
    cells = int(v["cells"])
    if hot <= wet:
        raise scope_error(
            CALC_ID,
            "the warm water is not above the wet bulb temperature of the air.",
            "A tower cools water only to a few degrees above the wet bulb temperature.",
        )
    water = [hot] * cells
    air = [saturated_enthalpy(wet, pressure)] * cells
    for row in range(cells):
        for column in range(cells):
            force = saturated_enthalpy(water[column], pressure) - air[row]
            if force <= 0.0:
                raise scope_error(
                    CALC_ID,
                    "the air reaches the water temperature before it leaves the fill: this flow of air cannot "
                    "cool the water that far.",
                    "Take more air, that is a smaller water to air ratio.",
                )
            water[column] -= merkel * force / (cells * WATER_HEAT)
            air[row] += merkel * ratio * force / cells
    cold = sum(water) / cells
    outlet = sum(air) / cells
    if cold <= wet:
        ctx.warn(
            "below_the_wet_bulb",
            "The grid cools the water to the wet bulb temperature or past it, which no tower does. Take a "
            "smaller Merkel number or a larger water to air ratio.",
        )
    return {
        "cold_water_temperature": cold,
        "cooling_range": hot - cold,
        "approach": cold - wet,
        "effectiveness": (hot - cold) / (hot - wet),
        "outlet_enthalpy": outlet,
        "outlet_wet_bulb": saturation_from_enthalpy(outlet, pressure),
        "heat_per_water": WATER_HEAT * (hot - cold),
        "coldest_column": min(water),
        "warmest_column": max(water),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross flow cooling tower: cold water and outlet air from a two dimensional difference of Merkel",
        version="1.0.0",
        summary=(
            "Water a cross flow tower gives back and air it sends out, worked out on a grid: the water falls down "
            "through the fill while the air crosses it sideways, so the two states change in different directions "
            "and a single curve will not do. The fill is cut into cells, and in each cell what passes is driven "
            "by the enthalpy of saturated air at the water of that cell less the enthalpy of the air that enters "
            "it, which carries the water down the rows and the air across the columns."
        ),
        keywords=(
            "cross flow cooling tower",
            "two dimensional difference of a tower",
            "Merkel number of a cross flow tower",
            "cold water of a cross flow tower",
            "outlet air of a cooling tower",
            "横流冷却塔",
            "二维差分",
            "横流塔热力计算",
            "冷却塔出水温度",
            "冷却塔出口空气",
        ),
        inputs=(
            Param(
                "hot_water_temperature",
                "Temperature of the warm water that is spread over the top of the fill.",
                unit="degC",
                symbol="T_h",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "wet_bulb",
                "Wet bulb temperature of the air that enters the fill from the side.",
                unit="degC",
                symbol="t_wb",
                hard_min=-10.0,
                hard_max=45.0,
            ),
            Param(
                "water_air_ratio",
                "Mass flow of water over the mass flow of dry air through the whole tower.",
                unit="1",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "merkel",
                "Merkel number of the fill, KaV/L, which mechanical/N-9002 works out from a test of the same fill.",
                unit="1",
                symbol="Me",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "cells",
                "Cells along each side of the grid. Twenty is enough for a result good to a few hundredths of a degree.",
                unit="1",
                symbol="n",
                hard_min=4.0,
                hard_max=80.0,
                default=20.0,
                default_reason="enough for a few hundredths of a degree",
                whole=True,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output(
                "cold_water_temperature",
                "Mean temperature of the water that leaves the bottom of the fill.",
                "degC",
                "T_c",
            ),
            Output("cooling_range", "Water temperature drop over the fill.", "K", "ΔT"),
            Output("approach", "Cold water above the wet bulb temperature of the entering air.", "K", "δT"),
            Output("effectiveness", "Range divided by the largest drop the air could drive.", "1", "ε"),
            Output("outlet_enthalpy", "Mean enthalpy of the air that leaves the far side.", "kJ/kg", "h_2"),
            Output("outlet_wet_bulb", "Wet bulb temperature of that air, taken as saturated.", "degC", "t_2"),
            Output("heat_per_water", "Heat each kg of water gives up.", "kJ/kg", "q"),
            Output(
                "coldest_column",
                "Coldest of the columns of water at the bottom, the one nearest the air inlet.",
                "degC",
                "T_min",
            ),
            Output("warmest_column", "Warmest of those columns, the one farthest from the air inlet.", "degC", "T_max"),
        ),
        formulas=(
            "cell: Δt_w = Me·(h_s(t_w) − h_a)/n",
            "cell: Δh_a = Me·λ·(h_s(t_w) − h_a)/n",
            "the water falls down the rows, the air crosses the columns",
            "T_c = mean of the columns at the bottom, h_2 = mean of the rows at the far side",
            "ΔT = T_h − T_c, δT = T_c − t_wb, ε = ΔT/(T_h − t_wb)",
        ),
        assumptions=(
            (
                "The heat and the mass that pass follow Merkel: the enthalpy of saturated air at the water is what "
                "drives them, and the water that evaporates is left out of the balance."
            ),
            (
                "The air that enters is on the saturation curve at its wet bulb temperature, which is what the Merkel "
                "method takes."
            ),
            (
                "The water is spread evenly over the top of the fill and the air evenly over its side, and neither "
                "mixes sideways inside it."
            ),
            "The transfer is spread evenly through the fill, so every cell holds the same share of it.",
        ),
        limitations=(
            (
                "This is a difference of our own on the Merkel model, not the method of a standard. A test of the "
                "tower is what settles its real performance."
            ),
            (
                "The Merkel number has to come from a test of that fill in a cross flow tower. A number measured in a "
                "counterflow tower is not the same number."
            ),
            (
                "The water that evaporates is left out, as Merkel does. It is about one part in a hundred of the "
                "flow, and leaving it out makes the result a little conservative."
            ),
            (
                "The outlet air is taken as saturated to report its wet bulb temperature. Real outlet air is close to "
                "saturated but not quite."
            ),
            (
                "The grid is explicit, so each cell is worked out from what enters it. Few cells cool a little too "
                "much; twenty by twenty is close to the limit of many."
            ),
        ),
        sources=(
            own(
                "Two dimensional difference of a cross flow cooling tower",
                "Merkel transfer in every cell of a grid, the water falling down the rows and the air crossing the columns.",
            ),
        ),
        related=(
            "mechanical/N-9002",
            "mechanical/N-9005",
            "mechanical/N-9006",
            "mechanical/N-9012",
        ),
        formula=_formula,
    )
)

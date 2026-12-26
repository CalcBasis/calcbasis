"""mechanical/X-7305 — time to start a column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7305"


WARMING = own(
    "Heating with a loss in proportion to the temperature difference",
    "Heat balance C·dt/dτ = Q − UA·(t − t_0), integrated; condensate for the trays from the heat left.",
)


def _formula(v, ctx):
    power, ua = v["heating_power"], v["loss_coefficient"] / 1000.0
    first, last, around = v["start_temperature"], v["boiling_temperature"], v["ambient_temperature"]
    if last <= first:
        raise value_error(CALC_ID, "the boiling point must be above the start.", "Check the temperatures.")
    store = v["liquid_mass"] * v["liquid_heat_capacity"] + v["steel_mass"] * v["steel_heat_capacity"]
    loss = ua * (last - around)
    if power <= loss * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the heat loss eats up all the heat before the boiling point.", "Raise the heat.")
    span = ua * (last - first) / (power - ua * (first - around))
    warm = store * (last - first) / (power - ua * (first - around))
    if span > 1e-9:
        warm *= -math.log1p(-span) / span
    load = v["tray_liquid"] * v["heat_of_vaporization"] / (power - loss)
    fill = v["liquid_mass"] / v["fill_rate"]
    if loss > 0.3 * power:
        ctx.warn("loss", "More than 30 % of the heat is lost at the boiling point: check the insulation.")
    return {
        "fill_time": fill,
        "heating_time": warm / 3600.0,
        "loading_time": load / 3600.0,
        "total_time": fill + (warm + load) / 3600.0,
        "heat": power * (warm + load) / 3600.0,
        "final_loss": loss,
        "lowest_power": max(loss, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column start-up: time to fill, heat up and load the trays",
        version="1.0.0",
        summary=(
            "Time from an empty cold column to total reflux: filling the sump, heating steel and liquid to the "
            "boiling point against the heat loss, and making the liquid that hangs on the trays."
        ),
        keywords=(
            "distillation column start-up time",
            "heat up time column",
            "time to total reflux",
            "filling trays start-up",
            "精馏塔 开工时间",
            "塔 升温时间",
            "开车 全回流 时间",
            "塔釜 装液 升温",
        ),
        inputs=(
            positive("liquid_mass", "Liquid in the sump and the reboiler.", "kg", "m_L"),
            positive("fill_rate", "Rate of filling.", "kg/h", "m_F"),
            positive("liquid_heat_capacity", "Heat capacity of the liquid.", "kJ/(kg*K)", "c_L"),
            positive("steel_mass", "Steel that is heated with it.", "kg", "m_S"),
            positive(
                "steel_heat_capacity",
                "Heat capacity of the steel.",
                "kJ/(kg*K)",
                "c_S",
                default=0.48,
                default_reason="carbon steel",
            ),
            temperature("start_temperature", "Temperature at the start.", "t_1"),
            temperature("boiling_temperature", "Boiling temperature in the sump.", "t_2"),
            temperature(
                "ambient_temperature",
                "Temperature of the surroundings.",
                "t_0",
                default=20.0,
                default_reason="mild day",
            ),
            positive("heating_power", "Heat of the reboiler during heating.", "kW", "Q"),
            Param(
                "loss_coefficient",
                "Heat loss for each kelvin above the surroundings.",
                unit="W/K",
                symbol="UA",
                default=0.0,
                default_reason="well insulated",
                hard_min=0.0,
            ),
            Param(
                "tray_liquid",
                "Liquid that hangs on trays or packing and in the reflux drum.",
                unit="kg",
                symbol="m_T",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            positive("heat_of_vaporization", "Heat of vaporization of the liquid.", "kJ/kg", "h_v"),
        ),
        outputs=(
            Output("fill_time", "Time to fill the sump.", "h", "τ_F"),
            Output("heating_time", "Time to heat to the boiling point.", "h", "τ_H"),
            Output("loading_time", "Time to make the liquid on the trays.", "h", "τ_T"),
            Output("total_time", "Time to total reflux.", "h", "τ"),
            Output("heat", "Heat of the reboiler until then.", "kWh", "E"),
            Output("final_loss", "Heat loss at the boiling point.", "kW", "Q_L"),
            Output("lowest_power", "Heat with which the boiling point is just never reached.", "kW", "Q_m"),
        ),
        formulas=(
            "τ_F = m_L/m_F",
            "C = m_L·c_L + m_S·c_S",
            "τ_H = C/UA·ln{[Q − UA·(t_1 − t_0)]/[Q − UA·(t_2 − t_0)]}, UA = 0: C·(t_2 − t_1)/Q",
            "Q_L = UA·(t_2 − t_0), Q_m = Q_L",
            "τ_T = m_T·h_v/(Q − Q_L)",
            "τ = τ_F + τ_H + τ_T, E = Q·(τ_H + τ_T)",
        ),
        assumptions=(
            "Steel and liquid have one temperature; the heat of the reboiler is constant.",
            "Filling is finished before heating starts.",
        ),
        limitations=(
            "Thick shells and glass set a limit to the rate of heating.",
            ("The time until the products are pure after total reflux is not in here; it is often the longest part."),
            "A vacuum column is evacuated first.",
        ),
        sources=(WARMING,),
        related=(
            "mechanical/X-2206",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)

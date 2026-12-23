"""mechanical/D-2001 — single effect evaporator: balances, steam and area."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    BOILING_POINT_RISE,
    COMPANION_EVAPORATION,
    IF97,
    NPTEL_EVAPORATION,
    boiling_temperature,
    check_solution_temperature,
    heat_to_vapor,
    latent_heat,
    positive,
    scope_error,
    share,
)

CALC_ID = "mechanical/D-2001"


def _formula(v, ctx):
    feed, xf, xp = v["feed_flow"], v["feed_fraction"], v["product_fraction"]
    if not xf < xp:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the product must hold more solute than the feed.",
            hint="Check whether the two fractions were swapped.",
        )
    boiling = boiling_temperature(CALC_ID, v["absolute_pressure"]) + v["boiling_point_rise"]
    check_solution_temperature(CALC_ID, boiling)
    steam_temperature = boiling_temperature(CALC_ID, v["steam_pressure"])
    if steam_temperature <= boiling:
        raise scope_error(
            CALC_ID,
            f"the steam ({steam_temperature:.4g} °C) is not hotter than the boiling solution ({boiling:.4g} °C).",
            "Raise the steam pressure or lower the pressure in the evaporator.",
        )
    product = feed * xf / xp
    vapor = feed - product
    warming = feed * v["feed_heat"] / 1000.0 * (boiling - v["feed_temperature"]) / 3600.0
    evaporation = vapor * heat_to_vapor(boiling, v["absolute_pressure"]) / 3600.0
    duty = warming + evaporation
    if duty <= 0.0:
        raise scope_error(
            CALC_ID,
            "the hot feed gives all the vapour by flashing; no steam is needed.",
            "Use mechanical/D-2201 for a flash.",
        )
    heat = duty / (1.0 - v["loss_share"])
    steam = heat * 3600.0 / latent_heat(steam_temperature)
    difference = steam_temperature - boiling
    out = {
        "product_flow": product,
        "vapor_flow": vapor,
        "boiling_temperature": boiling,
        "steam_temperature": steam_temperature,
        "temperature_difference": difference,
        "heat_duty": duty,
        "feed_heating": warming,
        "steam_flow": steam,
        "steam_economy": vapor / steam,
    }
    if v["heat_transfer_coefficient"] is not None:
        area = duty * 1000.0 / (v["heat_transfer_coefficient"] * difference)
        out["area"] = area
        out["evaporation_rate"] = vapor / area
        if v["installed_area"] is not None:
            out["area_use"] = area / v["installed_area"]
            if out["area_use"] > 1.0 + 1e-9:
                ctx.warn("area_too_small", "The installed surface is too small for this duty.")
    elif v["installed_area"] is not None:
        out["needed_coefficient"] = duty * 1000.0 / (v["installed_area"] * difference)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single effect evaporator: steam, vapour and area",
        version="1.0.0",
        summary=(
            "Mass and heat balance of one evaporator with steam heating: concentrate, water evaporated, steam "
            "used, steam economy, boiling temperature and heating surface. Or the coefficient an installed "
            "surface must reach."
        ),
        keywords=(
            "single effect evaporator",
            "evaporator area",
            "steam economy",
            "evaporator heat balance",
            "concentrate a solution",
            "evaporator capacity",
            "steam consumption evaporator",
            "单效蒸发器",
            "蒸发器面积",
            "蒸汽经济性",
            "蒸汽耗量",
            "蒸发量",
            "浓缩",
            "蒸发强度",
        ),
        inputs=(
            positive("feed_flow", "Mass flow of the feed solution.", "kg/h", "F"),
            share("feed_fraction", "Mass fraction of the solute in the feed.", "x_F"),
            share("product_fraction", "Mass fraction of the solute in the concentrate.", "x_P"),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=340.0
            ),
            positive(
                "feed_heat",
                "Specific heat of the feed.",
                "J/(kg*K)",
                "c_F",
                required=False,
                default=4186.0,
                default_reason="a dilute solution in water",
            ),
            positive("absolute_pressure", "Absolute pressure in the vapour space.", "kPa", "p_1"),
            BOILING_POINT_RISE,
            positive("steam_pressure", "Absolute pressure of the saturated heating steam.", "kPa", "p_S"),
            positive(
                "heat_transfer_coefficient",
                "Overall heat transfer coefficient of the heating surface.",
                "W/(m**2*K)",
                "U",
                required=False,
            ),
            positive("installed_area", "Heating surface of an evaporator you have.", "m**2", "A_g", required=False),
            Param(
                "loss_share",
                "Share of the steam heat lost to the surroundings.",
                unit="1",
                symbol="x_l",
                required=False,
                default=0.0,
                default_reason="a well insulated evaporator",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("product_flow", "Mass flow of the concentrate.", "kg/h", "L"),
            Output("vapor_flow", "Water evaporated.", "kg/h", "V"),
            Output("boiling_temperature", "Boiling temperature of the solution.", "degC", "t_1"),
            Output("steam_temperature", "Temperature of the condensing steam.", "degC", "t_S"),
            Output("temperature_difference", "Temperature difference over the heating surface.", "delta_degC", "Δt"),
            Output("heat_duty", "Heat through the heating surface.", "kW", "q"),
            Output(
                "feed_heating", "Part that brings the feed to the boil; negative for a feed that flashes.", "kW", "q_F"
            ),
            Output("steam_flow", "Heating steam.", "kg/h", "S"),
            Output("steam_economy", "Water evaporated per steam used.", "1", "e_s"),
            Output("area", "Heating surface needed.", "m**2", "A"),
            Output("evaporation_rate", "Water evaporated per area.", "kg/(m**2*h)", "g_v"),
            Output("area_use", "Surface needed over the installed one.", "1", "x_A"),
            Output("needed_coefficient", "Coefficient the installed surface must reach.", "W/(m**2*K)", "U_n"),
        ),
        formulas=(
            "L = F·x_F/x_P, V = F − L",
            "t_1 = t_sat(p_1) + Δt_b, t_S = t_sat(p_S), Δt = t_S − t_1",
            "q_F = F·c_F·(t_1 − t_F)/(3.6·10⁶)",
            "q = q_F + V·[h_v(t_1, p_1) − h_w(t_1)]/3600 (kJ/kg, kg/h, kW)",
            "S = 3600·q/[(1 − x_l)·r(t_S)], e_s = V/S",
            "A = 1000·q/(U·Δt), g_v = V/A, x_A = A/A_g",
            "U_n = 1000·q/(A_g·Δt)",
        ),
        assumptions=(
            (
                "The solution mixes without heat effect, so its enthalpy follows from its specific heat and the "
                "water it loses."
            ),
            ("The vapour leaves at the temperature of the solution, the condensate at that of the steam."),
            ("The solution in the evaporator has the concentration of the product."),
        ),
        limitations=(
            (
                "Strong sodium hydroxide, sulfuric acid and some salts give off heat when diluted; concentrating "
                "them takes more heat than given here."
            ),
            ("The static head lowers the difference further, see mechanical/D-1205."),
        ),
        sources=(
            NPTEL_EVAPORATION,
            COMPANION_EVAPORATION,
            IF97,
        ),
        related=(
            "mechanical/D-1203",
            "mechanical/D-1205",
            "mechanical/D-2101",
            "mechanical/D-2201",
        ),
        formula=_formula,
    )
)

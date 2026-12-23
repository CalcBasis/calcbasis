"""mechanical/D-4108 — heat balance of drying with superheated steam."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    BALANCE,
    IF97,
    WATER_HEAT,
    boiling_temperature,
    latent_heat,
    positive,
    region2,
    scope_error,
)

CALC_ID = "mechanical/D-4108"


def _formula(v, ctx):
    p = v["absolute_pressure"] / 1000.0  # MPa
    boiling = boiling_temperature(CALC_ID, v["absolute_pressure"])
    t1, t2, tf = v["steam_inlet_temperature"], v["steam_outlet_temperature"], v["feed_temperature"]
    if not tf <= boiling < t2 < t1:
        raise scope_error(
            CALC_ID,
            f"water boils at {boiling:.4g} °C here; the steam must stay hotter and cool down in the dryer.",
            "The feed must be colder than that, the outlet hotter, and the inlet hotter still.",
        )
    inlet, outlet = region2(t1 + 273.15, p), region2(t2 + 273.15, p)
    water = v["evaporation"]
    evaporation = water * (outlet["h"] - WATER_HEAT * tf)
    solid = v["dry_solid_flow"] * v["solid_specific_heat"] / 1000.0 * (boiling - tf)
    need = (evaporation + solid) * (1.0 + v["loss_share"])
    flow = need / (inlet["h"] - outlet["h"])
    recovered = water * latent_heat(boiling)
    return {
        "circulating_steam": flow,
        "heater_duty": need / 3600.0,
        "surplus_steam": water,
        "heat_per_water": need / water,
        "recoverable_heat": recovered / 3600.0,
        "net_heat_per_water": (need - recovered) / water,
        "boiling_temperature_result": boiling,
        "inlet_volume_flow": flow * inlet["v"],
        "outlet_volume_flow": (flow + water) * outlet["v"],
        "circulation_ratio": flow / water,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Superheated steam drying: circulating steam and heat",
        version="1.0.0",
        summary=(
            "Steam to circulate, heater duty and surplus steam of a dryer that uses superheated steam instead of "
            "air, and the heat left to pay if the surplus steam is used elsewhere."
        ),
        keywords=(
            "superheated steam drying",
            "airless drying",
            "steam dryer",
            "closed loop steam dryer",
            "surplus steam",
            "过热蒸汽干燥",
            "无空气干燥",
            "余汽利用",
            "干燥节能",
        ),
        inputs=(
            positive("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Param(
                "absolute_pressure",
                "Absolute pressure in the dryer.",
                unit="kPa",
                symbol="p",
                required=False,
                default=101.325,
                default_reason="atmospheric pressure",
                hard_min=0.7,
                hard_max=10000.0,
            ),
            Param(
                "steam_inlet_temperature",
                "Temperature of the steam before the dryer.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=700.0,
            ),
            Param(
                "steam_outlet_temperature",
                "Temperature of the steam behind the dryer.",
                unit="degC",
                symbol="t_2",
                hard_min=0.01,
                hard_max=700.0,
            ),
            Param(
                "feed_temperature",
                "Temperature of the wet feed.",
                unit="degC",
                symbol="t_F",
                hard_min=0.01,
                hard_max=300.0,
            ),
            Param(
                "dry_solid_flow",
                "Dry solid that is warmed to the boiling temperature.",
                unit="kg/h",
                symbol="G_s",
                required=False,
                default=0.0,
                default_reason="heat of the solid not counted",
                hard_min=0.0,
            ),
            positive(
                "solid_specific_heat",
                "Specific heat of the dry solid.",
                "J/(kg*K)",
                "c_s",
                required=False,
                default=1500.0,
                default_reason="typical of organic solids",
            ),
            Param(
                "loss_share",
                "Heat lost to the surroundings and with leaking steam, over the heat the drying takes.",
                unit="1",
                symbol="y_q",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("circulating_steam", "Superheated steam fed to the dryer.", "kg/h", "G_1"),
            Output("heater_duty", "Heat of the superheater.", "kW", "q"),
            Output("surplus_steam", "Steam that has to leave the loop.", "kg/h", "G_x"),
            Output("heat_per_water", "Heat per kg of water evaporated.", "kJ/kg", "e_w"),
            Output("recoverable_heat", "Heat of condensation of the surplus steam.", "kW", "q_r"),
            Output("net_heat_per_water", "Heat per kg of water after the use of the surplus steam.", "kJ/kg", "e_n"),
            Output("boiling_temperature_result", "Temperature of the wet material.", "degC", "t_s"),
            Output("inlet_volume_flow", "Volume flow of the steam at the inlet.", "m**3/h", "Q_1"),
            Output("outlet_volume_flow", "Volume flow of the steam at the outlet.", "m**3/h", "Q_2"),
            Output("circulation_ratio", "Circulating steam per kg of water evaporated.", "1", "R_G"),
        ),
        formulas=(
            "q = {m_v·[h(t_2, p) − 4.186·t_F] + G_s·c_s/1000·(t_s − t_F)}·(1 + y_q)/3600, t_s = t_s(p)",
            "G_1 = 3600·q/[h(t_1, p) − h(t_2, p)], R_G = G_1/m_v",
            "G_x = m_v, q_r = m_v·r(t_s)/3600",
            "e_w = 3600·q/m_v, e_n = 3600·(q − q_r)/m_v",
            "Q_1 = G_1·v(t_1, p), Q_2 = (G_1 + m_v)·v(t_2, p)",
        ),
        assumptions=(
            ("No air leaks in, and the wet material stays at the boiling temperature."),
            ("The surplus steam condenses at the pressure of the dryer."),
        ),
        limitations=(
            ("At the start steam condenses on the cold feed and wets it, which takes time but no extra heat in total."),
            (
                "The product becomes at least as hot as the boiling temperature: not for heat sensitive goods "
                "except under vacuum."
            ),
            ("Air that leaks in lowers the temperature at which the surplus steam condenses and spoils its use."),
        ),
        sources=(
            IF97,
            BALANCE,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4102",
            "mechanical/D-4106",
        ),
        formula=_formula,
    )
)

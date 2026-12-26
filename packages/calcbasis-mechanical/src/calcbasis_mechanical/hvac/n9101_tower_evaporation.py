"""mechanical/N-9101 — evaporation loss of a cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    EGG_TOWER,
    NPTEL_WATER,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_pressure,
    bisect,
    enthalpy,
    humidity_at_wet_bulb,
    missing,
    own,
    saturated_humidity,
    scope_error,
)
from ._tower import COLD, HOT

CALC_ID = "mechanical/N-9101"


LATENT_FIT = own(
    "Latent heat of water between 0 and 90 °C",
    "Straight line through 2501 kJ/kg at 0 °C. It agrees within 0.3 % up to 90 °C with the IAPWS-95 equation of state as "
    "worked out by CoolProp.",
)


def _formula(v, ctx):
    hot, cold, water = v["hot_water_temperature"], v["cold_water_temperature"], v["water_flow"]
    if cold >= hot:
        raise scope_error(CALC_ID, "the cold water is not colder than the warm water.", "Exchange the temperatures.")
    span = hot - cold
    limit = WATER_HEAT * span * water / (2501.0 - 2.361 * (hot + cold) / 2.0)
    out = {"evaporation_rule": 0.00085 * 1.8 * span * water, "evaporation_limit": limit}
    given = [v[n] is not None for n in ("air_temperature", "wet_bulb", "water_air_ratio")]
    if not any(given):
        out["evaporated_share"] = out["evaporation_rule"] / water
        return out
    if not all(given):
        raise missing(
            CALC_ID,
            "the balance needs the temperature and wet bulb of the air and the ratio of water to air.",
            "Leave all three out for the rule of thumb.",
        )
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, wet, ratio = v["air_temperature"], v["wet_bulb"], v["water_air_ratio"]
    w1 = humidity_at_wet_bulb(t1, wet, pressure)
    if wet > t1 or w1 < 0.0:
        raise scope_error(CALC_ID, "no air has these two temperatures.", "The wet bulb is the lower one, by a limit.")
    if cold <= wet:
        raise scope_error(
            CALC_ID, "the cold water is not above the wet bulb temperature.", "A tower cannot cool the water so far."
        )
    h1 = enthalpy(t1, w1)

    def surplus(t):
        w = saturated_humidity(t, pressure)
        return enthalpy(t, w) - h1 - (w - w1) * WATER_HEAT * cold - WATER_HEAT * ratio * span

    t2 = bisect(surplus, -20.0, 90.0)
    if t2 > hot:
        raise scope_error(
            CALC_ID, "the air would leave warmer than the water enters.", "The ratio of water to air is too large."
        )
    evaporation = water * (saturated_humidity(t2, pressure) - w1) / ratio
    out["evaporation"] = evaporation
    out["evaporated_share"] = evaporation / water
    out["evaporation_heat_share"] = evaporation / limit
    out["outlet_temperature"] = t2
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Evaporation loss of a cooling tower",
        version="1.0.0",
        summary=(
            "Water that evaporates in a cooling tower: by the balance of heat and water with the state of the "
            "air, by the rule of thumb of 0.85 % per 10 °F, and the upper limit if all heat left as vapour."
        ),
        keywords=(
            "cooling tower evaporation",
            "evaporation loss",
            "water consumption cooling tower",
            "evaporation rate circulating water",
            "冷却塔蒸发损失",
            "蒸发水量",
            "循环水蒸发",
        ),
        inputs=(
            HOT,
            COLD,
            Param(
                "water_flow",
                "Flow of the circulating water.",
                unit="m**3/h",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_temperature",
                "Temperature of the entering air. With the wet bulb and the ratio of water to air it gives the balance.",
                unit="degC",
                symbol="t_1",
                hard_min=-20.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "wet_bulb",
                "Wet bulb temperature of the entering air.",
                unit="degC",
                symbol="t_wb",
                hard_min=-20.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "water_air_ratio",
                "Mass flow of water over the mass flow of dry air.",
                unit="1",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("evaporation_rule", "Evaporated water by the rule of thumb.", "m**3/h", "E_r"),
            Output("evaporation_limit", "Evaporated water if all heat left as vapour.", "m**3/h", "E_m"),
            Output("evaporation", "Evaporated water by the balance with the air.", "m**3/h", "E"),
            Output(
                "evaporated_share",
                "Evaporated share of the circulating water, by the balance if it is known.",
                "1",
                "x_E",
            ),
            Output("evaporation_heat_share", "Share of the heat that leaves as vapour, by the balance.", "1", "x_l"),
            Output("outlet_temperature", "Temperature of the leaving, saturated air.", "degC", "t_2"),
        ),
        formulas=(
            "E_r = 0.00085·1.8·(T_h − T_c)·V_w",
            "E_m = 4.186·(T_h − T_c)·V_w/r, r = 2501 − 2.361·(T_h + T_c)/2",
            "h_s(t_2) − h_1 − (W_2 − W_1)·4.186·T_c = 4.186·λ·(T_h − T_c), W_2 = W_sat(t_2)",
            "E = V_w·(W_2 − W_1)/λ",
            "x_l = E/E_m",
        ),
        assumptions=(
            "The air leaves saturated.",
            "Water that evaporates has the same density as the circulating water.",
            "The make-up is not part of the balance.",
        ),
        limitations=(
            (
                "The rule of thumb fits warm weather. On cold days more heat leaves by warming the air and less water "
                "evaporates."
            ),
            "On hot and dry days the air itself gives heat and the balance can pass the limit.",
            "Drift and blowdown come on top: see mechanical/N-9102.",
        ),
        sources=(
            NPTEL_WATER,
            EGG_TOWER,
            PSYCHROLIB,
            LATENT_FIT,
        ),
        related=(
            "mechanical/N-9001",
            "mechanical/N-9102",
        ),
        formula=_formula,
    )
)

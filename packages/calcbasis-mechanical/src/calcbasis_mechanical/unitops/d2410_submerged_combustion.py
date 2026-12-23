"""mechanical/D-2410 — temperature and output of a submerged combustion evaporator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    IF97,
    MOLAR_RATIO,
    PRESSURE,
    SUBMERGED,
    air_pressure,
    bisect,
    boiling_temperature,
    enthalpy,
    latent_heat,
    positive,
    scope_error,
    share,
    vapor_pressure,
)

CALC_ID = "mechanical/D-2410"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    activity = v["water_activity"]
    if activity <= 0.0:
        raise scope_error(CALC_ID, "a liquid without vapour pressure does not evaporate.", "It is 1 for water.")
    gas, inside = v["dry_gas_flow"], v["gas_humidity_ratio"]
    fuel = v["burner_heat"] * (1.0 - v["loss_share"]) * 3600.0 / gas  # kJ per kg of dry gas
    given = fuel + enthalpy(v["air_temperature"], inside)
    feed, rest = v["feed_temperature"], v["concentrate_flow"] / gas
    heat = v["specific_heat"] / 1000.0
    boiling = boiling_temperature(CALC_ID, pressure / activity)

    def outlet(t: float) -> float:
        p = activity * vapor_pressure(t)
        return MOLAR_RATIO * p / (pressure - p)

    def missing(t: float) -> float:
        w = outlet(t)
        return enthalpy(t, w) - (w - inside) * 4.186 * feed + rest * heat * (t - feed) - given

    # just below the point where the vapour alone has the whole pressure
    high = bisect(lambda x: activity * vapor_pressure(x) - pressure * (1.0 - 1e-9), 0.01, boiling + 1.0)
    if missing(0.01) >= 0.0 or missing(high) <= 0.0:
        raise scope_error(CALC_ID, "no balance between 0 °C and the boiling point.", "Check the heat and the flows.")
    t = bisect(missing, 0.01, high)
    w = outlet(t)
    water = gas * (w - inside)
    if water <= 0.0:
        raise scope_error(CALC_ID, "the gas brings more water than it carries away.", "Use more air or a warmer feed.")
    return {
        "liquid_temperature": t,
        "below_boiling": boiling - t,
        "water_evaporated": water,
        "outlet_humidity": w,
        "vapor_share": w / (MOLAR_RATIO + w),
        "heat_per_water": v["burner_heat"] * 3600.0 / water,
        "heat_use": water * latent_heat(t) / (v["burner_heat"] * 3600.0),
        "feed_flow": water + v["concentrate_flow"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Submerged combustion evaporator",
        version="1.0.0",
        summary=(
            "Temperature that a liquid takes when burner gas bubbles through it, with the water evaporated and "
            "the fuel heat per kilogram of water."
        ),
        keywords=(
            "submerged combustion",
            "direct contact evaporator",
            "burner gas through liquid",
            "saturated exhaust gas",
            "equilibrium temperature",
            "浸没燃烧蒸发",
            "直接接触蒸发",
            "平衡温度",
            "烟气饱和",
        ),
        inputs=(
            positive("burner_heat", "Heat of the fuel by its lower heating value.", "kW", "Q_f"),
            positive("dry_gas_flow", "Dry gas after the burner.", "kg/h", "G"),
            Param(
                "gas_humidity_ratio",
                "Water in this gas from the air and the combustion, kg per kg of dry gas.",
                unit="1",
                symbol="W_1",
                hard_min=0.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air and the fuel before the burner.",
                unit="degC",
                symbol="t_0",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "feed_temperature",
                "Temperature of the liquid fed.",
                unit="degC",
                symbol="t_f",
                hard_min=0.01,
                hard_max=150.0,
            ),
            share(
                "water_activity",
                "Vapour pressure of the liquid over that of water.",
                "a_w",
                required=False,
                default=1.0,
                default_reason="water",
            ),
            Param(
                "concentrate_flow",
                "Concentrated liquid drawn off, which must be heated too.",
                unit="kg/h",
                symbol="L",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            positive(
                "specific_heat",
                "Specific heat of the concentrate.",
                "J/(kg*K)",
                "c_p",
                required=False,
                default=4186.0,
                default_reason="water",
                hard_max=10000.0,
            ),
            share(
                "loss_share",
                "Share of the heat lost to the surroundings.",
                "y_l",
                required=False,
                default=0.0,
                default_reason="no losses",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("liquid_temperature", "Temperature of the liquid and of the gas that leaves it.", "degC", "t"),
            Output("below_boiling", "Distance to the boiling point at this pressure.", "delta_degC", "Δt"),
            Output("water_evaporated", "Water evaporated.", "kg/h", "V"),
            Output("outlet_humidity", "Water in the gas that leaves, per kg of dry gas.", "1", "W_2"),
            Output("vapor_share", "Volume share of vapour in that gas.", "1", "y_v"),
            Output("heat_per_water", "Heat of the fuel per kg of water evaporated.", "kJ/kg", "e_w"),
            Output("heat_use", "Latent heat of the water over the heat of the fuel.", "1", "η"),
            Output("feed_flow", "Liquid to be fed.", "kg/h", "F"),
        ),
        formulas=(
            "W_2 = 0.621945·a_w·p_s(t)/[p − a_w·p_s(t)]",
            "3600·Q_f·(1 − y_l)/G + h(t_0, W_1) + (W_2 − W_1)·4.186·t_f = h(t, W_2) + L·c_p·(t − t_f)/(1000·G)",
            "h(t, W) = 1.006·t + W·(2501 + 1.86·t)",
            "V = G·(W_2 − W_1), F = V + L",
            "e_w = 3600·Q_f/V, η = V·r(t)/(3600·Q_f)",
            "y_v = W_2/(0.621945 + W_2), Δt = t_b(p/a_w) − t",
        ),
        assumptions=(
            ("The bubbles stay long enough to leave saturated and with the temperature of the liquid."),
            (
                "The dry gas has the specific heat and the molar mass of air, and the fuel enters with the "
                "temperature of the air."
            ),
        ),
        limitations=(
            ("The gas carries part of the vapour heat away and can hardly be used again below the liquid temperature."),
            ("Acid gases dissolve in the liquid; foam and droplets need free height above it."),
        ),
        sources=(
            SUBMERGED,
            ASHRAE,
            IF97,
        ),
        related=(
            "mechanical/D-4107",
            "mechanical/D-2001",
            "mechanical/D-1204",
            "mechanical/D-2008",
        ),
        formula=_formula,
    )
)

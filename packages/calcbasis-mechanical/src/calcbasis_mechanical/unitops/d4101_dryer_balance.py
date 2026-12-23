"""mechanical/D-4101 — mass and heat balance of a convective dryer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    AIR_TEMPERATURE_RANGE,
    ALTITUDE,
    BALANCE,
    NPTEL_DRYER,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_pressure,
    condensation_temperature,
    enthalpy,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    volume,
)

CALC_ID = "mechanical/D-4101"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    x1, x2 = v["feed_moisture"], v["product_moisture"]
    if not x2 < x1 < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the product must hold less water than the feed, both on wet basis below 100 %.",
            hint="Convert moisture per dry solid with mechanical/D-1101.",
        )
    solid = v["feed_flow"] * (1.0 - x1)
    d1, d2 = x1 / (1.0 - x1), x2 / (1.0 - x2)
    water = solid * (d1 - d2)
    t1, t2, w1 = v["air_inlet_temperature"], v["air_outlet_temperature"], v["air_humidity_ratio"]
    if t2 >= t1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the air must leave colder than it enters.",
            hint="The air gives the heat that evaporates the water.",
        )
    ts1, ts2 = v["feed_temperature"], v["product_temperature"]
    dry = v["solid_heat"] / 1000.0
    sensible = solid * (dry * (ts2 - ts1) + WATER_HEAT * d2 * (ts2 - ts1))
    evaporation = water * (enthalpy(t2, 1.0) - 1.006 * t2 - WATER_HEAT * ts1)
    need = sensible + evaporation + v["heat_loss"] * 3600.0
    if need <= 0.0:
        raise scope_error(CALC_ID, "the hot feed gives more heat than the drying needs.", "Check its temperature.")
    air = need / ((1.006 + 1.86 * w1) * (t1 - t2))
    w2 = w1 + water / air
    if w2 > saturated_humidity(t2, pressure):
        raise scope_error(
            CALC_ID,
            "the air would leave oversaturated.",
            "Let the air leave hotter, or start with drier or hotter air.",
        )
    out = {
        "water_evaporated": water,
        "product_flow": solid * (1.0 + d2),
        "dry_solid": solid,
        "dry_air": air,
        "outlet_humidity": w2,
        "outlet_relative_humidity": relative_humidity(t2, w2, pressure),
        "outlet_dew_point": condensation_temperature(pressure * w2 / (0.621945 + w2)),
        "inlet_volume_flow": air * volume(t1, w1, pressure),
        "outlet_volume_flow": air * volume(t2, w2, pressure),
        "evaporation_heat": evaporation / 3600.0,
        "solid_heating": sensible / 3600.0,
    }
    if v["ambient_temperature"] is not None:
        if v["ambient_temperature"] > t1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the ambient air is hotter than the drying air.",
                hint="ambient_temperature is the air before the heater.",
            )
        heater = air * (1.006 + 1.86 * w1) * (t1 - v["ambient_temperature"]) / 3600.0
        out["heater_duty"] = heater
        out["specific_heat_use"] = heater * 3600.0 / water
        if heater > 0.0:
            out["efficiency"] = evaporation / 3600.0 / heater
    if out["outlet_relative_humidity"] > 0.8:
        ctx.warn(
            "humid_exhaust", "The air leaves with more than 80 % relative humidity: water can condense in the ducts."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air flow and heat of a convective dryer",
        version="1.0.0",
        summary=(
            "Water evaporated, air flow, outlet humidity and heater duty of a dryer heated by air, from the "
            "balances of water and heat. For rotary, tray, belt, tunnel and fluidized bed dryers in steady "
            "operation."
        ),
        keywords=(
            "dryer mass and heat balance",
            "air flow for dryer",
            "dryer heat duty",
            "rotary dryer air",
            "exhaust humidity dryer",
            "dryer energy use",
            "convective dryer",
            "干燥器物料衡算",
            "干燥器热量衡算",
            "干燥空气量",
            "干燥热耗",
            "尾气湿度",
            "转筒干燥器空气量",
        ),
        inputs=(
            positive("feed_flow", "Mass flow of the wet feed.", "kg/h", "F"),
            share("feed_moisture", "Moisture of the feed on wet basis.", "x_1"),
            share("product_moisture", "Moisture of the product on wet basis.", "x_2"),
            Param(
                "air_inlet_temperature",
                "Temperature of the hot air at the inlet of the dryer.",
                unit="degC",
                symbol="t_1",
                **AIR_TEMPERATURE_RANGE,
            ),
            Param(
                "air_outlet_temperature",
                "Temperature of the air at the outlet.",
                unit="degC",
                symbol="t_2",
                **AIR_TEMPERATURE_RANGE,
            ),
            Param(
                "air_humidity_ratio",
                "Water in the inlet air, kg per kg of dry air.",
                unit="1",
                symbol="W_1",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=200.0
            ),
            Param(
                "product_temperature",
                "Temperature of the product.",
                unit="degC",
                symbol="t_P",
                hard_min=0.0,
                hard_max=200.0,
            ),
            positive("solid_heat", "Specific heat of the dry solid.", "J/(kg*K)", "c_s"),
            Param(
                "heat_loss",
                "Heat lost through the walls.",
                unit="kW",
                symbol="q_l",
                required=False,
                default=0.0,
                default_reason="an insulated dryer",
                hard_min=0.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the air before the heater, for the heater duty.",
                unit="degC",
                symbol="t_0",
                required=False,
                **AIR_TEMPERATURE_RANGE,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("water_evaporated", "Water evaporated.", "kg/h", "m_v"),
            Output("product_flow", "Mass flow of the product.", "kg/h", "P"),
            Output("dry_solid", "Dry solid.", "kg/h", "m_s"),
            Output("dry_air", "Mass flow of dry air.", "kg/h", "G_a"),
            Output("outlet_humidity", "Water in the outlet air, kg per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity", "Relative humidity of the outlet air.", "1", "φ_2"),
            Output("outlet_dew_point", "Dew point of the outlet air.", "degC", "t_d2"),
            Output("inlet_volume_flow", "Volume flow of the hot air at the inlet.", "m**3/h", "Q_1"),
            Output("outlet_volume_flow", "Volume flow of the outlet air.", "m**3/h", "Q_2"),
            Output("evaporation_heat", "Heat that evaporates the water and warms its vapour.", "kW", "q_v"),
            Output("solid_heating", "Heat that warms the product.", "kW", "q_s"),
            Output("heater_duty", "Heat of the air heater.", "kW", "q_h"),
            Output("specific_heat_use", "Heater duty per water evaporated.", "kJ/kg", "e_h"),
            Output("efficiency", "Heat for the water over the heater duty.", "1", "η"),
        ),
        formulas=(
            "m_s = F·(1 − x_1), X_i = x_i/(1 − x_i), m_v = m_s·(X_1 − X_2), P = F − m_v",
            "q_v = m_v·(2501 + 1.86·t_2 − 4.186·t_F)/3600",
            "q_s = m_s·(c_s/1000 + 4.186·X_2)·(t_P − t_F)/3600",
            "G_a = 3600·(q_v + q_s + q_l)/[(1.006 + 1.86·W_1)·(t_1 − t_2)]",
            "W_2 = W_1 + m_v/G_a",
            "Q_1 = G_a·v_1, Q_2 = G_a·v_2",
            "q_h = G_a·(1.006 + 1.86·W_1)·(t_1 − t_0)/3600, e_h = 3600·q_h/m_v, η = q_v/q_h",
        ),
        assumptions=(
            (
                "Steady operation. The heat that binds water to the solid is left out; it matters below a few "
                "percent of moisture in food and wood."
            ),
            ("Air leaks and evaporation outside the dryer are not included."),
        ),
        limitations=(
            (
                "The outlet temperatures of air and product are inputs: they follow from the size of the dryer "
                "and its heat transfer."
            ),
            ("Drying gas made by burning fuel in the air brings extra water: raise the inlet humidity accordingly."),
        ),
        sources=(
            NPTEL_DRYER,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-1101",
            "mechanical/D-1001",
            "mechanical/D-4102",
            "mechanical/D-1007",
        ),
        formula=_formula,
    )
)

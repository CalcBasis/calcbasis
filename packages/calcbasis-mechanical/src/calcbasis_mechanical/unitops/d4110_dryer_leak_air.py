"""mechanical/D-4110 — leak air and heat loss of a dryer from measured data."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    BALANCE,
    PRESSURE,
    PSYCHROLIB,
    T_HIGH,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    positive,
    scope_error,
)

CALC_ID = "mechanical/D-4110"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t0, w0 = humidity_from(CALC_ID, v, "ambient_", pressure)
    t2, w2 = humidity_from(CALC_ID, v, "exhaust_", pressure)
    if w2 - w0 <= 1e-7:
        raise scope_error(CALC_ID, "the exhaust holds no more water than the ambient air.", "Check the readings.")
    hot, water = v["hot_air_flow"], v["evaporation"]
    exhaust = water / (w2 - w0)
    leak = exhaust - hot
    if leak < -0.02 * hot:
        raise scope_error(
            CALC_ID,
            f"the water balance needs only {exhaust:.4g} kg/h of dry air, less than the hot air measured.",
            "Check the humidity of the exhaust, or air escapes before the exhaust duct.",
        )
    t1 = v["hot_air_temperature"]
    if t1 <= t0:
        raise scope_error(CALC_ID, "the hot air is not warmer than the ambient air.", "Check hot_air_temperature.")
    h0 = enthalpy(t0, w0)
    supplied = hot * (enthalpy(t1, w0) - h0) / 3600.0
    carried = exhaust * (enthalpy(t2, w2) - h0) / 3600.0 - water * WATER_HEAT * v["material_temperature"] / 3600.0
    loss = supplied - carried - v["product_heat"]
    if loss < 0.0:
        ctx.warn("balance_open", "More heat leaves than enters: a temperature, a flow or the evaporation is wrong.")
    return {
        "leak_air": leak,
        "leak_share": leak / exhaust,
        "exhaust_air": exhaust,
        "heat_loss": loss,
        "heat_loss_share": loss / supplied,
        "heat_supplied": supplied,
        "leak_heat": leak * (enthalpy(t2, w0) - h0) / 3600.0,
        "heat_per_water": 3600.0 * supplied / water,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Leak air and heat loss of a dryer from measured data",
        version="1.0.0",
        summary=(
            "Ambient air that a dryer under suction draws in, from the balance of water, and the heat it loses "
            "through its walls, from the balance of heat, with the heat that the leak air carries away."
        ),
        keywords=(
            "dryer audit",
            "dryer air leakage",
            "false air",
            "dryer heat loss",
            "dryer energy balance",
            "干燥器漏风率",
            "漏风",
            "干燥器热损失",
            "热平衡测试",
            "干燥机标定",
        ),
        inputs=(
            positive("evaporation", "Water evaporated, from the feed and its moistures.", "kg/h", "m_v"),
            positive("hot_air_flow", "Dry air that is measured behind the heater.", "kg/h", "G_1"),
            Param(
                "hot_air_temperature",
                "Temperature of the hot air at the dryer inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=T_HIGH,
            ),
            *air_inputs("ambient_", "ambient air, which also feeds the heater", "_0"),
            *air_inputs("exhaust_", "exhaust air", "_2"),
            Param(
                "material_temperature",
                "Temperature at which the water enters with the material.",
                unit="degC",
                symbol="t_m",
                required=False,
                default=20.0,
                default_reason="material at room temperature",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "product_heat",
                "Heat that the dry product takes along.",
                unit="kW",
                symbol="q_p",
                required=False,
                default=0.0,
                default_reason="product heat counted as loss",
                hard_min=0.0,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("leak_air", "Dry ambient air that leaks in.", "kg/h", "G_l"),
            Output("leak_share", "Leak air over the exhaust air.", "1", "y_l"),
            Output("exhaust_air", "Dry air in the exhaust.", "kg/h", "G_2"),
            Output("heat_loss", "Heat lost through the walls.", "kW", "q_l"),
            Output("heat_loss_share", "Heat lost over the heat supplied.", "1", "y_q"),
            Output("heat_supplied", "Heat that the hot air brings.", "kW", "q_1"),
            Output("leak_heat", "Heat that warms the leak air to the temperature of the exhaust.", "kW", "q_a"),
            Output("heat_per_water", "Heat supplied per kg of water.", "kJ/kg", "e_w"),
        ),
        formulas=(
            "G_2 = m_v/(W_2 − W_0), G_l = G_2 − G_1, y_l = G_l/G_2",
            "h(t, W) = 1.006·t + W·(2501 + 1.86·t)",
            "q_1 = G_1·[h(t_1, W_0) − h(t_0, W_0)]/3600",
            "q_l = q_1 − {G_2·[h(t_2, W_2) − h(t_0, W_0)] − m_v·4.186·t_m}/3600 − q_p, y_q = q_l/q_1",
            "q_a = G_l·[h(t_2, W_0) − h(t_0, W_0)]/3600",
            "e_w = 3600·q_1/m_v",
        ),
        assumptions=(
            ("The heater adds no water: steam, hot oil or electric heating, not a flame in the air."),
            ("The state is steady and all air leaves through the exhaust duct."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("Liquid water carries 4.186 kJ/(kg·K) above 0 °C."),
        ),
        limitations=(
            (
                "The leak air follows from a small difference of humidities: measure both with good instruments "
                "and average them."
            ),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-4102",
            "mechanical/D-4101",
            "mechanical/D-4105",
        ),
        formula=_formula,
    )
)

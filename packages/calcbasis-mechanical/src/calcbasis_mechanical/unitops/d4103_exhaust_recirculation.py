"""mechanical/D-4103 — dryer with part of the exhaust air returned."""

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
    condensation_temperature,
    enthalpy,
    humidity_from,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
    volume,
)

CALC_ID = "mechanical/D-4103"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t0, w0 = humidity_from(CALC_ID, v, "fresh_", pressure)
    t1, t2, back = v["dryer_inlet_temperature"], v["exhaust_temperature"], v["return_share"]
    if not t1 > t2 or t2 < t0:
        raise scope_error(
            CALC_ID,
            "the air must enter the dryer hotter than it leaves, and leave no colder than the fresh air.",
            "Check the three temperatures.",
        )
    liquid = WATER_HEAT * v["material_temperature"]

    def solve(r: float) -> tuple[float, float]:
        """Humidity of the exhaust and heat of the heater in kJ per kg of water, for a share r returned."""
        # 1.006·t1 + W1·a1 + (W2 - W1)·h_w = 1.006·t2 + W2·a2, with W1 = (1 - r)·W0 + r·W2
        a1, a2 = 2501.0 + 1.86 * t1 - liquid, 2501.0 + 1.86 * t2 - liquid
        below = a2 - r * a1
        if below <= 0.0:
            raise scope_error(CALC_ID, "with this share returned no balance exists.", "Return less of the exhaust.")
        w2 = (1.006 * (t1 - t2) + (1.0 - r) * w0 * a1) / below
        if w2 > saturated_humidity(t2, pressure):
            raise scope_error(
                CALC_ID,
                f"the exhaust would hold {w2:.4g} kg/kg, more than saturated air of {t2:.4g} °C.",
                "Return less of the exhaust or let it leave warmer.",
            )
        return w2, (enthalpy(t2, w2) - enthalpy(t0, w0)) / (w2 - w0) - liquid

    w2, heat = solve(back)
    once = solve(0.0)[1]
    w1 = (1.0 - back) * w0 + back * w2
    fresh = v["evaporation"] / (w2 - w0)
    through = fresh / (1.0 - back)
    humid = relative_humidity(t2, w2, pressure)
    if humid > 0.8:
        ctx.warn(
            "humid_exhaust", "The exhaust is above 80 % relative humidity: drying becomes slow and water may condense."
        )
    return {
        "exhaust_humidity": w2,
        "inlet_humidity": w1,
        "exhaust_relative_humidity": humid,
        "exhaust_dew_point": condensation_temperature(pressure * w2 / (0.621945 + w2)),
        "fresh_air": fresh,
        "dryer_air": through,
        "dryer_air_volume": through * volume(t1, w1, pressure),
        "heat_duty": v["evaporation"] * heat / 3600.0,
        "heat_per_water": heat,
        "saving": 1.0 - heat / once,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dryer with exhaust air recirculation",
        version="1.0.0",
        summary=(
            "Heat, fresh air and humidity of a dryer that returns part of its exhaust air to the heater, with the "
            "saving against a dryer that uses fresh air only."
        ),
        keywords=(
            "exhaust recirculation",
            "recirculated air dryer",
            "dryer heat saving",
            "return air ratio",
            "exhaust humidity",
            "排气循环",
            "循环风",
            "回风比",
            "干燥器节能",
            "排气露点",
        ),
        inputs=(
            positive("evaporation", "Water evaporated from the material.", "kg/h", "m_v"),
            *air_inputs("fresh_", "fresh air", "_0"),
            Param(
                "dryer_inlet_temperature",
                "Temperature of the air after the heater.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=T_HIGH,
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the exhaust air.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_max=T_HIGH,
            ),
            Param(
                "return_share",
                "Share of the exhaust air that goes back to the heater, by dry air. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="r",
                hard_min=0.0,
                hard_max=0.9999,
            ),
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
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("heat_duty", "Heat of the air heater.", "kW", "q"),
            Output("heat_per_water", "Heat per kg of water evaporated.", "kJ/kg", "e_w"),
            Output("saving", "Heat saved against fresh air only.", "1", "y_s"),
            Output("fresh_air", "Fresh air, and exhaust to the stack, as dry air.", "kg/h", "G_0"),
            Output("dryer_air", "Dry air through the dryer.", "kg/h", "G_1"),
            Output("dryer_air_volume", "Volume flow at the dryer inlet.", "m**3/h", "Q_1"),
            Output("inlet_humidity", "Humidity of the air at the dryer inlet.", "1", "W_1"),
            Output("exhaust_humidity", "Humidity of the exhaust.", "1", "W_2"),
            Output("exhaust_relative_humidity", "Relative humidity of the exhaust.", "1", "φ_2"),
            Output("exhaust_dew_point", "Dew point of the exhaust: surfaces below it get wet.", "degC", "t_d"),
        ),
        formulas=(
            "W_1 = (1 − r)·W_0 + r·W_2",
            "h(t_1, W_1) + (W_2 − W_1)·4.186·t_m = h(t_2, W_2)",
            "h(t, W) = 1.006·t + W·(2501 + 1.86·t)",
            "G_0 = m_v/(W_2 − W_0), G_1 = G_0/(1 − r)",
            "e_w = [h(t_2, W_2) − h(t_0, W_0)]/(W_2 − W_0) − 4.186·t_m, q = m_v·e_w/3600",
            "y_s = 1 − e_w/e_w(r = 0)",
            "φ_2 = p·W_2/[(0.621945 + W_2)·p_s(t_2)], p_s(t_d) = p·W_2/(0.621945 + W_2)",
            "Q_1 = G_1·v(t_1, W_1)",
        ),
        assumptions=(
            ("The dryer loses no heat, and the dry material leaves as cold as it came."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("Liquid water carries 4.186 kJ/(kg·K) above 0 °C."),
        ),
        limitations=(
            ("Moister air dries more slowly: the time grows with the share returned."),
            ("Heat losses and the heat in the product add to the duty, see mechanical/D-4101."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4105",
            "mechanical/D-1007",
        ),
        formula=_formula,
    )
)

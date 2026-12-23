"""mechanical/D-1008 — heating humid air without adding water."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    AIR_TEMPERATURE_RANGE,
    ALTITUDE,
    ASHRAE,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    dry_air_flow,
    enthalpy,
    flow_inputs,
    humidity_from,
    one_of,
    positive,
    relative_humidity,
    scope_error,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/D-1008"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w = humidity_from(CALC_ID, v, "inlet_", pressure)
    flow = dry_air_flow(CALC_ID, v, "", t1, w, pressure)
    h1 = enthalpy(t1, w)
    if one_of(CALC_ID, v, ("outlet_temperature", "heat")) == "heat":
        h2 = h1 + v["heat"] * 3600.0 / flow
        t2 = (h2 - 2501.0 * w) / (1.006 + 1.86 * w)
        if t2 > 200.0:
            raise scope_error(
                CALC_ID, f"the air would reach {t2:.5g} °C, above 200 °C.", "Check the heat and the flow."
            )
    else:
        t2 = v["outlet_temperature"]
        if t2 < t1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet is colder than the inlet.",
                hint="Cooling is calculated in mechanical/D-1009.",
            )
        h2 = enthalpy(t2, w)
    return {
        "heat_duty": flow * (h2 - h1) / 3600.0,
        "outlet_temperature_result": t2,
        "humidity": w,
        "outlet_relative_humidity": relative_humidity(t2, w, pressure),
        "outlet_wet_bulb": wet_bulb(t2, w, pressure),
        "dry_air": flow,
        "outlet_volume_flow": flow * volume(t2, w, pressure),
        "enthalpy_rise": h2 - h1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heating of humid air",
        version="1.0.0",
        summary=(
            "Heat needed to warm an air flow, or the temperature a heater reaches, with the relative humidity, "
            "wet bulb temperature and volume flow behind the heater. For the air heater of a dryer."
        ),
        keywords=(
            "air heater duty",
            "heating air",
            "dryer air heater",
            "sensible heating of moist air",
            "heat to warm air",
            "relative humidity after heating",
            "空气加热",
            "加热器热负荷",
            "热风炉热量",
            "加热后相对湿度",
            "空气升温",
        ),
        inputs=(
            *air_inputs("inlet_", "air at the inlet", "_1"),
            *flow_inputs("", "air at the inlet", ""),
            Param(
                "outlet_temperature",
                "Temperature behind the heater. Give this or the heat.",
                unit="degC",
                symbol="t_2g",
                required=False,
                **AIR_TEMPERATURE_RANGE,
            ),
            positive("heat", "Heat the heater gives to the air.", "kW", "q_g", required=False),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("heat_duty", "Heat given to the air.", "kW", "q"),
            Output("outlet_temperature_result", "Temperature behind the heater.", "degC", "t_2"),
            Output("humidity", "Water in the air, kg per kg of dry air.", "1", "W"),
            Output("outlet_relative_humidity", "Relative humidity behind the heater.", "1", "φ_2"),
            Output("outlet_wet_bulb", "Wet bulb temperature behind the heater.", "degC", "t_w2"),
            Output("dry_air", "Mass flow of dry air.", "kg/h", "G_a"),
            Output("outlet_volume_flow", "Volume flow behind the heater.", "m**3/h", "Q_2"),
            Output("enthalpy_rise", "Heat per kg of dry air.", "kJ/kg", "Δh"),
        ),
        formulas=(
            "G_a = Q/v_1",
            "Δh = (1.006 + 1.86·W)·(t_2 − t_1)",
            "q = G_a·Δh/3600",
            "φ_2 = p·W/[(0.621945 + W)·p_s(t_2)]",
            "Q_2 = G_a·v_2",
        ),
        assumptions=(
            (
                "The water content stays the same: indirect heating. Flue gas mixed into the air brings water of "
                "its own."
            ),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
        ),
        limitations=(("Heat loss of the heater and the duct is not included."),),
        sources=(
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/D-1009",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)

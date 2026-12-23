"""mechanical/D-1009 — cooling and dehumidification of humid air."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    PRESSURE,
    PSYCHROLIB,
    T_HIGH,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    condensation_temperature,
    dry_air_flow,
    enthalpy,
    flow_inputs,
    humidity_from,
    relative_humidity,
    saturated_humidity,
    share,
    vapor_pressure,
    volume,
)

CALC_ID = "mechanical/D-1009"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    flow = dry_air_flow(CALC_ID, v, "", t1, w1, pressure)
    t2 = v["outlet_temperature"]
    if t2 > t1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet is warmer than the inlet.",
            hint="Heating is calculated in mechanical/D-1008.",
        )
    if v["outlet_relative_humidity"] is None:
        w2 = min(w1, saturated_humidity(t2, pressure))
    else:
        partial = v["outlet_relative_humidity"] * vapor_pressure(t2)
        w2 = 0.621945 * partial / (pressure - partial) if partial < pressure else 2.0 * w1 + 1.0
        if w2 > w1 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet would hold more water than the inlet.",
                hint="Leave the outlet humidity out, or give a lower one.",
            )
    drop = enthalpy(t1, w1) - enthalpy(t2, w2)
    condensate = (w1 - w2) * WATER_HEAT * t2
    total = flow * (drop - condensate) / 3600.0
    sensible = flow * (1.006 + 1.86 * w1) * (t1 - t2) / 3600.0
    out = {
        "cooling_duty": total,
        "condensed_water": flow * (w1 - w2),
        "outlet_humidity": w2,
        "outlet_relative_humidity_result": relative_humidity(t2, w2, pressure),
        "sensible_duty": sensible,
        "latent_duty": total - sensible,
        "dry_air": flow,
        "outlet_volume_flow": flow * volume(t2, w2, pressure),
    }
    if total > 0.0:
        out["sensible_share"] = sensible / total
    partial = pressure * w1 / (0.621945 + w1)
    if partial >= vapor_pressure(-100.0):
        out["inlet_dew_point"] = condensation_temperature(partial)
        if w2 == w1 and t2 < t1:
            ctx.warn("no_condensation", "The air stays above its dew point: no water is removed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling and dehumidification of air",
        version="1.0.0",
        summary=(
            "Cooling duty and condensate when humid air is cooled below its dew point, split into sensible and "
            "latent heat. For condensers of closed drying loops, exhaust coolers and air conditioning."
        ),
        keywords=(
            "cooling coil",
            "dehumidification",
            "condensate from air",
            "latent heat load",
            "sensible heat ratio",
            "moist air cooling",
            "dryer exhaust condenser",
            "冷却除湿",
            "表冷器",
            "冷凝水量",
            "显热比",
            "潜热负荷",
            "除湿冷量",
        ),
        inputs=(
            *air_inputs("inlet_", "air at the inlet", "_1"),
            *flow_inputs("", "air at the inlet", ""),
            Param(
                "outlet_temperature",
                "Temperature of the air behind the cooler.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_max=T_HIGH,
                range_reason="below 0 °C the condensate freezes on the cooler",
            ),
            share(
                "outlet_relative_humidity",
                "Relative humidity behind the cooler, if known. Without it the air leaves saturated once it is colder than its dew point.",
                "φ_2g",
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("cooling_duty", "Heat taken from the air.", "kW", "q"),
            Output("condensed_water", "Water condensed.", "kg/h", "m_w"),
            Output("outlet_humidity", "Water in the air at the outlet, kg per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity_result", "Relative humidity at the outlet.", "1", "φ_2"),
            Output("inlet_dew_point", "Dew point of the air at the inlet.", "degC", "t_d1"),
            Output("sensible_duty", "Part of the duty that cools the air.", "kW", "q_s"),
            Output("latent_duty", "Part of the duty that condenses water.", "kW", "q_l"),
            Output("sensible_share", "Sensible part of the duty.", "1", "x_s"),
            Output("dry_air", "Mass flow of dry air.", "kg/h", "G_a"),
            Output("outlet_volume_flow", "Volume flow at the outlet.", "m**3/h", "Q_2"),
        ),
        formulas=(
            "G_a = Q/v_1",
            "W_2 = min[W_1, W_s(t_2)], or from φ_2",
            "m_w = G_a·(W_1 − W_2)",
            "q = G_a·[h_1 − h_2 − (W_1 − W_2)·4.186·t_2]/3600",
            "q_s = G_a·(1.006 + 1.86·W_1)·(t_1 − t_2)/3600, q_l = q − q_s",
            "x_s = q_s/q",
        ),
        assumptions=(
            ("The condensate leaves at the outlet temperature of the air."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("Liquid water carries 4.186 kJ/(kg·K) above 0 °C."),
        ),
        limitations=(
            (
                "Real coolers let some air pass untouched, so it leaves slightly below saturation: give the "
                "relative humidity from the maker."
            ),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/D-1008",
            "mechanical/D-1007",
        ),
        formula=_formula,
    )
)

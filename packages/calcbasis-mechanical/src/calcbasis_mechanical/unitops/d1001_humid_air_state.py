"""mechanical/D-1001 — state of humid air from the temperature and one other property."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AIR_TEMPERATURE_RANGE,
    ALTITUDE,
    ASHRAE,
    COMPANION_HUMIDITY,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    T_LOW,
    air_pressure,
    check_humidity,
    condensation_temperature,
    enthalpy,
    humidity_at_wet_bulb,
    one_of,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    vapor_pressure,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/D-1001"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t = v["temperature"]
    known = one_of(CALC_ID, v, ("relative_humidity", "wet_bulb", "dew_point", "humidity_ratio"))
    x = v[known]
    if known in ("wet_bulb", "dew_point") and x > t:
        raise scope_error(
            CALC_ID,
            f"the {known.replace('_', ' ')} temperature cannot lie above the air temperature.",
            "The two temperatures may be swapped.",
        )
    if known == "wet_bulb":
        w = humidity_at_wet_bulb(t, x, pressure)
        if w < 0.0:
            raise scope_error(
                CALC_ID, "even dry air has a higher wet bulb temperature than this.", "Check both temperatures."
            )
    elif known == "humidity_ratio":
        w = x
    else:
        p = vapor_pressure(x) if known == "dew_point" else x * vapor_pressure(t)
        w = MOLAR_RATIO * p / (pressure - p) if p < pressure else math.inf
    check_humidity(CALC_ID, t, w, pressure)
    p = pressure * w / (MOLAR_RATIO + w)
    v_air = volume(t, w, pressure)
    out = {
        "humidity": w,
        "relative_humidity_result": relative_humidity(t, w, pressure),
        "wet_bulb_result": wet_bulb(t, w, pressure),
        "enthalpy": enthalpy(t, w),
        "specific_volume": v_air,
        "density": (1.0 + w) / v_air,
        "vapor_pressure": p,
        "humid_heat": 1.006 + 1.86 * w,
        "total_pressure": pressure,
    }
    if p >= vapor_pressure(T_LOW):
        out["dew_point_result"] = condensation_temperature(p)
    top = saturated_humidity(t, pressure)
    if math.isfinite(top):
        out["saturation_humidity"] = top
    return out


register(
    Calculation(
        id=CALC_ID,
        name="State of humid air (psychrometrics)",
        version="1.0.0",
        summary=(
            "All properties of humid air from its temperature and one of relative humidity, wet bulb temperature, "
            "dew point or humidity ratio: water content, dew point, wet bulb, enthalpy, volume and density, at "
            "any pressure or altitude."
        ),
        keywords=(
            "psychrometrics",
            "psychrometric chart",
            "relative humidity",
            "wet bulb temperature",
            "dew point",
            "humidity ratio",
            "moist air enthalpy",
            "moist air density",
            "adiabatic saturation temperature",
            "湿空气",
            "焓湿图",
            "相对湿度",
            "湿球温度",
            "露点",
            "含湿量",
            "湿空气密度",
            "绝热饱和温度",
        ),
        inputs=(
            Param(
                "temperature", "Temperature of the air (dry bulb).", unit="degC", symbol="t", **AIR_TEMPERATURE_RANGE
            ),
            share(
                "relative_humidity",
                "Relative humidity. Give exactly one of the four properties.",
                "φ_g",
                required=False,
            ),
            Param(
                "wet_bulb", "Wet bulb temperature.", unit="degC", symbol="t_wg", required=False, **AIR_TEMPERATURE_RANGE
            ),
            Param(
                "dew_point",
                "Dew point; below 0 °C the frost point.",
                unit="degC",
                symbol="t_dg",
                required=False,
                **AIR_TEMPERATURE_RANGE,
            ),
            Param(
                "humidity_ratio",
                "Water in the air, kg per kg of dry air.",
                unit="1",
                symbol="W_g",
                required=False,
                hard_min=0.0,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("humidity", "Water in the air, kg per kg of dry air.", "1", "W"),
            Output("relative_humidity_result", "Relative humidity.", "1", "φ"),
            Output("dew_point_result", "Dew point; below 0 °C the frost point.", "degC", "t_d"),
            Output(
                "wet_bulb_result",
                "Thermodynamic wet bulb temperature, also called adiabatic saturation temperature.",
                "degC",
                "t_w",
            ),
            Output("enthalpy", "Enthalpy per kg of dry air, 0 for dry air and liquid water at 0 °C.", "kJ/kg", "h"),
            Output("specific_volume", "Volume of the humid air per kg of dry air.", "m**3/kg", "v"),
            Output("density", "Density of the humid air.", "kg/m**3", "ρ"),
            Output("vapor_pressure", "Partial pressure of the water vapour.", "kPa", "p_v"),
            Output(
                "saturation_humidity", "Water in saturated air of this temperature, kg per kg of dry air.", "1", "W_s"
            ),
            Output("humid_heat", "Heat capacity per kg of dry air.", "kJ/(kg*K)", "c_h"),
            Output("total_pressure", "Pressure used.", "kPa", "p_u"),
        ),
        formulas=(
            "p_v = φ·p_s(t) or p_s(t_d); p_s from mechanical/D-1002",
            "W = 0.621945·p_v/(p_u − p_v), W_s = 0.621945·p_s(t)/(p_u − p_s(t))",
            "W = [(2501 − 2.326·t_w)·W_s(t_w) − 1.006·(t − t_w)]/(2501 + 1.86·t − 4.186·t_w); over ice (2830 − 0.24·t_w) and (2830 + 1.86·t − 2.1·t_w)",
            "h = 1.006·t + W·(2501 + 1.86·t), c_h = 1.006 + 1.86·W",
            "v = 0.287042·(t + 273.15)·(1 + 1.607858·W)/p_u, ρ = (1 + W)/v",
            "p_u = 101.325·(1 − 2.25577·10⁻⁵·Z)^5.2559, if the altitude is given",
        ),
        assumptions=(
            (
                "Air and water vapour are ideal gases. The small enhancement of the vapour pressure by the air, "
                "about 0.5 % at sea level, is left out."
            ),
            (
                "The wet bulb is the thermodynamic one. A well ventilated wet thermometer reads nearly the same "
                "in air and water vapour, but not with other vapours."
            ),
        ),
        limitations=(
            ("The error grows at high pressure; above about 10 bar use real gas data."),
            ("For compressed air see mechanical/F-9003 and mechanical/F-9004."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            COMPANION_HUMIDITY,
        ),
        related=(
            "mechanical/D-1002",
            "mechanical/D-1008",
            "mechanical/D-1009",
            "mechanical/F-9003",
        ),
        formula=_formula,
    )
)

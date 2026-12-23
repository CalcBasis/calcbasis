"""mechanical/D-1002 — saturation pressure of water over liquid and ice."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AIR_TEMPERATURE_RANGE,
    ASHRAE,
    MOLAR_RATIO,
    PSYCHROLIB,
    R_DRY_AIR,
    T_HIGH,
    T_LOW,
    condensation_temperature,
    one_of,
    positive,
    saturated_humidity,
    scope_error,
    vapor_pressure,
)

CALC_ID = "mechanical/D-1002"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("temperature", "vapor_pressure")) == "temperature":
        t = v["temperature"]
        p = vapor_pressure(t)
    else:
        p = v["vapor_pressure"]
        if not vapor_pressure(T_LOW) <= p <= vapor_pressure(T_HIGH):
            raise scope_error(CALC_ID, "the pressure lies outside -100 to 200 °C.", "Use mechanical/P-123 for steam.")
        t = condensation_temperature(p)
    out = {
        "saturation_pressure": p,
        "saturation_temperature": t,
        "vapor_density": p * MOLAR_RATIO / (R_DRY_AIR * (t + 273.15)),
    }
    if 0.02 < t < T_HIGH - 0.01:
        out["pressure_slope"] = (vapor_pressure(t + 0.01) - vapor_pressure(t - 0.01)) / 0.02
    if t <= 0.01:
        ctx.warn("over_ice", "Below 0.01 °C the pressure over ice is given; over supercooled water it is higher.")
    if v["total_pressure"] is not None:
        w = saturated_humidity(t, v["total_pressure"])
        if math.isfinite(w):
            out["saturation_humidity"] = w
        else:
            ctx.warn("above_boiling", "At this total pressure the water boils: there is no saturated air.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vapour pressure of water over liquid and ice",
        version="1.0.0",
        summary=(
            "Saturation pressure of water from -100 to 200 °C, over ice below the triple point and over liquid "
            "above, or the temperature that belongs to a vapour pressure. With the density of the vapour and the "
            "water content of saturated air."
        ),
        keywords=(
            "vapor pressure of water",
            "saturation pressure",
            "water vapour pressure over ice",
            "dew point from vapor pressure",
            "saturated vapor density",
            "Hyland Wexler",
            "饱和水蒸气压",
            "冰面饱和蒸汽压",
            "饱和蒸气压",
            "水蒸气分压",
            "饱和含湿量",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature. Give this or the vapour pressure.",
                unit="degC",
                symbol="t",
                required=False,
                **AIR_TEMPERATURE_RANGE,
            ),
            positive(
                "vapor_pressure",
                "Vapour pressure, to get the temperature at which it is saturated.",
                "kPa",
                "p_v",
                required=False,
            ),
            positive(
                "total_pressure",
                "Absolute pressure of the air, for the water content of saturated air.",
                "kPa",
                "p",
                required=False,
            ),
        ),
        outputs=(
            Output("saturation_pressure", "Saturation pressure.", "kPa", "p_s"),
            Output("saturation_temperature", "Temperature of saturation.", "degC", "t_s"),
            Output("vapor_density", "Density of the saturated vapour as an ideal gas.", "kg/m**3", "ρ_v"),
            Output("pressure_slope", "Rise of the saturation pressure per degree, over liquid.", "kPa/K", "s_p"),
            Output("saturation_humidity", "Water in saturated air, kg per kg of dry air.", "1", "W_s"),
        ),
        formulas=(
            "ln(1000·p_s) = −5800.2206/T + 1.3914993 − 0.048640239·T + 4.1764768·10⁻⁵·T² − 1.4452093·10⁻⁸·T³ + 6.5459673·ln T (liquid, p_s in kPa, T = t_s + 273.15)",
            "ln(1000·p_s) = −5674.5359/T + 6.3925247 − 0.009677843·T + 6.2215701·10⁻⁷·T² + 2.0747825·10⁻⁹·T³ − 9.484024·10⁻¹³·T⁴ + 4.1635019·ln T (ice)",
            "ρ_v = 0.621945·p_s/(0.287042·T)",
            "s_p = dp_s/dt",
            "W_s = 0.621945·p_s/(p − p_s)",
        ),
        assumptions=(("Pure water, or its vapour in air at a pressure near the atmospheric one."),),
        limitations=(
            (
                "The density treats the vapour as an ideal gas; near 200 °C it is about 10 % too low. Use "
                "mechanical/P-123 for steam."
            ),
            ("Dissolved salt lowers the vapour pressure: multiply with the water activity, see mechanical/D-1204."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/P-123",
            "mechanical/D-1204",
        ),
        formula=_formula,
    )
)

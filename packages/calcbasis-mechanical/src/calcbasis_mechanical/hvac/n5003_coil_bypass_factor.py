"""mechanical/N-5003 — apparatus dew point and bypass factor of a cooling coil."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    MOLAR_RATIO,
    NPTEL_AIR,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    coil_dew_point,
    enthalpy,
    humidity_from,
    missing,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    vapor_pressure,
)

CALC_ID = "mechanical/N-5003"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    outlet = (v["outlet_temperature"], v["outlet_relative_humidity"])
    coil = (v["coil_dew_point"], v["bypass_factor"])
    if (
        (None in outlet) == (None in coil)
        or (None in outlet and outlet != (None, None))
        or (None in coil and coil != (None, None))
    ):
        raise missing(
            CALC_ID,
            "give either the temperature and humidity behind the coil or the dew point and bypass factor.",
            "One pair fixes the other.",
        )
    if None in coil:
        t2 = outlet[0]
        p = outlet[1] * vapor_pressure(t2)
        w2 = MOLAR_RATIO * p / (pressure - p) if p < pressure else math.inf
        if t2 >= t1:
            raise scope_error(CALC_ID, "the air is not colder behind the coil.", "Check the two temperatures.")
        if w2 > w1 * (1.0 + 1e-6) + 1e-9:
            raise scope_error(CALC_ID, "the air holds more water behind the coil.", "Check the two humidities.")
        w2 = min(w2, w1)
        dew = coil_dew_point(t1, w1, t2, w2, pressure)
        if dew is None or dew > t2 + 1e-9:
            raise scope_error(
                CALC_ID,
                "the line through the two states misses the saturation curve.",
                "The outlet is drier than a coil can make it without reheat; check the humidity.",
            )
        bypass = (t2 - dew) / (t1 - dew)
    else:
        dew, bypass = coil
        if dew >= t1:
            raise scope_error(CALC_ID, "the coil is not colder than the air.", "Check the dew point.")
        wd = min(saturated_humidity(dew, pressure), w1)
        t2, w2 = dew + bypass * (t1 - dew), wd + bypass * (w1 - wd)
    if saturated_humidity(dew, pressure) >= w1 * (1.0 - 1e-9):
        ctx.warn("dry_coil", "The coil stays dry: no water condenses.")
    drop = enthalpy(t1, w1) - enthalpy(t2, w2)
    out = {
        "dew_point_coil": dew,
        "bypass_factor_result": bypass,
        "contact_factor": 1.0 - bypass,
        "outlet_temperature_result": t2,
        "outlet_humidity": w2,
        "outlet_relative_humidity_result": relative_humidity(t2, w2, pressure),
        "enthalpy_drop": drop,
    }
    if drop > 0.0:
        out["sensible_factor"] = (1.006 + 1.86 * w1) * (t1 - t2) / drop
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling coil: apparatus dew point and bypass factor",
        version="1.0.0",
        summary=(
            "Apparatus dew point and bypass factor of a cooling coil from the air before and behind it, or the "
            "air behind the coil from these two values, with the sensible heat factor and the heat per kg of air."
        ),
        keywords=(
            "coil bypass factor",
            "apparatus dew point",
            "contact factor",
            "cooling coil leaving air",
            "coil sensible heat factor",
            "ADP",
            "机器露点",
            "旁通系数",
            "接触系数",
            "表冷器出风状态",
        ),
        inputs=(
            *air_inputs("inlet_", "air before the coil", "_1"),
            Param(
                "outlet_temperature",
                "Temperature of the air behind the coil. Give it with its humidity, or give dew point and bypass factor.",
                unit="degC",
                symbol="t_2g",
                hard_min=-30.0,
                hard_max=100.0,
                required=False,
            ),
            share("outlet_relative_humidity", "Relative humidity behind the coil.", "φ_2g", required=False),
            Param(
                "coil_dew_point",
                "Apparatus dew point of the coil.",
                unit="degC",
                symbol="t_Dg",
                hard_min=-30.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "bypass_factor",
                "Share of the air that passes the coil untouched.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("dew_point_coil", "Apparatus dew point of the coil.", "degC", "t_D"),
            Output("bypass_factor_result", "Bypass factor.", "1", "X"),
            Output("contact_factor", "Contact factor.", "1", "β_c"),
            Output("outlet_temperature_result", "Temperature behind the coil.", "degC", "t_2"),
            Output("outlet_humidity", "Water behind the coil, kg per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity_result", "Relative humidity behind the coil.", "1", "φ_2"),
            Output("enthalpy_drop", "Enthalpy taken from the air per kg of dry air.", "kJ/kg", "Δh"),
            Output("sensible_factor", "Coil sensible heat factor.", "1", "CSHF"),
        ),
        formulas=(
            "X = (t_2 − t_D)/(t_1 − t_D), β_c = 1 − X",
            "W_2 = W_D + X·(W_1 − W_D), W_D = W_sat(t_D)",
            "W_sat(t_D) = W_1 − (W_1 − W_2)·(t_1 − t_D)/(t_1 − t_2)",
            "Δh = h_1 − h_2",
            "CSHF = (1.006 + 1.86·W_1)·(t_1 − t_2)/Δh",
        ),
        assumptions=(
            "Part of the air reaches the state of the wet surface, the rest passes unchanged.",
            "The surface has one temperature.",
        ),
        limitations=(
            (
                "With a dry coil the dew point given is the one of the air: the bypass factor then says nothing about "
                "the surface."
            ),
            "The factor falls with more rows and closer fins and rises with the velocity.",
            "Condensate carries off a little heat, which is left out here; see mechanical/D-1009.",
        ),
        sources=(
            NPTEL_AIR,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5001",
            "mechanical/N-5004",
            "mechanical/D-1009",
        ),
        formula=_formula,
    )
)

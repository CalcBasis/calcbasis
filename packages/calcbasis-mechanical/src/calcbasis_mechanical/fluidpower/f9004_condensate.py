"""mechanical/F-9004 — condensate from compressed and cooled air."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._air import (
    ATLAS_COPCO,
    ESPOSITO_AIR,
    GAS_CONSTANT,
    KELVIN,
    M_WATER,
    NPL_HUMIDITY,
    dew_point_water,
    gauge,
    vapour_pressure_water,
)
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9004"


def _formula(v, ctx):
    patm, pout = v["atmospheric_pressure"], v["outlet_pressure"] + v["atmospheric_pressure"]
    tin = v["intake_temperature"]
    e_in = v["relative_humidity"] * vapour_pressure_water(tin)
    e_out = vapour_pressure_water(v["outlet_temperature"])
    if e_in >= patm or e_out >= pout:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vapour pressure is above the pressure of the air. No result is returned.",
            hint="Check the temperatures and the pressures.",
        )
    # g of vapour per m³ of intake air; bar to Pa and kg to g give 1e8
    factor = 1e8 * M_WATER / (GAS_CONSTANT * (tin + KELVIN))
    content = factor * e_in
    held = min(factor * (patm - e_in) * e_out / (pout - e_out), content)
    flow = 60.0 * v["intake_flow"]  # m³/h
    condensate = flow * (content - held) / 1000.0
    out = {
        "condensate": condensate,
        "intake_water": flow * content / 1000.0,
        "remaining_water": flow * held / 1000.0,
        "intake_water_content": content,
        "remaining_water_content": held,
        "pressure_dew_point": min(dew_point_water(e_in * pout / patm), v["outlet_temperature"]),
    }
    if v["hours_per_day"] is not None:
        out["condensate_per_day"] = condensate * v["hours_per_day"]
    if condensate <= 0.0:
        ctx.warn("no_condensate", "The air stays above its dew point, so no water falls out at this point.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condensate from compressed air",
        version="1.0.0",
        summary=(
            "Water that falls out when a compressor draws in moist air and the compressed air is cooled in an "
            "aftercooler, a receiver, a dryer or the pipes. From intake flow, temperature and humidity, and from "
            "pressure and temperature after cooling. With the water that stays in the air as vapour."
        ),
        keywords=(
            "condensate",
            "compressed air condensate",
            "water in compressed air",
            "aftercooler",
            "relative humidity",
            "drain",
            "refrigerant dryer",
            "冷凝水量",
            "压缩空气冷凝水",
            "后冷却器",
            "相对湿度",
            "排水",
            "冷干机",
        ),
        inputs=(
            positive("intake_flow", "Air drawn in, as volume at intake conditions (free air).", "m**3/min", "Q"),
            Param(
                "intake_temperature",
                "Temperature of the intake air.",
                unit="degC",
                symbol="T_1",
                hard_min=-45.0,
                hard_max=100.0,
                soft_max=60.0,
                range_reason="the vapour pressure formula is within 0.6 % from -45 to 60 °C",
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the intake air. Between 0 and 1, or in percent with the unit %.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            gauge("outlet_pressure", "Pressure of the air where it is cooled.", "p"),
            Param(
                "outlet_temperature",
                "Lowest temperature of the compressed air: behind the aftercooler, or the dew point of a dryer.",
                unit="degC",
                symbol="T_2",
                hard_min=-45.0,
                hard_max=100.0,
                soft_max=60.0,
                range_reason="the vapour pressure formula is within 0.6 % from -45 to 60 °C",
            ),
            positive("hours_per_day", "Running hours per day, for the daily amount.", "1", "h_d", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("condensate", "Water that falls out per hour (1 kg is 1 L).", "kg/h", "W_c"),
            Output("condensate_per_day", "Water that falls out per day.", "kg", "W_d"),
            Output("intake_water", "Water vapour drawn in per hour.", "kg/h", "W_1"),
            Output("remaining_water", "Water that stays in the air per hour.", "kg/h", "W_2"),
            Output("intake_water_content", "Water in a cubic metre of intake air.", "g/m**3", "a_1"),
            Output("remaining_water_content", "Water left for each cubic metre drawn in.", "g/m**3", "a_2"),
            Output("pressure_dew_point", "Dew point of the air after cooling, at pressure.", "degC", "T_d"),
        ),
        formulas=(
            "e_s(T) = 6.112 mbar·exp[17.62·T/(243.12 + T)]",
            "a_1 = φ·e_s(T_1)·M_w/(R·T_1)",
            "a_2 = (p_atm − φ·e_s(T_1))·e_s(T_2)/(p + p_atm − e_s(T_2))·M_w/(R·T_1), at most a_1",
            "W_1 = Q·a_1, W_2 = Q·a_2",
            "W_c = Q·(a_1 − a_2)",
            "W_d = W_c·h_d",
        ),
        assumptions=(
            "Ideal gas mixture; the air leaves saturated at the lowest temperature and the water is fully separated.",
        ),
        limitations=(
            "Real separators let part of the water pass; it falls out further down the line.",
            "Oil in the condensate of lubricated compressors must be separated before it is drained.",
        ),
        sources=(NPL_HUMIDITY, ATLAS_COPCO, ESPOSITO_AIR),
        related=("mechanical/F-9003", "mechanical/F-9303"),
        formula=_formula,
    )
)

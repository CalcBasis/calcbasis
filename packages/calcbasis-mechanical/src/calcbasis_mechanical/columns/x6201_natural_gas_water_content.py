"""mechanical/X-6201 — water in saturated natural gas."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, positive, scope_error
from ._water import BUKACEK, FULL, VAPOR_PRESSURE, WATER_PER_GAS, vapor_pressure, water_content

CALC_ID = "mechanical/X-6201"


def _formula(v, ctx):
    p = v["pressure"]
    if one_of(CALC_ID, v, "temperature", "water_content") == "temperature":
        t = v["temperature"]
    else:
        goal = v["water_content"] / WATER_PER_GAS
        low, high = 140.0 / 9.0, 2140.0 / 9.0
        if goal < water_content(CALC_ID, low, p)[0]:
            raise scope_error(CALC_ID, "the dew point lies below 15.6 °C.", "The correlation ends there.")
        while high - low > 1e-10:
            middle = 0.5 * (low + high)
            # above half steam the content is beyond every goal that is allowed
            if FULL * vapor_pressure(middle) / p > 0.5 * FULL or water_content(CALC_ID, middle, p)[0] > goal:
                high = middle
            else:
                low = middle
            if middle in (low, high) and high - low < 1e-9:
                break
        t = low
    content, ideal = water_content(CALC_ID, t, p)
    if v["water_content"] is not None and abs(content * WATER_PER_GAS / v["water_content"] - 1.0) > 1e-6:
        raise scope_error(CALC_ID, "this water content lies outside the correlation.", "Check content and pressure.")
    out = {
        "saturated_content": content * WATER_PER_GAS,
        "dew_point": t,
        "vapor_pressure": vapor_pressure(t),
        "water_fraction": content / FULL,
        "ideal_ratio": content / ideal,
    }
    if v["gas_flow"] is not None:
        out["water_flow"] = v["gas_flow"] * out["saturated_content"] / 1e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water content and water dew point of natural gas (Bukacek)",
        version="1.0.0",
        summary=(
            "Water that sweet natural gas holds when it is saturated at a pressure and temperature, or the dew "
            "point that belongs to a water content, after Bukacek, with the water in a gas flow."
        ),
        keywords=(
            "natural gas water content",
            "Bukacek",
            "McKetta water content",
            "water dew point natural gas",
            "saturated gas water lb/MMscf",
            "gas dehydration water load",
            "天然气含水量",
            "天然气水露点",
            "饱和含水量",
            "天然气脱水",
            "含水量 布卡切克",
        ),
        inputs=(
            positive("pressure", "Absolute pressure of the gas.", "kPa", "P"),
            Param(
                "temperature",
                "Temperature of the saturated gas, instead of water_content.",
                unit="degC",
                symbol="t",
                hard_min=-100.0,
                hard_max=1000.0,
                required=False,
            ),
            positive(
                "water_content",
                "Water in the gas per volume at 60 °F and 14.7 psia, instead of temperature.",
                "mg/m**3",
                "W_g",
                required=False,
            ),
            positive("gas_flow", "Gas flow at 60 °F and 14.7 psia.", "m**3/h", "Q", required=False),
        ),
        outputs=(
            Output(
                "saturated_content", "Water in the saturated gas per volume at 60 °F and 14.7 psia.", "mg/m**3", "W"
            ),
            Output("dew_point", "Temperature at which the gas is saturated.", "degC", "t_d"),
            Output("vapor_pressure", "Vapour pressure of water at this temperature.", "kPa", "p_s"),
            Output("water_fraction", "Mole fraction of water.", "1", "y_W"),
            Output("ideal_ratio", "Water content over that of an ideal gas.", "1", "r_i"),
            Output("water_flow", "Water in the gas flow.", "kg/h", "m_W"),
        ),
        formulas=(
            "w = 47484·p_s/P + B, in lb per million cubic feet",
            "log₁₀ B = 6.69449 − 3083.87/(459.6 + t_F), t_F in °F",
            (
                "ln(p_s/22064 kPa) = (647.096/T)·(a_1·x + a_2·x^1.5 + a_3·x³ + a_4·x^3.5 + a_5·x⁴ + a_6·x^7.5), x = 1 "
                "− T/647.096"
            ),
            "W = 16.018·w in mg/m³, y_W = w/47484",
            "r_i = w·P/(47484·p_s), m_W = Q·W",
        ),
        assumptions=(
            "Sweet gas, saturated over liquid water.",
            (
                "a_1 = −7.85951783, a_2 = 1.84408259, a_3 = −11.7866497, a_4 = 22.6807411, a_5 = −15.9618719, a_6 = "
                "1.80122502."
            ),
        ),
        limitations=(
            "Range of the correlation: 15.6 to 237.8 °C and 103.4 to 68,948 kPa.",
            "Not for gas with much hydrogen sulfide or carbon dioxide, which holds more water at high pressure.",
            "Salt in the water lowers the content by some per cent.",
            "Cold gas can form hydrates above its water dew point.",
        ),
        sources=(
            BUKACEK,
            VAPOR_PRESSURE,
        ),
        related=(
            "mechanical/X-6204",
            "mechanical/X-6205",
            "mechanical/X-6203",
            "mechanical/X-6207",
        ),
        formula=_formula,
    )
)

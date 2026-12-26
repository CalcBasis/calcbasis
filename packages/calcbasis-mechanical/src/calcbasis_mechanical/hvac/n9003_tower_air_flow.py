"""mechanical/N-9003 — least air flow of a cooling tower."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    NPTEL_EXAMPLES,
    NPTEL_TOWER,
    NPTEL_WATER,
    PSYCHROLIB,
    WATER_HEAT,
    saturated_enthalpy,
    saturation_from_enthalpy,
    volume,
)
from ._tower import AIR, COLD, HOT, check_water, crossing, inlet_air

CALC_ID = "mechanical/N-9003"


def _formula(v, ctx):
    hot, cold, water = v["hot_water_temperature"], v["cold_water_temperature"], v["water_flow"]
    t1, w1, h1, pressure = inlet_air(CALC_ID, v, ctx)
    check_water(CALC_ID, hot, cold, h1, pressure)
    if v["air_factor"] is not None and v["air_flow"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give the air factor or the air flow, not both.", hint="Leave one out."
        )

    def slope(t):
        return (saturated_enthalpy(t, pressure) - h1) / (t - cold)

    low, high = cold + 1e-6 * (hot - cold), hot
    for _ in range(200):  # the slope falls to the tangent and rises again
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if slope(a) < slope(b):
            high = b
        else:
            low = a
    touch = 0.5 * (low + high)
    largest = slope(touch) / WATER_HEAT
    least = water / largest
    out = {"least_air_flow": least, "largest_ratio": largest, "pinch_temperature": touch}
    if v["air_factor"] is None and v["air_flow"] is None:
        return out
    air = v["air_flow"] if v["air_factor"] is None else v["air_factor"] * least
    if air <= least:
        raise crossing(CALC_ID)
    h2 = h1 + water / air * WATER_HEAT * (hot - cold)
    return {
        **out,
        "air_flow_result": air,
        "air_factor_result": air / least,
        "water_air_ratio": water / air,
        "air_volume": 3600.0 * air * volume(t1, w1, pressure),
        "outlet_enthalpy": h2,
        "outlet_temperature": saturation_from_enthalpy(h2, pressure),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling tower: least air flow and operating line",
        version="1.0.0",
        summary=(
            "Smallest flow of air that can cool the water at all, where the operating line touches the saturation "
            "curve, and for the real flow the ratio of water to air and the state of the leaving air."
        ),
        keywords=(
            "minimum air flow cooling tower",
            "cooling tower operating line",
            "water to air ratio",
            "L/G ratio",
            "cooling tower fan air flow",
            "冷却塔最小风量",
            "气水比",
            "空气操作线",
            "冷却塔风量",
        ),
        inputs=(
            HOT,
            COLD,
            *AIR,
            Param(
                "water_flow",
                "Mass flow of the water.",
                unit="kg/s",
                symbol="L_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_factor",
                "Air flow over the least air flow. Give this, or the air flow, or neither.",
                unit="1",
                symbol="k_g",
                hard_min=1.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_flow",
                "Mass flow of dry air.",
                unit="kg/s",
                symbol="G_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("least_air_flow", "Least mass flow of dry air.", "kg/s", "G_m"),
            Output("largest_ratio", "Largest ratio of water to air.", "1", "λ_m"),
            Output("pinch_temperature", "Water temperature at which the line touches the curve.", "degC", "T_p"),
            Output("air_flow_result", "Mass flow of dry air.", "kg/s", "G"),
            Output("air_factor_result", "Air flow over the least one.", "1", "k_a"),
            Output("water_air_ratio", "Ratio of water to air.", "1", "λ"),
            Output("air_volume", "Volume flow at the inlet.", "m**3/h", "V_1"),
            Output("outlet_enthalpy", "Enthalpy of the leaving air per kg of dry air.", "kJ/kg", "h_2"),
            Output("outlet_temperature", "Temperature of the leaving air if it is saturated.", "degC", "t_2"),
        ),
        formulas=(
            "λ_m = min over T of [h_s(T) − h_1]/[4.186·(T − T_c)], T_c < T ≤ T_h",
            "G_m = L_w/λ_m",
            "G = k_g·G_m, k_a = G/G_m",
            "λ = L_w/G",
            "h_2 = h_1 + 4.186·λ·(T_h − T_c)",
            "V_1 = G·v_1",
        ),
        assumptions=(
            "Counterflow of water and air, with one state of each across the tower.",
            "The air at the surface of the water is saturated at the temperature of the water (Merkel).",
            "The evaporated water is left out of the balance; water has 4.186 kJ/(kg·K).",
        ),
        limitations=(
            "At the least flow the tower would be infinitely high. Real towers take a good deal more.",
            "The flow is dry air: moist air weighs one or two percent more.",
        ),
        sources=(
            NPTEL_TOWER,
            NPTEL_WATER,
            NPTEL_EXAMPLES,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-9002",
            "mechanical/N-9004",
        ),
        formula=_formula,
    )
)

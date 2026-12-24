"""mechanical/Q-7010 — heat load and condensate of a compressor cooler."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import vapour_pressure
from ._common import M_WATER, PSYCHROLIB, STEAM_IN_GAS, WATER, WATER_HEAT, scope_error

CALC_ID = "mechanical/Q-7010"


def dew_point(pressure: float) -> float:
    """Temperature in °C at which the vapour pressure of water has the value in kPa."""
    low, high = 0.0, 370.0
    for _ in range(100):
        middle = 0.5 * (low + high)
        low, high = (middle, high) if vapour_pressure(middle) < pressure else (low, middle)
    return 0.5 * (low + high)


def _formula(v, ctx):
    t2, t3 = v["cooler_inlet_temperature"], v["cooler_outlet_temperature"]
    if t3 >= t2:
        raise CalcError("invalid_value", f"{CALC_ID}: the cooler must lower the temperature.", hint="Swap the two.")
    ratio = M_WATER / v["molar_mass"]
    vapour = v["relative_humidity"] * vapour_pressure(v["inlet_temperature"])
    if vapour >= v["inlet_pressure"]:
        raise scope_error(CALC_ID, "the gas drawn in would be water vapour only.", "Check pressure and temperature.")
    drawn = ratio * vapour / (v["inlet_pressure"] - vapour)
    pressure, limit = v["cooler_pressure"], vapour_pressure(t3)
    left = drawn if limit >= pressure else min(drawn, ratio * limit / (pressure - limit))
    flow = v["dry_flow"]
    gas_heat = v["specific_heat"] * (t2 - t3)
    total = gas_heat + drawn * (2501.0 + 1.86 * t2) - left * (2501.0 + 1.86 * t3) - (drawn - left) * WATER_HEAT * t3
    load = flow * total / 3600.0
    out = {
        "heat_load": load,
        "condensate": flow * (drawn - left),
        "sensible_heat": flow * (gas_heat + 1.86 * drawn * (t2 - t3)) / 3600.0,
        "water_drawn_in": flow * drawn,
        "water_left": flow * left,
    }
    partial = pressure * drawn / (ratio + drawn)
    if partial > vapour_pressure(0.0):
        dew = dew_point(partial)
        out["dew_point_margin"] = t3 - dew
        if dew > t2 + 1e-6:
            ctx.warn("wet_inlet", "The gas would already be wet before the cooler; check the temperatures.")
    if v["water_temperature_rise"] is not None:
        out["cooling_water"] = 3600.0 * load / (WATER_HEAT * v["water_temperature_rise"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat load and condensate of a compressor cooler",
        version="1.0.0",
        summary="Heat that an intercooler or aftercooler must remove from a compressed gas with water vapour, the water that condenses, and the flow of cooling water.",
        keywords=(
            "intercooler",
            "aftercooler heat load",
            "compressor condensate",
            "moist air compression",
            "cooling water compressor",
            "中间冷却器",
            "后冷却器",
            "冷凝水量",
            "压缩空气析水",
            "冷却水量",
        ),
        inputs=(
            Param(
                "dry_flow",
                "Mass flow of the gas without its water.",
                unit="kg/hour",
                symbol="m_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature of the gas drawn in, for its water content.",
                unit="degC",
                symbol="t_1",
                hard_max=100.0,
                hard_min=0.0,
            ),
            Param(
                "relative_humidity", "Relative humidity of the gas drawn in.", symbol="φ", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure of the gas drawn in.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cooler_inlet_temperature",
                "Temperature of the gas before the cooler.",
                unit="degC",
                symbol="t_2",
                hard_max=400.0,
                hard_min=0.0,
            ),
            Param(
                "cooler_outlet_temperature",
                "Temperature of the gas after the cooler.",
                unit="degC",
                symbol="t_3",
                hard_max=200.0,
                hard_min=0.01,
            ),
            Param(
                "cooler_pressure",
                "Absolute pressure in the cooler.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the dry gas.",
                unit="g/mol",
                symbol="M",
                required=False,
                default=28.9647,
                default_reason="dry air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat of the dry gas at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                required=False,
                default=1.006,
                default_reason="dry air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_temperature_rise",
                "Temperature rise of the cooling water.",
                unit="delta_degC",
                symbol="Δt_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_load", "Heat to remove.", "kW", "q"),
            Output("condensate", "Water that condenses in the cooler.", "kg/hour", "m_c"),
            Output("sensible_heat", "Part of the heat from cooling gas and vapour.", "kW", "q_s"),
            Output("water_drawn_in", "Water in the gas drawn in.", "kg/hour", "m_w1"),
            Output("water_left", "Water vapour after the cooler.", "kg/hour", "m_w3"),
            Output(
                "dew_point_margin",
                "Outlet temperature less the dew point of the gas in the cooler; negative when water condenses.",
                "delta_degC",
                "Δt_d",
            ),
            Output("cooling_water", "Flow of cooling water.", "kg/hour", "m_k"),
        ),
        formulas=(
            "Y_1 = (18.01528/M)·φ·p_v(t_1)/(p_1 − φ·p_v(t_1))",
            "Y_3 = min(Y_1; (18.01528/M)·p_v(t_3)/(p_2 − p_v(t_3)))",
            "m_c = m_g·(Y_1 − Y_3)",
            "q = m_g·[c_p·(t_2 − t_3) + Y_1·(2501 + 1.86·t_2) − Y_3·(2501 + 1.86·t_3) − (Y_1 − Y_3)·4.186·t_3]/3600",
            "q_s = m_g·(c_p + 1.86·Y_1)·(t_2 − t_3)/3600",
            "m_k = 3600·q/(4.186·Δt_w)",
        ),
        assumptions=(
            "Ideal gases; the gas leaves the cooler saturated once water condenses.",
            "The condensate leaves at the outlet temperature.",
        ),
        limitations=(
            "For a later stage enter the state that was drawn in and saturate it again at the last cooler: temperature, 100 % and pressure there.",
            "Above about 3 MPa a real gas holds more water than Dalton's law says.",
            "Oil from the cylinder and droplets carried along are not counted.",
        ),
        sources=(
            STEAM_IN_GAS,
            WATER,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/Q-7009",
            "mechanical/Q-7001",
            "mechanical/D-1001",
            "mechanical/F-9309",
        ),
        formula=_formula,
    )
)

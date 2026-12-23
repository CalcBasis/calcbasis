"""mechanical/D-4107 — humidity and fuel of directly fired drying air."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    COMBUSTION,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    humidity_from,
    positive,
    scope_error,
    vapor_pressure,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/D-4107"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t0, w0 = humidity_from(CALC_ID, v, "ambient_", pressure)
    t1, air = v["gas_temperature"], v["dry_air_flow"]
    if t1 <= t0:
        raise scope_error(CALC_ID, "the hot gas is not hotter than the ambient air.", "Raise gas_temperature.")
    water, value = v["water_per_fuel"], v["lower_heating_value"] * v["burner_efficiency"]
    per_air = (1.006 + 1.86 * w0) * (t1 - t0)
    # each kg of fuel turns into water vapour and dry gas (with the air already counted), warmed from 25 °C
    per_fuel = value - (1.86 * water + 1.006 * (1.0 - water)) * (t1 - 25.0)
    if per_fuel <= 0.0:
        raise scope_error(CALC_ID, "the flame does not reach this temperature.", "Lower gas_temperature.")
    fuel = air * per_air / per_fuel
    dry = air + fuel * (1.0 - water)
    if dry <= 0.0:
        raise scope_error(CALC_ID, "more fuel than air would be needed.", "Lower gas_temperature.")
    w1 = (air * w0 + fuel * water) / dry
    needed = fuel * v["stoichiometric_air"]
    if needed > air:
        raise scope_error(
            CALC_ID,
            f"the flame would need {needed / air:.3g} times the air there is.",
            "Lower gas_temperature: about 1900 °C is the end for air and common fuels.",
        )
    out = {
        "fuel_flow": fuel,
        "gas_humidity": w1,
        "added_humidity": w1 - w0,
        "dry_gas_flow": dry,
        "heat_input": fuel * v["lower_heating_value"] / 3600.0,
        "excess_air_ratio": air / needed,
        "gas_volume_flow": dry * volume(t1, w1, pressure),
        "vapor_partial_pressure": pressure * w1 / (MOLAR_RATIO + w1),
    }
    if t1 <= 200.0:
        out["wet_bulb_direct"] = wet_bulb(t1, w1, pressure)
        out["wet_bulb_indirect"] = wet_bulb(t1, w0, pressure)
        if t1 < 100.0:
            out["gas_relative_humidity"] = out["vapor_partial_pressure"] / vapor_pressure(t1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Direct fired drying air: fuel and humidity",
        version="1.0.0",
        summary=(
            "Fuel needed to heat drying air with a flame inside the air stream, the water that the combustion "
            "adds to it, and what this does to the wet bulb temperature."
        ),
        keywords=(
            "direct fired dryer",
            "combustion gas humidity",
            "direct fired air heater",
            "gas burner drying air",
            "excess air",
            "直接燃烧热风",
            "热风炉",
            "烟气含湿量",
            "直燃干燥",
            "燃气热风",
            "空气过剩系数",
        ),
        inputs=(
            *air_inputs("ambient_", "ambient air", "_0"),
            PRESSURE,
            ALTITUDE,
            positive("dry_air_flow", "Dry air in total, for the flame and for mixing.", "kg/h", "G_0"),
            Param(
                "gas_temperature",
                "Temperature of the hot gas wanted.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=1500.0,
            ),
            positive("lower_heating_value", "Lower heating value of the fuel.", "kJ/kg", "H_u"),
            Param(
                "water_per_fuel",
                "Water formed per kg of fuel, for instance 2.25 for methane, with the moisture of the fuel.",
                unit="1",
                symbol="w_f",
                hard_min=0.0,
                hard_max=9.5,
            ),
            positive(
                "stoichiometric_air",
                "Dry air for complete combustion per kg of fuel, for instance 17.2 for methane.",
                "1",
                "l_min",
            ),
            Param(
                "burner_efficiency",
                "Share of the heating value that reaches the gas.",
                unit="1",
                symbol="η_b",
                required=False,
                default=1.0,
                default_reason="no heat lost",
                hard_min=0.05,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("fuel_flow", "Fuel.", "kg/h", "B_f"),
            Output("gas_humidity", "Water in the hot gas per kg of dry gas.", "1", "W_1"),
            Output("added_humidity", "Rise of the humidity by the combustion.", "1", "ΔW"),
            Output("dry_gas_flow", "Dry gas after the burner.", "kg/h", "G_1"),
            Output("heat_input", "Heat of the fuel.", "kW", "q_f"),
            Output("excess_air_ratio", "Air over the air needed for combustion.", "1", "λ_a"),
            Output("gas_volume_flow", "Volume flow of the hot gas.", "m**3/h", "Q_1"),
            Output("vapor_partial_pressure", "Partial pressure of the water vapour in the hot gas.", "kPa", "p_v"),
            Output("gas_relative_humidity", "Relative humidity of the hot gas, below 100 °C.", "1", "φ_1"),
            Output("wet_bulb_direct", "Wet bulb temperature of the hot gas, up to 200 °C.", "degC", "t_wd"),
            Output("wet_bulb_indirect", "Wet bulb temperature with an indirect heater instead.", "degC", "t_wi"),
        ),
        formulas=(
            "B_f = G_0·(1.006 + 1.86·W_0)·(t_1 − t_0)/{H_u·η_b − [1.86·w_f + 1.006·(1 − w_f)]·(t_1 − 25)}",
            "G_1 = G_0 + B_f·(1 − w_f), W_1 = (G_0·W_0 + B_f·w_f)/G_1, ΔW = W_1 − W_0",
            "q_f = B_f·H_u/3600",
            "λ_a = G_0/(B_f·l_min)",
            "p_v = p·W_1/(0.621945 + W_1), φ_1 = p_v/p_s(t_1)",
            "Q_1 = G_1·v(t_1, W_1)",
        ),
        assumptions=(
            ("The combustion is complete. The dry gas has the properties of air, and the fuel enters at 25 °C."),
        ),
        limitations=(
            (
                "The specific heats are those of air and vapour near 100 °C; at 800 °C they are about 10 % "
                "higher, so more fuel is needed than calculated."
            ),
            (
                "The product meets carbon dioxide, nitrogen oxides and traces of the fuel. Food and fine "
                "chemicals often need an indirect heater."
            ),
        ),
        sources=(
            COMBUSTION,
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4102",
            "mechanical/D-1008",
        ),
        formula=_formula,
    )
)

"""mechanical/H-9106 — ventilation of an electrical cabinet."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._convection import GRAVITY, US_ATMOSPHERE, air, need_range

CALC_ID = "mechanical/H-9106"


CARRIED = own(
    "Heat carried by an air stream and lift of warm air",
    "Derived from the balances of energy and momentum. The discharge coefficient of a slot is that of the free jet of "
    "an ideal fluid from a slot in a wall, π/(π + 2).",
)


def _formula(v, ctx):
    if (v["rise"] is None) == (v["fan_flow"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give rise or fan_flow.", hint="Give exactly one.")
    heat = v["heat"] - v["wall_heat"]
    if heat <= 0.0:
        raise scope_error(CALC_ID, "the walls carry off all of the heat.", "No ventilation is needed.")
    need_range(CALC_ID, "the ambient temperature in °C", v["ambient_temperature"], -60.0, 100.0)
    need_range(CALC_ID, "the pressure in kPa", v["pressure"], 20.0, 200.0)
    outside, pressure = v["ambient_temperature"] + 273.15, v["pressure"] * 1000.0
    cold = air(outside, pressure)
    rise = v["rise"]
    if rise is None:
        rise = heat / (cold["specific_heat"] * cold["density"] * v["fan_flow"] / 3600.0)
    if rise > 100.0:
        raise scope_error(CALC_ID, f"a warming of {rise:.4g} K is above 100 K.", "Raise the air flow.")
    mass = heat / (cold["specific_heat"] * rise)
    warm = air(outside + rise, pressure)
    flow = mass / cold["density"]
    out = {
        "air_flow": flow * 3600.0,
        "air_flow_out": mass / warm["density"] * 3600.0,
        "air_mass": mass * 3600.0,
        "outlet": v["ambient_temperature"] + rise,
        "density": cold["density"],
    }
    if v["vent_height"] is not None:
        inside = air(outside + v["mean_rise"] * rise, pressure)
        lift = (cold["density"] - inside["density"]) * GRAVITY * v["vent_height"]
        area = mass / v["discharge"] * math.sqrt((1.0 / cold["density"] + 1.0 / warm["density"]) / (2.0 * lift))
        out |= {"lift": lift, "vent_area": area * 1e4}
    if rise > 20.0:
        ctx.warn("large_rise", "The air warms up by more than 20 K: check the parts near the outlet.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ventilation of a cabinet or enclosure: fan airflow and size of the vents",
        version="1.0.0",
        summary=(
            "Air a cabinet, enclosure or machine room needs to carry off its heat at a permitted warming, at any "
            "altitude, and the free area of the vents when the warm air rises by itself; or the inside "
            "temperature with a given fan."
        ),
        keywords=(
            "cabinet fan airflow calculation",
            "enclosure ventilation",
            "electrical cabinet cooling fan",
            "CFM required for heat load",
            "ventilation opening size heat",
            "stack effect vent area",
            "机柜风量计算",
            "电气柜散热风扇选型",
            "机箱风扇风量",
            "通风口面积计算",
            "配电柜通风",
            "自然通风开孔",
        ),
        inputs=(
            positive("heat", "Heat set free inside, with that of the fan and of the sun.", "W", "P"),
            Param(
                "wall_heat",
                "Heat that leaves through the walls, for example from mechanical/H-9107.",
                unit="W",
                symbol="Q_w",
                hard_min=0.0,
                default=0.0,
                default_reason="left out, on the safe side",
            ),
            temperature("ambient_temperature", "Highest temperature of the air outside.", "t_a"),
            positive(
                "rise", "Warming of the air from inlet to outlet that is allowed.", "delta_degC", "Δt", required=False
            ),
            positive(
                "fan_flow",
                "Air a given fan moves against the resistance of filter and cabinet, at the temperature outside.",
                "m**3/h",
                "V_f",
                required=False,
            ),
            positive(
                "pressure",
                "Air pressure.",
                "kPa",
                "p",
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
            positive(
                "vent_height",
                "Height from the middle of the lower vent to the middle of the upper one, for cooling without a fan.",
                "m",
                "H",
                required=False,
            ),
            Param(
                "discharge",
                "Discharge coefficient of the vents: less with louvres, mesh or filter.",
                unit="1",
                symbol="C_d",
                hard_min=0.05,
                hard_max=1.0,
                default=0.61,
                default_reason="sharp-edged slot, π/(π + 2)",
            ),
            Param(
                "mean_rise",
                "Mean warming of the air between the vents over that at the outlet.",
                unit="1",
                symbol="x_m",
                hard_min=0.1,
                hard_max=1.0,
                default=0.5,
                default_reason="heat spread evenly over the height",
            ),
        ),
        outputs=(
            Output("air_flow", "Air needed, at the temperature outside.", "m**3/h", "V"),
            Output("air_flow_out", "The same at the outlet, warm.", "m**3/h", "V_2"),
            Output("air_mass", "The same as mass.", "kg/h", "m"),
            Output("outlet", "Temperature of the air at the outlet.", "degC", "t_o"),
            Output("density", "Density of the air outside.", "kg/m**3", "ρ"),
            Output("lift", "Pressure of the rising warm air.", "Pa", "Δp"),
            Output("vent_area", "Free area of the lower vent, and the same again of the upper one.", "cm**2", "A"),
        ),
        formulas=(
            "m = (P − Q_w)/(c·Δt), V = m/ρ, V_2 = m/ρ_2",
            "Given fan: Δt = (P − Q_w)/(c·ρ·V_f)",
            "Δp = (ρ − ρ_m)·g·H, ρ_m at t_a + x_m·Δt",
            "A = m/C_d·[(1/ρ + 1/ρ_2)/(2·Δp)]^0.5",
        ),
        assumptions=(
            ("Dry air, ideal gas. The air passes over all of the parts and does not go straight from inlet to outlet."),
            "Without a fan: two equal vents, one low and one high, no wind, nothing in the way inside.",
        ),
        limitations=(
            (
                "The free flow in the data sheet of a fan is not reached with filter and cabinet: take the point "
                "where its curve meets their resistance, often half of it."
            ),
            "A fan moves the same volume in thin air but less mass, and builds up less pressure.",
            "Hot spots are warmer than the air at the outlet.",
            (
                "Below about 5 K above the highest outside temperature ventilation needs very much air: use a heat "
                "exchanger or cooling unit, see mechanical/H-9107."
            ),
            "Dust and water protection of the vents is not checked.",
        ),
        sources=(
            CARRIED,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-9107",
            "mechanical/H-9102",
            "mechanical/H-9104",
        ),
        formula=_formula,
    )
)

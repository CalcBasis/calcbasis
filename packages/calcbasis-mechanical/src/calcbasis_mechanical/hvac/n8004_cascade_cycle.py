"""mechanical/N-8004 — cascade refrigeration of two circuits."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-8004"


def _formula(v, ctx):
    load = v["cooling_load"]
    evaporating = v["evaporating_temperature"] + 273.15
    condensing = v["condensing_temperature"] + 273.15
    difference = v["cascade_difference"]
    best = math.sqrt(evaporating * condensing) + difference / 2.0
    middle = v["intermediate_temperature"]
    middle = best if middle is None else middle + 273.15
    if middle - difference <= evaporating or condensing <= middle - difference:
        raise CalcError(
            "out_of_scope",
            "The temperature the low stage condenses at does not leave both circuits a lift to work over.",
            hint="Put the middle temperature between the evaporating and the condensing temperature, far enough "
            "from each for the cascade heat exchanger.",
        )
    low_cop = v["low_efficiency"] * evaporating / (middle - evaporating)
    high_evaporating = middle - difference
    high_cop = v["high_efficiency"] * high_evaporating / (condensing - high_evaporating)
    low_power = load / low_cop
    cascade = load + low_power
    high_power = cascade / high_cop
    out = {
        "cop": load / (low_power + high_power),
        "total_power": low_power + high_power,
        "low_power": low_power,
        "high_power": high_power,
        "cascade_load": cascade,
        "rejected": cascade + high_power,
        "low_cop": low_cop,
        "high_cop": high_cop,
        "best_intermediate": best - 273.15,
        "low_lift": middle - evaporating,
        "high_lift": condensing - high_evaporating,
    }
    if v["low_enthalpy"] is not None:
        out["low_flow"] = load / v["low_enthalpy"]
    if v["high_enthalpy"] is not None:
        out["high_flow"] = cascade / v["high_enthalpy"]
    if abs(middle - best) > 10.0:
        ctx.warn(
            "far_from_best",
            "The middle temperature is more than 10 K from the usual one, which gives both circuits the same reversible "
            "coefficient of performance.",
        )
    if v["evaporating_temperature"] > -30.0:
        ctx.warn(
            "warm_for_a_cascade",
            "The low stage evaporates above -30 °C, where one circuit or a two stage compressor usually does "
            "better than a cascade.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cascade refrigeration cycle: two circuits joined by one heat exchanger",
        version="1.0.1",
        summary=(
            "Cascade refrigeration cycle, where a low stage circuit with its own refrigerant takes the cooling "
            "load and throws its heat into the evaporator of a high stage circuit that throws it to the air or "
            "the water: the heat that crosses the cascade heat exchanger, the work of each circuit, the "
            "refrigerant each one carries and the coefficient of performance of the two together, with the usual "
            "middle temperature, which gives both circuits the same reversible coefficient of performance."
        ),
        keywords=(
            "cascade refrigeration",
            "two stage refrigeration with two refrigerants",
            "cascade heat exchanger",
            "low temperature refrigeration",
            "best middle temperature",
            "复叠式制冷",
            "复叠式制冷循环",
            "冷凝蒸发器",
            "低温制冷",
            "中间温度优化",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Cooling the low stage circuit takes at its evaporator.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "evaporating_temperature",
                "Temperature the low stage evaporates at.",
                unit="degC",
                symbol="t_e",
                hard_min=-100.0,
                hard_max=10.0,
                default=-55.0,
                default_reason="a low temperature store",
            ),
            Param(
                "condensing_temperature",
                "Temperature the high stage condenses at.",
                unit="degC",
                symbol="t_c",
                hard_min=10.0,
                hard_max=70.0,
                default=40.0,
                default_reason="an air cooled condenser in summer",
            ),
            Param(
                "intermediate_temperature",
                "Temperature the low stage condenses at in the cascade heat exchanger. Leave it out to use the usual one, from the geometric mean.",
                unit="degC",
                symbol="t_m",
                hard_min=-60.0,
                hard_max=40.0,
                required=False,
            ),
            Param(
                "cascade_difference",
                "Temperature the cascade heat exchanger needs between the two circuits.",
                unit="degC",
                symbol="Δt_c",
                hard_min=1.0,
                hard_max=15.0,
                default=5.0,
                default_reason="a usual cascade heat exchanger",
            ),
            Param(
                "low_efficiency",
                "How much of the reversible cycle the low stage reaches, with its compressor.",
                unit="1",
                symbol="η_l",
                hard_min=0.1,
                hard_max=0.9,
                default=0.45,
                default_reason="a low stage with its compressor",
            ),
            Param(
                "high_efficiency",
                "How much of the reversible cycle the high stage reaches.",
                unit="1",
                symbol="η_h",
                hard_min=0.1,
                hard_max=0.9,
                default=0.5,
                default_reason="a high stage with its compressor",
            ),
            Param(
                "low_enthalpy",
                "Refrigerating effect of the low stage refrigerant, per kg. Leave it out not to report the flow.",
                unit="kJ/kg",
                symbol="Δh_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "high_enthalpy",
                "Refrigerating effect of the high stage refrigerant, per kg. Leave it out not to report the flow.",
                unit="kJ/kg",
                symbol="Δh_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("cop", "Coefficient of performance of the two circuits together.", "1", "COP"),
            Output("total_power", "Work the two compressors take together.", "kW", "P"),
            Output("low_power", "Work the low stage takes.", "kW", "P_l"),
            Output("high_power", "Work the high stage takes.", "kW", "P_h"),
            Output("cascade_load", "Heat that crosses the cascade heat exchanger.", "kW", "Q_m"),
            Output("rejected", "Heat the high stage throws away at its condenser.", "kW", "Q_c"),
            Output("low_cop", "Coefficient of performance of the low stage.", "1", "COP_l"),
            Output("high_cop", "Coefficient of performance of the high stage.", "1", "COP_h"),
            Output(
                "best_intermediate",
                "Usual temperature for the low stage to condense at: both circuits then have the same reversible coefficient of performance.",
                "degC",
                "t_b",
            ),
            Output("low_flow", "Refrigerant the low stage carries.", "kg/s", "m_l"),
            Output("high_flow", "Refrigerant the high stage carries.", "kg/s", "m_h"),
            Output("low_lift", "Temperature the low stage lifts over.", "K", "Δt_l"),
            Output("high_lift", "Temperature the high stage lifts over.", "K", "Δt_h"),
        ),
        formulas=(
            "COP_l = η_l·T_e/(T_m − T_e), COP_h = η_h·(T_m − Δt_c)/(T_c − T_m + Δt_c)",
            "P_l = Q_e/COP_l, Q_m = Q_e + P_l",
            "P_h = Q_m/COP_h, Q_c = Q_m + P_h",
            "COP = Q_e/(P_l + P_h), usual T_m = √(T_e·T_c) + Δt_c/2",
        ),
        assumptions=(
            (
                "Each circuit reaches the same share of its reversible cycle whatever it lifts over, which is what "
                "the two efficiencies stand for."
            ),
            (
                "All the heat the low stage throws away crosses into the high stage; the cascade heat exchanger loses "
                "nothing to the room."
            ),
            (
                "The high stage evaporates as far below the temperature the low stage condenses at as the cascade "
                "heat exchanger needs."
            ),
            (
                "The refrigerating effect of each refrigerant is a figure of the cycle it runs, taken from its own "
                "property table."
            ),
        ),
        limitations=(
            (
                "The share of the reversible cycle is what carries the model. Reading it off a real pair of "
                "compressors matters far more than the arithmetic here. A screw or a scroll at a large lift often "
                "falls below 0.4."
            ),
            (
                "The usual middle temperature is a rule of thumb that splits the lift evenly. It does not make the work of "
                "this model least: with a fixed share for each circuit the work has no lowest point between the ends. "
                "In a real plant the share falls as the lift grows, and that is what makes an even split good. Find "
                "the best temperature with the data of the compressors at several lifts."
            ),
            (
                "Which refrigerants may be paired is set by their triple point, their critical point and by what the "
                "rules allow. The cold circuit usually runs carbon dioxide, ethene or R-23, which have to be kept "
                "from bursting the circuit when the plant stands still and warms up."
            ),
            (
                "The refrigerating effect has to come from the property table of the refrigerant at the temperatures "
                "of this cycle. Use mechanical/N-8001 or mechanical/N-8002 to work the circuits out point by point."
            ),
        ),
        sources=(
            own(
                "Cascade refrigeration of two circuits",
                "The heat the low stage throws away is its load plus its work, and that heat is the load of the high stage, so the two coefficients of performance combine through the cascade heat exchanger.",
            ),
        ),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8002",
            "mechanical/N-8003",
            "mechanical/N-8507",
        ),
        formula=_formula,
    )
)

"""mechanical/N-7111 — a coil and its control valve together."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own
from ._hydronic import CHARACTERISTIC, RANGEABILITY, valve_share

CALC_ID = "mechanical/N-7111"


def _formula(v, ctx):
    share = valve_share(v["lift"], v["characteristic"], v["rangeability"])
    authority = v["authority"]
    flow_share = share / math.sqrt(authority + (1.0 - authority) * share**2)
    water_capacity = v["design_flow"] * 4186.8 / 3600.0 * flow_share
    air_capacity = v["density"] * v["specific_heat"] * v["air_flow"] / 3600.0
    difference = v["entering_water"] - v["entering_air"]
    if difference == 0.0:
        raise CalcError(
            "out_of_scope",
            "The water and the air go in at the same temperature, so the coil carries nothing.",
            hint="Give entering temperatures that differ, as they do at the design point of the coil.",
        )
    design_water = v["design_flow"] * 4186.8 / 3600.0
    design_min, design_max = min(design_water, air_capacity), max(design_water, air_capacity)
    design_effectiveness = v["design_output"] / (design_min * abs(difference))
    if design_effectiveness >= 1.0:
        raise CalcError(
            "out_of_scope",
            "The coil would have to be more than fully effective at its design point.",
            hint="Check the design output against the flows and the entering temperatures: the heat cannot pass what the smaller stream carries over the whole difference.",
        )
    ratio = design_min / design_max
    if abs(1.0 - ratio) < 1e-9:
        design_ntu = design_effectiveness / (1.0 - design_effectiveness)
    else:
        design_ntu = math.log((1.0 - design_effectiveness * ratio) / (1.0 - design_effectiveness)) / (1.0 - ratio)
    design_ua = design_ntu * design_min
    if flow_share <= 0.0:
        return {
            "valve_share": share,
            "flow_share": 0.0,
            "water_flow": 0.0,
            "output": 0.0,
            "output_share": 0.0,
            "effectiveness": 0.0,
            "ntu": 0.0,
            "design_ua": design_ua,
            "leaving_air": v["entering_air"],
            "deviation": -v["lift"],
        }
    ua = design_ua * flow_share ** v["flow_exponent"]
    minimum, maximum = min(water_capacity, air_capacity), max(water_capacity, air_capacity)
    part = minimum / maximum
    ntu = ua / minimum
    if abs(1.0 - part) < 1e-9:
        effectiveness = ntu / (1.0 + ntu)
    else:
        decay = math.exp(-ntu * (1.0 - part))
        effectiveness = (1.0 - decay) / (1.0 - part * decay)
    output = effectiveness * minimum * difference
    return {
        "valve_share": share,
        "flow_share": flow_share,
        "water_flow": v["design_flow"] * flow_share,
        "output": output,
        "output_share": abs(output) / v["design_output"],
        "leaving_water": v["entering_water"] - output / water_capacity,
        "leaving_air": v["entering_air"] + output / air_capacity,
        "effectiveness": effectiveness,
        "ntu": ntu,
        "design_ua": design_ua,
        "deviation": abs(output) / v["design_output"] - v["lift"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="A coil and its control valve together: what the room really gets as the valve opens",
        version="1.0.1",
        summary=(
            "Output of a water coil as its control valve opens: the flow the valve passes at that opening with "
            "the authority it has, the coil solved by the effectiveness and the number of transfer units with the "
            "water side falling off with the flow, and the line of output against opening that the two make "
            "together."
        ),
        keywords=(
            "valve and coil together",
            "installed characteristic",
            "equal percentage valve",
            "coil part load",
            "effectiveness NTU of a coil",
            "阀门流量特性",
            "盘管部分负荷",
            "等百分比",
            "阀权度",
            "实际工作特性",
        ),
        inputs=(
            Param(
                "design_output",
                "Output of the coil at full flow.",
                unit="kW",
                symbol="Q_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_flow",
                "Water the coil takes at full flow.",
                unit="m**3/h",
                symbol="G_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "entering_water",
                "Temperature of the water going into the coil.",
                unit="degC",
                symbol="t_w",
                hard_min=-10.0,
                hard_max=120.0,
            ),
            Param(
                "entering_air",
                "Temperature of the air going into the coil.",
                unit="degC",
                symbol="t_a",
                hard_min=-20.0,
                hard_max=60.0,
            ),
            Param(
                "air_flow",
                "Air the coil takes.",
                unit="m**3/h",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "lift",
                "How far the valve is open, from 0 to 1.",
                symbol="x",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="a valve half open",
            ),
            CHARACTERISTIC,
            RANGEABILITY,
            Param(
                "authority",
                "Authority of the valve: the pressure it takes wide open over the pressure of the whole branch.",
                unit="1",
                symbol="P_v",
                hard_min=0.05,
                hard_max=1.0,
                default=0.5,
                default_reason="the value usually aimed at",
            ),
            Param(
                "flow_exponent",
                "How the heat transfer of the coil follows the water flow: UA grows with the flow raised to this. About 0.8 for the water film alone, about 0.3 to 0.5 for a coil where the air side carries most of the resistance.",
                unit="1",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.4,
                default_reason="a coil where the air side carries most of the resistance",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.005,
                default_reason="dry air near room temperature",
            ),
        ),
        outputs=(
            Output(
                "valve_share",
                "Share of its own capacity the valve passes at this opening, before the authority.",
                "1",
                "φ_i",
            ),
            Output("flow_share", "Share of the design flow that really goes through.", "1", "φ"),
            Output("water_flow", "Water that goes through.", "m**3/h", "G"),
            Output("output", "Output of the coil; negative when it cools the air.", "kW", "Q"),
            Output("output_share", "Output over the design output, heating or cooling.", "1", "q"),
            Output("leaving_water", "Temperature of the water coming back.", "degC", "t_wo"),
            Output("leaving_air", "Temperature of the air leaving the coil.", "degC", "t_ao"),
            Output("effectiveness", "Effectiveness of the coil at this flow.", "1", "ε"),
            Output("ntu", "Number of transfer units at this flow.", "1", "NTU"),
            Output("design_ua", "Heat transfer of the coil at full flow.", "kW/K", "UA_0"),
            Output("deviation", "Output over opening: how far the line lies over the straight one.", "1", "Δ"),
        ),
        formulas=(
            "φ_i = R^(x − 1) for an equal percentage valve, φ_i = x for a linear one",
            "φ = φ_i/√[P_v + (1 − P_v)·φ_i²]",
            "UA = UA_0·φ^m",
            "ε = (1 − e^(−NTU·(1 − C_r)))/(1 − C_r·e^(−NTU·(1 − C_r))) in counterflow",
            "Q = ε·C_min·(t_w − t_a)",
        ),
        assumptions=(
            (
                "The coil works dry: only sensible heat passes, so a cooling coil that takes water out of the air is "
                "not covered."
            ),
            "The capacity rate of the air does not change, only that of the water.",
            "The heat transfer of the coil follows the water flow raised to one exponent over the whole range.",
            ("The pressure of the branch stays as it is while the valve moves, which is what the authority assumes."),
        ),
        limitations=(
            (
                "The authority is taken at the branch the valve sits in. In a real system it changes as the other "
                "valves move."
            ),
            (
                "Where the air gives up water, the coil carries latent heat as well and this model gives too little "
                "output. Use mechanical/N-5102 for a wet coil."
            ),
            (
                "The flow exponent stands for the whole coil. Measured values of the same coil are better than the "
                "usual range."
            ),
            (
                "At a small opening the real valve leaks and sticks, and the line below about 5 % of the flow means "
                "little."
            ),
        ),
        sources=(
            own(
                "A valve and a coil solved together",
                "The characteristic of the valve, the authority written as the square root form, and the effectiveness of a counterflow exchanger are each their own definition. Only the exponent of the heat transfer against the flow is an input.",
            ),
        ),
        related=(
            "mechanical/N-5101",
            "mechanical/N-5102",
            "mechanical/N-7109",
            "mechanical/N-7108",
        ),
        formula=_formula,
    )
)

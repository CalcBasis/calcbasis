"""mechanical/N-5209 — reheat of a variable air volume box."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-5209"


def _formula(v, ctx):
    swing = v["room_temperature"] - v["primary_temperature"]
    if swing <= 0.0:
        raise scope_error(CALC_ID, "the primary air is not colder than the room.", "The box cannot cool with it.")
    rate = v["air_density"] * v["air_heat"] / 3600.0  # kW per (m³/h · K)
    least = v["minimum_share"] * v["design_flow"]
    floor_cooling = rate * least * swing
    if (v["load"] is None) == (v["heat_load"] is None):
        raise missing(CALC_ID, "the load is not given once.", "Give load or heat_load, not both and not neither.")
    if v["heat_load"] is not None:
        load = -v["heat_load"]
    else:
        load = -v["load"] if v["load_can_be_negative"] else v["load"]
    needed = load / (rate * swing) if load > 0.0 else 0.0
    flow = max(least, needed)
    out = {
        "minimum_flow": least,
        "flow": flow,
        "minimum_cooling": floor_cooling,
        "reheat_load": floor_cooling,
        "share": flow / v["design_flow"],
        "reheat": max(0.0, floor_cooling - load) if flow <= least + 1e-12 else 0.0,
        "primary_cooling": min(floor_cooling, max(0.0, floor_cooling - load)),
    }
    if least > 0.0:
        out["turndown"] = v["design_flow"] / least
    if flow > 0.0:
        out["supply_temperature"] = v["room_temperature"] - load / (rate * flow)
    if needed > v["design_flow"] * (1.0 + 1e-9):
        ctx.warn("over_design", "The load asks for more air than the box was sized for. It cannot hold the room.")
    if out.get("supply_temperature", 0.0) > v["highest_supply"]:
        ctx.warn(
            "too_warm", "The air is blown in warmer than the highest temperature given. It will stay at the ceiling."
        )
    if v["hours"] is not None:
        out["yearly_reheat"] = out["reheat"] * v["hours"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Variable air volume box: flow at part load, the load where reheat begins and the reheat itself",
        version="1.0.0",
        summary=(
            "What a variable air volume box with reheat does at part load: the flow it settles at, the least flow "
            "it may go down to, the load below which it has to reheat and the heat it then puts in."
        ),
        keywords=(
            "VAV terminal reheat",
            "variable air volume box",
            "minimum flow setpoint",
            "reheat coil load",
            "part load air flow",
            "dead band reheat",
            "变风量末端",
            "再热量",
            "最小风量",
            "变风量箱",
            "部分负荷风量",
            "再热盘管",
        ),
        inputs=(
            Param(
                "design_flow", "Air the box lets through at the design load.", unit="m**3/h", symbol="L_d", hard_min=0.0
            ),
            Param(
                "minimum_share",
                "Least flow of the box over its design flow. Often 0.3, and more where the fresh air or the air changes ask for it.",
                symbol="f_min",
                hard_min=0.0,
                hard_max=1.0,
                default=0.3,
                default_reason="a usual least flow of a box",
            ),
            Param(
                "load",
                "Sensible cooling load of the room at this time. Zero or negative when the room needs heat.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "load_can_be_negative",
                "Set this to 1 to give a load that heats the room instead of cooling it, as a negative number.",
                symbol="s",
                hard_min=0.0,
                hard_max=1.0,
                whole=True,
                default=0,
                default_reason="the room is being cooled",
            ),
            Param(
                "heat_load",
                "Heat the room loses at this time, as a positive number. Give this instead of a load when the room needs heat.",
                unit="kW",
                symbol="Q_h",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "room_temperature", "Temperature in the room.", unit="degC", symbol="t_i", hard_min=5.0, hard_max=40.0
            ),
            Param(
                "primary_temperature",
                "Temperature of the primary air that reaches the box.",
                unit="degC",
                symbol="t_p",
                hard_min=5.0,
                hard_max=30.0,
            ),
            Param(
                "highest_supply",
                "Highest temperature the air may be blown into the room at, so that it still reaches the floor. About 10 K over the room for a ceiling diffuser.",
                unit="degC",
                symbol="t_max",
                hard_min=10.0,
                hard_max=60.0,
                default=35.0,
                default_reason="about 10 K over a room of 24 °C",
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "air_heat",
                "Specific heat of the moist air.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.3,
                default=1.02,
                default_reason="moist air at the usual indoor humidity",
            ),
            Param(
                "hours",
                "Hours a year at this condition, for the yearly reheat.",
                unit="h",
                symbol="h",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("minimum_flow", "Least flow of the box.", "m**3/h", "L_min"),
            Output(
                "flow",
                "Flow the box settles at: what the load asks for, but never below the least flow.",
                "m**3/h",
                "L",
            ),
            Output("reheat", "Heat the coil has to put in.", "kW", "Q_r"),
            Output("supply_temperature", "Temperature the air is blown into the room at.", "degC", "t_s"),
            Output("reheat_load", "Load below which the box reaches its least flow and reheat begins.", "kW", "Q_x"),
            Output("minimum_cooling", "Cooling the least flow carries into the room without reheat.", "kW", "Q_min"),
            Output(
                "turndown", "Ratio of the design flow to the least flow. Left out when the box shuts fully.", "1", "R"
            ),
            Output("share", "Flow over the design flow.", "1", "f"),
            Output("yearly_reheat", "Reheat over the hours that were given.", "kW*h", "E_r"),
            Output("primary_cooling", "Cooling the primary air gives up to the reheat, which is wasted.", "kW", "Q_w"),
        ),
        formulas=(
            "L_min = f_min·L_d, Q_min = ρ·c_p·L_min·(t_i − t_p)/3600",
            "L = max(L_min, 3600·Q/(ρ·c_p·(t_i − t_p)))",
            "Q_r = Q_min − Q, when the load falls below Q_min",
            "t_s = t_i − 3600·Q/(ρ·c_p·L)",
        ),
        assumptions=(
            "The primary air reaches the box at the temperature that was given, however far the box is open.",
            "The box holds its flow, so the flow follows the load down to the least flow and no further.",
            "The room is fully mixed, so the heat balance of the room gives the flow.",
        ),
        limitations=(
            (
                "The reheat is what this way of running costs. Where much of the year is spent in reheat, raising the "
                "primary temperature, changing the zones or using a box that mixes with ceiling air saves more than "
                "any coil can."
            ),
            (
                "The least flow is taken as a share of the design flow. Where it is really set by the fresh air or by "
                "the air changes, work that flow out with mechanical/N-5010 and give it as the share."
            ),
            (
                "The pressure that the box needs, the noise it makes and how well it holds its flow at a low signal "
                "are not covered."
            ),
            ("The fan power that goes with the flow is not in here. Use mechanical/Q-2102 or the fan law for that."),
        ),
        sources=(
            own(
                "Heat balance of a variable air volume box",
                "The flow follows from the sensible heat balance of the room and is held at the least flow of the box; the reheat is what the least flow carries in beyond the load. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-5010",
            "mechanical/N-5001",
            "mechanical/N-5004",
            "mechanical/N-2109",
            "mechanical/N-5207",
        ),
        formula=_formula,
    )
)

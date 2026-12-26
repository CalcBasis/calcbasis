"""mechanical/N-5208 — air flows of a variable air volume terminal."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_WATER, scope_error
from ._smoke import AIR

CALC_ID = "mechanical/N-5208"


def _formula(v, ctx):
    difference = v["room_temperature"] - v["supply_temperature"]
    if difference < 1.0:
        raise scope_error(CALC_ID, "the supply air is less than 1 K colder than the room.", "Lower supply_temperature.")
    heat = v["air_density"] * 1.01 / 3600.0  # kWh-based: kW per m³/h and K
    largest = v["sensible_load"] / (heat * difference)
    fresh = v["fresh_flow"] / v["fresh_share"]
    smallest = max(v["minimum_share"] * largest, fresh)
    if smallest <= 0.0:
        raise scope_error(CALC_ID, "the smallest flow is zero.", "Give minimum_share or fresh_flow.")
    if smallest > largest * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the fresh air needs more primary air than the cooling load.",
            "Supply this zone with a constant flow, or raise fresh_share.",
        )
    warm = v["winter_room_temperature"] + v["heating_load"] / (heat * smallest)
    if warm > 80.0:
        raise scope_error(CALC_ID, f"the warm air would reach {warm:.0f} °C.", "Raise the smallest flow.")
    if smallest > 0.8 * largest * (1.0 + 1e-9):
        ctx.warn("narrow_range", "The smallest flow is above 80 % of the largest: a constant flow is simpler.")
    if warm - v["winter_room_temperature"] > 8.0 + 1e-9:
        ctx.warn("warm_air", "The warm air is more than 8 K above the room and tends to stay under the ceiling.")
    out = {
        "maximum_flow": largest,
        "minimum_flow": smallest,
        "share": smallest / largest,
        "fresh_minimum": fresh,
        "overcooling": heat * smallest * difference,
    }
    if v["heating_load"] > 0.0:
        out["warm_temperature"] = warm
        out["reheat"] = heat * smallest * (warm - v["supply_temperature"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Variable air volume terminal: largest and smallest air flow, reheat",
        version="1.0.0",
        summary=(
            "Largest primary air of a VAV terminal from the sensible load of its zone, the smallest flow from its "
            "control range and the fresh air, the reheat at the smallest flow and the temperature of the warm "
            "air."
        ),
        keywords=(
            "variable air volume",
            "VAV box",
            "minimum air flow",
            "terminal reheat",
            "turndown",
            "primary air",
            "变风量末端",
            "最小风量",
            "最大风量",
            "变风量再热",
            "VAV 末端",
        ),
        inputs=(
            Param(
                "sensible_load",
                "Highest sensible cooling load of the zone.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_temperature", "Temperature of the room.", unit="degC", symbol="t_n", hard_min=10.0, hard_max=40.0
            ),
            Param(
                "supply_temperature",
                "Temperature of the cold primary air.",
                unit="degC",
                symbol="t_s",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "minimum_share",
                "Smallest flow over the largest, for the control range of the terminal and the air pattern.",
                symbol="k_m",
                hard_min=0.0,
                hard_max=1.0,
                default=0.3,
                default_reason="lower value of 30 to 40 % in clause 5.11.4 of the technical measures",
            ),
            Param(
                "fresh_flow",
                "Fresh air that the zone needs.",
                unit="m**3/h",
                symbol="V_o",
                hard_min=0.0,
                default=0.0,
                default_reason="not checked",
            ),
            Param(
                "fresh_share",
                "Share of fresh air in the primary air when the flow is smallest.",
                symbol="Y",
                hard_min=0.01,
                hard_max=1.0,
                default=1.0,
                default_reason="all primary air counts as fresh air",
            ),
            Param(
                "heating_load",
                "Heat loss of the zone in winter that the terminal has to cover.",
                unit="kW",
                symbol="Q_h",
                hard_min=0.0,
                default=0.0,
                default_reason="no reheat for heat losses",
            ),
            Param(
                "winter_room_temperature",
                "Temperature of the room in winter.",
                unit="degC",
                symbol="t_w",
                hard_min=5.0,
                hard_max=35.0,
                default=20.0,
                default_reason="usual design value",
            ),
            AIR,
        ),
        outputs=(
            Output("maximum_flow", "Largest primary air.", "m**3/h", "V_max"),
            Output("minimum_flow", "Smallest primary air.", "m**3/h", "V_min"),
            Output("share", "Smallest over largest flow.", "1", "k"),
            Output("fresh_minimum", "Primary air that brings the needed fresh air.", "m**3/h", "V_f"),
            Output("overcooling", "Cooling that the smallest flow still gives.", "kW", "Q_min"),
            Output("reheat", "Heat of the reheat coil in winter.", "kW", "Q_r"),
            Output("warm_temperature", "Temperature of the warm supply air.", "degC", "t_h"),
        ),
        formulas=(
            "V_max = 3600·Q_s/(ρ·c_p·(t_n − t_s)), c_p = 1.01 kJ/(kg·K)",
            "V_f = V_o/Y",
            "V_min = max(k_m·V_max, V_f)",
            "k = V_min/V_max",
            "Q_min = ρ·c_p·V_min·(t_n − t_s)/3600",
            "t_h = t_w + 3600·Q_h/(ρ·c_p·V_min)",
            "Q_r = ρ·c_p·V_min·(t_h − t_s)/3600",
        ),
        assumptions=(
            "The terminal works independently of the pressure in the duct and sees air of constant temperature.",
            "In winter the primary air enters the reheat coil with the temperature of the cold supply air.",
        ),
        limitations=(
            "Do not enlarge the terminal by a margin: this narrows its control range.",
            (
                "The measured velocity at the inlet of the terminal must stay above the limit of its sensor at the "
                "smallest flow."
            ),
            (
                "Clause 5.11.4 of the technical measures advises warm air of at most 8 K above the room. Warmer air "
                "stays under the ceiling."
            ),
            "Terminals with fans mix in room air and need their own check.",
        ),
        sources=(MEASURES_WATER,),
        related=(
            "mechanical/N-5001",
            "mechanical/N-5008",
            "mechanical/N-6104",
        ),
        formula=_formula,
    )
)

"""mechanical/U-5009 — shortest dosing time allowed by the cooling."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, missing, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-5009"


def _formula(v, ctx):
    released = v["dosed"] * -v["reaction_enthalpy"]
    if released <= 0.0:
        raise scope_error(CALC_ID, "no heat is released.", "Give a negative heat of reaction.")
    feed = (v["dosed_mass"], v["feed_specific_heat"], v["feed_temperature"])
    if any(x is None for x in feed) and any(x is not None for x in feed):
        raise missing(CALC_ID, "the feed needs its data.", "Give dosed_mass, feed_specific_heat and feed_temperature.")
    t = v["temperature"]
    taken = 0.0 if feed[0] is None else feed[0] * feed[1] * (t - feed[2]) / 1000.0
    total = released - taken
    if t <= v["coolant_temperature"] or v["reserve"] >= 1.0:
        raise scope_error(CALC_ID, "there is no cooling capacity.", "Give a colder coolant and a reserve below 1.")
    if total <= 0.0:
        raise scope_error(CALC_ID, "the cold feed takes up all the heat.", "The cooling does not limit the dosing.")
    end_area = v["area_start"] if v["area_end"] is None else v["area_end"]
    if end_area < v["area_start"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the area cannot shrink.", hint="Check area_end.")
    first, last = (
        (1.0 - v["reserve"]) * v["heat_transfer"] * a * (t - v["coolant_temperature"]) / 1000.0
        for a in (v["area_start"], end_area)
    )
    growth = last / first - 1.0
    constant = total / (3.6 * first)
    return {
        "time_constant": constant,
        "time_growing": constant * (math.log1p(growth) / growth if growth > 1e-9 else 1.0),
        "dosing_rate": v["dosed"] / constant,
        "cooling_start": first,
        "cooling_end": last,
        "heat_total": total,
        "heat_feed": taken,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shortest dosing time that the cooling allows",
        version="1.0.0",
        summary=(
            "Shortest time in which a reactant can be dosed into a semi-batch reactor if it reacts at once and "
            "the jacket must carry away the heat, with a cold feed and a jacket area that grows with the filling."
        ),
        keywords=(
            "minimum dosing time",
            "feed rate limited by cooling",
            "semi-batch cooling capacity",
            "dosing controlled reaction",
            "addition time exothermic",
            "最短加料时间",
            "滴加时间",
            "冷却能力",
            "半间歇反应",
            "滴加速度",
        ),
        inputs=(
            Param(
                "reaction_enthalpy",
                "Heat of reaction per mole of the dosed reactant: negative, because heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-10000.0,
                hard_max=0.0,
            ),
            positive("dosed", "Amount of the dosed reactant.", "kmol", "n_D"),
            positive("dosed_mass", "Mass of the feed, for the heat it takes up.", "kg", "m_f", required=False),
            positive("feed_specific_heat", "Specific heat capacity of the feed.", "kJ/(kg*K)", "c_f", required=False),
            temperature("feed_temperature", "Temperature of the feed.", "t_f", required=False),
            temperature("temperature", "Temperature of the reactor.", "t"),
            temperature("coolant_temperature", "Lowest mean temperature of the coolant.", "t_c"),
            positive("heat_transfer", "Overall heat transfer coefficient.", "W/(m**2*K)", "U"),
            positive("area_start", "Wetted heat transfer area at the start of the dosing.", "m**2", "A_1"),
            positive(
                "area_end",
                "Wetted heat transfer area at the end of the dosing; without it the area at the start.",
                "m**2",
                "A_2",
                required=False,
            ),
            fraction(
                "reserve",
                "Share of the cooling capacity that is kept in reserve.",
                "f_r",
                required=False,
                default=0.0,
                default_reason="full use of the cooling",
            ),
        ),
        outputs=(
            Output("time_constant", "Shortest time with a constant dosing rate.", "h", "θ_c"),
            Output("time_growing", "Shortest time if the rate follows the growing area.", "h", "θ_g"),
            Output("dosing_rate", "Highest dosing rate at the start.", "kmol/h", "F_D"),
            Output("cooling_start", "Cooling capacity at the start, less the reserve.", "kW", "Q_1"),
            Output("cooling_end", "Cooling capacity at the end, less the reserve.", "kW", "Q_2"),
            Output("heat_total", "Heat to be removed during the dosing.", "MJ", "H_t"),
            Output("heat_feed", "Heat taken up by the feed.", "MJ", "H_f"),
        ),
        formulas=(
            "H_t = n_D·(−ΔH) − H_f, H_f = m_f·c_f·(t − t_f)/1000",
            "Q_i = (1 − f_r)·U·A_i·(t − t_c)/1000",
            "θ_c = H_t/(3.6·Q_1), F_D = n_D/θ_c",
            "θ_g = H_t·ln(Q_2/Q_1)/[3.6·(Q_2 − Q_1)]",
        ),
        assumptions=(
            ("The reaction is much faster than the dosing, so that heat is released as fast as the reactant is added."),
            (
                "The area grows in a straight line with the dosed amount, and the heat transfer coefficient stays the "
                "same."
            ),
        ),
        limitations=(
            (
                "If the reaction is slow, the reactant piles up and the heat comes later: check with "
                "mechanical/U-3101 and mechanical/U-1106."
            ),
            "Mixing must be able to spread the feed.",
        ),
        sources=(
            own(
                "Heat balance during dosing",
                "The heat of the dosed reactant is set equal to the capacity of the jacket; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-3101",
            "mechanical/U-1106",
            "mechanical/U-5001",
            "mechanical/U-5012",
        ),
        formula=_formula,
    )
)

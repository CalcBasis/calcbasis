"""mechanical/U-5001 — heat released and cooling needed."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, missing, nonnegative, one_of, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-5001"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("reacted", "rate")) == "rate":
        if v["volume"] is None:
            raise missing(CALC_ID, "the rate needs the volume.", "Give volume.")
        moles = 60.0 * v["rate"] * v["volume"]
    else:
        moles = v["reacted"]
    released = -moles * v["reaction_enthalpy"] / 3.6
    t = v["temperature"]
    feed = 0.0
    if v["feed_mass_flow"] > 0.0:
        if v["feed_specific_heat"] is None or v["feed_temperature"] is None:
            raise missing(CALC_ID, "the feed needs its data.", "Give feed_specific_heat and feed_temperature.")
        feed = v["feed_mass_flow"] * v["feed_specific_heat"] * (t - v["feed_temperature"]) / 3600.0
    duty = released - feed + v["stirrer_power"] - v["heat_loss"]
    out = {"heat_released": released, "heat_feed": feed, "heat_removal": duty}
    if v["volume"] is not None:
        out["specific_release"] = released / v["volume"]
    if v["area"] is not None or v["coolant_temperature"] is not None:
        if v["heat_transfer"] is None:
            raise missing(CALC_ID, "the heat transfer coefficient is missing.", "Give heat_transfer.")
    if v["area"] is not None:
        out["coolant_needed"] = t - 1000.0 * duty / (v["heat_transfer"] * v["area"])
        if out["coolant_needed"] <= -ZERO:
            raise scope_error(CALC_ID, "no coolant is cold enough for this area.", "Give more area.")
    if v["coolant_temperature"] is not None:
        gap = t - v["coolant_temperature"]
        if duty * gap <= 0.0:
            raise scope_error(
                CALC_ID, "the coolant is on the wrong side of the reactor temperature.", "Check coolant_temperature."
            )
        out["area_needed"] = 1000.0 * duty / (v["heat_transfer"] * gap)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat released in a reactor and the cooling it needs",
        version="1.0.0",
        summary=(
            "Heat flow from the reaction rate or the converted flow, less the heat taken up by a cold feed, plus "
            "stirring and losses, with the cooling area or the coolant temperature that carries it away."
        ),
        keywords=(
            "heat of reaction flow",
            "reactor cooling duty",
            "jacket cooling area",
            "required coolant temperature",
            "heat balance stirred reactor",
            "specific heat release W per litre",
            "反应放热速率",
            "移热量",
            "夹套换热面积",
            "冷却水温度",
            "反应釜热量衡算",
        ),
        inputs=(
            Param(
                "reaction_enthalpy",
                "Heat of reaction per mole of the key reactant: negative if heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-10000.0,
                hard_max=10000.0,
            ),
            positive(
                "reacted",
                "Key reactant that reacts per time. Give this, or the rate with the volume.",
                "kmol/h",
                "F_r",
                required=False,
            ),
            positive("rate", "Reaction rate of the key reactant.", "mol/(L*min)", "r_A", required=False),
            positive("volume", "Volume of the reacting mixture; needed with the rate.", "m**3", "V", required=False),
            temperature("temperature", "Temperature of the reactor.", "t"),
            nonnegative(
                "feed_mass_flow",
                "Feed that has to be heated up or cooled down to the temperature of the reactor.",
                "kg/h",
                "m_f",
                required=False,
                default=0.0,
                default_reason="no feed",
            ),
            positive("feed_specific_heat", "Specific heat capacity of the feed.", "kJ/(kg*K)", "c_f", required=False),
            temperature("feed_temperature", "Temperature of the feed.", "t_0", required=False),
            nonnegative(
                "stirrer_power",
                "Power of the stirrer that ends as heat.",
                "kW",
                "P_s",
                required=False,
                default=0.0,
                default_reason="left out",
            ),
            nonnegative(
                "heat_loss",
                "Heat lost to the surroundings.",
                "kW",
                "Q_l",
                required=False,
                default=0.0,
                default_reason="on the safe side for cooling",
            ),
            positive("heat_transfer", "Overall heat transfer coefficient.", "W/(m**2*K)", "U", required=False),
            positive("area", "Heat transfer area, for the temperature of the coolant.", "m**2", "A_h", required=False),
            temperature("coolant_temperature", "Mean temperature of the coolant, for the area.", "t_c", required=False),
        ),
        outputs=(
            Output("heat_released", "Heat released by the reaction.", "kW", "Q_r"),
            Output("heat_feed", "Heat taken up by the feed.", "kW", "Q_f"),
            Output("heat_removal", "Heat that has to be removed; negative if heating is needed.", "kW", "Q"),
            Output("specific_release", "Heat released per volume.", "W/L", "q_V"),
            Output("area_needed", "Heat transfer area for the given coolant.", "m**2", "A_n"),
            Output("coolant_needed", "Coolant temperature for the given area.", "degC", "t_n"),
        ),
        formulas=(
            "Q_r = −F_r·ΔH/3.6, F_r = 0.06·r_A·V·1000 with r_A in mol/(L·min)",
            "Q_f = m_f·c_f·(t − t_0)/3600",
            "Q = Q_r − Q_f + P_s − Q_l",
            "A_n = 1000·Q/[U·(t − t_c)], t_n = t − 1000·Q/(U·A_h)",
        ),
        assumptions=("Steady state, or a batch at constant temperature, with an ideally mixed content.",),
        limitations=(
            "For a batch take the highest rate, not the mean.",
            "The area that really touches the liquid counts; it grows with the filling.",
        ),
        sources=(
            own(
                "Heat balance of a stirred reactor",
                "Heat of the reaction, of the feed, of the stirrer and of the surroundings; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1102",
            "mechanical/U-5003",
            "mechanical/U-5009",
            "mechanical/U-5011",
        ),
        formula=_formula,
    )
)

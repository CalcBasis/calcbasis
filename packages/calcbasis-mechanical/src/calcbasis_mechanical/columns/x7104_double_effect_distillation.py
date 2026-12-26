"""mechanical/X-7104 — two columns that share their heat."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7104"


EFFECTS = own(
    "Heat balance of two columns in series for heat",
    "Condenser duty of one equal to the reboiler duty of the other; pressure after Clausius and Clapeyron.",
)


def _formula(v, ctx):
    low, spread = v["low_condenser"], v["low_reboiler"] - v["low_condenser"]
    if spread <= 0.0:
        raise value_error(CALC_ID, "the reboiler must be hotter than the condenser.", "Check the temperatures.")
    share = v["reboiler_duty"] / (v["reboiler_duty"] + v["condenser_duty"])
    single = v["feed"] * v["reboiler_duty"] / 3.6
    heat = share * v["duty_ratio"] * single
    hot = v["low_reboiler"] + v["temperature_difference"]
    rise = 1000.0 * v["heat_of_vaporization"] / R_GAS * (1.0 / (low + ZERO) - 1.0 / (hot + ZERO))
    if rise > math.log(100.0):
        raise scope_error(CALC_ID, "the pressure would be more than a hundred times higher.", "Not a case for this.")
    out = {
        "hot_feed_share": share,
        "heat": heat,
        "single_heat": single,
        "saving": 1.0 - heat / single,
        "hot_condenser": hot,
        "high_pressure": v["low_pressure"] * math.exp(rise),
        "hot_reboiler": hot + spread,
    }
    if v["steam_temperature"] is not None:
        out["steam_difference"] = v["steam_temperature"] - hot - spread
        if out["steam_difference"] < 5.0:
            ctx.warn("steam", "The steam is hardly hotter than the hot reboiler: lower both pressures.")
    if heat >= single:
        ctx.warn("no_saving", "The hot column needs so much heat that nothing is saved.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double-effect distillation: split of the feed, pressure and steam saved",
        version="1.0.0",
        summary=(
            "Two columns for the same separation at different pressures, where the vapour of the one heats the "
            "other: feed to each, heat saved, and the pressure and temperature that the hot column needs."
        ),
        keywords=(
            "double effect distillation",
            "multi-effect distillation column",
            "heat integrated columns",
            "pressure staging columns",
            "双效精馏",
            "多效精馏",
            "热集成 精馏塔",
            "高低压塔",
            "精馏 节能 压力安排",
        ),
        inputs=(
            positive("feed", "Feed of both columns together.", "kmol/h", "F"),
            positive(
                "reboiler_duty", "Heat to the reboiler per kmol of feed, column at low pressure.", "MJ/kmol", "q_R"
            ),
            positive(
                "condenser_duty", "Heat from the condenser per kmol of feed, column at high pressure.", "MJ/kmol", "q_C"
            ),
            positive(
                "duty_ratio",
                "Reboiler heat per kmol of feed at high over that at low pressure.",
                "1",
                "r_q",
                default=1.1,
                default_reason="separation is harder at high pressure, estimated",
                hard_max=10.0,
            ),
            temperature("low_condenser", "Temperature of the condenser at low pressure.", "t_C1"),
            temperature("low_reboiler", "Temperature of the reboiler at low pressure.", "t_R1"),
            positive("low_pressure", "Absolute pressure at the top of the column at low pressure.", "kPa", "P_1"),
            positive(
                "temperature_difference",
                "Temperature difference in the exchanger between the columns.",
                "K",
                "Δt_m",
                default=10.0,
                default_reason="a value to start with",
            ),
            positive("heat_of_vaporization", "Heat of vaporization of the distillate.", "kJ/mol", "h_v"),
            temperature("steam_temperature", "Temperature of the heating steam.", "t_S", required=False),
        ),
        outputs=(
            Output("hot_feed_share", "Part of the feed that goes to the column at high pressure.", "1", "s_H"),
            Output("heat", "Heat to both columns with the exchange.", "kW", "Q"),
            Output("single_heat", "Heat for one column at low pressure.", "kW", "Q_1"),
            Output("saving", "Part of the heat that is saved.", "1", "r_Q"),
            Output("hot_condenser", "Condensing temperature needed at high pressure.", "degC", "t_C2"),
            Output("high_pressure", "Absolute pressure needed at the top of that column.", "kPa", "P_2"),
            Output("hot_reboiler", "Temperature of its reboiler, with the spread of the other column.", "degC", "t_R2"),
            Output("steam_difference", "Temperature difference left for the steam.", "K", "Δt_S"),
        ),
        formulas=(
            "s_H·q_C = (1 − s_H)·q_R",
            "Q = s_H·F·r_q·q_R, Q_1 = F·q_R",
            "r_Q = 1 − Q/Q_1",
            "t_C2 = t_R1 + Δt_m",
            "ln(P_2/P_1) = h_v/R·(1/T_C1 − 1/T_C2)",
            "t_R2 = t_C2 + (t_R1 − t_C1), Δt_S = t_S − t_R2",
        ),
        assumptions=(
            "All heat of the hot condenser goes into the cold reboiler, without loss.",
            (
                "Straight vapour pressure curve of the distillate over 1/T; the same spread between top and bottom in "
                "both columns."
            ),
        ),
        limitations=(
            "The bottoms may not stand the higher temperature.",
            (
                "A wide boiling range makes the pressure climb fast: then an intermediate reboiler or a heat pump is "
                "better."
            ),
            "Both columns must run together: plan start-up and part load.",
        ),
        sources=(EFFECTS,),
        related=(
            "mechanical/X-7001",
            "mechanical/X-7103",
            "mechanical/X-7106",
        ),
        formula=_formula,
    )
)

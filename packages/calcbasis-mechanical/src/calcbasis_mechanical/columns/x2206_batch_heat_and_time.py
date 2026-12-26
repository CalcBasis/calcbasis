"""mechanical/X-2206 — heat and time of a batch distillation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, own, positive, temperature, value_error

CALC_ID = "mechanical/X-2206"


HEAT = own(
    "Heat balance of a batch still", "Sum of the heat of the charge, the vessel and the vapour over a constant duty."
)


def _formula(v, ctx):
    rise = v["boiling_temperature"] - v["start_temperature"]
    if rise < 0.0:
        raise value_error(CALC_ID, "the charge is hotter than its boiling point.", "Exchange the temperatures.")
    warming = (v["charge"] * v["heat_capacity"] + v["vessel_heat"]) * rise / 1000.0
    boiling = v["vapor"] * v["heat_of_vaporization"]
    useful = 1.0 - v["loss_share"]
    if one_of(CALC_ID, v, "heating_duty", "vapor_rate") == "heating_duty":
        duty = v["heating_duty"]
    else:
        duty = v["vapor_rate"] * v["heat_of_vaporization"] / 3.6 / useful
    per_hour = 3.6 * duty * useful
    first, second = warming / per_hour, boiling / per_hour
    cycle = first + second + v["idle_time"]
    out = {
        "warming_heat": warming,
        "vapor_heat": boiling,
        "total_heat": (warming + boiling) / useful,
        "duty": duty,
        "warming_time": first,
        "distilling_time": second,
        "cycle_time": cycle,
        "batches_per_day": 24.0 / cycle,
        "share_distilling": second / cycle,
    }
    if v["distillate"] is not None:
        if v["distillate"] > min(v["charge"], v["vapor"]):
            raise value_error(CALC_ID, "the distillate is more than the charge or the vapour.", "Check the amounts.")
        out["daily_distillate"] = 24.0 / cycle * v["distillate"]
    if second < 0.5 * cycle:
        ctx.warn("idle_column", "Less than half of the cycle makes distillate: a larger charge would pay.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat, steam and cycle time of a batch distillation",
        version="1.0.0",
        summary=(
            "Heat to warm up a charge and to raise its vapour, the time that takes with a given heating duty or "
            "vapour rate, and the batches and the distillate per day with filling and emptying."
        ),
        keywords=(
            "batch distillation time",
            "batch cycle time",
            "heating up time still",
            "batch still heat duty",
            "batches per day",
            "campaign capacity batch column",
            "间歇精馏时间",
            "间歇精馏热负荷",
            "升温时间",
            "批次周期",
            "每天批数",
            "蒸馏釜加热量",
        ),
        inputs=(
            positive("charge", "Charge.", "kmol", "W_0"),
            positive("heat_capacity", "Molar heat capacity of the charge.", "J/(mol*K)", "c_L"),
            temperature("start_temperature", "Temperature of the charge when the heating starts.", "t_0"),
            temperature("boiling_temperature", "Temperature at which it boils.", "t_b"),
            positive(
                "vapor",
                "Vapour to be raised over the whole batch, from mechanical/X-2204 or mechanical/X-2205.",
                "kmol",
                "V_t",
            ),
            positive("heat_of_vaporization", "Molar heat of vaporization.", "kJ/mol", "H_v"),
            positive("heating_duty", "Heating duty, the same over the whole batch.", "kW", "Q_h", required=False),
            positive(
                "vapor_rate",
                "Vapour rate that the column allows; the heating follows it.",
                "kmol/h",
                "V_b",
                required=False,
            ),
            Param(
                "vessel_heat",
                "Heat that vessel and packing take up per kelvin.",
                unit="kJ/K",
                symbol="C_V",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "loss_share",
                "Share of the duty that is lost to the surroundings.",
                unit="1",
                symbol="f_l",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "idle_time",
                "Time for filling, emptying, cleaning and running at total reflux.",
                unit="h",
                symbol="τ_i",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            positive("distillate", "Distillate of a batch.", "kmol", "D", required=False),
        ),
        outputs=(
            Output("warming_heat", "Heat to reach the boiling point.", "MJ", "Q_1"),
            Output("vapor_heat", "Heat for the vapour.", "MJ", "Q_2"),
            Output("total_heat", "Heat supplied with the losses.", "MJ", "Q_t"),
            Output("duty", "Heating duty.", "kW", "Q_u"),
            Output("warming_time", "Time to reach the boiling point.", "h", "τ_1"),
            Output("distilling_time", "Time of the distillation.", "h", "τ_2"),
            Output("cycle_time", "Time from one batch to the next.", "h", "τ_c"),
            Output("batches_per_day", "Batches in 24 hours.", "1/day", "n_d"),
            Output("daily_distillate", "Distillate in 24 hours.", "kmol/day", "D_d"),
            Output("share_distilling", "Share of the cycle in which distillate is made.", "1", "s_d"),
        ),
        formulas=(
            "Q_1 = (W_0·c_L + C_V)·(t_b − t_0)",
            "Q_2 = V_t·H_v",
            "Q_t = (Q_1 + Q_2)/(1 − f_l)",
            "with a vapour rate: Q_u = V_b·H_v/(1 − f_l), else Q_u = Q_h",
            "τ_1 = Q_1/[(1 − f_l)·Q_u], τ_2 = Q_2/[(1 − f_l)·Q_u]",
            "τ_c = τ_1 + τ_2 + τ_i, n_d = 24 h/τ_c, D_d = n_d·D",
            "s_d = τ_2/τ_c",
        ),
        assumptions=(
            "The same duty heats and distils; heat capacity and heat of vaporization are means over the batch.",
            (
                "The boiling point rises while the light component leaves; that heat is part of the mean heat of "
                "vaporization only if it was put there."
            ),
        ),
        limitations=(
            "A jacket gives less heat when the level falls below it: check the duty at the end of the batch.",
            (
                "With a jacket at a constant steam temperature the duty falls as the still gets hotter; take the duty "
                "near the end."
            ),
        ),
        sources=(HEAT,),
        related=(
            "mechanical/X-2204",
            "mechanical/X-2205",
            "mechanical/X-2201",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)

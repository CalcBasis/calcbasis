"""mechanical/X-7006 — heat balance of a whole column with feed preheating."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7006"


ENVELOPE = own(
    "Heat balance around column, condenser and reboiler", "What goes in with feed and steam leaves somewhere."
)


def _formula(v, ctx):
    feed, d = v["feed"], v["distillate"]
    w = feed - d
    if w <= 0.0:
        raise value_error(CALC_ID, "the distillate must be less than the feed.", "Check the flows.")
    if v["bottom_temperature"] <= v["top_temperature"]:
        raise value_error(CALC_ID, "the bottoms must be hotter than the distillate.", "Exchange the temperatures.")
    cold, useful = v["feed_temperature"], 1.0 - v["loss_share"]
    condenser = (v["reflux_ratio"] + 1.0) * d * v["top_heat"] / 3.6
    flow = w * v["bottoms_heat_capacity"] / 3600.0
    products = d * v["distillate_heat_capacity"] / 3600.0 * (v["top_temperature"] - cold)
    products += flow * (v["bottom_temperature"] - cold)
    plain = (condenser + products) / useful
    if plain <= 0.0:
        raise scope_error(CALC_ID, "the feed brings more heat than the column needs.", "Check temperatures and flows.")
    recovered, outlet = 0.0, v["bottoms_outlet"]
    if outlet is not None:
        if not cold < outlet <= v["bottom_temperature"]:
            raise value_error(
                CALC_ID, "the bottoms leave the exchanger between feed and bottom temperature.", "Check bottoms_outlet."
            )
        recovered = flow * (v["bottom_temperature"] - outlet)
    heated = cold + recovered / (feed * v["feed_heat_capacity"] / 3600.0)
    if heated > v["bottom_temperature"]:
        raise scope_error(CALC_ID, "the feed would get hotter than the bottoms.", "Raise bottoms_outlet.")
    duty = plain - recovered / useful
    if duty <= 0.0:
        raise scope_error(CALC_ID, "the exchanger would replace the reboiler.", "Raise bottoms_outlet.")
    if outlet is not None and heated > v["top_temperature"]:
        ctx.warn("feed_boils", "The heated feed is hotter than the distillate boils: it may boil in the exchanger.")
    difference = d * v["distillate_heat_capacity"] + w * v["bottoms_heat_capacity"] - feed * v["feed_heat_capacity"]
    if abs(difference) > 0.1 * feed * v["feed_heat_capacity"]:
        ctx.warn("heat_capacities", "The heat capacities of feed and products differ by more than 10 %: check them.")
    return {
        "condenser_duty": condenser,
        "plain_duty": plain,
        "reboiler_duty": duty,
        "recovered": recovered,
        "saving": 1.0 - duty / plain,
        "heated_feed": heated,
        "bottoms": w,
        "duty_per_distillate": 3.6 * duty / d,
        "feed_share": products / useful / plain,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat balance of a whole column with a feed heated by the bottoms",
        version="1.0.0",
        summary=(
            "Reboiler duty of a column from the condenser duty and the heat that feed, distillate and bottoms "
            "bring and take, and what an exchanger between bottoms and feed saves."
        ),
        keywords=(
            "column energy balance",
            "feed preheater bottoms exchanger",
            "reboiler duty overall heat balance",
            "feed effluent exchanger column",
            "heat recovery from bottoms",
            "distillation heat balance",
            "全塔热量衡算",
            "塔釜液预热进料",
            "进料预热",
            "再沸器热负荷 全塔",
            "热量回收 精馏",
            "进料换热器",
        ),
        inputs=(
            positive("feed", "Feed.", "kmol/h", "F"),
            positive("distillate", "Distillate.", "kmol/h", "D"),
            positive("reflux_ratio", "Reflux ratio.", "1", "R", hard_max=10000.0),
            positive("top_heat", "Molar heat of vaporization at the top.", "kJ/mol", "H_D"),
            temperature("feed_temperature", "Temperature of the feed before any exchanger.", "t_F"),
            temperature("top_temperature", "Boiling point of the distillate, at which it leaves the condenser.", "t_D"),
            temperature("bottom_temperature", "Temperature of the bottoms in the column.", "t_W"),
            positive("feed_heat_capacity", "Molar heat capacity of the liquid feed.", "J/(mol*K)", "c_F"),
            positive("distillate_heat_capacity", "Molar heat capacity of the distillate.", "J/(mol*K)", "c_D"),
            positive("bottoms_heat_capacity", "Molar heat capacity of the bottoms.", "J/(mol*K)", "c_W"),
            temperature(
                "bottoms_outlet", "Temperature of the bottoms behind an exchanger with the feed.", "t_X", required=False
            ),
            Param(
                "loss_share",
                "Heat lost to the surroundings over the reboiler duty.",
                unit="1",
                symbol="f_l",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("condenser_duty", "Condenser duty.", "kW", "Q_C"),
            Output("plain_duty", "Reboiler duty without an exchanger.", "kW", "Q_0"),
            Output("reboiler_duty", "Reboiler duty.", "kW", "Q_R"),
            Output("recovered", "Heat from the bottoms to the feed.", "kW", "Q_X"),
            Output("saving", "Share of the reboiler duty that the exchanger saves.", "1", "s_X"),
            Output("heated_feed", "Temperature of the feed behind the exchanger.", "degC", "t_P"),
            Output("bottoms", "Bottoms.", "kmol/h", "W"),
            Output("duty_per_distillate", "Reboiler duty per mole of distillate.", "kJ/mol", "q_D"),
            Output("feed_share", "Heat to bring the feed to the products over the duty without exchanger.", "1", "s_F"),
        ),
        formulas=(
            "W = F − D, Q_C = (R + 1)·D·H_D",
            "Q_0·(1 − f_l) = Q_C + D·c_D·(t_D − t_F) + W·c_W·(t_W − t_F)",
            "the feed is the level of zero heat; with the exchanger Q_X = W·c_W·(t_W − t_X)",
            "Q_R = Q_0 − Q_X/(1 − f_l)",
            "t_P = t_F + Q_X/(F·c_F)",
            "s_X = 1 − Q_R/Q_0, q_D = Q_R/D, s_F = [D·c_D·(t_D − t_F) + W·c_W·(t_W − t_F)]/[(1 − f_l)·Q_0]",
        ),
        assumptions=(
            (
                "Total condenser without subcooling; liquid feed that stays liquid in the exchanger; heats of mixing "
                "left out."
            ),
            "The reflux ratio stays the same with a hotter feed.",
        ),
        limitations=(
            (
                "A hotter feed needs a little more reflux for the same number of stages, so that not all of the "
                "recovered heat is saved: check with mechanical/X-1410 and mechanical/S-4012."
            ),
            "The heat capacities of feed and products should agree: D·c_D + W·c_W close to F·c_F.",
        ),
        sources=(ENVELOPE,),
        related=(
            "mechanical/X-7001",
            "mechanical/X-1410",
            "mechanical/X-2001",
            "mechanical/X-7103",
        ),
        formula=_formula,
    )
)

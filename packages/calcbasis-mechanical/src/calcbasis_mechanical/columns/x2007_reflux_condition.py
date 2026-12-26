"""mechanical/X-2007 — partial condenser and subcooled reflux."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, temperature, value_error
from ._stages import liquid

CALC_ID = "mechanical/X-2007"


TOP = own(
    "Heat and material balance of the top stage and the condenser",
    "The heat that the cold reflux takes up condenses the same heat of vapour. Balances with constant molar heats.",
)


def _formula(v, ctx):
    r, cooling = v["reflux_ratio"], v["boiling_temperature"] - v["reflux_temperature"]
    if cooling < 0.0:
        raise value_error(CALC_ID, "the reflux is hotter than its boiling point.", "Take the bubble point or less.")
    sensible, partial = v["heat_capacity"] * cooling / 1000.0, v["condenser"] == "partial"
    extra = sensible / v["heat_of_vaporization"]
    inside = r * (1.0 + extra)
    duty = (r if partial else r + 1.0) * (v["heat_of_vaporization"] + sensible)
    out = {
        "internal_reflux": inside,
        "extra_reflux": extra,
        "line_slope": inside / (inside + 1.0),
        "specific_duty": duty,
    }
    top, a = v["top_fraction"], v["relative_volatility"]
    if top is not None and (not partial or a is not None):
        reflux = liquid(a, top) if partial else top
        out["reflux_fraction"] = reflux
        out["top_vapor_fraction"] = (r * reflux + top) / (r + 1.0)
    if v["distillate"] is not None:
        out["duty"] = duty * v["distillate"] / 3.6
        out["top_vapor"] = (r + 1.0) * v["distillate"]
        out["internal_vapor"] = (inside + 1.0) * v["distillate"]
    if extra > 0.3:
        ctx.warn("cold_reflux", "More than 30 % additional liquid on the top stage: check its capacity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Partial condenser and subcooled reflux: reflux ratio inside the column",
        version="1.0.0",
        summary=(
            "What a reflux colder than its boiling point or a partial condenser does to a column: the liquid that "
            "really runs down, the vapour at the top, the condenser duty and the composition of reflux and top "
            "vapour."
        ),
        keywords=(
            "subcooled reflux",
            "internal reflux ratio",
            "partial condenser",
            "dephlegmator",
            "cold reflux",
            "external reflux ratio",
            "过冷回流",
            "内回流比",
            "部分冷凝器",
            "分凝器",
            "冷回流",
            "外回流比",
        ),
        inputs=(
            Param(
                "condenser",
                "Kind of condenser: total gives a liquid distillate, partial a vapour one.",
                kind="choice",
                choices=("total", "partial"),
            ),
            positive(
                "reflux_ratio",
                "Reflux that is pumped back over the distillate, both in moles.",
                "1",
                "R",
                hard_max=10000.0,
            ),
            temperature("boiling_temperature", "Boiling point of the reflux at the pressure of the top.", "t_b"),
            temperature("reflux_temperature", "Temperature of the reflux.", "t_R"),
            positive("heat_capacity", "Molar heat capacity of the reflux.", "J/(mol*K)", "c_R"),
            positive("heat_of_vaporization", "Molar heat of vaporization at the top.", "kJ/mol", "H_v"),
            inner_fraction(
                "top_fraction", "Mole fraction of the light component in the distillate.", "x_D", required=False
            ),
            Param(
                "relative_volatility",
                "Relative volatility at the top, for a partial condenser.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
            positive("distillate", "Distillate.", "kmol/h", "D", required=False),
        ),
        outputs=(
            Output("internal_reflux", "Liquid below the top stage over the distillate.", "1", "R_i"),
            Output("extra_reflux", "Share by which the liquid grows on the top stage.", "1", "e_R"),
            Output("line_slope", "Slope of the operating line below the top stage.", "1", "s_R"),
            Output("specific_duty", "Condenser duty per mole of distillate.", "kJ/mol", "Q_s"),
            Output("duty", "Condenser duty.", "kW", "Q_c"),
            Output("top_vapor", "Vapour from the top stage to the condenser.", "kmol/h", "V_1"),
            Output("internal_vapor", "Vapour below the top stage.", "kmol/h", "V_2"),
            Output("reflux_fraction", "Mole fraction of the light component in the reflux.", "1", "x_R"),
            Output("top_vapor_fraction", "The same in the vapour to the condenser.", "1", "y_1"),
        ),
        formulas=(
            "e_R = c_R·(t_b − t_R)/H_v",
            "R_i = R·(1 + e_R), s_R = R_i/(R_i + 1)",
            "total: Q_s = (R + 1)·[H_v + c_R·(t_b − t_R)]",
            "partial: Q_s = R·[H_v + c_R·(t_b − t_R)]",
            "partial: x_R = x_D/[α − (α − 1)·x_D], total: x_R = x_D",
            "y_1 = (R·x_R + x_D)/(R + 1)",
            "V_1 = (R + 1)·D, V_2 = (R_i + 1)·D",
        ),
        assumptions=(
            "The cold reflux is heated to its boiling point on the top stage by vapour that condenses there.",
            "With a total condenser distillate and reflux leave at the same temperature.",
            (
                "In a partial condenser the liquid and the vapour that leave are in equilibrium, so that it works as "
                "one more ideal stage."
            ),
        ),
        limitations=(
            (
                "A dephlegmator with countercurrent flow separates better than one stage; a condenser that takes all "
                "the vapour down in parallel flow does not reach more."
            ),
            "The sensible heat of the vapour in a partial condenser is left out.",
        ),
        sources=(TOP,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-2004",
            "mechanical/X-7001",
            "mechanical/X-7002",
        ),
        formula=_formula,
    )
)

"""mechanical/X-2013 — cheapest reflux ratio."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error
from ._moebius import stages_between
from ._stages import minimum_reflux

CALC_ID = "mechanical/X-2013"


OPTIMUM = own(
    "Least sum of two costs",
    "Stages in closed form over the reflux, both costs as functions of the vapour flow, least sum by search.",
)


def _formula(v, ctx):
    a, q = v["relative_volatility"], v["feed_quality"]
    feed, top, bottom = v["feed_fraction"], v["distillate_fraction"], v["bottoms_fraction"]
    if not bottom < feed < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    least = minimum_reflux(CALC_ID, a, feed, top, q)

    def stages(r):
        x = (feed * (r + 1.0) - (1.0 - q) * top) / (r + q)
        y = (r * x + top) / (r + 1.0)
        if not bottom < x < top:
            raise scope_error(CALC_ID, "the operating lines do not cross between the products.", "Check the feed.")
        slope = (y - bottom) / (x - bottom)
        upper = stages_between(CALC_ID, a, r / (r + 1.0), top / (r + 1.0), top, x)
        return upper + stages_between(CALC_ID, a, slope, bottom * (1.0 - slope), x, bottom)

    def costs(r):
        flow = v["distillate"] * (r + 1.0)
        tower = v["stage_cost"] * stages(r) * (flow / v["reference_vapor"]) ** v["size_exponent"]
        return tower, v["vapor_cost"] * flow * v["hours"]

    def reflux(t):
        return least + (least + 1.0) * math.exp(t)

    low, high = math.log(1e-6), math.log(1e3)
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(100):
        left, right = high - golden * (high - low), low + golden * (high - low)
        if sum(costs(reflux(left))) <= sum(costs(reflux(right))):
            high = right
        else:
            low = left
    best = reflux(0.5 * (low + high))
    if not 2e-6 < (best - least) / (least + 1.0) < 900.0:
        raise scope_error(CALC_ID, "one of the two costs is negligible.", "Check the units of both costs.")
    tower, heat = costs(best)
    out = {
        "minimum_reflux": least,
        "best_reflux": best,
        "best_factor": best / least,
        "stages": stages(best),
        "vapor_flow": v["distillate"] * (best + 1.0),
        "stage_costs": tower,
        "vapor_costs": heat,
        "total_cost": tower + heat,
    }
    if v["reflux_ratio"] is not None:
        if v["reflux_ratio"] <= least * (1.0 + 1e-9):
            raise scope_error(CALC_ID, f"the reflux must be above the least one, {least:.4g}.", "Raise it.")
        out["compared_cost"] = sum(costs(v["reflux_ratio"]))
        out["extra_cost"] = out["compared_cost"] / (tower + heat) - 1.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best reflux ratio: cost of trays against cost of heat",
        version="1.0.0",
        summary=(
            "Reflux ratio at which the yearly cost of the trays and the shell plus the cost of the heat is least, "
            "for a binary column with a constant relative volatility, and what a wrong reflux costs."
        ),
        keywords=(
            "optimum reflux ratio",
            "economic reflux ratio",
            "cost of stages versus energy",
            "cheapest column design",
            "最佳回流比",
            "适宜回流比",
            "经济回流比",
            "回流比 费用",
            "板数与能耗 折中",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light component, constant.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction("distillate_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottoms_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            Param(
                "feed_quality",
                "Liquid share of the feed: 1 for boiling liquid, 0 for saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("distillate", "Distillate.", "kmol/h", "D"),
            positive(
                "stage_cost",
                "Yearly cost of one ideal stage with its share of the shell, in any currency, at the reference vapour flow.",
                "1",
                "c_N",
            ),
            positive("reference_vapor", "Vapour flow for which this cost holds.", "kmol/h", "V_0"),
            Param(
                "size_exponent",
                "Exponent of the stage cost over the vapour flow.",
                symbol="n",
                default=0.5,
                default_reason="cost in proportion to the diameter",
                hard_min=0.0,
                hard_max=1.5,
            ),
            positive(
                "vapor_cost", "Cost of heating and cooling for one kmol of vapour, in the same currency.", "1", "c_V"
            ),
            positive(
                "hours",
                "Hours of operation per year.",
                "h",
                "t_a",
                default=8000.0,
                default_reason="continuous operation",
                hard_max=8784.0,
            ),
            positive("reflux_ratio", "Reflux ratio to compare.", "1", "R_1", required=False, hard_max=1e5),
        ),
        outputs=(
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("best_reflux", "Reflux ratio with the least cost.", "1", "R_b"),
            Output("best_factor", "Best over least reflux ratio.", "1", "f_R"),
            Output("stages", "Ideal stages at the best reflux, the reboiler included.", "1", "N"),
            Output("vapor_flow", "Vapour flow at the best reflux.", "kmol/h", "V"),
            Output("stage_costs", "Yearly cost of the stages.", "1", "C_N"),
            Output("vapor_costs", "Yearly cost of the vapour.", "1", "C_V"),
            Output("total_cost", "Yearly cost at the best reflux.", "1", "C"),
            Output("compared_cost", "Yearly cost at the compared reflux.", "1", "C_1"),
            Output("extra_cost", "Extra cost of the compared reflux over the least.", "1", "r_C"),
        ),
        formulas=(
            "N(R) from the closed form of mechanical/X-2003",
            "V = D·(R + 1)",
            "C_N = c_N·N·(V/V_0)^n",
            "C_V = c_V·V·t_a",
            "C = C_N + C_V, least at R = R_b",
            "f_R = R_b/R_m, r_C = C_1/C − 1",
        ),
        assumptions=(
            "Constant relative volatility and constant molar flows, feed on the best stage.",
            "Costs of exchangers count with the vapour, those of pumps and controls stay the same.",
        ),
        limitations=(
            "The curve is flat above the best point and steep below it: design a little above.",
            "For a vapour feed add the heat to evaporate it.",
            "Costs are yours to give; none are built in.",
        ),
        sources=(OPTIMUM,),
        related=(
            "mechanical/S-4011",
            "mechanical/X-2003",
            "mechanical/X-2010",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)

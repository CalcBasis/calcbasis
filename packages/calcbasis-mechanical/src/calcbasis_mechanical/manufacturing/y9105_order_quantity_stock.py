"""mechanical/Y-9105 — economic order quantity and safety stock."""

from __future__ import annotations

import math
from statistics import NormalDist

from calcbasis import Calculation, Output, Param, register

from ._common import LOT_SIZE, SAFETY_STOCK, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-9105"


def _formula(v, ctx):
    demand, lead = v["weekly_demand"], v["lead_time"]
    z = NormalDist().inv_cdf(v["service_level"] / 100.0)
    a, b = math.sqrt(lead) * v["demand_deviation"], v["lead_time_deviation"] * demand
    safety = z * (math.hypot(a, b) if v["relation"] == "independent" else a + b)
    out = {"safety_stock": safety, "z_score": z, "reorder_point": demand * lead + safety}
    if v["order_cost"] is None and v["holding_cost"] is None:
        reject_unused(CALC_ID, v, ("production_rate",), "a safety stock without order_cost")
        return out
    need(CALC_ID, v, ("order_cost", "holding_cost"), "an economic lot")
    if v["order_cost"] <= 0.0 or v["holding_cost"] <= 0.0:
        raise scope_error(CALC_ID, "without order and holding cost there is no best lot.", "Give both above zero.")
    rest = 1.0
    if v["production_rate"] is not None:
        rest = 1.0 - demand / v["production_rate"]
        if rest <= 0.0:
            raise scope_error(CALC_ID, "the production is not faster than the demand.", "The lot would never end.")
    year = 52.0 * demand
    lot = math.sqrt(2.0 * year * v["order_cost"] / (v["holding_cost"] * rest))
    stock = 0.5 * lot * rest + safety
    return out | {
        "order_quantity": lot,
        "orders_per_year": year / lot,
        "mean_stock": stock,
        "yearly_cost": year / lot * v["order_cost"] + stock * v["holding_cost"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Economic order quantity and safety stock",
        version="1.0.0",
        summary="Economic lot of purchased or made parts, safety stock for a service level with varying demand and lead time, reorder point and yearly cost.",
        keywords=(
            "EOQ",
            "economic order quantity",
            "safety stock",
            "reorder point",
            "service level",
            "经济订货批量",
            "安全库存",
            "再订货点",
            "服务水平",
            "经济批量",
        ),
        inputs=(
            Param("weekly_demand", "Mean demand per week.", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("order_cost", "Cost of one order or setup.", symbol="K_o", required=False, hard_min=0.0),
            Param("holding_cost", "Cost of keeping one piece for a year.", symbol="k_l", required=False, hard_min=0.0),
            Param(
                "production_rate",
                "Pieces made per week when the lot is made in house.",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("lead_time", "Whole lead time with review.", unit="week", symbol="t_L", hard_min=0.0),
            Param(
                "demand_deviation",
                "Standard deviation of the weekly demand.",
                symbol="σ_D",
                required=False,
                default=0.0,
                default_reason="even demand",
                hard_min=0.0,
            ),
            Param(
                "lead_time_deviation",
                "Standard deviation of the lead time.",
                unit="week",
                symbol="σ_L",
                required=False,
                default=0.0,
                default_reason="fixed lead time",
                hard_min=0.0,
            ),
            Param(
                "service_level",
                "Share of the cycles without a stockout.",
                unit="percent",
                symbol="P_s",
                required=False,
                default=95.0,
                default_reason="typical goals are 90 to 98 %",
                hard_max=99.999,
                hard_min=50.0,
            ),
            Param(
                "relation",
                "Whether demand and lead time vary on their own or together.",
                kind="choice",
                choices=("independent", "dependent"),
                required=False,
                default="independent",
                default_reason="usual case",
            ),
        ),
        outputs=(
            Output("safety_stock", "Safety stock.", "1", "S_s"),
            Output("z_score", "Number of standard deviations.", "1", "z"),
            Output("reorder_point", "Stock at which to order.", "1", "B_r"),
            Output("order_quantity", "Economic lot.", "1", "Q_o"),
            Output("orders_per_year", "Lots per year of 52 weeks.", "1", "n_o"),
            Output("mean_stock", "Mean stock with the safety stock.", "1", "L_m"),
            Output("yearly_cost", "Order and holding cost per year.", "1", "K_y"),
        ),
        formulas=(
            "Q_o = √(2·52·d·K_o/(k_l·(1 − d/p)))",
            "S_s = z·√(t_L·σ_D² + (σ_L·d)²) (independent)",
            "S_s = z·(√t_L·σ_D + σ_L·d) (dependent)",
            "B_r = d·t_L + S_s",
        ),
        assumptions=(
            "Demand and lead time follow normal distributions; weeks are independent.",
            "For the lot the demand is even and prices do not depend on the lot.",
        ),
        limitations=(
            "The service level counts cycles without stockout, not the share of pieces delivered.",
            "Slow movers and seasonal parts need other methods.",
            "The cost near the best lot is flat: round to packs or pallets.",
        ),
        sources=(
            SAFETY_STOCK,
            LOT_SIZE,
        ),
        related=(
            "mechanical/Y-9101",
            "mechanical/Y-9201",
        ),
        formula=_formula,
    )
)

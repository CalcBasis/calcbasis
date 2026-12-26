"""mechanical/Y-1403 — high-efficiency range of the cutting speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..machine._strength import bisect
from ._common import NPTEL_LIFE, OPTIMUM

CALC_ID = "mechanical/Y-1403"


def _formula(v, ctx):
    n, constant = v["taylor_exponent"], v["taylor_constant"]
    lost = {"time": v["change_time"], "cost": v["change_time"] + v["edge_cost"] / v["machine_rate"]}
    best = {k: constant * (n / ((1.0 - n) * w)) ** n for k, w in lost.items()}

    def extra(kind, speed):
        """Cost or time over its lowest value, less one; x is the speed over the best speed."""
        x = speed / best[kind]
        return ((1.0 - n) + n * math.exp(min(700.0, math.log(x) / n))) / x - 1.0

    allowed = v["extra_cost"] / 100.0
    out = {
        "speed_lowest_cost": best["cost"],
        "speed_shortest_time": best["time"],
        "band_low": bisect(
            lambda s: extra("cost", s) - allowed, best["cost"] * (1.0 - n) / (2.0 + allowed), best["cost"]
        ),
        "band_high": bisect(lambda s: extra("cost", s) - allowed, best["cost"], best["cost"] * (2.0 + allowed) ** 60),
        "cost_at_shortest_time": 100.0 * extra("cost", best["time"]),
        "time_at_lowest_cost": 100.0 * extra("time", best["cost"]),
    }
    if v["cutting_speed"] is not None:
        out["cost_at_speed"] = 100.0 * extra("cost", v["cutting_speed"])
        out["time_at_speed"] = 100.0 * extra("time", v["cutting_speed"])
        if not best["cost"] * (1.0 - 1e-9) <= v["cutting_speed"] <= best["time"] * (1.0 + 1e-9):
            ctx.warn("outside_range", "This speed is outside the range: another speed is both cheaper and faster.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="High-efficiency range of the cutting speed",
        version="1.0.0",
        summary="Range between the speed of lowest cost and the speed of shortest time from Taylor's equation, with the extra cost and time at each end and the band of speeds that stays within an allowed extra cost.",
        keywords=(
            "high efficiency range",
            "economic cutting speed",
            "cost curve",
            "maximum production speed",
            "speed band",
            "高效切削速度",
            "经济切削速度",
            "成本曲线",
            "最大生产率速度",
        ),
        inputs=(
            Param(
                "taylor_exponent",
                "Exponent n of v·Tⁿ = C.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
            ),
            Param(
                "taylor_constant",
                "Constant C: cutting speed for a life of one minute.",
                unit="m/min",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "change_time",
                "Time to change the edge.",
                unit="min",
                symbol="t_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("edge_cost", "Cost of one cutting edge.", symbol="K_e", hard_min=0.0),
            Param(
                "machine_rate",
                "Cost of machine and operator per minute.",
                symbol="K_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "extra_cost",
                "Extra cost over the lowest that is accepted.",
                unit="percent",
                symbol="x",
                required=False,
                default=5.0,
                default_reason="a usual limit",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "A speed to judge.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed_lowest_cost", "Speed of lowest cost.", "m/min", "v_K"),
            Output("speed_shortest_time", "Speed of shortest time.", "m/min", "v_t"),
            Output("band_low", "Lowest speed within the extra cost.", "m/min", "v_1"),
            Output("band_high", "Highest speed within the extra cost.", "m/min", "v_2"),
            Output("cost_at_shortest_time", "Extra cost at the speed of shortest time.", "percent", "x_t"),
            Output("time_at_lowest_cost", "Extra time at the speed of lowest cost.", "percent", "y_K"),
            Output("cost_at_speed", "Extra cost at the speed to judge.", "percent", "x_v"),
            Output("time_at_speed", "Extra time at the speed to judge.", "percent", "y_v"),
        ),
        formulas=(
            "T = (C/v)^(1/n)",
            "cost ∝ (1 + W/T)/v with W = t_c + K_e/K_m; time ∝ (1 + t_c/T)/v",
            "v_K = C·(n/((1 − n)·W))^n, v_t = C·(n/((1 − n)·t_c))^n",
            "k(v_1) = k(v_2) = (1 + x)·k(v_K)",
        ),
        assumptions=(
            "Only the cost and the time that depend on the speed are compared: cutting and changing edges.",
            "Feed and depth stay the same.",
        ),
        limitations=(
            "Loading and other fixed costs make the extra cost of the whole part smaller.",
            "The equation holds only in the range of speeds of the tests.",
        ),
        sources=(
            OPTIMUM,
            NPTEL_LIFE,
        ),
        related=(
            "mechanical/Y-1401",
            "mechanical/Y-1404",
            "mechanical/Y-1405",
        ),
        formula=_formula,
    )
)

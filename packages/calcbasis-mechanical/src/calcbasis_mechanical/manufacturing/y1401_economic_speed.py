"""mechanical/Y-1401 — cutting speed for the lowest cost and for the highest output."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KSU, NPTEL_LIFE, OPTIMUM, need, scope_error

CALC_ID = "mechanical/Y-1401"


def _formula(v, ctx):
    n, c, rate = v["exponent"], v["speed_for_one_minute"], v["hourly_rate"] / 60.0
    change, edge = v["change_time"], v["edge_cost"]
    if change + edge <= 0.0:
        raise scope_error(
            CALC_ID, "with no change time and no edge cost there is no best speed.", "Give at least one of the two."
        )
    piece = ("diameter", "length", "feed_per_turn")
    with_piece = any(v[k] is not None for k in piece)
    if with_piece:
        need(CALC_ID, v, piece, "the cost per piece")

    def one_piece(speed: float) -> tuple[float, float]:
        cut = math.pi * v["diameter"] * v["length"] / (1000.0 * v["feed_per_turn"] * speed)
        edges = cut * (speed / c) ** (1.0 / n)
        time = v["idle_time"] + cut + change * edges
        return rate * time + edge * edges, time

    life = (1.0 / n - 1.0) * (change + edge / rate)
    cheapest = c / life**n
    out = {"life_lowest_cost": life, "speed_lowest_cost": cheapest}
    if with_piece:
        out["cost_lowest"], out["time_at_lowest_cost"] = one_piece(cheapest)
    if change > 0.0:
        short = (1.0 / n - 1.0) * change
        out["life_shortest_time"], out["speed_shortest_time"] = short, c / short**n
        if with_piece:
            out["cost_at_shortest_time"], out["time_shortest"] = one_piece(c / short**n)
    if v["cutting_speed"] is not None:
        need(CALC_ID, v, piece, "the comparison")
        out["cost_at_speed"], out["time_at_speed"] = one_piece(v["cutting_speed"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cutting speed for the lowest cost and for the highest output",
        version="1.0.0",
        summary="Tool life and cutting speed for the lowest cost per piece and for the shortest time per piece from Taylor's equation, with cost and time of a turned piece at these speeds and at a speed of your choice.",
        keywords=(
            "economic cutting speed",
            "minimum cost speed",
            "maximum production rate",
            "machining economics",
            "经济切削速度",
            "最低成本",
            "最大生产率",
            "切削经济性",
            "经济耐用度",
        ),
        inputs=(
            Param(
                "exponent",
                "Exponent n of Taylor's equation.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
            ),
            Param(
                "speed_for_one_minute",
                "Constant C of Taylor's equation: the speed for a life of one minute.",
                unit="m/min",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("change_time", "Time to change or index the edge.", unit="min", symbol="t_ch", hard_min=0.0),
            Param("edge_cost", "Cost of one cutting edge, in any currency.", symbol="C_e", hard_min=0.0),
            Param(
                "hourly_rate",
                "Cost of machine and operator per hour, in that currency.",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter that is turned, for cost and time per piece.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length that is turned.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_per_turn",
                "Feed per turn.",
                unit="mm",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "idle_time",
                "Time per piece without cutting: loading, positioning.",
                unit="min",
                symbol="t_0",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "cutting_speed",
                "A speed to compare.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("life_lowest_cost", "Tool life for the lowest cost.", "min", "T_c"),
            Output("speed_lowest_cost", "Cutting speed for the lowest cost.", "m/min", "v_co"),
            Output("life_shortest_time", "Tool life for the shortest time.", "min", "T_t"),
            Output("speed_shortest_time", "Cutting speed for the shortest time.", "m/min", "v_t"),
            Output("cost_lowest", "Lowest cost per piece.", "1", "K_min"),
            Output("time_at_lowest_cost", "Time per piece at that speed.", "min", "t_c"),
            Output("time_shortest", "Shortest time per piece.", "min", "t_min"),
            Output("cost_at_shortest_time", "Cost per piece at that speed.", "1", "K_t"),
            Output("cost_at_speed", "Cost per piece at the speed to compare.", "1", "K"),
            Output("time_at_speed", "Time per piece at the speed to compare.", "min", "t"),
        ),
        formulas=(
            "T_c = (1/n − 1)·(t_ch + 60·C_e/R)",
            "T_t = (1/n − 1)·t_ch",
            "v = C/T^n",
            "t_cut = π·D·L/(1000·f·v), t = t_0 + t_cut·(1 + t_ch/T)",
            "K = R·t/60 + C_e·t_cut/T",
        ),
        assumptions=(
            "Feed and depth are fixed; only the speed changes. First choose the largest feed that finish and power allow.",
            "The edge is used up to its life and then changed at once.",
        ),
        limitations=(
            "The best speed can lie above what the spindle, the power or the tool material allow; check these.",
            "The cost curve is flat near its lowest point, so a rounded speed costs little.",
        ),
        sources=(
            OPTIMUM,
            KSU,
            NPTEL_LIFE,
        ),
        related=(
            "mechanical/Y-1304",
            "mechanical/Y-1404",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)

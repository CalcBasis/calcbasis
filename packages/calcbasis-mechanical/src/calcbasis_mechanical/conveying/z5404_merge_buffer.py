"""mechanical/Z-5404 — capacity and queues of a conveyor merge."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SPACING

CALC_ID = "mechanical/Z-5404"


def _formula(v, ctx):
    lines, gap, speed = v["lines"], v["gap"], 3.6e6 * v["speed"]
    shares = [row["flow"] * (row["load_length"] + gap) / speed for row in lines]
    share, lost = sum(shares), len(lines) * v["changeover"]
    out = {"total_flow": sum(row["flow"] for row in lines), "utilisation": share}
    if share >= 1.0:
        ctx.warn("overloaded", "The main line cannot take this flow: raise its speed or reduce the gap.")
        return out
    out["shortest_cycle"] = lost / (1.0 - share)
    cycle = v["cycle"]
    if cycle is not None:
        out["spare_time"] = cycle * (1.0 - share) - lost
        if out["spare_time"] < -1e-9 * cycle:
            ctx.warn("cycle_too_short", "Too much time is lost in changeovers: lengthen the cycle.")
        queues = [row["flow"] * cycle * (1.0 - part) / 3600.0 for row, part in zip(lines, shares, strict=True)]
        out["largest_queue"] = max(queues)
        out["queue_length"] = max(
            count * (row["load_length"] + v["queue_gap"]) / 1000.0 for count, row in zip(queues, lines, strict=True)
        )
        out["longest_release"] = cycle * max(shares)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and queues of a conveyor merge",
        version="1.0.0",
        summary="Share of the main line that several infeed lines take when they are released in turn, the shortest cycle, and the length each line needs to queue its loads.",
        keywords=(
            "conveyor merge",
            "infeed lanes",
            "slug release",
            "merge utilisation",
            "queue length",
            "合流",
            "输送线汇流",
            "缓存长度",
            "放行周期",
            "支线",
        ),
        inputs=(
            Param(
                "lines",
                "Infeed lines.",
                kind="table",
                fields=(
                    Param(
                        "flow",
                        "Loads per hour of this line.",
                        unit="1/hour",
                        symbol="q_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "load_length",
                        "Length of its loads.",
                        unit="mm",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=30,
            ),
            Param("gap", "Gap between released loads on the main line.", unit="mm", symbol="s", hard_min=0.0),
            Param("speed", "Speed of the main line.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "changeover",
                "Time lost when the next line is released.",
                unit="s",
                symbol="t_c",
                required=False,
                default=0.0,
                default_reason="no time lost",
                hard_min=0.0,
            ),
            Param(
                "cycle",
                "Time in which every line is released once.",
                unit="s",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "queue_gap",
                "Gap between queued loads.",
                unit="mm",
                symbol="s_q",
                required=False,
                default=0.0,
                default_reason="loads touch",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("total_flow", "Loads per hour of all lines.", "1/hour", "q"),
            Output("utilisation", "Share of the main line that the loads take.", "1", "u"),
            Output("shortest_cycle", "Shortest cycle that still passes the flow.", "s", "T_min"),
            Output("spare_time", "Time left in the given cycle.", "s", "t_r"),
            Output("largest_queue", "Most loads in one queue.", "1", "N_q"),
            Output("queue_length", "Length of the longest queue.", "m", "L_q"),
            Output("longest_release", "Longest release time of a line.", "s", "t_g"),
        ),
        formulas=(
            "u = Σ q_i·(l_i + s)/(3600·v)",
            "T_min = z·t_c/(1 − u), t_r = T·(1 − u) − z·t_c",
            "t_g,i = T·q_i·(l_i + s)/(3600·v), N_i = q_i·(T − t_g,i)/3600, L_i = N_i·(l_i + s_q)",
        ),
        assumptions=(
            "Every line is released once per cycle until its queue is empty.",
            "The loads arrive evenly.",
        ),
        limitations=(
            "Loads that arrive in bursts need longer queues than this mean.",
            "Keep the share of the main line clearly below 1: near 1 every disturbance lets the queues grow.",
        ),
        sources=(SPACING,),
        related=(
            "mechanical/Z-5401",
            "mechanical/Z-5406",
            "mechanical/Z-5405",
        ),
        formula=_formula,
    )
)

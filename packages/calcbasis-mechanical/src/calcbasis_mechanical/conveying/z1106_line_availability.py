"""mechanical/Z-1106 — availability and bottleneck of a conveying line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATES, STATION

CALC_ID = "mechanical/Z-1106"


def _formula(v, ctx):
    rows = v["stations"]
    if any(r["rate"] <= 0.0 for r in rows):
        raise CalcError("invalid_value", f"{CALC_ID}: a station has no flow.", hint="Give a rate above zero.")
    levels = sorted({k * r["rate"] for r in rows for k in range(1, int(r["machines"]) + 1)})

    def reached(flow):
        share = 1.0
        for r in rows:
            n, a = int(r["machines"]), r["availability"]
            share *= sum(
                math.comb(n, k) * a**k * (1.0 - a) ** (n - k)
                for k in range(1, n + 1)
                if k * r["rate"] >= flow * (1.0 - 1e-12)
            )
        return share

    rated = min(r["machines"] * r["rate"] for r in rows)
    mean, before = 0.0, 0.0
    for level in levels:
        if level > rated * (1.0 + 1e-12):
            break
        mean += (level - before) * reached(level)
        before = level
    means = [r["machines"] * r["availability"] * r["rate"] for r in rows]
    out = {
        "rated_flow": rated,
        "mean_flow": mean,
        "buffered_flow": min(means),
        "full_availability": reached(rated),
        "any_availability": reached(levels[0]),
        "effectiveness": mean / rated,
        "bottleneck": float(means.index(min(means)) + 1),
    }
    if v["demand"] is not None:
        out["demand_ratio"] = mean / v["demand"]
        if min(means) < v["demand"] * (1.0 - 1e-12):
            ctx.warn("never_enough", "Even large buffers cannot bring this line to the demand: a station is too weak.")
        elif mean < v["demand"] * (1.0 - 1e-12):
            ctx.warn("needs_buffer", "The line reaches the demand only with buffers between the stations.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Availability and bottleneck of a conveying line",
        version="1.0.0",
        summary="Mean flow of a line of stations in series, each with one or more equal machines, from their rates and availabilities: without buffers and as the limit with large buffers.",
        keywords=(
            "line availability",
            "bottleneck",
            "series and parallel machines",
            "mean throughput",
            "standby conveyor",
            "可用率",
            "瓶颈",
            "串联",
            "并联",
            "备用线",
            "系统能力",
        ),
        inputs=(
            Param(
                "stations",
                "Stations in series, one row each.",
                kind="table",
                fields=(*STATION,),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "demand",
                "Flow that the line must reach on average.",
                unit="t/h",
                symbol="Q_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("rated_flow", "Flow with all machines running.", "t/h", "Q_r"),
            Output("mean_flow", "Mean flow without buffers.", "t/h", "Q_m"),
            Output(
                "buffered_flow", "Upper limit of the mean flow with large buffers between the stations.", "t/h", "Q_b"
            ),
            Output("full_availability", "Share of the time with the rated flow.", "1", "A_f"),
            Output("any_availability", "Share of the time with any flow.", "1", "A_0"),
            Output("effectiveness", "Mean flow over rated flow.", "1", "η_L"),
            Output("bottleneck", "Station with the smallest mean capacity, counted from the first row.", "1", "k_b"),
            Output("demand_ratio", "Mean flow over demand.", "1", "r_d"),
        ),
        formulas=(
            "P(q) = Π_i P(k_i·Q_i ≥ q), k_i binomial (n_i, A_i)",
            "Q_m = Σ_j (q_j − q_(j−1))·P(q_j)",
            "Q_b = min_i (n_i·A_i·Q_i)",
        ),
        assumptions=(
            "The machines fail and are repaired independently of each other.",
            "Machines that stand still because the line is down still count with their full failure rate: this is slightly on the safe side.",
        ),
        limitations=(
            "Availabilities must include planned maintenance if it stops the line.",
            "The result is a long term mean. Single weeks may be much worse.",
        ),
        sources=(STATES,),
        related=(
            "mechanical/Z-1102",
            "mechanical/Z-1107",
        ),
        formula=_formula,
    )
)

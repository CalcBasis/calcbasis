"""mechanical/Y-9201 — bottleneck, throughput and lead time of a line."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_LINES

CALC_ID = "mechanical/Y-9201"


def _formula(v, ctx):
    rates, raw = [], 0.0
    for row in v["stations"]:
        share = row["availability"] / 100.0
        time = row["process_time"] / share
        raw += time
        rates.append(row["machines"] / time)
    rate = min(rates)
    out = {
        "bottleneck_rate": 60.0 * rate,
        "bottleneck": rates.index(rate) + 1,
        "raw_time": raw,
        "critical_wip": rate * raw,
    }
    if v["work_in_progress"] is not None:
        pieces = v["work_in_progress"]
        flow = min(rate, pieces / raw)
        lead = pieces / flow
        out["throughput"] = 60.0 * flow
        out["lead_time"] = lead
        out["waiting_share"] = max(0.0, 100.0 * (1.0 - raw / lead))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bottleneck, throughput and lead time of a line",
        version="1.0.0",
        summary="Output of the bottleneck of a line with several stations, the work in progress that just keeps it busy, and output and lead time for a given work in progress by Little's law.",
        keywords=(
            "bottleneck",
            "Little's law",
            "work in progress",
            "WIP",
            "lead time",
            "throughput",
            "瓶颈",
            "在制品",
            "生产周期",
            "利特尔定律",
            "产出率",
        ),
        inputs=(
            Param(
                "stations",
                "Stations in order.",
                kind="table",
                fields=(
                    Param(
                        "process_time",
                        "Time per piece on one machine.",
                        unit="min",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "machines",
                        "Machines side by side.",
                        symbol="m_i",
                        required=False,
                        default=1.0,
                        default_reason="one machine",
                        hard_min=1.0,
                        whole=True,
                    ),
                    Param(
                        "availability",
                        "Share of the time that a machine runs.",
                        unit="percent",
                        symbol="a_i",
                        required=False,
                        default=100.0,
                        default_reason="no failures",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=100.0,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "work_in_progress",
                "Pieces in the line.",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bottleneck_rate", "Output of the slowest station.", "1/hour", "r_b"),
            Output("bottleneck", "Number of the slowest station.", "1", "i_b"),
            Output("raw_time", "Time of a piece without waiting.", "min", "T_0"),
            Output("critical_wip", "Work in progress that just feeds the bottleneck when nothing varies.", "1", "W_0"),
            Output("throughput", "Highest output with the work in progress given.", "1/hour", "λ"),
            Output("lead_time", "Shortest lead time with this work in progress.", "min", "W"),
            Output("waiting_share", "Waiting over lead time.", "percent", "p_w"),
        ),
        formulas=(
            "r_b = min(m_i·a_i/t_i)",
            "T_0 = Σ t_i/a_i, W_0 = r_b·T_0",
            "L = λ·W, λ = min(r_b, L/T_0)",
        ),
        assumptions=(
            "Steady state: as many pieces leave as enter.",
            "The bound for output and lead time holds without any variation; stops are spread evenly into the process time.",
        ),
        limitations=(
            "Real lines give less output and longer lead times at the same work in progress, because arrivals and times vary.",
            "For one machine with random arrivals use the queue calculation.",
        ),
        sources=(MIT_LINES,),
        related=(
            "mechanical/Y-9202",
            "mechanical/Y-9203",
            "mechanical/Y-9003",
        ),
        formula=_formula,
    )
)

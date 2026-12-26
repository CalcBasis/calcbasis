"""mechanical/Y-9203 — output of a line with machines that fail."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_LINES

CALC_ID = "mechanical/Y-9203"


def _formula(v, ctx):
    ratios = [m["time_to_repair"] / m["time_to_failure"] for m in v["machines"]]
    pace = 3600.0 / v["cycle_time"]
    without, with_buffers = 1.0 / (1.0 + sum(ratios)), 1.0 / (1.0 + max(ratios))
    return {
        "rate_without_buffers": pace * without,
        "rate_with_buffers": pace * with_buffers,
        "efficiency_without": 100.0 * without,
        "efficiency_with": 100.0 * with_buffers,
        "worst_machine": ratios.index(max(ratios)) + 1,
        "buffer_gain": pace * (with_buffers - without),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Output of a line with machines that fail",
        version="1.0.0",
        summary="Output of a line of machines with one cycle time from the mean times to failure and repair: without buffers (Buzacott) and with endless buffers, which bound the real line.",
        keywords=(
            "transfer line",
            "Buzacott",
            "MTTF",
            "MTTR",
            "buffer",
            "production rate",
            "产线产能",
            "缓冲",
            "故障",
            "平均修复时间",
            "自动线",
        ),
        inputs=(
            Param(
                "cycle_time",
                "Cycle time of every machine.",
                unit="s",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "machines",
                "Machines in order.",
                kind="table",
                fields=(
                    Param(
                        "time_to_failure",
                        "Mean time to failure while running.",
                        unit="min",
                        symbol="MTTF",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("time_to_repair", "Mean time to repair.", unit="min", symbol="MTTR", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=60,
            ),
        ),
        outputs=(
            Output("rate_without_buffers", "Output without buffers.", "1/hour", "P_0"),
            Output("rate_with_buffers", "Output with endless buffers.", "1/hour", "P_∞"),
            Output("efficiency_without", "Output without buffers over the cycle.", "percent", "e_0"),
            Output("efficiency_with", "Output with endless buffers over the cycle.", "percent", "e_∞"),
            Output("worst_machine", "Number of the machine with the lowest availability.", "1", "i_b"),
            Output("buffer_gain", "Most that buffers can add.", "1/hour", "ΔP"),
        ),
        formulas=(
            "P_0 = (1/τ)/(1 + Σ MTTR_i/MTTF_i)",
            "P_∞ = (1/τ)·min(MTTF_i/(MTTF_i + MTTR_i))",
            "ΔP = P_∞ − P_0",
        ),
        assumptions=(
            "All machines have the same fixed cycle time and fail only while they work.",
            "At most one machine is down at a time, which holds when failures are rare.",
        ),
        limitations=(
            "Real buffers give an output between both values; how close depends on their size against the length of the repairs.",
            "Bad pieces and changeovers are not included.",
        ),
        sources=(MIT_LINES,),
        related=(
            "mechanical/Y-9201",
            "mechanical/Y-9003",
            "mechanical/Y-9004",
        ),
        formula=_formula,
    )
)

"""mechanical/Y-9003 — takt time and line balance."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WORK_TIME

CALC_ID = "mechanical/Y-9003"


def _formula(v, ctx):
    takt = 60.0 * v["available_time"] / v["demand"]
    rows = [(s["work_time"], s["workers"]) for s in v["stations"]]
    paces = [t / m for t, m in rows]
    cycle = max(paces)
    content, places = sum(t for t, _ in rows), sum(m for _, m in rows)
    if cycle > takt * (1.0 + 1e-9):
        ctx.warn("slower_than_takt", "The slowest station needs more than the takt time: the demand is not met.")
    return {
        "takt_time": takt,
        "cycle_time": cycle,
        "bottleneck": paces.index(cycle) + 1,
        "work_content": content,
        "least_stations": math.ceil(content / takt - 1e-9),
        "efficiency": 100.0 * content / (cycle * places),
        "takt_efficiency": 100.0 * content / (takt * places),
        "smoothness": math.sqrt(sum(m * (cycle - p) ** 2 for (_, m), p in zip(rows, paces, strict=True))),
        "possible_output": 60.0 * v["available_time"] / cycle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Takt time and line balance",
        version="1.0.0",
        summary="Takt time from working time and demand, the least number of stations for the work content, and the balance efficiency, smoothness and output of a line with given station times.",
        keywords=(
            "takt time",
            "line balancing",
            "balance efficiency",
            "cycle time",
            "bottleneck station",
            "smoothness index",
            "节拍",
            "产线平衡",
            "平衡率",
            "工位数",
            "瓶颈工位",
        ),
        inputs=(
            Param(
                "available_time",
                "Working time of the period without breaks.",
                unit="min",
                symbol="T_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("demand", "Pieces wanted in the period.", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stations",
                "Stations in order with their work per piece.",
                kind="table",
                fields=(
                    Param(
                        "work_time",
                        "Work per piece at the station.",
                        unit="s",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "workers",
                        "Parallel places at the station.",
                        symbol="m_i",
                        required=False,
                        default=1.0,
                        default_reason="one place",
                        hard_min=1.0,
                        whole=True,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
        ),
        outputs=(
            Output("takt_time", "Time between two pieces that the demand asks for.", "s", "T_t"),
            Output("cycle_time", "Time between two pieces that the line can hold.", "s", "T_c"),
            Output("bottleneck", "Number of the slowest station.", "1", "i_b"),
            Output("work_content", "Work per piece over all stations.", "s", "ΣT"),
            Output("least_stations", "Least number of places for the takt.", "1", "n_m"),
            Output("efficiency", "Balance efficiency at the cycle of the line.", "percent", "E"),
            Output("takt_efficiency", "Work content over the time of all places at the takt.", "percent", "E_t"),
            Output("smoothness", "Smoothness index of the places.", "s", "S_x"),
            Output("possible_output", "Pieces that the line can make in the period.", "1", "N_p"),
        ),
        formulas=(
            "T_t = T_a/N, T_c = max(t_i/m_i)",
            "n_m = ⌈ΣT/T_t⌉",
            "E = ΣT/(T_c·Σ m_i)",
            "S_x = √(Σ m_i·(T_c − t_i/m_i)²)",
        ),
        assumptions=(
            "All pieces pass all stations and the line runs without stops.",
            "Parallel places at one station share its work evenly.",
        ),
        limitations=(
            "The least number of stations ignores the order of the tasks and tasks that cannot be split; more may be needed.",
            "Walking, breakdowns and changeovers belong in the working time or in the station times.",
        ),
        sources=(WORK_TIME,),
        related=(
            "mechanical/Y-9001",
            "mechanical/Y-9004",
            "mechanical/Y-9201",
            "mechanical/Y-9203",
        ),
        formula=_formula,
    )
)

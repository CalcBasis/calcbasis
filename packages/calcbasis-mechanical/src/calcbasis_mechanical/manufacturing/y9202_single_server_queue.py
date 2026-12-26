"""mechanical/Y-9202 — waiting in front of a machine (M/M/1 queue)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_LINES, scope_error

CALC_ID = "mechanical/Y-9202"


def _formula(v, ctx):
    time = v["process_time"]
    use = v["arrival_rate"] / 60.0 * time
    if use >= 1.0:
        raise scope_error(
            CALC_ID, f"the machine would have to work {100.0 * use:.4g} % of the time.", "The queue grows without end."
        )
    lead = time / (1.0 - use)
    out = {
        "utilisation": 100.0 * use,
        "jobs": use / (1.0 - use),
        "jobs_waiting": use**2 / (1.0 - use),
        "lead_time": lead,
        "waiting_time": use * lead,
    }
    if v["queue_limit"] is not None:
        out["chance_of_more"] = 100.0 * use ** (v["queue_limit"] + 1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Waiting in front of a machine (M/M/1 queue)",
        version="1.0.0",
        summary="Use of a machine, mean number of jobs, waiting time and chance of a long queue with random arrivals and random processing times.",
        keywords=(
            "queueing",
            "M/M/1",
            "waiting time",
            "utilisation",
            "queue length",
            "排队",
            "等待时间",
            "排队论",
            "设备利用率",
        ),
        inputs=(
            Param(
                "arrival_rate",
                "Mean number of jobs that arrive.",
                unit="1/hour",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "process_time", "Mean time per job.", unit="min", symbol="t_m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "queue_limit",
                "Number of jobs in the system for the chance of having more.",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_max=100000.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("utilisation", "Share of the time in which the machine works.", "percent", "ρ"),
            Output("jobs", "Mean number of jobs waiting and in work.", "1", "L"),
            Output("jobs_waiting", "Mean number of jobs waiting.", "1", "L_q"),
            Output("lead_time", "Mean time of a job in the system.", "min", "W"),
            Output("waiting_time", "Mean time before the work starts.", "min", "W_q"),
            Output("chance_of_more", "Chance of more jobs than the number given.", "percent", "P_n"),
        ),
        formulas=(
            "ρ = λ/μ = λ·t_m",
            "L = ρ/(1 − ρ), W = 1/(μ − λ)",
            "W_q = W − t_m, L_q = λ·W_q",
            "P_n = ρ^(n + 1)",
        ),
        assumptions=(
            "Times between arrivals and processing times are exponentially distributed.",
            "One machine, first come first served, endless room to wait.",
        ),
        limitations=(
            "Less variation gives shorter queues: with fixed times and arrivals nothing waits below full use.",
            "Means over a long time; a shift can differ much.",
        ),
        sources=(MIT_LINES,),
        related=(
            "mechanical/Y-9201",
            "mechanical/Y-9005",
            "mechanical/Y-9203",
        ),
        formula=_formula,
    )
)

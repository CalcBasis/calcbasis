"""mechanical/Y-9005 — number of machines and their load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WORK_TIME, need, scope_error

CALC_ID = "mechanical/Y-9005"


def _formula(v, ctx):
    good = 1.0 - v["reject_share"] / 100.0
    started = v["good_pieces"] / good
    minutes = v["piece_time"]
    if v["setup_time"] > 0.0:
        need(CALC_ID, v, ("batch_size",), "a setup time")
        minutes += v["setup_time"] / v["batch_size"]
    hours = started * minutes / 60.0
    usable = v["available_time"] * v["usable_share"] / 100.0
    exact = hours / usable
    if not exact <= 1e6:
        raise scope_error(CALC_ID, "more than a million machines would be needed.", "Check the units of the times.")
    count = max(1, math.ceil(exact - 1e-9))
    out = {
        "needed_machines": count,
        "exact_machines": exact,
        "load": 100.0 * exact / count,
        "work_hours": hours,
        "started_pieces": started,
        "possible_pieces": count * usable * 60.0 / minutes * good,
    }
    if v["machines"] is not None:
        out["hand_load"] = 100.0 * exact / v["machines"]
        if exact > v["machines"] * (1.0 + 1e-9):
            ctx.warn("too_few_machines", "The machines on hand cannot make this number in the period.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Number of machines and their load",
        version="1.0.0",
        summary="Machines needed for one operation from the yearly number, the time per piece, setups, rejects and the usable hours, with the load and the spare capacity.",
        keywords=(
            "number of machines",
            "machine load",
            "capacity planning",
            "utilisation",
            "设备数量",
            "设备负荷率",
            "产能",
            "机床台数",
        ),
        inputs=(
            Param(
                "good_pieces", "Good pieces wanted in the period.", symbol="N", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("piece_time", "Time per piece.", unit="min", symbol="T_p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "reject_share",
                "Share of the pieces made that is rejected.",
                unit="percent",
                symbol="p_r",
                required=False,
                default=0.0,
                default_reason="no rejects",
                hard_min=0.0,
                hard_max=95.0,
            ),
            Param(
                "setup_time",
                "Setup per batch.",
                unit="min",
                symbol="T_s",
                required=False,
                default=0.0,
                default_reason="no setup",
                hard_min=0.0,
            ),
            Param("batch_size", "Pieces started per batch.", symbol="N_b", required=False, hard_min=1.0, whole=True),
            Param(
                "available_time",
                "Hours of one machine in the period, from shifts and days.",
                unit="hour",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "usable_share",
                "Share of these hours that can be used, such as availability times speed.",
                unit="percent",
                symbol="u",
                required=False,
                default=100.0,
                default_reason="no losses",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param("machines", "Machines on hand.", symbol="n_h", required=False, hard_min=1.0, whole=True),
        ),
        outputs=(
            Output("needed_machines", "Whole number of machines.", "1", "n"),
            Output("exact_machines", "Machines before rounding.", "1", "n_e"),
            Output("load", "Load of these machines.", "percent", "L"),
            Output("work_hours", "Machine hours needed.", "hour", "H_n"),
            Output("started_pieces", "Pieces to start.", "1", "N_s"),
            Output("possible_pieces", "Good pieces that the machines can make.", "1", "N_m"),
            Output("hand_load", "Load of the machines on hand.", "percent", "L_h"),
        ),
        formulas=(
            "N_s = N/(1 − p_r)",
            "H_n = N_s·(T_p + T_s/N_b)",
            "n_e = H_n/(H·u), n = ⌈n_e⌉, L = n_e/n",
        ),
        assumptions=(
            "The work can be spread freely over equal machines.",
            "Setups are shared evenly over the pieces started.",
        ),
        limitations=(
            "For several products add the machine hours of all of them on one machine group.",
            "A load near 100 % leaves no room for breakdowns and long queues build up.",
        ),
        sources=(WORK_TIME,),
        related=(
            "mechanical/Y-9001",
            "mechanical/Y-9004",
            "mechanical/Y-9202",
        ),
        formula=_formula,
    )
)

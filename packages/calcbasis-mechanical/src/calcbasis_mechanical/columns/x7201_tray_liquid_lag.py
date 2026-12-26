"""mechanical/X-7201 — liquid lag of trays and time from reflux to reboiler."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, own, positive
from ._response import SKOGESTAD

CALC_ID = "mechanical/X-7201"


LAG = own(
    "Lags in series", "Each tray fills according to its weir; a row of equal lags answers as an Erlang distribution."
)


def _arrived(s, n):
    """Share of a step that has passed n equal lags after the time s."""
    term, total = math.exp(-s), 0.0
    if term == 0.0:
        return 1.0
    for k in range(n):
        total += term
        term *= s / (k + 1)
    return 1.0 - total


def _formula(v, ctx):
    flow, n = v["liquid_flow"] / 3600.0, round(v["trays"])
    crest = 0.75 * (flow / v["weir_length"]) ** (2.0 / 3.0)
    lag = 2.0 / 3.0 * v["active_area"] * crest / flow
    volume = v["active_area"] * (v["froth_density"] * v["weir_height"] / 1000.0 + crest)

    def when(share):
        return bisect(lambda s: _arrived(s, n) - share, 0.0, 2.0 * n + 30.0) * lag / 60.0

    return {
        "tray_lag": lag,
        "delay": n * lag / 60.0,
        "time_first": when(0.1),
        "time_most": when(0.9),
        "weir_crest": 1000.0 * crest,
        "tray_holdup": volume,
        "passage_time": n * volume / flow / 60.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquid lag of trays: time until more reflux reaches the bottom of the column",
        version="1.0.0",
        summary=(
            "Time constant of the liquid on a tray with a weir and the delay after which a change of the reflux "
            "arrives at the bottom of a column with many trays."
        ),
        keywords=(
            "hydraulic lag tray",
            "reflux to reboiler delay",
            "liquid flow dynamics distillation",
            "tray time constant",
            "weir hydraulics lag",
            "塔板 液体滞后",
            "回流 到塔釜 时间",
            "液流 动态 时间常数",
            "塔板 水力滞后",
            "精馏塔 动态 延迟",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow over the trays.", "m**3/h", "Q_l"),
            positive("weir_length", "Length of the outlet weir.", "m", "l_w"),
            Param(
                "weir_height",
                "Height of the outlet weir above the tray.",
                unit="mm",
                symbol="h_w",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            positive("active_area", "Active area of a tray.", "m**2", "A_a"),
            positive("trays", "Trays that the liquid passes.", "1", "N_T", whole=True, hard_max=300.0),
            inner_fraction(
                "froth_density",
                "Height of clear liquid over height of froth on the tray.",
                "φ_e",
                default=0.5,
                default_reason="middle value of froth on trays",
            ),
        ),
        outputs=(
            Output("tray_lag", "Time constant of the liquid on one tray.", "s", "τ_L"),
            Output("delay", "Mean time until the change arrives below the last tray.", "min", "θ_L"),
            Output("time_first", "Time until a tenth of the change has arrived.", "min", "t_10"),
            Output("time_most", "Time until nine tenths have arrived.", "min", "t_90"),
            Output("weir_crest", "Height of the liquid above the weir.", "mm", "h_c"),
            Output("tray_holdup", "Liquid on one tray.", "m**3", "V_L"),
            Output("passage_time", "Time that the liquid itself needs through all trays.", "min", "t_p"),
        ),
        formulas=(
            "h_c = 0.75·(Q_l/l_w)^(2/3), in m, Q_l in m³/s",
            "V_L = φ_e·A_a·h_w + A_a·h_c",
            "τ_L = dV_L/dQ_l = 2/3·A_a·h_c/Q_l",
            "θ_L = N_T·τ_L",
            "1 − exp(−s)·Σ s^k/k! = 0.1 and 0.9, k = 0 to N_T − 1, s = t/τ_L",
            "t_p = N_T·V_L/Q_l",
        ),
        assumptions=(
            (
                "The liquid above the weir follows the formula of Francis and counts as clear liquid; below the weir "
                "froth with the given density stands on the tray."
            ),
            "The vapour flow stays the same. Downcomers are left out.",
        ),
        limitations=(
            (
                "More vapour can push liquid off the trays or hold it back, which adds a quick first response of "
                "either sign."
            ),
            "Packed columns have a smaller hold-up; take their slope of hold-up over liquid load.",
        ),
        sources=(
            LAG,
            SKOGESTAD,
        ),
        related=(
            "mechanical/X-7202",
            "mechanical/X-7203",
            "mechanical/X-3103",
            "mechanical/S-4004",
        ),
        formula=_formula,
    )
)

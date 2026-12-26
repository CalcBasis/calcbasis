"""mechanical/X-7202 — time constants of the composition in a column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive
from ._response import SKOGESTAD, STATE, Column, column_inputs

CALC_ID = "mechanical/X-7202"


def _formula(v, ctx):
    column = Column(CALC_ID, v)
    top, xd, xb = column.top, column.xd, column.xb
    bottom, held, feed = 1.0 - top, v["tray_holdup"], v["feed"] / 60.0
    (stages, product), _ = column.changes()
    moved = v["reboiler_holdup"] * stages[0] + held * sum(stages[1:]) + v["drum_holdup"] * product
    inside = (column.n - 1) * held
    factor = xd / (1.0 - xd) * (1.0 - xb) / xb
    impurity = top * xd * (1.0 - xd) + bottom * xb * (1.0 - xb)
    slow = moved / (top * product + bottom * stages[0]) / feed
    short = (
        inside / math.log(factor) + v["drum_holdup"] * xd * (1.0 - xd) + v["reboiler_holdup"] * xb * (1.0 - xb)
    ) / (feed * impurity)
    if slow > 600.0:
        ctx.warn("very_slow", "The column needs many hours to settle; tests at steady state must wait as long.")
    return {
        "time_constant": slow,
        "shortcut": short,
        "inner_constant": column.n / (2.0 * math.log(factor)) * inside / (column.reflux * feed),
        "settling_time": math.log(20.0) * slow,
        "impurity_sum": impurity,
        "separation_factor": factor,
        "reflux": column.reflux * v["feed"],
        "boilup": column.boilup * v["feed"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Time constants of a distillation column: how slowly the compositions answer",
        version="1.0.0",
        summary=(
            "Main time constant of the compositions of a column for two components after a change of the reflux "
            "or the boilup, from the hold-ups and the profile of the column, and the quicker one for changes "
            "inside."
        ),
        keywords=(
            "distillation time constant",
            "composition dynamics column",
            "response time distillation",
            "dominant time constant",
            "holdup response column",
            "精馏塔 时间常数",
            "精馏塔 动态 响应时间",
            "主导时间常数",
            "组成 响应",
            "塔 滞留量 动态",
        ),
        inputs=(
            *column_inputs(),
            positive("feed", "Flow of the feed.", "kmol/h", "F"),
            positive("tray_holdup", "Liquid on each stage inside the column.", "kmol", "M_i"),
            Param("reboiler_holdup", "Liquid in the reboiler and the sump.", unit="kmol", symbol="M_B", hard_min=0.0),
            Param(
                "drum_holdup", "Liquid in the condenser and the reflux drum.", unit="kmol", symbol="M_D", hard_min=0.0
            ),
        ),
        outputs=(
            Output("time_constant", "Main time constant, from the change of the whole profile.", "min", "τ_1"),
            Output("shortcut", "The same from the shortcut formula.", "min", "τ_s"),
            Output("inner_constant", "Time constant for changes of reflux and boilup together.", "min", "τ_2"),
            Output("settling_time", "Time until 95 % of a change has shown.", "min", "t_95"),
            Output("impurity_sum", "Impurity leaving with the products, over the feed.", "1", "I_s"),
            Output("separation_factor", "Separation factor of the column.", "1", "S"),
            Output("reflux", "Reflux that gives the products.", "kmol/h", "L_R"),
            Output("boilup", "Vapour from the reboiler.", "kmol/h", "V_B"),
        ),
        formulas=(
            "τ_1 = Σ M_j·Δx_j/(D·Δx_D + B·Δx_B)",
            "Δx_j: change of the stages for a little more reflux at the same boilup",
            "S = x_D/(1 − x_D)·(1 − x_B)/x_B",
            "I_s = [D·x_D·(1 − x_D) + B·x_B·(1 − x_B)]/F",
            "τ_s = [M_I/ln S + M_D·x_D·(1 − x_D) + M_B·x_B·(1 − x_B)]/(F·I_s), M_I = (N − 1)·M_i",
            "τ_2 = N/(2·ln S)·M_I/L_R",
            "t_95 = ln 20·τ_1",
        ),
        assumptions=(
            (
                "Total condenser; the levels are held by the products, so that a change of the reflux changes the "
                "split of the feed."
            ),
            "Constant molar flows, hold-ups and relative volatility; vapour hold-up left out.",
        ),
        limitations=(
            (
                "Small changes only. After a large change the time is shorter where a product becomes less pure and "
                "longer where it becomes purer."
            ),
            "With the compositions under control the column answers much faster.",
        ),
        sources=(
            SKOGESTAD,
            STATE,
        ),
        related=(
            "mechanical/X-7201",
            "mechanical/X-7203",
            "mechanical/X-7305",
            "mechanical/X-7204",
        ),
        formula=_formula,
    )
)

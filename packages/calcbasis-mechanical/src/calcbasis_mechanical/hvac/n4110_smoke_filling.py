"""mechanical/N-4110 — smoke filling of an atrium."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NISTIR_5516, missing, scope_error

CALC_ID = "mechanical/N-4110"


def _formula(v, ctx):
    high, shape = v["ceiling_height"], v["floor_area"] / v["ceiling_height"] ** 2
    steady = v["fire"] == "steady"
    low, top = (0.9, 14.0) if steady else (1.0, 23.0)
    if not low * (1.0 - 1e-9) <= shape <= top * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the section is {shape:.2f} times the square of the height.",
            f"The equation holds from {low:g} to {top:g}. Use a zone model for other shapes.",
        )
    if v["time"] is None and v["height"] is None:
        raise missing(CALC_ID, "neither a time nor a height is given.", "Give time, height or both.")
    if steady:
        if v["heat_release"] is None:
            raise missing(CALC_ID, "a steady fire needs its heat release rate.", "Give heat_release.")
        scale = shape * high ** (4 / 3) / v["heat_release"] ** (1 / 3)
    else:
        if v["growth_time"] is None:
            raise missing(CALC_ID, "a growing fire needs its growth time.", "Give growth_time, for example 150 s.")
        scale = v["growth_time"] ** 0.4 * high**0.8 * shape**0.6

    def moment(part: float) -> float:
        return scale * (math.exp((1.11 - part) / 0.28) if steady else (part / 0.91) ** (-1 / 1.45))

    out = {"shape": shape, "start_time": moment(1.0)}
    if v["time"] is not None:
        if v["time"] <= out["start_time"]:
            part = 1.0
            ctx.warn("not_yet_down", "The smoke has not begun to come down from the ceiling.")
        else:
            ratio = v["time"] / scale
            part = 1.11 - 0.28 * math.log(ratio) if steady else 0.91 * ratio**-1.45
        if part < 0.2:
            raise scope_error(
                CALC_ID,
                "the smoke is below 20 % of the height, where the equation ends.",
                f"It gets there after {moment(0.2):.0f} s.",
            )
        out["smoke_height"] = part * high
    if v["height"] is not None:
        part = v["height"] / high
        if not 0.2 * (1.0 - 1e-9) <= part <= 1.0:
            raise scope_error(CALC_ID, "the given height must be 20 to 100 % of that of the ceiling.", "Change it.")
        out["filling_time"] = moment(part)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Smoke filling of an atrium: height of the smoke over time (NISTIR 5516)",
        version="1.0.0",
        summary=(
            "Height of the first smoke above a fire in an atrium without exhaust after a given time, or the time "
            "until the smoke comes down to a height, for a steady fire and for a fire that grows with the square "
            "of time."
        ),
        keywords=(
            "atrium smoke filling",
            "smoke filling time",
            "smoke layer descent",
            "unsteady filling equation",
            "steady filling equation",
            "available safe egress time",
            "烟气充填时间",
            "中庭烟气沉降",
            "烟层下降时间",
            "自然填充",
        ),
        inputs=(
            Param(
                "ceiling_height",
                "Height of the ceiling above the fire.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Section of the atrium, the same at all heights.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fire",
                "steady: the fire has its full size from the start. growing: it grows with the square of time.",
                kind="choice",
                choices=("steady", "growing"),
                default="steady",
                default_reason="safe side",
            ),
            Param(
                "heat_release",
                "Heat release rate of the steady fire.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "growth_time",
                "Time in which the growing fire reaches 1055 kW: 600 s slow, 300 s medium, 150 s fast, 75 s ultra fast.",
                unit="s",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "time",
                "Time since the fire began.",
                unit="s",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "height",
                "Height above the fire to which the smoke may come down.",
                unit="m",
                symbol="z_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("smoke_height", "Height of the first smoke above the fire after the time.", "m", "z"),
            Output("filling_time", "Time until the first smoke is down at the given height.", "s", "t_f"),
            Output("start_time", "Time until the smoke layer begins to come down.", "s", "t_b"),
            Output("shape", "Section over the square of the height.", "1", "s"),
        ),
        formulas=(
            "s = A/H²",
            "steady: z/H = 1.11 − 0.28·ln[t·Q^(1/3)·H^(−4/3)/s]",
            "growing: z/H = 0.91·[t·t_1^(−2/5)·H^(−4/5)·s^(−3/5)]^(−1.45)",
            "t_f: the same equations solved for t at z = z_a",
            "t_b: the same equations solved for t at z = H",
        ),
        assumptions=(
            "The plume touches no wall and nothing is exhausted.",
            (
                "The equations fit tests. They give the first sign of smoke at the lower end of the blurred edge of "
                "the layer, which is on the safe side."
            ),
        ),
        limitations=(
            ("For s from 0.9 to 14 with a steady fire, 1 to 23 with a growing one, and down to 20 % of the height."),
            "Smoke that cools on its way up can stop below the ceiling: see mechanical/N-4112.",
            (
                "The report gives the equations of NFPA 92B of 1991. The current NFPA 92 has to be bought and was not "
                "compared."
            ),
        ),
        sources=(NISTIR_5516,),
        related=(
            "mechanical/N-4001",
            "mechanical/N-4111",
            "mechanical/N-4101",
        ),
        formula=_formula,
    )
)

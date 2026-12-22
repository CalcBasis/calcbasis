"""mechanical/F-8101 — pressure lost by leakage in a locked volume."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import MECHANICS, pressure
from ._dynamics import volume
from ._oil import AALTO_FLOW, oil_modulus, positive

CALC_ID = "mechanical/F-8101"


def _formula(v, ctx):
    p0 = v["start_pressure"]
    laminar = v["leakage_type"] == "laminar"
    # K in bar, leakage in L/s
    rate = 10.0 * v["bulk_modulus"] * v["leakage_flow"] / 6e4 / v["trapped_volume"]
    tau = p0 / rate
    out = {"initial_rate": rate, "time_constant": tau}
    if v["time"] is not None:
        x = v["time"] / tau
        out["pressure_after"] = p0 * math.exp(-x) if laminar else max(p0 * (1.0 - x), 0.0)
        out["pressure_lost"] = p0 - out["pressure_after"]
    low = v["lowest_pressure"]
    if low is not None:
        if laminar and low <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with laminar leakage the pressure never quite reaches zero. No result is returned.",
                hint="Give a lowest pressure above zero.",
            )
        out["holding_time"] = tau * math.log(p0 / low) if laminar else tau * (1.0 - low / p0)
    if 10.0 * v["bulk_modulus"] < 20.0 * p0:
        ctx.warn(
            "soft_oil", "The pressure is more than 5 % of the bulk modulus; the small-compression model gets rough."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure loss by leakage while holding",
        version="1.0.0",
        summary=(
            "How fast the pressure falls in a locked oil volume, such as a clamping cylinder behind a check valve, "
            "when a little oil leaks away: dp/dt = K·Q_l/V. Gives the pressure after a time and the time until the "
            "pressure reaches a lower limit."
        ),
        keywords=(
            "pressure holding",
            "holding time",
            "leakage pressure drop",
            "clamping cylinder",
            "pressure decay",
            "locked volume",
            "internal leakage",
            "保压",
            "保压时间",
            "泄漏压降",
            "压力下降",
            "夹紧缸",
        ),
        inputs=(
            volume("trapped_volume", "Oil volume locked in, with the lines.", "V"),
            oil_modulus(
                "Effective bulk modulus of the oil with air and container, see mechanical/F-1204 and mechanical/F-1205."
            ),
            positive("start_pressure", "Gauge pressure at the start.", "bar", "p_0"),
            positive("leakage_flow", "Leakage at the start pressure.", "cm**3/min", "Q_l"),
            Param(
                "leakage_type",
                "laminar: leakage through narrow gaps, in proportion to the pressure. constant: the leakage stays as "
                "at the start, the less favourable case.",
                kind="choice",
                choices=("laminar", "constant"),
                required=False,
                default="laminar",
                default_reason="gaps of spools, pistons and seats leak in laminar flow",
            ),
            positive("time", "Time after which the pressure is wanted.", "s", "t", required=False),
            pressure("lowest_pressure", "Lowest pressure allowed, to get the holding time.", "p_min", required=False),
        ),
        checks=(
            Check(
                "limit_below_start",
                "hard",
                "The lowest pressure must be below the start pressure.",
                lambda v: v["lowest_pressure"] is None or v["lowest_pressure"] < v["start_pressure"],
                hint="Check that the two pressures were not swapped.",
            ),
        ),
        outputs=(
            Output("initial_rate", "Fall of the pressure at the start.", "bar/s", "r_0"),
            Output("pressure_after", "Pressure after the time.", "bar", "p"),
            Output("holding_time", "Time until the lowest pressure is reached.", "s", "t_h"),
            Output("pressure_lost", "Pressure lost in the time.", "bar", "Δp"),
            Output("time_constant", "Start pressure over the rate at the start.", "s", "τ"),
        ),
        formulas=(
            "r_0 = K·Q_l/V",
            "τ = p_0/r_0",
            "p = p_0·e^(−t/τ) (laminar), p_0·(1 − t/τ) (constant)",
            "t_h = τ·ln(p_0/p_min) (laminar), τ·(1 − p_min/p_0) (constant)",
            "Δp = p_0 − p",
        ),
        assumptions=("The volume does not move: a locked cylinder on a stiff stop. Constant temperature.",),
        limitations=(
            "Cooling oil loses pressure too, often more than the leakage does; that is not counted.",
            "With an accumulator in the circuit use its volume and mechanical/F-6101 instead.",
        ),
        sources=(MECHANICS, AALTO_FLOW),
        related=("mechanical/F-8102", "mechanical/F-1406", "mechanical/F-6102"),
        formula=_formula,
    )
)

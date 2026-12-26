"""mechanical/Z-3111 — peak acceleration and jerk of a soft start ramp."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import RAMPS

CALC_ID = "mechanical/Z-3111"


def _formula(v, ctx):
    shape, share = v["shape"], v["rounding_share"]
    if (share is not None) != (shape == "trapezoid"):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a trapezoid, and only a trapezoid, needs rounding_share.",
            hint="Check the shape.",
        )
    if shape == "trapezoid":
        peak, sharp = 1.0 / (1.0 - share), 1.0 / (share * (1.0 - share))
    else:
        peak = {"constant": 1.0, "triangle": 2.0, "half_sine": math.pi / 2.0}[shape]
        sharp = {"constant": None, "triangle": 4.0, "half_sine": math.pi**2 / 2.0}[shape]
    change, time = v["speed_change"], v["ramp_time"]
    out = {
        "peak_acceleration": peak * change / time,
        "mean_acceleration": change / time,
        "peak_factor": peak,
        "distance": change * time / 2.0,
    }
    if sharp is not None:
        out["jerk"] = sharp * change / time**2
    least = []
    if v["allowed_acceleration"] is not None:
        least.append(peak * change / v["allowed_acceleration"])
    if v["allowed_jerk"] is not None:
        if sharp is None:
            ctx.warn(
                "jerk_unlimited",
                "Constant acceleration starts with a jump: no ramp time keeps the jerk within a limit.",
            )
        else:
            least.append(math.sqrt(sharp * change / v["allowed_jerk"]))
    if least:
        out["shortest_time"] = max(least)
        if time < max(least) * (1.0 - 1e-9):
            ctx.warn("ramp_too_short", "The ramp is shorter than the allowed values need.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Peak acceleration and jerk of a soft start ramp",
        version="1.0.0",
        summary="Peak acceleration, jerk and distance of a start or stop ramp with constant, triangular, half sine or trapezoidal acceleration, and the shortest ramp for an allowed acceleration or jerk.",
        keywords=(
            "soft start",
            "S curve",
            "start ramp",
            "peak acceleration",
            "jerk",
            "controlled start",
            "软起动",
            "S 形曲线",
            "起动曲线",
            "峰值加速度",
            "加加速度",
        ),
        inputs=(
            Param(
                "speed_change",
                "Change of speed over the ramp.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("ramp_time", "Time of the ramp.", unit="s", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shape",
                "Course of the acceleration: constant, a triangle, a half sine wave, or a trapezoid.",
                kind="choice",
                choices=("constant", "triangle", "half_sine", "trapezoid"),
            ),
            Param(
                "rounding_share",
                "Share of the ramp time in which the acceleration rises, equal to that in which it falls; only for the trapezoid.",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.5,
            ),
            Param(
                "allowed_acceleration",
                "Greatest allowed acceleration, for example from mechanical/Z-3103.",
                unit="m/s**2",
                symbol="a_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_jerk",
                "Greatest allowed jerk.",
                unit="m/s**3",
                symbol="j_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("peak_acceleration", "Greatest acceleration.", "m/s**2", "a_max"),
            Output("mean_acceleration", "Mean acceleration.", "m/s**2", "a_m"),
            Output("peak_factor", "Greatest over mean acceleration.", "1", "k_a"),
            Output(
                "jerk", "Greatest jerk; not given for constant acceleration, where it has no limit.", "m/s**3", "j_max"
            ),
            Output("distance", "Distance covered during the ramp from or to standstill.", "m", "s"),
            Output("shortest_time", "Shortest ramp of this shape within the allowed values.", "s", "T_min"),
        ),
        formulas=(
            "a_max = k_a·V/T, s = V·T/2",
            "k_a = 1, 2, π/2, 1/(1 − r)",
            "j_max = 4·V/T², π²·V/(2·T²), V/(r·(1 − r)·T²)",
        ),
        assumptions=(
            "The drive follows the ramp exactly.",
            "The course is the same forwards and backwards, so the mean speed is half the change.",
        ),
        limitations=("The belt needs time to pass the start on along its length: compare with mechanical/Z-3201.",),
        sources=(RAMPS,),
        related=(
            "mechanical/Z-3102",
            "mechanical/Z-3103",
            "mechanical/Z-3201",
            "mechanical/Z-5403",
        ),
        formula=_formula,
    )
)

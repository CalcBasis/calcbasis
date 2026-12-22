"""mechanical/F-8307 — ramp time and swinging of an axis."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-8307"

RAMP = Source(
    title="CalcBasis derivation: mass on a spring whose base is brought to a speed by an even ramp",
    license_status="own_derivation",
    note="The swinging left after the ramp is that of two equal and opposite steps of the acceleration, one ramp time apart.",
)


def _formula(v, ctx):
    omega = 2.0 * math.pi * v["natural_frequency"]
    speed, allowed = 1000.0 * v["speed"], v["allowed_swing"]  # mm/s, mm
    least = 2.0 * speed / (omega * omega * allowed)
    ramp = v["ramp_time"] / 1000.0 if v["ramp_time"] is not None else least
    largest = 2.0 * speed / (omega * omega * ramp)
    out = {
        "least_ramp_time": 1000.0 * least,
        "period": 1000.0 / v["natural_frequency"],
        "used_ramp_time": 1000.0 * ramp,
        "acceleration": speed / ramp / 1000.0,
        "largest_swing": largest,
        "swing_after_ramp": largest * abs(math.sin(omega * ramp / 2.0)),
        "lag_during_ramp": speed / ramp / omega**2,
    }
    if largest > allowed * (1.0 + 1e-9):
        ctx.warn("ramp_is_short", "With this ramp the axis can swing by more than allowed after the ramp.")
    settle = 0.0
    if v["damping_ratio"] > 0.0:
        settle = max(0.0, math.log(largest / allowed)) / (v["damping_ratio"] * omega)
        out["settling_time"] = 1000.0 * settle
    if v["stroke"] is not None:
        stroke = v["stroke"]
        if stroke >= speed * ramp:
            out["positioning_time"] = 1000.0 * (stroke / speed + ramp + settle)
        else:
            # the axis brakes before it has reached its speed; same acceleration
            out["positioning_time"] = 1000.0 * (2.0 * math.sqrt(stroke * ramp / speed) + settle)
            ctx.warn("speed_is_not_reached", "The stroke is too short for the full speed: the axis brakes halfway.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shortest ramp for a hydraulic axis from its natural frequency",
        version="1.0.0",
        summary=(
            "Shortest time to bring a hydraulic axis to its speed, or to a stop, so that the load swings by no "
            "more than an allowed amount afterwards, from the natural frequency, with the acceleration and the "
            "time for a stroke."
        ),
        keywords=(
            "ramp time from natural frequency",
            "shortest acceleration time hydraulic axis",
            "load swings after stop",
            "positioning time servo cylinder",
            "residual vibration ramp",
            "斜坡时间",
            "最短加速时间",
            "固有频率加减速",
            "停车后晃动",
            "伺服缸定位时间",
        ),
        inputs=(
            positive("natural_frequency", "Lowest natural frequency of the axis with its load.", "Hz", "f_0"),
            positive("speed", "Speed reached at the end of the ramp.", "m/s", "v"),
            positive("allowed_swing", "Swinging allowed after the ramp, to one side.", "mm", "s_a"),
            positive(
                "ramp_time", "Ramp time to check; without it the shortest one is used.", "ms", "t_R", required=False
            ),
            Param(
                "damping_ratio",
                "Damping ratio, to get the time until the swinging has died down.",
                symbol="D",
                required=False,
                default=0.0,
                default_reason="no damping",
                hard_min=0.0,
                hard_max=0.3,
            ),
            positive("stroke", "Stroke, to get the time for the whole movement.", "mm", "s", required=False),
        ),
        outputs=(
            Output("least_ramp_time", "Shortest ramp that keeps the allowed swinging at any phase.", "ms", "t_min"),
            Output("used_ramp_time", "Ramp used for the values below.", "ms", "t_r"),
            Output("acceleration", "Acceleration on the ramp.", "m/s**2", "a"),
            Output("largest_swing", "Greatest swinging this ramp can leave.", "mm", "s_max"),
            Output("swing_after_ramp", "Swinging at exactly this ramp and frequency.", "mm", "s_R"),
            Output("lag_during_ramp", "Mean distance by which the load lags on the ramp.", "mm", "s_n"),
            Output("period", "Period of the swinging: a ramp of just this length leaves none.", "ms", "T_0"),
            Output("settling_time", "Time until the swinging has fallen to the allowed amount.", "ms", "t_b"),
            Output("positioning_time", "Time for the stroke with both ramps and the settling.", "ms", "t_s"),
        ),
        formulas=(
            "ω = 2π·f_0, T_0 = 1/f_0",
            "t_min = 2·v/(ω²·s_a)",
            "a = v/t_r, s_n = a/ω²",
            "s_max = 2·a/ω², s_R = s_max·|sin(ω·t_r/2)|",
            "t_b = ln(s_max/s_a)/(D·ω) ≥ 0",
            "s ≥ v·t_r: t_s = s/v + t_r + t_b; else t_s = 2·√(s·t_r/v) + t_b",
        ),
        assumptions=(
            ("One mass on one spring; the ramp has constant acceleration and starts at rest."),
            ("The damping is small and is left out while the ramp lasts."),
        ),
        limitations=(
            ("A ramp of exactly one period works only as long as mass and position do not change."),
            (
                "The valve must be faster than the axis, and the pressure must be enough for the acceleration: "
                "see mechanical/F-8306 and mechanical/F-3009."
            ),
            ("A ramp with rounded corners swings less than this."),
        ),
        sources=(RAMP,),
        related=(
            "mechanical/F-8301",
            "mechanical/F-8306",
            "mechanical/F-3009",
            "mechanical/F-8203",
        ),
        formula=_formula,
    )
)

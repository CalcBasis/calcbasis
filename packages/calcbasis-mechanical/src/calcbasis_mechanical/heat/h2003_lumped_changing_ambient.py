"""mechanical/H-2003 — body of even temperature in changing surroundings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import _ahtt, positive, scope_error, temperature
from ._transient import LUMPED

CALC_ID = "mechanical/H-2003"


AHTT_RAMP = _ahtt(
    "Section 5.2, equations 5.12 to 5.14, example 5.1",
    "Read for the thermometer in a bath that warms at a steady rate; the sine is derived here from the same equation.",
)


def _formula(v, ctx):
    constant, time, base = v["time_constant"], v["time"], v["ambient_temperature"]
    start = v["initial_temperature"] if v["initial_temperature"] is not None else base
    needs = ("ramp_rate",) if v["change"] == "ramp" else ("amplitude", "period")
    if any(v[n] is None for n in needs):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a {v['change']} needs {' and '.join(needs)}.", hint="Give all of them."
        )
    fade = math.exp(-time / constant)
    if v["change"] == "ramp":
        rate = v["ramp_rate"] / 60.0
        around = base + rate * time
        body = around - rate * constant + (start - base + rate * constant) * fade
        out = {"steady_lag": constant, "steady_error": -rate * constant}
    else:
        omega = 2.0 * math.pi / v["period"]
        damping = 1.0 / math.hypot(1.0, omega * constant)
        swing, lag = damping * v["amplitude"], math.atan(omega * constant) / omega
        around = base + v["amplitude"] * math.sin(omega * time)
        body = base + swing * math.sin(omega * (time - lag)) + (start - base + swing * math.sin(omega * lag)) * fade
        out = {"steady_lag": lag, "body_amplitude": swing, "damping": damping}
    if min(around, body) < -273.15:
        raise scope_error(CALC_ID, "the temperature falls below absolute zero.", "Check the rate and the time.")
    return {**out, "temperature": body, "ambient_now": around, "error": body - around}


register(
    Calculation(
        id=CALC_ID,
        name="Sensor or body in surroundings that drift or swing: lag and damping",
        version="1.0.0",
        summary=(
            "Temperature, lag and damping of a thermometer, a tank or a building part of even temperature when "
            "its surroundings warm at a steady rate or swing like a sine: the error of a sensor, the swing of a "
            "store over the day."
        ),
        keywords=(
            "thermometer lag ramp",
            "sensor dynamic error",
            "first order response sinusoidal ambient temperature",
            "thermocouple response error",
            "damping of daily temperature swing",
            "温度计滞后",
            "热电偶动态误差",
            "环境温度正弦变化",
            "线性升温滞后",
            "温度波动衰减",
        ),
        inputs=(
            Param(
                "change",
                "Surroundings that change at a steady rate (ramp) or swing about a mean (sine).",
                kind="choice",
                choices=("ramp", "sine"),
            ),
            positive("time_constant", "Time constant of the body, m·c/(h·A); mechanical/V-9018 gives it.", "s", "τ_c"),
            temperature(
                "ambient_temperature",
                "Temperature of the surroundings at the start (ramp), or their mean (sine).",
                "t_f",
            ),
            Param(
                "ramp_rate",
                "Change of the surroundings per time, for a ramp.",
                unit="delta_degC/min",
                symbol="b",
                required=False,
            ),
            positive(
                "amplitude",
                "Greatest departure of the surroundings from their mean, for a sine.",
                "delta_degC",
                "Δt_f",
                required=False,
            ),
            positive("period", "Time of one full swing, for a sine.", "s", "τ_p", required=False),
            temperature(
                "initial_temperature",
                "Temperature of the body at the start; that of the surroundings when left out.",
                "t_i",
                required=False,
            ),
            Param("time", "Time since the start.", unit="s", symbol="τ", hard_min=0.0),
        ),
        outputs=(
            Output("temperature", "Temperature of the body at the time.", "degC", "t"),
            Output("ambient_now", "Temperature of the surroundings at the time.", "degC", "t_a"),
            Output("error", "Body less surroundings at the time.", "delta_degC", "Δt"),
            Output("steady_lag", "Time by which the body follows once the start is forgotten.", "s", "τ_l"),
            Output("steady_error", "Error of the ramp once the start is forgotten.", "delta_degC", "Δt_e"),
            Output(
                "body_amplitude", "Swing of the body about the mean once the start is forgotten.", "delta_degC", "Δt_b"
            ),
            Output("damping", "Swing of the body over that of the surroundings.", "1", "x_d"),
        ),
        formulas=(
            "t_a = t_f + b·τ (ramp), t_f + Δt_f·sin(ω·τ), ω = 2·π/τ_p (sine)",
            "ramp: t = t_a − b·τ_c + (t_i − t_f + b·τ_c)·exp(−τ/τ_c), τ_l = τ_c, Δt_e = −b·τ_c",
            "x_d = 1/√(1 + (ω·τ_c)²), Δt_b = x_d·Δt_f, τ_l = arctan(ω·τ_c)/ω",
            "sine: t = t_f + Δt_b·sin(ω·(τ − τ_l)) + (t_i − t_f + Δt_b·sin(ω·τ_l))·exp(−τ/τ_c)",
            "Δt = t − t_a",
        ),
        assumptions=("The body has one temperature inside and a constant time constant.",),
        limitations=(
            "Walls that damp the swing inside themselves need mechanical/H-2103.",
            "The swing starts at its mean and rises first.",
        ),
        sources=(
            LUMPED,
            AHTT_RAMP,
        ),
        related=(
            "mechanical/V-9018",
            "mechanical/H-2103",
        ),
        formula=_formula,
    )
)

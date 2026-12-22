"""mechanical/F-8306 — gain and errors of a hydraulic position loop."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-8306"

LOOP_STABILITY = Source(
    title="Designing closed-loop circuits for stability",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics/hydraulic-valves/article/21885225/"
    "designing-closedloop-circuits-for-stability",
    note="Read for the loop gain 2·δ·ω over the gain margin, with a damping of about 0.2 and a margin of 2.5, for the "
    "following error v/K_v and for the time constant 1/K_v.",
)
LOOP_GAINS = Source(
    title="How to calculate allowable loop gains for position-control servos",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/sensors-software/controls-instrumentation/article/21884735/"
    "how-to-calculate-allowable-loop-gains-for-position-control-servos",
    note="Read for the second limit from the valve: 2.39 × its frequency in Hz.",
)
VALVE_FACTOR = 2.39


def _formula(v, ctx):
    omega = 2.0 * math.pi * v["natural_frequency"]
    limit = 2.0 * v["damping_ratio"] * omega
    allowed = limit / v["gain_margin"]
    if v["valve_frequency"] is not None:
        allowed = min(allowed, VALVE_FACTOR * v["valve_frequency"])
    gain = allowed if v["loop_gain"] is None else v["loop_gain"]
    if gain >= limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a loop gain of {gain:.4g} 1/s is at or above the stability limit of {limit:.4g} 1/s: the drive "
            "would swing. No result is returned.",
            hint="Lower the gain, or stiffen the drive so that its natural frequency rises.",
        )
    if gain > allowed * (1.0 + 1e-9):
        ctx.warn("gain_high", f"The loop gain is above the allowed {allowed:.4g} 1/s: expect overshoot and ringing.")
    out = {
        "allowed_gain": allowed,
        "stability_limit": limit,
        "used_gain": gain,
        "time_constant": 1000.0 / gain,
        "remaining_margin": limit / gain,
    }
    if v["speed"] is not None:
        out["following_error"] = 1000.0 * v["speed"] / gain
    if v["maximum_speed"] is not None:
        out["position_error"] = 1000.0 * v["valve_error"] * v["maximum_speed"] / gain
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic position control: loop gain, following error and position error",
        version="1.0.0",
        summary=(
            "Highest loop gain of a servo or proportional cylinder drive in position control from its natural "
            "frequency and damping, with the following error at a speed and the position error from the faults of "
            "the valve."
        ),
        keywords=(
            "loop gain",
            "velocity gain",
            "position control",
            "following error",
            "positioning accuracy",
            "servo cylinder",
            "gain margin",
            "velocity error",
            "开环增益",
            "速度增益",
            "跟随误差",
            "定位误差",
            "位置闭环",
            "电液伺服位置控制",
        ),
        inputs=(
            positive(
                "natural_frequency",
                "Natural frequency of the drive with its load, from mechanical/F-8301 or mechanical/F-8303.",
                "Hz",
                "f_0",
            ),
            positive(
                "damping_ratio",
                "Damping ratio of the drive.",
                "1",
                "δ",
                required=False,
                default=0.2,
                default_reason="usual value for hydraulic drives",
                hard_max=1.0,
            ),
            Param(
                "gain_margin",
                "How many times the gain could rise before the drive swings.",
                symbol="g",
                required=False,
                default=2.5,
                default_reason="value of the source",
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            positive(
                "valve_frequency",
                "Frequency of the valve at 90° phase lag, as a second limit.",
                "Hz",
                "f_v",
                required=False,
            ),
            positive("loop_gain", "Loop gain used, if it is not the allowed one.", "1/s", "K_u", required=False),
            positive(
                "speed", "Speed at which the drive follows, to get the following error.", "m/s", "v", required=False
            ),
            positive(
                "maximum_speed",
                "Speed at full valve signal, to get the position error.",
                "m/s",
                "v_max",
                required=False,
            ),
            Param(
                "valve_error",
                "Hysteresis, dead band and drift of the valve as a share of the full signal.",
                symbol="x_v",
                required=False,
                default=0.06,
                default_reason="value of the source for all valve and load faults together",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("allowed_gain", "Highest loop gain with the margin.", "1/s", "K_v"),
            Output("following_error", "Distance the drive lags behind at the speed.", "mm", "e_f"),
            Output("position_error", "Error at standstill from the faults of the valve.", "mm", "e_p"),
            Output("time_constant", "Time constant of the loop.", "ms", "T_v"),
            Output("stability_limit", "Gain at which the drive would swing.", "1/s", "K_c"),
            Output("used_gain", "Loop gain of the errors.", "1/s", "K_u"),
            Output("remaining_margin", "Stability limit over the gain used.", "1", "g_u"),
        ),
        formulas=(
            "K_c = 2·δ·2·π·f_0",
            "K_v = min(K_c/g, 2.39·f_v)",
            "T_v = 1/K_u, g_u = K_c/K_u",
            "e_f = v/K_u",
            "e_p = x_v·v_max/K_u",
        ),
        assumptions=(
            ("Proportional controller, and a drive that acts as an integrator with one weakly damped swing."),
            ("Without a given gain the errors use the allowed one."),
        ),
        limitations=(
            ("Feed-forward and state feedback reach higher gains and smaller following errors; they are not covered."),
            ("The damping of a drive changes with valve opening and friction. Set the final gain on the machine."),
        ),
        sources=(
            LOOP_STABILITY,
            LOOP_GAINS,
        ),
        related=(
            "mechanical/F-8301",
            "mechanical/F-8303",
            "mechanical/F-4402",
            "mechanical/F-4403",
        ),
        formula=_formula,
    )
)

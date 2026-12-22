"""mechanical/F-4410 — position error from hysteresis, resolution and overlap of the valve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-4410"

SHARES = ("hysteresis", "repeatability", "resolution", "zero_drift", "overlap")


def _formula(v, ctx):
    speed = 1000.0 * v["full_flow"] / (6.0 * v["piston_area"])
    scale = speed / v["loop_gain"]
    parts = {name: v[name] * scale for name in SHARES}
    parts["hysteresis"] /= 2.0
    sensor = v["sensor_error"]
    errors = [*parts.values(), sensor]
    total, likely = sum(errors), math.sqrt(sum(e * e for e in errors))
    out = {
        "full_speed": speed / 1000.0,
        **{f"{name}_error": value for name, value in parts.items()},
        "largest_error": total,
        "likely_error": likely,
        "error_per_percent": 0.01 * scale,
    }
    allowed = v["allowed_error"]
    if allowed is not None:
        if total > allowed * (1.0 + 1e-9):
            ctx.warn("error_too_large", "In the worst case the axis stops farther off than allowed.")
        if allowed > sensor:
            out["needed_loop_gain"] = (total - sensor) * v["loop_gain"] / (allowed - sensor)
        else:
            ctx.warn("sensor_too_coarse", "The sensor alone uses up the allowed error; no loop gain can help.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Positioning error of a hydraulic axis from valve hysteresis, resolution and overlap",
        version="1.0.0",
        summary=(
            "How far a hydraulic positioning axis can stop beside its target because of the hysteresis, "
            "repeatability, resolution, zero drift and overlap of its proportional or servo valve, with the worst "
            "case, the likely error and the loop gain an allowed error needs."
        ),
        keywords=(
            "positioning error valve hysteresis",
            "proportional valve hysteresis accuracy",
            "valve resolution position error",
            "servo axis accuracy",
            "zero drift position error",
            "滞环 定位误差",
            "比例阀 重复精度 定位精度",
            "阀分辨率 定位精度",
            "零漂 定位误差",
            "死区 定位误差",
        ),
        inputs=(
            positive(
                "full_flow", "Flow of the valve at full signal and at the pressure drop in the axis.", "L/min", "Q_m"
            ),
            positive("piston_area", "Area of the piston.", "cm**2", "A"),
            positive("loop_gain", "Velocity gain of the position loop.", "1/s", "K_v"),
            Param(
                "hysteresis",
                "Hysteresis of the valve, full width as a share of the full signal.",
                symbol="x_h",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "repeatability",
                "Repeatability of the valve, share of the full signal.",
                symbol="x_r",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "resolution",
                "Resolution or response sensitivity, share of the full signal.",
                symbol="x_a",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "zero_drift",
                "Shift of the zero point with temperature and pressure, share of the full signal.",
                symbol="x_n",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "overlap",
                "Overlap on one side that is not compensated, share of the full signal.",
                symbol="x_o",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "sensor_error",
                "Error of the position sensor.",
                unit="mm",
                symbol="e_s",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
            ),
            positive("allowed_error", "Allowed error of the position.", "mm", "e_all", required=False),
        ),
        outputs=(
            Output("full_speed", "Speed of the axis at full signal.", "m/s", "v_m"),
            Output("hysteresis_error", "Error from the hysteresis, to each side.", "mm", "e_h"),
            Output("repeatability_error", "Error from the repeatability.", "mm", "e_r"),
            Output("resolution_error", "Error from the resolution.", "mm", "e_a"),
            Output("zero_drift_error", "Error from the zero drift.", "mm", "e_n"),
            Output("overlap_error", "Error from the overlap.", "mm", "e_o"),
            Output("largest_error", "Worst case: all errors on the same side.", "mm", "e_max"),
            Output("likely_error", "Root of the sum of the squares.", "mm", "e_g"),
            Output("error_per_percent", "Error for each percent of the valve signal.", "mm", "e_1"),
            Output("needed_loop_gain", "Loop gain that keeps the worst case within the allowed error.", "1/s", "K_n"),
        ),
        formulas=(
            "v_m = Q_m/A",
            "e_h = (x_h/2)·v_m/K_v",
            "e_r = x_r·v_m/K_v, e_a = x_a·v_m/K_v, e_n = x_n·v_m/K_v, e_o = x_o·v_m/K_v",
            "e_max = e_h + e_r + e_a + e_n + e_o + e_s",
            "e_g = √(e_h² + e_r² + e_a² + e_n² + e_o² + e_s²)",
            "e_1 = 0.01·v_m/K_v",
            "K_n = K_v·(e_max − e_s)/(e_all − e_s)",
        ),
        assumptions=(
            (
                "The controller is proportional: at rest the position error times the gain gives the signal that "
                "the valve needs."
            ),
            ("The flow of the valve is in proportion to its signal."),
        ),
        limitations=(
            ("The loop gain is limited by the natural frequency of the axis: check it with mechanical/F-8306."),
            ("Friction, leakage and outside forces add an error of their own, see mechanical/F-8308."),
            (
                "An integral part in the controller removes a steady shift, but can make the axis hunt around the "
                "hysteresis."
            ),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-8306",
            "mechanical/F-8308",
            "mechanical/F-4403",
        ),
        formula=_formula,
    )
)

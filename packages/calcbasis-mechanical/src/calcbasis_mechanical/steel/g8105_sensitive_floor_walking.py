"""mechanical/G-8105 — walking response of floors for sensitive equipment, resonance and footfall impulses."""

from __future__ import annotations

from math import exp, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

WALKING = {
    "very_slow": (1.25, None, None, None),
    "slow": (1.60, 0.10, 6.0, 8.0),
    "moderate": (1.85, 0.09, 7.0, 9.0),
    "fast": (2.10, 0.08, 8.0, 10.0),
}


CALC_ID = "mechanical/G-8105"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _resonant(frequency, gamma, scale):
    decay = exp(-gamma * frequency) / scale
    return 21.5 * decay, 7.2 * decay, 175e6 * decay / sqrt(frequency)


def _impulse(frequency, step, damping, weight):
    scale = damping * weight
    build = 1.0 - exp(-2.0 * pi * damping * frequency / step)
    return (
        308.0 / weight * step**1.43 / frequency**0.3,
        7.93 / scale * step**2.43 / frequency**1.3 * build,
        252e6 / scale * step**2.43 / frequency**1.8 * build,
    )


def _formula(v, ctx):
    frequency, damping = v["natural_frequency"], v["damping_ratio"]
    weight = v["effective_weight"] * 1e3 / 4.4482216152605
    step, gamma, low, high = WALKING[v["walking_speed"]]
    if low is None or frequency > high:
        kind, result = 1.0, _impulse(frequency, step, damping, weight)
    else:
        if frequency < 3.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the natural frequency is {frequency:.2f} Hz. Below 3 Hz the first harmonic of walking can cause "
                "resonance, and the method does not cover it. No result is returned.",
                hint="Use the walking check for low-frequency floors, G-8103 or G-8104.",
            )
        if frequency <= low:
            kind, result = 0.0, _resonant(frequency, gamma, damping * weight)
        else:
            kind = (frequency - low) / (high - low)
            first, last = _resonant(low, gamma, damping * weight), _impulse(high, step, damping, weight)
            result = tuple(a + kind * (b - a) for a, b in zip(first, last, strict=True))
            ctx.warn(
                "intermediate_range",
                f"The frequency lies between {low:g} and {high:g} Hz. The result is interpolated between resonance and impulse response.",
            )
    place = v["mode_shape_equipment"] * v["mode_shape_walker"]
    out = {
        "peak_acceleration_ratio": place * result[0] * 100.0,
        "peak_acceleration": place * result[0] * 9.80665,
        "narrowband_acceleration_ratio": place * result[1] * 100.0,
        "third_octave_velocity": place * result[2] * 25.4e-6,
        "impulse_share": kind,
        "step_frequency": step,
    }
    if v["velocity_limit"] is not None:
        out["velocity_use"] = out["third_octave_velocity"] / v["velocity_limit"]
        if out["velocity_use"] > 1.0:
            ctx.warn("velocity_exceeded", "The predicted velocity is above the limit of the equipment.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="High-frequency floor: response to walking near sensitive equipment",
        version="1.0.0",
        summary="Peak acceleration, narrowband acceleration and one-third octave velocity of a steel-framed floor bay from a person walking, by resonance or by single footfall impulses.",
        keywords=(
            "high frequency floor vibration",
            "footfall impulse response",
            "sensitive equipment floor vibration",
            "one-third octave velocity walking",
            "generic vibration criteria floor",
            "peak acceleration footstep impulse",
            "laboratory floor vibration",
            "AISC Design Guide 11 chapter 6",
            "高频楼盖",
            "脉冲响应 楼盖",
            "精密设备 楼板振动",
            "人行 峰值加速度 高频",
        ),
        inputs=(
            Param(
                "natural_frequency",
                "Lowest natural frequency of the bay.",
                unit="Hz",
                symbol="f_n",
                hard_max=40.0,
                **_POS,
            ),
            Param(
                "effective_weight",
                "Effective weight of the floor bay in its first mode. It is twice the weight of the modal mass.",
                unit="kN",
                symbol="W",
                **_POS,
            ),
            Param(
                "damping_ratio",
                "Viscous damping ratio of the floor with its fit-out.",
                unit="1",
                symbol="β",
                hard_max=0.2,
                **_POS,
            ),
            Param(
                "walking_speed",
                "very_slow: 1.25 steps per second, in small rooms. slow: 1.6. moderate: 1.85. fast: 2.1, in corridors.",
                kind="choice",
                choices=("very_slow", "slow", "moderate", "fast"),
            ),
            Param(
                "mode_shape_equipment",
                "Mode shape at the equipment over that at the middle of the bay.",
                unit="1",
                symbol="φ_e",
                default=1.0,
                default_reason="Equipment at the middle of the bay.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "mode_shape_walker",
                "Largest mode shape along the walking path over that at the middle of the bay.",
                unit="1",
                symbol="φ_w",
                default=1.0,
                default_reason="Path through the middle of the bay.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "velocity_limit",
                "Largest one-third octave RMS velocity that the equipment allows.",
                unit="mm/s",
                symbol="V_lim",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("third_octave_velocity", "One-third octave velocity, RMS.", "mm/s", "V_1/3"),
            Output("velocity_use", "Velocity over its limit.", "1", "U_V"),
            Output("peak_acceleration", "Peak acceleration.", "m/s**2", "a_p"),
            Output("peak_acceleration_ratio", "Peak acceleration in percent of gravity.", "%", "a_p/g"),
            Output(
                "narrowband_acceleration_ratio",
                "Largest narrowband spectral acceleration, RMS, in percent of gravity.",
                "%",
                "A_NB/g",
            ),
            Output(
                "impulse_share",
                "0 for resonance, 1 for footfall impulses, between them when interpolated.",
                "1",
                "s",
                intermediate=True,
            ),
            Output("step_frequency", "Step frequency used.", "Hz", "f_step", intermediate=True),
        ),
        formulas=(
            "W in lbf, a and A as a part of g, V in 10⁻⁶ in/s",
            "resonance (f_n ≤ f_L): a_p = 21.5·e^(−γ·f_n)/(β·W)",
            "A_NB = 7.2·e^(−γ·f_n)/(β·W), V_1/3 = 175·10⁶·e^(−γ·f_n)/(β·W·√(f_n))",
            "impulse (f_n > f_U): a_p = 308·f_step^1.43/(W·f_n^0.3)",
            "A_NB = 7.93·f_step^2.43·(1 − e^(−2·π·β·f_n/f_step))/(β·W·f_n^1.3)",
            "V_1/3 = 252·10⁶·f_step^2.43·(1 − e^(−2·π·β·f_n/f_step))/(β·W·f_n^1.8)",
            "f_L < f_n ≤ f_U: linear between resonance at f_L and impulse at f_U",
            "at the equipment: value at mid-bay·φ_e·φ_w",
        ),
        assumptions=(
            "The constants hold for a person of 168 lb (747 N).",
            "About one in ten measured responses is above these predictions, by calibration.",
            "For very slow walking only impulses count.",
            "The lower and upper limits are 6 and 8 Hz for slow, 7 and 9 Hz for moderate, and 8 and 10 Hz for fast walking.",
        ),
        limitations=(
            "The method needs the natural frequency and the effective weight of the bay from a separate floor calculation.",
            "Damping has a large effect on the result, and it is hard to predict.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="B. Davis and D. Liu, Walking-induced vibration of steel-framed floors supporting sensitive equipment, Engineering Journal, third quarter 2019",
                publisher="American Institute of Steel Construction",
                url="https://ej.aisc.org/index.php/engj/article/view/1151",
                license_status="method_cited",
                section="Equations 9, 14, 22, 26, 29, 31 and 33 to 37; Tables 1 and 3",
                note="Resonant and impulse response, interpolation between them and the mode shape factors. Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-8101",
            "mechanical/G-8103",
            "mechanical/G-8104",
        ),
        formula=_formula,
    )
)

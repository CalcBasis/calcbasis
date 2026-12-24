"""mechanical/K-2506 — time until a crane girder stops to swing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DYNAMICS, positive

CALC_ID = "mechanical/K-2506"


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: '{name}' is missing for this method.",
                hint="Give the damping ratio, or two measured amplitudes and the number of swings between them.",
            )


def _formula(v, ctx):
    if v["method"] == "measured":
        _need(v, "first_amplitude", "later_amplitude", "swings")
        if v["later_amplitude"] >= v["first_amplitude"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the later amplitude is not smaller than the first one.",
                hint="Take both amplitudes from the free swing after the drive has stopped.",
            )
        drop = math.log(v["first_amplitude"] / v["later_amplitude"]) / v["swings"]
        ratio = drop / math.hypot(2.0 * math.pi, drop)
    else:
        _need(v, "damping_ratio")
        ratio = v["damping_ratio"] / 100.0
        drop = 2.0 * math.pi * ratio / math.sqrt(1.0 - ratio**2)
    count = max(0.0, math.log(v["start_amplitude"] / v["end_amplitude"]) / drop)
    time = count / v["frequency"]
    result = {
        "decrement": drop,
        "damping": 100.0 * ratio,
        "swing_ratio": math.exp(-drop),
        "swing_count": count,
        "decay_time": time,
        "half_time": math.log(2.0) / drop / v["frequency"],
        "largest_acceleration": (2.0 * math.pi * v["frequency"]) ** 2 * v["start_amplitude"] / 1000.0,
    }
    if v["wait"] is not None:
        result["left_amplitude"] = v["start_amplitude"] * math.exp(-drop * v["frequency"] * v["wait"])
    if v["time_limit"] is not None and time > v["time_limit"]:
        ctx.warn("too_long", "The girder swings longer than the limit allows.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Time for a crane girder to stop vibrating",
        version="1.0.0",
        summary="Time and number of swings until the vertical vibration of a crane girder has died down to a small amplitude, with the damping given or found from a measured curve.",
        keywords=(
            "crane girder vibration decay time",
            "logarithmic decrement crane girder",
            "damping ratio from measurement",
            "bridge crane bounce damping",
            "主梁 振动 衰减时间",
            "对数衰减率 阻尼比",
            "起重机 动刚度 衰减",
        ),
        inputs=(
            Param(
                "method",
                "Damping ratio as input (given), or from two amplitudes of a measured curve (measured).",
                kind="choice",
                choices=("given", "measured"),
            ),
            positive("frequency", "Frequency of the vibration.", "Hz", "f"),
            Param(
                "damping_ratio",
                "Damping ratio, only for the method given.",
                unit="percent",
                symbol="ζ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            positive("first_amplitude", "Measured amplitude at the start.", "mm", "A_a", required=False),
            positive("later_amplitude", "Measured amplitude some swings later.", "mm", "A_b", required=False),
            positive("swings", "Number of full swings between both.", None, "N_m", required=False),
            positive("start_amplitude", "Amplitude at which the decay starts.", "mm", "A_0"),
            positive("end_amplitude", "Amplitude at which the vibration counts as gone.", "mm", "A_1"),
            positive("wait", "Time after which you want the amplitude.", "s", "t_w", required=False),
            positive("time_limit", "Longest time that you allow.", "s", "t_l", required=False),
        ),
        outputs=(
            Output("decrement", "Logarithmic decrement.", "1", "δ"),
            Output("damping", "Damping ratio.", "percent", "ζ_1"),
            Output("swing_ratio", "Amplitude of a swing over that of the swing before.", "1", "q"),
            Output("swing_count", "Number of swings until the vibration is gone.", "1", "N"),
            Output("decay_time", "Time until then.", "s", "t"),
            Output("half_time", "Time in which the amplitude halves.", "s", "t_h"),
            Output("largest_acceleration", "Largest acceleration at the start.", "m/s**2", "a"),
            Output("left_amplitude", "Amplitude after the asked time.", "mm", "A_w"),
        ),
        formulas=(
            "Given: δ = 2·π·ζ/√(1 − ζ²), ζ_1 = ζ",
            "Measured: δ = ln(A_a/A_b)/N_m, ζ_1 = δ/√(4·π² + δ²)",
            "N = ln(A_0/A_1)/δ, t = N/f, q = e^(−δ)",
            "t_h = ln 2/(δ·f), A_w = A_0·e^(−δ·f·t_w)",
            "a = (2·π·f)²·A_0",
        ),
        assumptions=(
            "One vibration shape swings freely, and its damping grows with the speed of the motion.",
            "The frequency is the one you would measure, with damping.",
        ),
        limitations=(
            "Friction in joints and ropes does not follow this rule. Small amplitudes can last longer or stop sooner.",
            "Damping of steel cranes varies a lot. Measure it if the answer matters.",
        ),
        sources=(DYNAMICS,),
        related=("mechanical/K-2505", "mechanical/K-2501", "mechanical/K-5009", "mechanical/K-1204"),
        formula=_formula,
    )
)

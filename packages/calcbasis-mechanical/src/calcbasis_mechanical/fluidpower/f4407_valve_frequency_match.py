"""mechanical/F-4407 — frequency response of a valve against that of the axis."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

MOOG_VALVES = Source(
    title="Valves introduction",
    publisher="Moog",
    license_status="method_cited",
    url="https://www.moog.com/literature/ICD/Valves-Introduction.pdf",
    note="Read for the rule that the 90° phase point of the valve should exceed the resonant frequency of the load by a "
    "factor of three or more.",
)
PM_FREQUENCY = Source(
    title="The importance of frequency response",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics/hydraulic-valves/article/21885043/the-importance-of-frequency-response",
    note="Read for the rule that the lower of the two frequencies limits the axis, for the bandwidth 2·ζ·f_n when the axis "
    "is the slower one, and for the example with 18 Hz, 65 Hz and a damping of 0.05.",
)

CALC_ID = "mechanical/F-4407"


def _formula(v, ctx):
    axis, valve, factor = v["axis_frequency"], v["valve_frequency"], v["least_ratio"]
    out = {"needed_valve_frequency": factor * axis}
    if v["wanted_bandwidth"] is not None:
        out["needed_axis_frequency"] = v["wanted_bandwidth"] / (2.0 * v["damping"])
    if valve is None:
        out["bandwidth_limit"] = 2.0 * v["damping"] * axis
    else:
        out["frequency_ratio"] = valve / axis
        out["fastest_axis"] = valve / factor
        out["limiting_frequency"] = min(axis, valve)
        if valve >= axis:
            out["bandwidth_limit"] = 2.0 * v["damping"] * axis
        else:
            ctx.warn(
                "valve_is_the_bottleneck",
                "The valve is slower than the axis: the simple limit for the bandwidth does "
                "not hold, so none is given.",
            )
        if valve < factor * axis * (1.0 - 1e-9):
            ctx.warn("valve_too_slow", "The valve should be faster; its lag takes away stability and accuracy.")
    if v["wanted_bandwidth"] is not None and "bandwidth_limit" in out:
        out["bandwidth_use"] = v["wanted_bandwidth"] / out["bandwidth_limit"]
        if out["bandwidth_use"] > 1.0 + 1e-9:
            ctx.warn(
                "bandwidth_out_of_reach",
                "The axis is too soft for this bandwidth: raise its natural frequency or its damping.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Servo valve frequency response against the natural frequency of the axis",
        version="1.0.0",
        summary=(
            "Checks whether a servo or proportional valve is fast enough for a hydraulic axis: the frequency at "
            "90° phase lag the valve needs, which of the two limits the axis, and the closed-loop bandwidth that "
            "can be reached."
        ),
        keywords=(
            "servo valve bandwidth axis",
            "valve 90 degree phase lag frequency",
            "valve frequency response selection",
            "closed loop bandwidth hydraulic axis",
            "proportional valve fast enough",
            "伺服阀 频响 选择",
            "阀 相位滞后 90度 频率",
            "比例阀 频宽",
            "系统带宽 匹配",
            "伺服阀 固有频率 倍数",
        ),
        inputs=(
            positive(
                "axis_frequency", "Natural frequency of the axis with its load, see mechanical/F-8301.", "Hz", "f_n"
            ),
            positive(
                "valve_frequency",
                "Frequency at which the valve lags by 90°, from its data sheet at the signal you use.",
                "Hz",
                "f_v",
                required=False,
            ),
            positive(
                "least_ratio",
                "Valve frequency over axis frequency, at least.",
                "1",
                "k",
                required=False,
                default=3.0,
                default_reason="rule of Moog",
                soft_min=1.0,
                range_reason="below 1 the valve limits the axis",
            ),
            Param(
                "damping",
                "Damping ratio of the axis.",
                symbol="ζ",
                required=False,
                default=0.05,
                default_reason="low friction guides, as in the example of the source",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("wanted_bandwidth", "Closed-loop bandwidth you want.", "Hz", "f_b", required=False),
        ),
        outputs=(
            Output("needed_valve_frequency", "Frequency at 90° lag the valve should have.", "Hz", "f_vn"),
            Output("frequency_ratio", "Valve frequency over axis frequency.", "1", "r"),
            Output("fastest_axis", "Highest axis frequency this valve is good for.", "Hz", "f_nmax"),
            Output("limiting_frequency", "The lower of the two frequencies.", "Hz", "f_l"),
            Output("bandwidth_limit", "Highest closed-loop bandwidth when the axis is the slower one.", "Hz", "f_bmax"),
            Output("needed_axis_frequency", "Natural frequency the wanted bandwidth needs.", "Hz", "f_nn"),
            Output("bandwidth_use", "Wanted bandwidth over the limit.", "1", "x"),
        ),
        formulas=(
            "f_vn = k·f_n, r = f_v/f_n",
            "f_nmax = f_v/k",
            "f_l = min(f_v, f_n)",
            "f_bmax = 2·ζ·f_n for f_v ≥ f_n",
            "f_nn = f_b/(2·ζ), x = f_b/f_bmax",
        ),
        assumptions=(
            (
                "A plain position loop with proportional gain. Pressure or acceleration feedback raises the "
                "damping and with it the limit."
            ),
        ),
        limitations=(
            (
                "The frequency of a valve falls with the size of the signal and rises with the supply pressure: "
                "read the curve for 100 % signal and for small signals."
            ),
            ("The damping is rarely known before the axis runs; 0.03 to 0.2 is a common guess."),
        ),
        sources=(
            MOOG_VALVES,
            PM_FREQUENCY,
        ),
        related=(
            "mechanical/F-8301",
            "mechanical/F-8306",
            "mechanical/F-4403",
            "mechanical/F-4411",
        ),
        formula=_formula,
    )
)

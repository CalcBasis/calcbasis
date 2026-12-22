"""mechanical/M-7312 — heating of an electric motor in short-time and intermittent duty."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect, optional

CALC_ID = "mechanical/M-7312"
HEAT = Source(
    title="Motor as one body that is heated by its losses",
    license_status="own_derivation",
    note="Losses are a constant part and a part that grows with the square of the load. The temperature rise moves towards the value of the present losses with e^(−t/τ), with a longer time constant while the fan "
    "stands still. In a cycle that repeats, the start and the end have the same temperature.",
)


def _formula(v, ctx):
    fixed = v["loss_ratio"]
    rows = []
    for row in v["cycle"]:
        running = row["running"] > 0.0
        if not running and row["load"] > 0.0:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: a step has a load although the motor stands still.",
                hint="Set running to 1, or load to 0 for a pause.",
            )
        rows.append((row["duration"], row["load"], running))
    if not any(running for _, _, running in rows):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the motor never runs.", hint="Give at least one step with running = 1."
        )
    slow = v["time_constant"] * v["standstill_factor"]

    def swing(scale: float) -> tuple[float, float, float]:
        """(highest, lowest, start) temperature rise over that of full load all the time"""
        steps = []
        for time, load, running in rows:
            aim = (fixed + (scale * load) ** 2) / (1.0 + fixed) if running else 0.0
            steps.append((aim, math.exp(-time / (v["time_constant"] if running else slow))))
        start = 0.0
        if v["use"] == "repeating":
            gain, keep = 0.0, 1.0
            for aim, fade in steps:
                gain, keep = aim + (gain - aim) * fade, keep * fade
            start = gain / (1.0 - keep) if keep < 1.0 else 0.0
        now, points = start, [start]
        for aim, fade in steps:
            now = aim + (now - aim) * fade
            points.append(now)
        return max(points), min(points), start

    high, low, start = swing(1.0)
    total = sum(time for time, _, _ in rows)
    work = sum(time for time, _, running in rows if running)
    cooled = sum(time if running else time / v["standstill_factor"] for time, _, running in rows)
    peak = max(load for _, load, _ in rows)
    out = {
        "peak_heating": high,
        "lowest_heating": low,
        "duty_share": 100.0 * work / total,
        "cycle_time": total,
        "largest_load": peak,
        "equivalent_load": math.sqrt(sum(time * load**2 for time, load, _ in rows) / cooled),
        "mean_losses": sum(time * (fixed + load**2) for time, load, running in rows if running)
        / ((1.0 + fixed) * total),
        "start_heating": start,
    }
    if peak > 0.0 and swing(0.0)[0] < 1.0:
        far = 1.0
        while swing(far)[0] < 1.0 and far < 1e4:
            far *= 2.0
        if far < 1e4:
            factor = bisect(lambda x: swing(x)[0] - 1.0, 0.0, far)
            out["load_factor"] = factor
            out["allowable_peak_load"] = factor * peak
            if v["peak_power"] is not None:
                out["needed_power"] = v["peak_power"] / (factor * peak)
    if v["rated_rise"] is not None:
        out["temperature_rise"] = high * v["rated_rise"]
        if v["ambient_temperature"] is not None:
            out["motor_temperature"] = v["ambient_temperature"] + out["temperature_rise"]
    if v["pull_out_ratio"] is not None and peak > 0.0:
        out["overload_safety"] = v["pull_out_ratio"] / peak
        if out["overload_safety"] < 1.0:
            ctx.warn(
                "motor_stalls",
                "The largest load is above the breakdown torque of the motor. It stalls, whatever the heating.",
            )
    if v["wanted_load"] is not None:
        aim = (fixed + v["wanted_load"] ** 2) / (1.0 + fixed)
        if aim > 1.0:
            out["cold_running_time"] = -v["time_constant"] * math.log(1.0 - 1.0 / aim)
    if high > 1.0 + 1e-9:
        ctx.warn("too_hot", "The motor gets hotter than at its rated load all the time. The winding ages faster.")
    if total > v["time_constant"] and v["use"] == "repeating":
        ctx.warn(
            "long_cycle",
            "The cycle is longer than the time constant. The root mean square of the load says too little there; use the peak heating.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Motor heating in short-time and intermittent duty",
        version="1.0.0",
        summary="Highest temperature of an electric motor in a duty cycle against that of rated load all the time, the equivalent load, and how much more the motor may give.",
        keywords=(
            "motor duty type",
            "intermittent duty motor",
            "short-time duty S2",
            "S3 duty cycle",
            "motor thermal time constant",
            "motor overload short time",
            "电机工作制",
            "短时工作制",
            "断续周期工作制",
            "电机发热",
            "负载持续率",
            "电机热等效",
        ),
        inputs=(
            Param(
                "cycle",
                "Steps of the duty cycle in their order.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "duration",
                        "Time of the step.",
                        unit="min",
                        symbol="t_j",
                        required=True,
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "load",
                        "Torque or power over the rated value.",
                        symbol="x_j",
                        default=0.0,
                        default_reason="no load",
                        hard_min=0.0,
                        hard_max=10.0,
                    ),
                    Param(
                        "running",
                        "1 if the motor runs, 0 if it stands still.",
                        symbol="r_j",
                        default=1.0,
                        default_reason="running",
                        hard_min=0.0,
                        hard_max=1.0,
                        whole=True,
                    ),
                ),
            ),
            positive("time_constant", "Thermal time constant of the running motor.", "min", "τ"),
            Param(
                "standstill_factor",
                "Time constant at standstill over that of the running motor.",
                symbol="k_τ",
                default=1.0,
                default_reason="motor with separate fan",
                hard_min=1.0,
                hard_max=10.0,
            ),
            Param(
                "loss_ratio",
                "Constant losses over the load losses at rated load.",
                symbol="v_0",
                default=0.5,
                default_reason="small and medium induction motors",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "use",
                "repeating: the cycle runs again and again; single: it runs once from the cold motor.",
                kind="choice",
                choices=("repeating", "single"),
                default="repeating",
                default_reason="the usual machine",
            ),
            optional("peak_power", "Power of the machine at the step with the largest load.", "kW", "P_p"),
            Param(
                "wanted_load",
                "A load for which the longest running time from cold is wanted.",
                symbol="x_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "rated_rise",
                "Temperature rise at rated load all the time.",
                unit="delta_degC",
                symbol="Δ θ_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("ambient_temperature", "Temperature of the surroundings.", unit="degC", symbol="θ_a", required=False),
            optional("pull_out_ratio", "Breakdown torque over rated torque.", None, "m_k"),
        ),
        outputs=(
            Output("peak_heating", "Highest temperature rise over that at rated load all the time.", "1", "h_max"),
            Output("lowest_heating", "Lowest temperature rise over the same value.", "1", "h_min"),
            Output("start_heating", "Temperature rise at the start of the cycle over the same value.", "1", "h_0"),
            Output("load_factor", "Factor on all loads until the motor is as hot as at rated load.", "1", "k"),
            Output("allowable_peak_load", "Largest load over rated load with this factor.", "1", "x_zul"),
            Output("needed_power", "Rated power that is just enough for the heating.", "kW", "P_N"),
            Output(
                "equivalent_load", "Root mean square of the load, with pauses counted by their cooling.", "1", "x_eq"
            ),
            Output("mean_losses", "Mean losses over rated losses.", "1", "v_m"),
            Output("duty_share", "Share of the time in which the motor runs.", "percent", "ED"),
            Output("cycle_time", "Time of one cycle.", "min", "t_c"),
            Output("largest_load", "Largest load over rated load.", "1", "x_max"),
            Output("cold_running_time", "Time from cold until the rated temperature at the wanted load.", "min", "t_w"),
            Output("temperature_rise", "Highest temperature rise.", "delta_degC", "Δ θ"),
            Output("motor_temperature", "Highest temperature of the winding.", "degC", "θ"),
            Output("overload_safety", "Breakdown torque over largest torque.", "1", "S_k"),
        ),
        formulas=(
            "a_j = (v_0 + x_j²)/(1 + v_0) running, 0 at standstill; τ_j = τ or k_τ·τ",
            "h_j = a_j + (h_{j−1} − a_j)·e^(−t_j/τ_j), repeating: h at the end = h_0, single: h_0 = 0",
            "k: h_max with loads k·x_j equals 1, x_zul = k·x_max, P_N = P_p/x_zul",
            "x_eq = √[Σ t_j·x_j²/(Σ t_running + Σ t_standstill/k_τ)]",
            "v_m = Σ t_j·(v_0 + x_j²)/[(1 + v_0)·t_c], t_w = −τ·ln(1 − (1 + v_0)/(v_0 + x_w²))",
            "Δθ = h_max·Δθ_N, θ = θ_a + Δθ, S_k = m_k/x_max",
        ),
        assumptions=(
            "The motor is one body with one temperature, and its losses do not change with the temperature.",
            "The load losses grow with the square of the load, as for induction motors near rated speed.",
            "The heat of starting and braking is not contained; add it as a short step with a high load.",
        ),
        limitations=(
            "The winding is a small body of its own that heats up within a minute or so. High short loads make it hotter than calculated.",
            "IEC 60034-1 was not read; it defines the duty types S1 to S10 that motor makers state.",
            "For motors on a converter the cooling falls with the speed; use the data of the maker.",
        ),
        sources=(HEAT,),
        related=("mechanical/M-7305", "mechanical/M-7304", "mechanical/M-7303"),
        formula=_formula,
    )
)

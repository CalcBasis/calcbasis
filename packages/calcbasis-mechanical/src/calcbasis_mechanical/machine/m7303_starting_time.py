"""mechanical/M-7303 — starting time of a drive from the torque curves of motor and load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM

CALC_ID = "mechanical/M-7303"

RUNUP = Source(
    title="Run-up of a machine with torques that depend on speed",
    license_status="own_derivation",
    note="J·dω/dt = T_M − T_L. Between two given speeds both torques are taken as straight lines, so each step of the time "
    "and of the angle can be integrated exactly.",
)


def _step(inertia: float, w1: float, w2: float, d1: float, d2: float) -> tuple[float, float]:
    """Time and angle to go from w1 to w2 while the surplus torque changes evenly from d1 to d2."""
    span = w2 - w1
    slope = (d2 - d1) / d1
    if abs(slope) < 1e-4:
        first = 1.0 - slope / 2.0 + slope**2 / 3.0
        second = 0.5 - slope / 3.0 + slope**2 / 4.0
    else:
        first = math.log1p(slope) / slope
        second = (1.0 - first) / slope
    return inertia * span / d1 * first, inertia * span / d1 * (w1 * first + span * second)


def _formula(v, ctx):
    rows = v["torque_curve"]
    speeds = [row["speed"] for row in rows]
    if len(rows) < 2 or any(b <= a for a, b in zip(speeds, speeds[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the speeds of the curve have to rise from row to row.",
            hint="Start with the lowest speed, usually 0, and end with the final speed.",
        )
    surplus = [row["motor_torque"] - row["load_torque"] for row in rows]
    lowest = min(range(len(rows)), key=surplus.__getitem__)
    if surplus[lowest] <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {speeds[lowest]:g} rpm the motor torque is not above the load torque, so the drive does not get "
            "past this speed.",
            hint="End the curve a little below the running speed, where both torques are equal, or use a stronger motor.",
        )
    inertia = v["inertia"]
    time = angle = 0.0
    for a, b, d1, d2 in zip(rows, rows[1:], surplus, surplus[1:], strict=False):
        w1, w2 = a["speed"] * RPM, b["speed"] * RPM
        dt, da = _step(inertia, w1, w2, d1, d2)
        time += dt
        angle += da
    gain = inertia * ((speeds[-1] * RPM) ** 2 - (speeds[0] * RPM) ** 2) / 2.0
    result = {
        "starting_time": time,
        "turns": angle / (2.0 * math.pi),
        "energy_gain": gain / 1000.0,
        "smallest_surplus": surplus[lowest],
        "critical_speed": speeds[lowest],
        "mean_surplus": inertia * (speeds[-1] - speeds[0]) * RPM / time,
        "largest_acceleration": max(surplus) / inertia,
    }
    if surplus[lowest] < 0.1 * rows[lowest]["motor_torque"]:
        ctx.warn(
            "small_surplus",
            f"At {speeds[lowest]:g} rpm only {surplus[lowest]:.4g} N·m are left to accelerate. A slightly lower voltage or a "
            "heavier load may stop the start there.",
        )
    allowed = v["allowable_time"]
    if allowed is not None:
        result["time_utilization"] = 100.0 * time / allowed
        if time > allowed:
            ctx.warn("start_too_long", f"The start takes {time:.4g} s, longer than the allowable {allowed:g} s.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Starting time from motor and load torque curves",
        version="1.0.0",
        summary=(
            "Time and turns to bring a machine up to speed when motor and load torque change with speed, with the point where the "
            "start is weakest."
        ),
        keywords=(
            "starting time",
            "run-up time",
            "acceleration torque",
            "motor start",
            "torque speed curve",
            "起动时间",
            "启动时间",
            "加速力矩",
            "电机起动",
            "机械特性",
        ),
        inputs=(
            positive("inertia", "Inertia of all parts at the motor shaft, with the motor.", "kg*m**2", "J"),
            Param(
                "torque_curve",
                "Torques at rising speeds, at the motor shaft. Two rows are enough for constant torques.",
                kind="table",
                min_rows=2,
                max_rows=50,
                fields=(
                    Param("speed", "Speed.", unit="rpm", symbol="n_j", hard_min=0.0),
                    positive("motor_torque", "Torque of the motor.", "N*m", "T_M"),
                    Param(
                        "load_torque",
                        "Torque of the load.",
                        unit="N*m",
                        symbol="T_L",
                        default=0.0,
                        default_reason="start without load",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive("allowable_time", "Longest start that the motor allows.", "s", "t_zul", required=False),
        ),
        outputs=(
            Output("starting_time", "Time from the first to the last speed.", "s", "t"),
            Output("time_utilization", "Starting time over the allowable one.", "percent", "U"),
            Output("turns", "Turns during the start.", "1", "N"),
            Output("mean_surplus", "Constant torque that would need the same time.", "N*m", "T_m"),
            Output("smallest_surplus", "Smallest torque left to accelerate.", "N*m", "T_min"),
            Output("critical_speed", "Speed at which it occurs.", "rpm", "n_min"),
            Output("largest_acceleration", "Largest angular acceleration.", "rad/s**2", "α_max"),
            Output("energy_gain", "Kinetic energy put into the machine.", "kJ", "ΔE"),
        ),
        formulas=(
            "T_B = T_M − T_L, J·dω/dt = T_B, ω = π·n/30",
            "Δt = J·(ω_2 − ω_1)/(T_B2 − T_B1)·ln(T_B2/T_B1), or J·(ω_2 − ω_1)/T_B if both are equal",
            "t = Σ Δt, 2·π·N = ∫ ω dt",
            "T_m = J·Δω/t, α_max = T_Bmax/J, ΔE = J·(ω_e² − ω_a²)/2",
        ),
        assumptions=("Both torques change evenly between the given speeds, and the drive is stiff.",),
        limitations=(
            "The torque of a motor falls with the square of the voltage; use the curve for the lowest voltage.",
            "Heating of the motor during the start is not calculated.",
        ),
        sources=(RUNUP,),
        related=("mechanical/M-7302", "mechanical/M-7104", "mechanical/M-7206"),
        formula=_formula,
    )
)

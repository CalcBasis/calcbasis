"""mechanical/M-7305 — motor torque and power for a repeated duty cycle."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM

CALC_ID = "mechanical/M-7305"

RMS = Source(
    title="Root mean square torque of a duty cycle",
    license_status="own_derivation",
    note="The copper loss of a motor grows with the square of its torque, so a constant torque with the same mean square "
    "heats it equally. This holds for cycles that are short compared with the thermal time constant of the motor.",
)


def _angles(start: float, end: float, time: float) -> tuple[float, ...]:
    """Angles turned in one section, split where the direction changes."""
    if start * end >= 0.0:
        return ((start + end) / 2.0 * time,)
    turn = time * start / (start - end)
    return start / 2.0 * turn, end / 2.0 * (time - turn)


def _formula(v, ctx):
    inertia = v["load_inertia"] + v["motor_inertia"]
    speed = first = v["start_speed"] * RPM
    time = square = work = back = 0.0
    peak = fastest = strongest = turned = 0.0
    for row in v["cycle"]:
        end, dt = row["end_speed"] * RPM, row["duration"]
        torque = row["load_torque"] + inertia * (end - speed) / dt
        time += dt
        square += torque**2 * dt
        for angle in _angles(speed, end, dt):
            turned += abs(angle)
            # power goes to the load while torque and speed have the same sign
            work += max(torque * angle, 0.0)
            back += max(-torque * angle, 0.0)
        peak = max(peak, abs(torque))
        fastest = max(fastest, abs(speed), abs(end))
        strongest = max(strongest, torque * speed, torque * end)
        speed = end
    if abs(speed - first) > 1e-9 * max(fastest, 1.0):
        ctx.warn(
            "cycle_not_closed",
            "The cycle does not end at the speed at which it starts, so it cannot repeat as given. Check the last end_speed.",
        )
    rms = math.sqrt(square / time)
    result = {
        "rms_torque": rms,
        "peak_torque": peak,
        "peak_speed": fastest / RPM,
        "mean_speed": turned / time / RPM,
        "peak_power": strongest / 1000.0,
        "cycle_time": time,
        "energy_per_cycle": work / 1000.0,
        "braking_energy": back / 1000.0,
        "total_inertia": inertia,
    }
    if v["motor_inertia"] > 0.0:
        result["inertia_ratio"] = v["load_inertia"] / v["motor_inertia"]
    rated, limit = v["rated_torque"], v["maximum_torque"]
    if rated is not None:
        result["rms_utilization"] = 100.0 * rms / rated
        if rms > rated * (1.0 + 1e-9):
            ctx.warn("motor_overheats", f"The effective torque of {rms:.4g} N·m is above the rated {rated:g} N·m.")
    if limit is not None:
        result["peak_utilization"] = 100.0 * peak / limit
        if peak > limit * (1.0 + 1e-9):
            ctx.warn("peak_too_high", f"The largest torque of {peak:.4g} N·m is above the maximum {limit:g} N·m.")
    if v["rated_speed"] is not None and fastest > v["rated_speed"] * RPM * (1.0 + 1e-9):
        ctx.warn("speed_too_high", f"The cycle needs {fastest / RPM:.4g} rpm, more than {v['rated_speed']:g} rpm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Motor sizing for a duty cycle",
        version="1.0.0",
        summary=(
            "Effective and peak torque, speed, power and braking energy of a motor over a repeated cycle, compared with the data "
            "of a chosen motor."
        ),
        keywords=(
            "motor sizing",
            "rms torque",
            "duty cycle torque",
            "servo motor selection",
            "peak torque",
            "电机选型",
            "均方根力矩",
            "有效转矩",
            "伺服电机选型",
            "工作循环",
        ),
        inputs=(
            Param(
                "load_inertia",
                "Inertia of the load at the motor shaft, for example from mechanical/M-7302.",
                unit="kg*m**2",
                symbol="J_L",
                default=0.0,
                default_reason="only given torques",
                hard_min=0.0,
            ),
            Param(
                "motor_inertia",
                "Inertia of the motor.",
                unit="kg*m**2",
                symbol="J_M",
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "start_speed",
                "Speed at the start of the cycle.",
                unit="rpm",
                symbol="n_0",
                default=0.0,
                default_reason="starts at rest",
            ),
            Param(
                "cycle",
                "Sections of the cycle in order. In each section the speed changes evenly.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    positive("duration", "Duration of the section.", "s", "t_j"),
                    Param("end_speed", "Speed at its end; negative for the other direction.", unit="rpm", symbol="n_j"),
                    Param(
                        "load_torque",
                        "Torque at the motor for load and friction, without acceleration. Positive when it is needed in the "
                        "positive direction.",
                        unit="N*m",
                        symbol="T_Lj",
                        default=0.0,
                        default_reason="no load torque",
                    ),
                ),
            ),
            positive("rated_torque", "Torque that the motor can give all the time.", "N*m", "T_N", required=False),
            positive("maximum_torque", "Largest torque of the motor for a short time.", "N*m", "T_max", required=False),
            positive("rated_speed", "Largest speed of the motor.", "rpm", "n_N", required=False),
        ),
        outputs=(
            Output("rms_torque", "Effective torque, the root of the mean square.", "N*m", "T_rms"),
            Output("rms_utilization", "Effective torque over the rated one.", "percent", "U_r"),
            Output("peak_torque", "Largest torque.", "N*m", "T_p"),
            Output("peak_utilization", "Largest torque over that of the motor.", "percent", "U_p"),
            Output("peak_speed", "Largest speed.", "rpm", "n_p"),
            Output("mean_speed", "Mean speed without regard to direction.", "rpm", "n_m"),
            Output("peak_power", "Largest power at the shaft.", "kW", "P_p"),
            Output("inertia_ratio", "Inertia of the load over that of the motor.", "1", "k_J"),
            Output("cycle_time", "Duration of the cycle.", "s", "t"),
            Output("energy_per_cycle", "Work of the motor per cycle.", "kJ", "W_M"),
            Output("braking_energy", "Work that the load gives back per cycle.", "kJ", "W_B"),
            Output("total_inertia", "Inertia of load and motor.", "kg*m**2", "J"),
        ),
        formulas=(
            "T_j = T_Lj + J·(ω_j − ω_j−1)/t_j, J = J_L + J_M, ω = π·n/30",
            "T_rms = √(Σ T_j²·t_j/Σ t_j), T_p = max |T_j|",
            "P_p = max(T_j·ω), k_J = J_L/J_M",
            "W_M = ∫ T·ω dt where T·ω > 0, W_B = −∫ T·ω dt where T·ω < 0",
        ),
        assumptions=(
            "The torque is constant within a section, and the cycle is much shorter than the thermal time constant.",
        ),
        limitations=(
            "The torque that a motor can give falls at high speed; compare with its torque curve.",
            "A motor with its own fan cools badly at low speed and needs more reserve.",
        ),
        sources=(RMS,),
        related=("mechanical/M-7302", "mechanical/M-7304", "mechanical/M-7306"),
        formula=_formula,
    )
)

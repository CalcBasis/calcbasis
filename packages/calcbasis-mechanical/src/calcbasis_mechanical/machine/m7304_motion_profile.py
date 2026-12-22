"""mechanical/M-7304 — trapezoidal, triangular and S-shaped motion profiles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7304"

KINEMATICS = Source(
    title="Motion with limited speed, acceleration and jerk",
    license_status="own_derivation",
    note="A ramp from rest to the speed v takes v/a + a/j; if v is below a²/j the acceleration a is not reached and it takes "
    "2·√(v/j). Every ramp is symmetrical, so its distance is half of speed times time.",
)


def _ramp(speed: float, limit: float, jerk: float | None) -> tuple[float, float, float]:
    """Time, acceleration reached and integral of its square for one ramp."""
    if jerk is None:
        return speed / limit, limit, speed * limit
    if speed >= limit**2 / jerk:
        rise = limit / jerk
        return speed / limit + rise, limit, limit**2 * (speed / limit - rise / 3.0)
    top = math.sqrt(speed * jerk)
    return 2.0 * top / jerk, top, 2.0 / 3.0 * top**2 * top / jerk


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "max_speed", "move_time")
    way, up, jerk = v["distance"] / 1000.0, v["acceleration"], v["jerk"]
    down = up if v["deceleration"] is None else v["deceleration"]

    def ramps(speed: float) -> float:
        return _ramp(speed, up, jerk)[0] + _ramp(speed, down, jerk)[0]

    # highest speed that still leaves room for both ramps
    low, high = 0.0, math.sqrt(2.0 * way * max(up, down)) + 1e-300
    for _ in range(200):
        middle = (low + high) / 2.0
        if middle in (low, high):
            break
        low, high = (middle, high) if middle * ramps(middle) / 2.0 < way else (low, middle)
    top = (low + high) / 2.0
    if given == "max_speed":
        speed = min(v["max_speed"], top)
    else:
        wanted = v["move_time"]
        fastest = ramps(top)
        if wanted < fastest * (1.0 - 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the move takes at least {fastest:.6g} s with these accelerations, {wanted:g} s are given.",
                hint="Allow more time or a higher acceleration and jerk.",
            )
        low, high = 0.0, top
        for _ in range(200):
            middle = (low + high) / 2.0
            if middle in (low, high):
                break
            low, high = (middle, high) if way / middle + ramps(middle) / 2.0 > wanted else (low, middle)
        speed = (low + high) / 2.0
    t1, a1, q1 = _ramp(speed, up, jerk)
    t2, a2, q2 = _ramp(speed, down, jerk)
    steady = max(way / speed - (t1 + t2) / 2.0, 0.0)
    if steady < 1e-12 * (t1 + t2):
        steady = 0.0
    total = t1 + steady + t2
    dwell = v["dwell_time"]
    result = {
        "total_time": total,
        "peak_speed": speed,
        "acceleration_time": t1,
        "constant_time": steady,
        "deceleration_time": t2,
        "acceleration_distance": 1000.0 * speed * t1 / 2.0,
        "constant_distance": 1000.0 * speed * steady,
        "deceleration_distance": 1000.0 * speed * t2 / 2.0,
        "peak_acceleration": max(a1, a2),
        "mean_speed": way / total,
        "rms_acceleration": math.sqrt((q1 + q2) / (total + dwell)),
        "cycles_per_minute": 60.0 / (total + dwell),
    }
    if given == "max_speed" and speed < v["max_speed"] * (1.0 - 1e-9):
        ctx.warn(
            "speed_not_reached",
            f"The way is too short for {v['max_speed']:g} m/s. The move reaches {speed:.4g} m/s and brakes at once.",
        )
    if max(a1, a2) < max(up, down) * (1.0 - 1e-9):
        ctx.warn("acceleration_not_reached", f"With this jerk the acceleration only reaches {max(a1, a2):.4g} m/s².")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Motion profile: trapezoid, triangle and S-curve",
        version="1.0.0",
        summary=(
            "Time, speed and distances of a move with limited speed, acceleration and jerk, or the speed needed for a wanted "
            "time."
        ),
        keywords=(
            "motion profile",
            "trapezoidal velocity profile",
            "s-curve",
            "jerk limited motion",
            "positioning time",
            "运动曲线",
            "梯形速度曲线",
            "S形曲线",
            "定位时间",
            "加加速度",
        ),
        inputs=(
            positive("distance", "Length of the move.", "mm", "s"),
            positive("max_speed", "Largest speed. Give this or move_time.", "m/s", "v_max", required=False),
            positive("move_time", "Wanted time of the move.", "s", "t", required=False),
            positive("acceleration", "Largest acceleration.", "m/s**2", "a"),
            positive(
                "deceleration",
                "Largest deceleration. Leave out if equal to the acceleration.",
                "m/s**2",
                "d",
                required=False,
            ),
            positive(
                "jerk",
                "Largest change of the acceleration per time. Leave out for sudden changes.",
                "m/s**3",
                "j",
                required=False,
            ),
            Param(
                "dwell_time",
                "Pause before the next move.",
                unit="s",
                symbol="t_p",
                default=0.0,
                default_reason="no pause",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("total_time", "Time of the move.", "s", "t"),
            Output("peak_speed", "Speed that is reached.", "m/s", "v"),
            Output("acceleration_time", "Time to speed up.", "s", "t_1"),
            Output("constant_time", "Time at constant speed.", "s", "t_2"),
            Output("deceleration_time", "Time to slow down.", "s", "t_3"),
            Output("acceleration_distance", "Distance while speeding up.", "mm", "s_1"),
            Output("constant_distance", "Distance at constant speed.", "mm", "s_2"),
            Output("deceleration_distance", "Distance while slowing down.", "mm", "s_3"),
            Output("peak_acceleration", "Largest acceleration or deceleration that is reached.", "m/s**2", "a_p"),
            Output("mean_speed", "Mean speed of the move.", "m/s", "v_m"),
            Output("rms_acceleration", "Root mean square of the acceleration, with the pause.", "m/s**2", "a_rms"),
            Output("cycles_per_minute", "Moves per minute.", "1/min", "z_m"),
        ),
        formulas=(
            "without jerk limit: t_1 = v/a, t_3 = v/d",
            "with jerk limit: t_1 = v/a + a/j if v ≥ a²/j, else t_1 = 2·√(v/j); t_3 in the same way with d",
            "s_1 = v·t_1/2, s_3 = v·t_3/2, s_2 = s − s_1 − s_3 ≥ 0, t_2 = s_2/v",
            "t = t_1 + t_2 + t_3, v_m = s/t, z_m = 1/(t + t_p)",
            "a_rms = √(∫a² dt/(t + t_p))",
        ),
        assumptions=("The move starts and ends at rest.",),
        limitations=(
            "Settling after the stop is not included.",
            "The controller has to follow the profile; check torque and speed of the motor with mechanical/M-7305.",
        ),
        sources=(KINEMATICS,),
        related=("mechanical/M-7302", "mechanical/M-7305"),
        formula=_formula,
    )
)

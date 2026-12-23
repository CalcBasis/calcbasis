"""mechanical/K-1201 — inertia force of a crane or trolley that starts or brakes (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, INDIAN, STATICS, interpolate, is807, positive

CALC_ID = "mechanical/K-1201"

# Speed in m/s, then the acceleration time in s for the three working conditions of table 8.
SPEEDS = (0.16, 0.25, 0.40, 0.63, 1.00, 1.50, 2.00, 2.50, 3.15, 4.00)
TIMES = {
    "low_speed_long_travel": (2.5, 3.2, 4.1, 5.2, 6.6, 8.3, 9.1),
    "normal": (2.5, 3.2, 4.0, 5.0, 5.6, 6.3, 7.1, 8.0),
    "high_acceleration": (3.0, 3.7, 4.2, 4.8, 5.4, 6.0),
}
FIRST = {"low_speed_long_travel": 0, "normal": 2, "high_acceleration": 4}


def _formula(v, ctx):
    speed, mass, driven = v["speed"], v["moving_mass"], v["driven_load"]
    weight = mass * GRAVITY
    if driven > weight * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the driven wheels carry more than the whole moving weight.",
            hint="Enter the load on all driven wheels, at most the weight of moving_mass.",
        )
    beta = 0.01 * math.sqrt(60.0 * speed)
    simple = beta * weight
    cap = 0.15 * driven
    force = min(simple, cap)
    time = v["acceleration_time"]
    if time is None:
        times = TIMES[v["condition"]]
        speeds = SPEEDS[FIRST[v["condition"]] :][: len(times)]
        if not speeds[0] * (1.0 - 1e-9) <= speed <= speeds[-1] * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: table 8 has no acceleration time for this speed and condition.",
                hint=f"The column runs from {speeds[0]:g} to {speeds[-1]:g} m/s. Choose another condition or enter acceleration_time.",
            )
        time = interpolate(speed, speeds, times)
    acceleration = speed / time
    needed = mass * acceleration
    grip = v["friction"] * driven
    if needed > grip * (1.0 + 1e-9):
        ctx.warn("wheels_slip", "The driven wheels would slip at this acceleration.")
    return {
        "inertia_force": force,
        "force_factor": beta,
        "weight_force": simple,
        "drive_cap": cap,
        "governing": 1.0 if simple <= cap else 2.0,
        "acceleration_time": time,
        "acceleration": acceleration,
        "drive_force": needed,
        "grip_force": grip,
        "grip_utilization": 100.0 * needed / grip,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Inertia force of a travelling crane or trolley",
        version="1.0.0",
        summary="Horizontal inertia force when a crane or trolley starts or brakes, with the limit from the load on the driven wheels, the acceleration time of table 8 and a check of wheel slip, by IS 807.",
        keywords=(
            "crane inertia force",
            "crane acceleration time",
            "trolley braking force",
            "long travel cross travel inertia",
            "wheel slip driven wheels",
            "IS 807",
            "起重机启制动惯性力",
            "大车 小车 加速时间",
            "驱动轮打滑",
        ),
        inputs=(
            positive("speed", "Travel speed at full speed.", "m/s", "v", hard_max=10.0),
            positive("moving_mass", "Mass that moves, with the hook load.", "t", "m"),
            positive("driven_load", "Load on all driven wheels together.", "kN", "R_d"),
            Param(
                "condition",
                "Working condition of table 8, for the acceleration time.",
                kind="choice",
                choices=tuple(TIMES),
                default="normal",
                default_reason="moderate and high speed, normal use",
            ),
            positive("acceleration_time", "Time to reach full speed. Empty: from table 8.", "s", "t_a", required=False),
            positive(
                "friction",
                "Friction between driven wheel and rail, for the slip check.",
                None,
                "μ",
                required=False,
                default=0.14,
                default_reason="value of IS 807 for braked wheels on the rail",
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("inertia_force", "Horizontal inertia force for the structure.", "kN", "H"),
            Output("governing", "What counts: 1 the weight, 2 the driven wheels.", "1", "i"),
            Output("force_factor", "Inertia force over moving weight.", "1", "β"),
            Output("weight_force", "Force from the moving weight.", "kN", "H_1"),
            Output("drive_cap", "Largest force from the driven wheels.", "kN", "H_2"),
            Output("acceleration_time", "Acceleration time.", "s", "t_u"),
            Output("acceleration", "Mean acceleration.", "m/s**2", "a"),
            Output("drive_force", "Force that this acceleration needs.", "kN", "F_a"),
            Output("grip_force", "Largest force before the driven wheels slip.", "kN", "F_μ"),
            Output("grip_utilization", "Needed force over grip.", "percent", "η"),
        ),
        formulas=(
            "β = 0.01·√v with v in m/min, H_1 = β·m·g",
            "H_2 = 0.15·R_d, H = min(H_1, H_2)",
            "t_u = t_a or table 8 (v, condition), a = v/t_u",
            "F_a = m·a, F_μ = μ·R_d, η = F_a/F_μ",
        ),
        assumptions=("The mean acceleration applies during the whole start.",),
        limitations=(
            INDIAN,
            "The force of the standard does not depend on the acceleration time. Compare it with F_a: the larger one is on the safe side for a drive with a short start.",
            "A load on ropes starts to swing and the structure vibrates. Other codes double the force for this. IS 807 does not.",
            "Rolling resistance, wind and slopes are not part of the slip check.",
            "Table 8 gives times and accelerations that do not always fit together, for example 0.43 m/s² for 1.5 m/s in 3.7 s. The page uses the time.",
        ),
        sources=(
            is807(
                "6.1.3.1, table 8, 10.2",
                "Factor β, limit of 15 % of the driven wheel load, acceleration times, and friction 0.14 between wheel and rail.",
            ),
            STATICS,
        ),
        related=(
            "mechanical/K-3305",
            "mechanical/K-1301",
            "mechanical/K-1306",
        ),
        formula=_formula,
    )
)

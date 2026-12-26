"""mechanical/Z-3102 — starting time and starting force of a belt conveyor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOTION, belt_code, scope_error

CALC_ID = "mechanical/Z-3102"


def _formula(v, ctx):
    total, moved, force = v["moving_mass"], v["belt_side_mass"], v["drive_force"]
    if moved > total:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: belt_side_mass is a part of moving_mass.", hint="It cannot be larger."
        )
    available = v["drive_efficiency"] * v["torque_ratio"] * v["motor_power"] / v["speed"]
    surplus = available - force
    if surplus <= 0.0 or available < v["breakaway_factor"] * force:
        raise scope_error(CALC_ID, "the motor cannot start this belt.", "Raise the torque or unload the belt.")
    rate = 1000.0 * surplus / total
    time = v["speed"] / rate
    on_belt = force + moved * rate / 1000.0
    out = {
        "starting_time": time,
        "acceleration": rate,
        "starting_distance": v["speed"] * time / 2.0,
        "available_force": available,
        "accelerating_force": surplus,
        "belt_force": on_belt,
    }
    if force > 0.0:
        out["starting_factor"] = on_belt / force
        out["breakaway_reserve"] = available / (v["breakaway_factor"] * force)
    if v["longest_time"] is not None and time > v["longest_time"]:
        ctx.warn("slow_start", "The start takes longer than the drive can stand.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Starting time and starting force of a belt conveyor",
        version="1.0.0",
        summary="Time and distance to bring a belt conveyor to speed with a given mean starting torque, its acceleration, the force on the belt while starting and the factor over steady running.",
        keywords=(
            "conveyor starting time",
            "acceleration time",
            "starting tension",
            "motor starting torque",
            "breakaway",
            "起动时间",
            "起动加速度",
            "起动张力",
            "起动力矩",
            "带式输送机起动",
        ),
        inputs=(
            Param(
                "moving_mass",
                "All moving masses reduced to the belt, from mechanical/Z-3101.",
                unit="kg",
                symbol="m_eq",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_side_mass",
                "Part of it that the belt moves, without the drive, from mechanical/Z-3101.",
                unit="kg",
                symbol="m_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the belt.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param("drive_force", "Force for steady running with the load of this start.", unit="kN", symbol="T_E"),
            Param(
                "motor_power",
                "Rated power of all motors.",
                unit="kW",
                symbol="P_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque_ratio",
                "Mean torque of the motor or coupling in the start over the rated torque.",
                symbol="ρ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drive_efficiency",
                "Efficiency from the motor to the drive pulley.",
                symbol="η_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "breakaway_factor",
                "Force to break the belt loose over the steady force.",
                symbol="k_b",
                required=False,
                default=1.0,
                default_reason="not checked",
                hard_min=1.0,
            ),
            Param(
                "longest_time",
                "Longest starting time the motor or coupling can take.",
                unit="s",
                symbol="t_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("starting_time", "Time to full speed.", "s", "t_m"),
            Output("acceleration", "Mean acceleration.", "m/s**2", "a"),
            Output("starting_distance", "Belt travel in the start.", "m", "s_m"),
            Output("available_force", "Mean force of the drive, referred to the belt.", "kN", "F_m"),
            Output("accelerating_force", "Part of it that speeds up the masses.", "kN", "F_a"),
            Output("belt_force", "Force that the drive pulley puts on the belt.", "kN", "T_s"),
            Output("starting_factor", "This force over the steady force.", "1", "ξ"),
            Output("breakaway_reserve", "Mean force over the force to break loose.", "1", "r_b"),
        ),
        formulas=(
            "F_m = η_1·ρ_1·P_N/V, F_a = F_m − T_E",
            "a = F_a/m_eq, t_m = V/a, s_m = V·t_m/2",
            "T_s = T_E + m_b·a, ξ = T_s/T_E, r_b = F_m/(k_b·T_E)",
        ),
        assumptions=(
            "The mean torque and the steady force stay constant during the start.",
            "The belt is stiff: waves of tension along it are not included.",
        ),
        limitations=(
            "On long belts the tension waves add to the force; the peak torque of the motor counts for the slip, not its mean.",
            "The code limits the tension in start to about 1.5 times the rated tension for steel cord and 1.6 times for fabric belts.",
        ),
        sources=(
            belt_code(
                "Clauses 8.10.3 and 8.11.3, equations 49, 50 and 53",
                "Read for the time, the accelerating force and the limits of the tension.",
            ),
            MOTION,
        ),
        related=(
            "mechanical/Z-3101",
            "mechanical/Z-3103",
            "mechanical/Z-3001",
            "mechanical/Z-2201",
            "mechanical/M-7303",
        ),
        formula=_formula,
    )
)

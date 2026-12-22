"""mechanical/M-7211 — braking of a two-axle vehicle: axle loads and brake balance."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive
from ._strength import optional

CALC_ID = "mechanical/M-7211"
BALANCE = Source(
    title="Axle loads and brake balance of a braking vehicle",
    license_status="own_derivation",
    note="Moments about the tyre contacts with the inertia force at the centre of gravity: braking moves the load m·a·h/L from the "
    "rear to the front axle. An axle locks when its brake force reaches the friction force of its load.",
)


def _formula(v, ctx):
    wheelbase, height, back = v["wheelbase"], v["centre_height"], v["front_distance"]
    if back >= wheelbase:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the centre of gravity is not between the axles.",
            hint="front_distance runs from the front axle to the centre of gravity.",
        )
    share, mu = v["front_share"] / 100.0, v["road_friction"]
    front, rear, lift = (wheelbase - back) / wheelbase, back / wheelbase, height / wheelbase
    weight = v["mass"] * GRAVITY / 1e3
    # Deceleration in units of g at which each axle would lock.
    lock_front = mu * front / (share - mu * lift) if share > mu * lift else None
    lock_rear = mu * rear / (1.0 - share + mu * lift)
    first = lock_rear if lock_front is None else min(lock_front, lock_rear)
    out = {
        "largest_deceleration": first * GRAVITY,
        "rear_lock_deceleration": lock_rear * GRAVITY,
        "ideal_front_share": 100.0 * (front + mu * lift),
        "brake_efficiency": 100.0 * first / mu,
        "static_front_load": weight * front,
        "static_rear_load": weight * rear,
    }
    if lock_front is not None:
        out["front_lock_deceleration"] = lock_front * GRAVITY
    rear_first = lock_front is None or lock_rear < lock_front * (1.0 - 1e-9)
    if rear_first:
        ctx.warn(
            "rear_locks_first",
            "The rear axle locks first; the vehicle can then swing round. Brake the front axle more.",
        )
    z = first if v["deceleration"] is None else v["deceleration"] / GRAVITY
    if z > first * (1.0 + 1e-9):
        ctx.warn(
            "wheels_lock", "At this deceleration at least one axle locks; the wanted value cannot be reached like this."
        )
    load_front, load_rear = weight * (front + z * lift), weight * (rear - z * lift)
    if load_rear < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rear axle lifts off at this deceleration.",
            hint=f"The deceleration has to stay below {rear / lift * GRAVITY:.4g} m/s² for this centre of gravity.",
        )
    out |= {
        "front_load": load_front,
        "rear_load": load_rear,
        "load_shift": weight * z * lift,
        "front_brake_force": share * z * weight,
        "rear_brake_force": (1.0 - share) * z * weight,
        "front_friction_use": share * z * weight / load_front,
    }
    if load_rear > 1e-9 * weight:
        out["rear_friction_use"] = (1.0 - share) * z * weight / load_rear
    if v["wheel_radius"] is not None:
        out["front_brake_torque"] = out["front_brake_force"] * v["wheel_radius"]
        out["rear_brake_torque"] = out["rear_brake_force"] * v["wheel_radius"]
    if v["speed"] is not None:
        speed = v["speed"] / 3.6
        way = speed**2 / (2.0 * z * GRAVITY)
        out["braking_distance"] = way
        out["stopping_distance"] = way + speed * v["reaction_time"]
        out["brake_work"] = v["mass"] * speed**2 / 2e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vehicle braking: axle loads, brake balance and stopping distance",
        version="1.0.0",
        summary="Largest deceleration of a two-axle vehicle before an axle locks, axle loads and brake forces front and rear, and the "
        "stopping distance.",
        keywords=(
            "vehicle braking",
            "brake balance",
            "axle load transfer",
            "stopping distance",
            "wheel lock",
            "brake bias",
            "汽车制动",
            "制动力分配",
            "轴荷转移",
            "制动距离",
            "车轮抱死",
        ),
        inputs=(
            positive("mass", "Mass of the vehicle.", "kg", "m"),
            positive("wheelbase", "Distance between the axles.", "mm", "L"),
            positive("front_distance", "Distance from the front axle to the centre of gravity.", "mm", "a_v"),
            positive("centre_height", "Height of the centre of gravity.", "mm", "h"),
            Param(
                "front_share",
                "Share of the front axle in the brake force.",
                unit="percent",
                symbol="φ",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive("road_friction", "Friction coefficient between tyre and road.", None, "μ", hard_max=2.0),
            optional("deceleration", "Deceleration. Left out: the largest one without locking.", "m/s**2", "a"),
            optional("speed", "Speed at the start of braking.", "km/h", "v"),
            Param(
                "reaction_time",
                "Time before the brakes act.",
                unit="s",
                symbol="t_r",
                default=1.0,
                default_reason="common value for an alert driver",
                hard_min=0.0,
            ),
            optional("wheel_radius", "Rolling radius of the wheels, for the brake torques.", "mm", "r"),
        ),
        outputs=(
            Output("largest_deceleration", "Largest deceleration without a locked axle.", "m/s**2", "a_max"),
            Output("front_lock_deceleration", "Deceleration at which the front axle locks.", "m/s**2", "a_V"),
            Output("rear_lock_deceleration", "Deceleration at which the rear axle locks.", "m/s**2", "a_H"),
            Output("brake_efficiency", "Largest deceleration over μ·g.", "percent", "ε"),
            Output("ideal_front_share", "Front share at which both axles lock together.", "percent", "φ_0"),
            Output("front_load", "Front axle load when braking.", "kN", "N_V"),
            Output("rear_load", "Rear axle load when braking.", "kN", "N_H"),
            Output("load_shift", "Load that moves to the front axle.", "kN", "ΔN"),
            Output("static_front_load", "Front axle load at rest.", "kN", "G_V"),
            Output("static_rear_load", "Rear axle load at rest.", "kN", "G_H"),
            Output("front_brake_force", "Brake force of the front axle.", "kN", "B_V"),
            Output("rear_brake_force", "Brake force of the rear axle.", "kN", "B_H"),
            Output("front_friction_use", "Brake force over load, front axle.", "1", "f_V"),
            Output("rear_friction_use", "Brake force over load, rear axle.", "1", "f_H"),
            Output("front_brake_torque", "Brake torque of the front axle, both wheels.", "N*m", "T_V"),
            Output("rear_brake_torque", "Brake torque of the rear axle, both wheels.", "N*m", "T_H"),
            Output("braking_distance", "Way from the start of braking.", "m", "s_B"),
            Output("stopping_distance", "Way with the reaction time.", "m", "s"),
            Output("brake_work", "Energy that the brakes take up.", "kJ", "W"),
        ),
        formulas=(
            "G_V = m·g·(L − a_v)/L, G_H = m·g·a_v/L, g = 9.80665 m/s²",
            "ΔN = m·a·h/L, N_V = G_V + ΔN, N_H = G_H − ΔN",
            "a_V = μ·g·(L − a_v)/(φ·L − μ·h)",
            "a_H = μ·g·a_v/((1 − φ)·L + μ·h)",
            "a_max = min(a_V, a_H), ε = a_max/(μ·g), φ_0 = (L − a_v + μ·h)/L",
            "B_V = φ·m·a, B_H = (1 − φ)·m·a, f_V = B_V/N_V, f_H = B_H/N_H",
            "T_V = B_V·r, T_H = B_H·r",
            "s_B = v²/(2·a), s = s_B + v·t_r, W = m·v²/2",
        ),
        assumptions=(
            "Level road, straight line, constant deceleration and equal friction on all wheels.",
            "Air drag, rolling resistance and engine drag are not counted, which is on the safe side for the distance.",
        ),
        limitations=(
            "Trailers and more than two axles are not covered.",
            "The spinning wheels and the drive train add a little work.",
            "Legal rules for brake balance are not checked.",
        ),
        sources=(BALANCE,),
        related=("mechanical/M-7206", "mechanical/M-7207", "mechanical/M-7204"),
        formula=_formula,
    )
)

"""mechanical/M-8107 — external Geneva drive: geometry, times, speed, acceleration and pin force."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM

CALC_ID = "mechanical/M-8107"

GENEVA = Source(
    title="Kinematics of the external Geneva drive",
    license_status="own_derivation",
    note="The pin enters a slot along the slot, so crank and slot are square there. The wheel angle follows from the triangle of "
    "the two shafts and the pin; speed and acceleration are its derivatives. Checked against numerical derivatives.",
)


def _shape(ratio: float, alpha: float) -> tuple[float, float, float, float]:
    """Wheel angle, first and second derivative by the crank angle, and pin distance over centre distance."""
    square = 1.0 + ratio**2 - 2.0 * ratio * math.cos(alpha)
    angle = math.atan2(ratio * math.sin(alpha), 1.0 - ratio * math.cos(alpha))
    return (
        angle,
        ratio * (math.cos(alpha) - ratio) / square,
        -ratio * (1.0 - ratio**2) * math.sin(alpha) / square**2,
        math.sqrt(square),
    )


def _formula(v, ctx):
    slots, pins = int(v["slots"]), int(v["pins"])
    half = math.pi / slots
    ratio, moving = math.sin(half), math.pi * (1.0 - 2.0 / slots)
    if pins * moving >= 2.0 * math.pi:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {pins} pins are too many for {slots} slots; the next pin would enter before the last one has left.",
            hint=f"At most {math.ceil(2.0 * math.pi / moving) - 1} pins fit with {slots} slots.",
        )
    centre, omega = v["centre_distance"], v["speed"] * RPM
    middle = (1.0 + ratio**2) / (4.0 * ratio)
    peak = math.acos(math.sqrt(middle**2 + 2.0) - middle)
    top = abs(_shape(ratio, peak)[2]) * omega**2
    turn = 60.0 / v["speed"]
    result = {
        "crank_radius": centre * ratio,
        "wheel_radius": centre * math.cos(half),
        "slot_depth": centre * (ratio + math.cos(half) - 1.0) + v["pin_diameter"] / 2.0,
        "indexing_crank_angle": math.degrees(moving),
        "indexing_time": turn * moving / (2.0 * math.pi),
        "dwell_time": turn * (1.0 / pins - moving / (2.0 * math.pi)),
        "motion_share": pins * moving / (2.0 * math.pi),
        "largest_speed": omega * ratio / (1.0 - ratio),
        "start_acceleration": omega**2 * math.tan(half),
        "largest_acceleration": top,
        "peak_angle": math.degrees(peak),
    }
    if v["position"] is not None:
        alpha = math.radians(v["position"])
        if abs(alpha) > moving / 2.0 * (1.0 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at a crank angle of {v['position']:g}° the wheel stands still.",
                hint=f"The wheel moves between {-math.degrees(moving) / 2.0:g}° and {math.degrees(moving) / 2.0:g}°.",
            )
        angle, first, second, _ = _shape(ratio, alpha)
        result["wheel_angle"] = math.degrees(angle)
        result["wheel_speed"] = first * omega
        result["wheel_acceleration"] = second * omega**2
    if v["inertia"] is not None or v["friction_torque"] > 0.0:
        inertia, drag = v["inertia"] or 0.0, v["friction_torque"]

        def force(alpha: float) -> float:
            _, _, second, distance = _shape(ratio, alpha)
            return (inertia * second * omega**2 + drag) / (distance * centre) * 1000.0

        result["largest_wheel_torque"] = inertia * top + drag
        # the load torque and the inertia add up while the wheel speeds up, before the middle position
        grid = [-moving / 2.0 + moving / 2.0 * k / 200.0 for k in range(201)]
        best = max(range(201), key=lambda k: force(grid[k]))
        low, high = grid[max(0, best - 1)], grid[min(200, best + 1)]
        for _ in range(100):
            one, two = low + (high - low) / 3.0, high - (high - low) / 3.0
            low, high = (one, high) if force(one) < force(two) else (low, two)
        result["pin_force"] = max(force(low), force(-moving / 2.0), force(0.0))
    if slots == 3:
        ctx.warn(
            "three_slots",
            "With 3 slots speed and acceleration of the wheel are very high. Use 4 slots or more if you can.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Geneva drive: geometry, indexing time and acceleration",
        version="1.0.0",
        summary=(
            "Radii, slot depth, indexing and dwell time, largest speed and acceleration of the wheel and pin force of an external "
            "Geneva drive."
        ),
        keywords=(
            "Geneva drive",
            "Maltese cross",
            "indexing mechanism",
            "intermittent motion",
            "槽轮机构",
            "马耳他机构",
            "间歇机构",
            "分度时间",
        ),
        inputs=(
            Param("slots", "Number of slots of the wheel.", symbol="z", whole=True, hard_min=3, hard_max=100),
            positive("centre_distance", "Distance between the shafts of crank and wheel.", "mm", "C"),
            positive("speed", "Speed of the crank.", "rpm", "n"),
            Param(
                "pins",
                "Number of pins on the crank, evenly spaced.",
                symbol="k",
                default=1,
                default_reason="one pin",
                whole=True,
                hard_min=1,
                hard_max=6,
            ),
            Param(
                "pin_diameter",
                "Diameter of the pin or roller.",
                unit="mm",
                symbol="d_p",
                default=0.0,
                default_reason="slot depth to the centre of the pin",
                hard_min=0.0,
            ),
            Param(
                "position",
                "Crank angle from the line of the shafts, negative before the middle of the step.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-180.0,
                hard_max=180.0,
            ),
            positive(
                "inertia", "Moment of inertia of wheel and load on the wheel shaft.", "kg*m**2", "J", required=False
            ),
            Param(
                "friction_torque",
                "Friction or load torque on the wheel shaft.",
                unit="N*m",
                symbol="T_R",
                default=0.0,
                default_reason="only inertia",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("crank_radius", "Radius of the pin circle.", "mm", "r"),
            Output("wheel_radius", "Radius of the wheel at the slot openings, to the pin centre.", "mm", "R"),
            Output("slot_depth", "Smallest depth of the slot from that radius.", "mm", "h"),
            Output("indexing_crank_angle", "Crank angle during one step.", "deg", "φ_s"),
            Output("indexing_time", "Time of one step.", "s", "t_s"),
            Output("dwell_time", "Time the wheel stands still between two steps.", "s", "t_r"),
            Output("motion_share", "Share of the time in which the wheel moves.", "1", "τ"),
            Output("largest_speed", "Largest angular speed of the wheel.", "rad/s", "ω_max"),
            Output("start_acceleration", "Angular acceleration when the pin enters the slot.", "rad/s**2", "ε_0"),
            Output("largest_acceleration", "Largest angular acceleration.", "rad/s**2", "ε_max"),
            Output("peak_angle", "Crank angle of the largest acceleration, from the line of the shafts.", "deg", "φ_ε"),
            Output("wheel_angle", "Angle of the slot from the line of the shafts at the given position.", "deg", "ψ"),
            Output("wheel_speed", "Angular speed there.", "rad/s", "ω_2"),
            Output("wheel_acceleration", "Angular acceleration there.", "rad/s**2", "ε_2"),
            Output("largest_wheel_torque", "Largest torque on the wheel shaft.", "N*m", "T_max"),
            Output("pin_force", "Largest force on the pin.", "N", "F_max"),
        ),
        formulas=(
            "λ = r/C = sin(180°/z), R = C·cos(180°/z), h = r + R − C + d_p/2",
            "φ_s = 180°·(1 − 2/z), t_s = (60/n)·φ_s/360°",
            "t_r = (60/n)/k − t_s, τ = k·(1/2 − 1/z) < 1",
            "ψ = arctan(λ·sin φ/(1 − λ·cos φ)), g = 1 + λ² − 2·λ·cos φ",
            "ω_2 = ω·λ·(cos φ − λ)/g, ε_2 = −ω²·λ·(1 − λ²)·sin φ/g², ω = π·n/30",
            "ω_max = ω·λ/(1 − λ), ε_0 = ω²·tan(180°/z), ε_max = |ε_2(φ_ε)|",
            "cos φ_ε = √(q² + 2) − q, q = (1 + λ²)/(4·λ)",
            "T_max = J·ε_max + T_R, F_max = max((J·ε_2 + T_R)/(C·√g)) while the wheel speeds up",
        ),
        assumptions=(
            "The crank turns at constant speed.",
            "The pin enters each slot along the slot, without a jolt in speed.",
        ),
        limitations=(
            "The acceleration jumps when the pin enters and leaves. Play in the slot makes the shock worse.",
            "Friction between pin and slot is not counted.",
        ),
        sources=(GENEVA,),
        related=("mechanical/M-8108", "mechanical/M-7304", "mechanical/M-8010"),
        formula=_formula,
    )
)

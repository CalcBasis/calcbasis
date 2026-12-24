"""mechanical/K-7108 — driven wheels that slip when a crane starts or brakes."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DYNAMICS, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7108"


def _formula(v, ctx):
    loads = [r["load"] for r in v["wheels"]]
    number, grip = len(loads), v["friction"]
    limit = grip * (number * min(loads) if v["drive"] == "separate" else sum(loads))
    sign = 1.0 if v["motion"] == "starting" else -1.0
    against = v["travel_resistance"] + v["wind_force"]
    need = v["mass"] * v["acceleration"] + sign * against
    if need <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: resistance alone slows the crane down faster than this, so the brakes have nothing to do.",
            hint="Give a larger deceleration, or a wind force from behind as a negative value.",
        )
    result = {
        "wheel_force": need,
        "slip_safety": limit / need,
        "grip_limit": limit,
        "largest_acceleration": (limit - sign * against) / v["mass"],
        "weakest_wheel": float(loads.index(min(loads)) + 1),
        "needed_friction": need * grip / limit,
        "all_wheels_safety": grip * sum(loads) / need,
    }
    if v["speed"] is not None and result["largest_acceleration"] > 0.0:
        result["shortest_time"] = v["speed"] / 60.0 / result["largest_acceleration"]
    if result["slip_safety"] < v["safety"]:
        ctx.warn("wheels_slip", "The wheel with the least load slips or has less safety than asked.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Driven crane wheels: slip when starting or braking",
        version="1.0.0",
        summary="Checks if the driven or braked wheels of a crane or trolley grip the rail, with separate drives or a shared shaft, and gives the largest acceleration and the shortest time without slip.",
        keywords=(
            "crane drive wheel slip adhesion",
            "traction check driven wheels crane",
            "wheel skid braking crane travel",
            "起重机 大车 打滑 验算",
            "主动轮 车轮打滑 启动",
            "制动 车轮 抱死 滑行",
        ),
        inputs=(
            Param("motion", "Starting or braking.", kind="choice", choices=("starting", "braking")),
            Param(
                "drive",
                "Each wheel has its own drive or brake with equal torque (separate), or one shaft turns all of them (shared).",
                kind="choice",
                choices=("separate", "shared"),
            ),
            Param(
                "wheels",
                "Driven or braked wheels, with the least load that each one can have.",
                kind="table",
                min_rows=1,
                max_rows=32,
                fields=(positive("load", "Wheel load.", "kN", "P_i"),),
            ),
            positive("mass", "Mass that starts or stops, with rotating parts.", "t", "m"),
            positive("acceleration", "Acceleration or deceleration.", "m/s**2", "a"),
            optional_zero("travel_resistance", "Rolling and flange resistance.", "kN", "F_r", "left out"),
            Param(
                "wind_force",
                "Wind and slope force against the motion. Negative: from behind.",
                unit="kN",
                symbol="F_w",
                default=0.0,
                default_reason="no wind, level track",
            ),
            Param(
                "friction",
                "Friction between wheel and rail.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "safety", "Safety against slip that you ask for.", None, "ν", default=1.0, default_reason="none asked"
            ),
            positive("speed", "Travel speed.", "m/min", "v", required=False),
        ),
        outputs=(
            Output("slip_safety", "Safety against slip.", "1", "ν_S"),
            Output("wheel_force", "Force that all these wheels together put on the rail.", "kN", "F"),
            Output("grip_limit", "Force at which the first wheel slips.", "kN", "F_max"),
            Output("largest_acceleration", "Largest acceleration without slip.", "m/s**2", "a_max"),
            Output("shortest_time", "Shortest time to reach the speed or to stop.", "s", "t"),
            Output("weakest_wheel", "Number of the wheel with the least load.", "1", "i"),
            Output("needed_friction", "Friction that is just enough.", "1", "μ_req"),
            Output("all_wheels_safety", "Safety if all wheels could slip only together.", "1", "ν_A"),
        ),
        formulas=(
            "Starting: F = m·a + F_r + F_w, a_max = (F_max − F_r − F_w)/m",
            "Braking: F = m·a − F_r − F_w, a_max = (F_max + F_r + F_w)/m",
            "Separate: F_max = μ·z·min P_i, shared: F_max = μ·Σ P_i, z: number of these wheels",
            "ν_S = F_max/F, μ_req = F/(z·min P_i) or F/Σ P_i, ν_A = μ·Σ P_i/F",
            "t = v/a_max",
        ),
        assumptions=(
            "Separate drives all give the same torque, so the wheel with the least load slips first.",
            "Speed and acceleration stay even while the crane starts or stops.",
        ),
        limitations=(
            "Take the least wheel loads: without load, with the trolley on the other side. Braking also takes load off the rear wheels.",
            "Wet rails grip much less than dry ones. Take the friction from your code.",
            "Motors give more torque at first. Use the largest acceleration, not the mean one.",
        ),
        sources=(DYNAMICS, STATICS),
        related=("mechanical/M-7308", "mechanical/K-1201", "mechanical/K-7101", "mechanical/K-2309"),
        formula=_formula,
    )
)

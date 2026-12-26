"""mechanical/Z-5403 — acceleration of a load by belt friction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LOAD_BALANCE, G, scope_error

CALC_ID = "mechanical/Z-5403"


def _formula(v, ctx):
    slope, first, last = math.radians(v["slope"]), v["start_speed"], v["end_speed"]
    if v["reserve"] < 1.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the reserve must be at least 1.", hint="Usual values: 1.5 to 2.")
    if first == last:
        raise CalcError("invalid_value", f"{CALC_ID}: both speeds are the same.", hint="Give two different speeds.")
    grip = G * v["friction"] / v["reserve"] * math.cos(slope)
    rate = grip - math.copysign(1.0, last - first) * G * math.sin(slope)
    if rate <= 1e-9 * G:
        raise scope_error(CALC_ID, "the friction cannot hold the load on this slope.", "Reduce the slope.")
    out = {
        "greatest_acceleration": rate,
        "time": abs(last - first) / rate,
        "distance": abs(last - first) * (last + first) / (2.0 * rate),
        "slip_distance": (last - first) ** 2 / (2.0 * rate),
    }
    if v["load_mass"] is not None:
        out["belt_force"] = v["load_mass"] * grip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acceleration of a load by belt friction",
        version="1.0.0",
        summary="Length and time that a load needs to change from one speed to another without slip, or with slip on a belt that already runs at the new speed.",
        keywords=(
            "acceleration belt length",
            "carton slips on belt",
            "induction belt",
            "speed change of a box",
            "加速段长度",
            "不打滑加速度",
            "减速段",
            "件货加速",
            "皮带打滑",
        ),
        inputs=(
            Param(
                "start_speed",
                "Speed at the start.",
                unit="m/s",
                symbol="v_1",
                required=False,
                default=0.0,
                default_reason="starts from rest",
                hard_min=0.0,
            ),
            Param("end_speed", "Speed at the end.", unit="m/s", symbol="v_2", hard_min=0.0),
            Param(
                "friction",
                "Friction factor between load and belt.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "slope",
                "Slope of the belt, positive uphill.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-45.0,
                hard_max=45.0,
            ),
            Param(
                "reserve",
                "Factor by which the friction must exceed what is needed.",
                symbol="S",
                required=False,
                default=1.0,
                default_reason="limit of the friction",
            ),
            Param(
                "load_mass",
                "Mass of the load, for the force.",
                unit="kg",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("greatest_acceleration", "Greatest change of speed per time with this reserve.", "m/s**2", "a"),
            Output("time", "Time for the change of speed.", "s", "t"),
            Output("distance", "Distance over ground.", "m", "x"),
            Output(
                "slip_distance", "Distance that the load slips if the belt already runs at the end speed.", "m", "x_s"
            ),
            Output("belt_force", "Force on the belt during the change, without rolling resistance.", "N", "F"),
        ),
        formulas=(
            "a = g·(μ/S·cos β − sin β) for v_2 > v_1, a = g·(μ/S·cos β + sin β) for v_2 < v_1",
            "t = |v_2 − v_1|/a, x = |v_2² − v_1²|/(2·a)",
            "x_s = (v_2 − v_1)²/(2·a), F = m·g·μ/S·cos β",
        ),
        assumptions=(
            "The full friction with this reserve acts during the whole change of speed.",
            "Sliding friction is as high as friction at rest.",
        ),
        limitations=(
            "Sliding friction is usually lower than friction at rest: use the lower value if the load slips on purpose.",
            "The load must also not tip, see mechanical/Z-5111.",
        ),
        sources=(LOAD_BALANCE,),
        related=(
            "mechanical/Z-5111",
            "mechanical/Z-5402",
            "mechanical/Z-5407",
        ),
        formula=_formula,
    )
)

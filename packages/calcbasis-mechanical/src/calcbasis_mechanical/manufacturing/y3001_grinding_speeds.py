"""mechanical/Y-3001 — grinding: wheel speed, work speed and speed ratio."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, need, one_of, reject_unused, scope_error, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-3001"


def _formula(v, ctx):
    d = v["wheel_diameter"]
    if one_of(CALC_ID, v, ("wheel_rpm", "wheel_speed")) == "wheel_rpm":
        rpm = v["wheel_rpm"]
        speed = surface_speed(rpm, d) / 60.0
    else:
        speed = v["wheel_speed"]
        rpm = spindle_speed(60.0 * speed, d)
    out = {"wheel_speed": speed, "wheel_rpm": rpm}
    turning = ("work_diameter", "work_rpm")
    if v["work_speed"] is not None:
        reject_unused(CALC_ID, v, turning, "a given work speed")
        out["work_speed"] = v["work_speed"]
    elif any(v[x] is not None for x in turning):
        need(CALC_ID, v, turning, "the work speed")
        out["work_speed"] = surface_speed(v["work_rpm"], v["work_diameter"])
    if "work_speed" in out:
        out["speed_ratio"] = 60.0 * speed / out["work_speed"]
    if v["marked_speed"] is not None:
        out["highest_rpm"] = spindle_speed(60.0 * v["marked_speed"], d)
        if speed > v["marked_speed"] * (1.0 + 1e-9):
            ctx.warn("wheel_too_fast", "The wheel runs faster than marked on it. It may burst: do not use it this way.")
    if v["worn_diameter"] is not None:
        if v["worn_diameter"] > d:
            raise scope_error(CALC_ID, "the worn wheel is larger than the wheel now.", "Check the diameters.")
        out["worn_speed"] = speed * v["worn_diameter"] / d
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grinding: wheel speed, work speed and speed ratio",
        version="1.0.0",
        summary="Surface speed of a grinding wheel or its spindle speed, the speed of the work and the ratio between both, with the check against the highest speed marked on the wheel.",
        keywords=(
            "grinding wheel speed",
            "surface speed",
            "speed ratio",
            "wheel rpm",
            "砂轮线速度",
            "砂轮转速",
            "工件速度",
            "速比",
        ),
        inputs=(
            Param(
                "wheel_diameter",
                "Diameter of the wheel as it is now.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_rpm",
                "Speed of the wheel. Give this or wheel_speed.",
                unit="rpm",
                symbol="n_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_speed",
                "Speed at the circumference of the wheel. Give this or wheel_rpm.",
                unit="m/s",
                symbol="v_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_diameter",
                "Diameter of the work in cylindrical grinding.",
                unit="mm",
                symbol="d_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_rpm",
                "Speed of the work in cylindrical grinding.",
                unit="rpm",
                symbol="n_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_speed",
                "Speed of the surface of the work, or of the table. Give this instead of diameter and rpm.",
                unit="m/min",
                symbol="v_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "marked_speed",
                "Highest working speed marked on the wheel.",
                unit="m/s",
                symbol="v_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "worn_diameter",
                "Smallest diameter down to which the wheel is used.",
                unit="mm",
                symbol="d_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wheel_speed", "Speed at the circumference of the wheel.", "m/s", "v_s"),
            Output("wheel_rpm", "Speed of the wheel.", "rpm", "n_s"),
            Output("work_speed", "Speed of the surface of the work.", "m/min", "v_w"),
            Output("speed_ratio", "Wheel speed over work speed.", "1", "q"),
            Output("highest_rpm", "Highest spindle speed for this diameter.", "rpm", "n_max"),
            Output(
                "worn_speed", "Speed at the circumference of the worn wheel at the same spindle speed.", "m/s", "v_min"
            ),
        ),
        formulas=(
            "v_s = π·d_s·n_s/60000",
            "v_w = π·d_w·n_w/1000",
            "q = 60·v_s/v_w",
            "n_max = 60000·v_max/(π·d_s)",
            "v_min = v_s·d_min/d_s",
        ),
        assumptions=(
            "The work speed is small against the wheel speed, so the direction of both does not matter for the ratio.",
        ),
        limitations=(
            "The speed marked on the wheel is the limit, whatever the machine can do. Fit guards and test the wheel as the maker says.",
        ),
        sources=(MOTION,),
        related=(
            "mechanical/Y-3003",
            "mechanical/Y-3010",
            "mechanical/Y-1001",
        ),
        formula=_formula,
    )
)

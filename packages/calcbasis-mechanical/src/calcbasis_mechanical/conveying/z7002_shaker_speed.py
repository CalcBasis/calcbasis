"""mechanical/Z-7002 — conveying speed and capacity of a vibrating conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLOW, SHAKER, G, flight, scope_error

CALC_ID = "mechanical/Z-7002"


def _formula(v, ctx):
    turning, stroke = math.pi * v["frequency"] / 30.0, v["amplitude"] / 1000.0
    angle, slope = math.radians(v["throw_angle"]), math.radians(v["incline"])
    throw = stroke * turning**2 * math.sin(angle) / (G * math.cos(slope))
    if throw <= 1.0:
        raise scope_error(CALC_ID, "the material does not leave the trough (throw number up to 1).", "Raise the speed.")
    start, length = flight(CALC_ID, throw)
    along = stroke * math.cos(angle)
    step = along * (length * math.cos(start) + math.sin(start) - math.sin(start + length))
    step += G * math.sin(slope) * length**2 / (2.0 * turning**2)
    if step <= 0.0:
        raise scope_error(CALC_ID, "the material does not move forward on this slope.", "Reduce slope or throw angle.")
    ideal = step * v["frequency"] / 60.0
    speed = v["speed_factor"] * ideal
    out = {
        "conveying_speed": speed,
        "theoretical_speed": ideal,
        "throw_number": throw,
        "step": 1000.0 * step,
    }
    if along > 1e-9 * stroke:
        out["speed_ratio"] = ideal / (along * turning)
    layer = [v[k] for k in ("width", "depth", "bulk_density")]
    if None not in layer:
        out["capacity"] = 3.6 * layer[2] * layer[0] * layer[1] / 1e6 * speed
    elif any(x is not None for x in layer):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the flow needs width, depth and bulk_density.", hint="Give all three."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conveying speed and capacity of a vibrating conveyor",
        version="1.0.0",
        summary="Speed at which a vibrating trough throws material forward, from amplitude, frequency, throw angle and slope, and the flow for a layer of given width and depth.",
        keywords=(
            "vibratory conveyor speed",
            "fast moves vibrating conveyor",
            "conveying velocity",
            "throw flight",
            "vibrating feeder capacity",
            "shaker trough",
            "振动输送速度",
            "振动给料量",
            "抛掷运动",
            "槽宽",
            "料层厚度",
        ),
        inputs=(
            Param(
                "amplitude",
                "Amplitude: half of the stroke along the line of motion.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "frequency",
                "Cycles per minute, for an unbalance drive its speed.",
                unit="rpm",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throw_angle",
                "Angle between the line of motion and the trough.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "incline",
                "Slope of the trough, positive if it falls in the direction of flow.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level trough",
                hard_min=-30.0,
                hard_max=45.0,
            ),
            Param(
                "speed_factor",
                "Real speed over theoretical speed, for the depth and the kind of material.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="theoretical speed of a single point",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "width",
                "Width of the trough.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the layer.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("conveying_speed", "Mean speed of the material, with the factor.", "m/s", "v"),
            Output("theoretical_speed", "Mean speed of a single point.", "m/s", "v_t"),
            Output("throw_number", "Throw number.", "1", "Γ"),
            Output("step", "Way per cycle.", "mm", "s"),
            Output("speed_ratio", "Theoretical speed over the peak speed of the trough along its length.", "1", "i"),
            Output("capacity", "Mass flow of the layer.", "t/h", "Q"),
        ),
        formulas=(
            "Γ = a·ω²·sin β/(g·cos α), sin φ_1 = 1/Γ, ω = π·n/30",
            "s = a·cos β·(δ·cos φ_1 + sin φ_1 − sin(φ_1 + δ)) + g·sin α·δ²/(2·ω²)",
            "v_t = s·n/60, v = η·v_t, Q = ρ·b·h·v",
        ),
        assumptions=(
            "A single point is carried without slip while it touches the trough, flies freely and lands without rebound.",
            "The flight ends within one cycle.",
        ),
        limitations=(
            "With little friction the material slides while it touches the trough, and the speed differs.",
            "Real layers move more slowly, deep and fine ones much more so: use a factor from trials.",
        ),
        sources=(
            SHAKER,
            FLOW,
        ),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7005",
            "mechanical/Z-7007",
        ),
        formula=_formula,
    )
)

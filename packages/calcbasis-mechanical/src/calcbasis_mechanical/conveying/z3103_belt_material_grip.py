"""mechanical/Z-3103 — acceleration and braking without slip of the material on the belt."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRIP, SLOPE, G, scope_error

CALC_ID = "mechanical/Z-3103"


def _formula(v, ctx):
    slope = math.radians(v["slope"])
    grip = v["friction"] / v["safety_factor"]
    start = G * (grip * math.cos(slope) - math.sin(slope))
    stop = G * (grip * math.cos(slope) + math.sin(slope))
    if start <= 0.0 or stop <= 0.0:
        raise scope_error(
            CALC_ID, "the material slides on this slope even at steady speed.", "Use a lower slope or cleats."
        )
    out = {
        "highest_acceleration": start,
        "highest_deceleration": stop,
        "shortest_start": v["speed"] / start,
        "shortest_stop": v["speed"] / stop,
        "shortest_stopping_distance": v["speed"] ** 2 / stop / 2.0,
        "limit_slope": math.degrees(math.atan(grip)),
    }
    for given, highest, name in (("acceleration", start, "start_reserve"), ("deceleration", stop, "braking_reserve")):
        if v[given] is not None:
            out[name] = highest / v[given]
            if v[given] > highest:
                ctx.warn("material_slips", f"The material slides at this {given}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acceleration and braking without slip of the material on the belt",
        version="1.0.0",
        summary="Highest acceleration in start and deceleration in braking at which bulk material stays in place on a sloping belt, with the shortest times and a check of given values.",
        keywords=(
            "material slip on the belt",
            "allowable acceleration",
            "allowable deceleration",
            "friction of material on belt",
            "rollback",
            "物料打滑",
            "允许加速度",
            "允许减速度",
            "料带摩擦系数",
            "滑料",
        ),
        inputs=(
            SLOPE,
            Param(
                "friction",
                "Friction between material and belt.",
                symbol="μ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "safety_factor",
                "Reserve on the friction.",
                symbol="S_s",
                required=False,
                default=1.0,
                default_reason="no reserve",
                hard_min=1.0,
            ),
            Param("speed", "Speed of the belt.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "acceleration",
                "Acceleration in start, for a check.",
                unit="m/s**2",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deceleration",
                "Deceleration in braking, for a check.",
                unit="m/s**2",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("highest_acceleration", "Highest acceleration.", "m/s**2", "a_max"),
            Output("highest_deceleration", "Highest deceleration.", "m/s**2", "b_max"),
            Output("shortest_start", "Shortest time to full speed.", "s", "t_s"),
            Output("shortest_stop", "Shortest time to stop.", "s", "t_b"),
            Output("shortest_stopping_distance", "Belt travel in this stop.", "m", "s_b"),
            Output(
                "limit_slope", "Slope at which the material slides at steady speed, with the reserve.", "deg", "δ_max"
            ),
            Output("start_reserve", "Highest over given acceleration.", "1", "r_a"),
            Output("braking_reserve", "Highest over given deceleration.", "1", "r_d"),
        ),
        formulas=(
            "a_max = g·(μ_1·cos δ/S_s − sin δ)",
            "b_max = g·(μ_1·cos δ/S_s + sin δ)",
            "t_s = V/a_max, t_b = V/b_max, s_b = V·t_b/2, δ_max = arctan(μ_1/S_s)",
        ),
        assumptions=(
            "Dry friction between material and belt; the material moves as one body.",
            "The slope counts positive for a belt that carries uphill.",
        ),
        limitations=(
            "Vibration over the idlers lowers the grip, and lumps can roll at much lower slopes.",
            "Sliding inside the material is not included.",
        ),
        sources=(GRIP,),
        related=(
            "mechanical/Z-3102",
            "mechanical/Z-3106",
            "mechanical/Z-2104",
        ),
        formula=_formula,
    )
)

"""mechanical/K-1204 — swing of the hanging load when a crane starts or stops."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-1204"


def _formula(v, ctx):
    length, ramp = v["rope_length"], v["ramp_time"]
    pull = v["speed_change"] / ramp
    wave = math.sqrt(GRAVITY / length)
    period = 2.0 * math.pi / wave
    lean = pull / GRAVITY  # rad
    during = lean * (2.0 if ramp >= period / 2.0 else 1.0 - math.cos(wave * ramp))
    after = 2.0 * lean * abs(math.sin(wave * ramp / 2.0))
    top = max(during, after)
    if top > math.radians(20.0):
        ctx.warn("large_swing", "The swing is above 20 degrees. The formulas for small angles are no longer good.")
    result = {
        "acceleration": pull,
        "period": period,
        "mean_angle": math.degrees(lean),
        "largest_angle": math.degrees(top),
        "remaining_angle": math.degrees(after),
        "largest_offset": length * top,
        "remaining_offset": length * after,
        "calm_ramp": period * max(1.0, math.ceil(ramp / period - 1e-9)),
    }
    if v["load_mass"] is not None:
        result["mean_force"] = v["load_mass"] * pull
        result["largest_force"] = v["load_mass"] * GRAVITY * top
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Swing of a crane load from starting and stopping",
        version="1.0.0",
        summary="Largest and remaining swing angle and side offset of a load on hoist ropes when a crane or trolley changes its speed evenly, the period, and a ramp time without remaining swing.",
        keywords=(
            "crane load swing angle",
            "payload pendulum crane",
            "trolley acceleration load sway",
            "anti sway ramp time",
            "吊重 偏摆角 摆幅",
            "起重机 吊物 摆动 周期",
            "小车 加速 吊重 摆角",
        ),
        inputs=(
            positive(
                "rope_length", "Hanging length from the ropes at the trolley to the center of the load.", "m", "l"
            ),
            positive("speed_change", "Change of speed.", "m/s", "Δv"),
            positive("ramp_time", "Time of this change, with even acceleration.", "s", "t_a"),
            positive("load_mass", "Mass of load and hook block, for the forces.", "t", "m_Q", required=False),
        ),
        outputs=(
            Output("acceleration", "Acceleration.", "m/s**2", "a"),
            Output("period", "Period of the swing.", "s", "T"),
            Output("mean_angle", "Mean angle during the change of speed.", "deg", "β_m"),
            Output("largest_angle", "Largest angle.", "deg", "β_max"),
            Output("remaining_angle", "Swing angle that remains afterwards.", "deg", "β_r"),
            Output("largest_offset", "Largest side offset of the load.", "m", "x_max"),
            Output("remaining_offset", "Side offset that remains afterwards.", "m", "x_r"),
            Output("calm_ramp", "Next longer ramp time that leaves no swing.", "s", "t_0"),
            Output("mean_force", "Mean horizontal force of the load on the crane.", "kN", "F_m"),
            Output("largest_force", "Largest horizontal force of the load on the crane.", "kN", "F_max"),
        ),
        formulas=(
            "a = Δv/t_a, T = 2·π·√(l/g), β_m = a/g",
            "β_a = 2·β_m for t_a ≥ T/2, else β_m·[1 − cos(2·π·t_a/T)]",
            "β_r = 2·β_m·|sin(π·t_a/T)|, β_max = max(β_a, β_r)",
            "x = l·β, F_m = m_Q·a, F_max = m_Q·g·β_max",
            "t_0 = n·T, n = 1, 2, 3 …, t_0 ≥ t_a",
        ),
        assumptions=(
            "The load hangs still before the change, and the drive keeps its acceleration in spite of the swing.",
            "Small angles, one stiff pendulum without damping, and a constant rope length.",
        ),
        limitations=(
            "Two changes of speed one after the other can add their swing. In the worst case, add both remaining angles.",
            "Hoisting while travelling, wind and slewing change the swing.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-1201", "mechanical/K-1205", "mechanical/K-1306", "mechanical/K-1001"),
        formula=_formula,
    )
)

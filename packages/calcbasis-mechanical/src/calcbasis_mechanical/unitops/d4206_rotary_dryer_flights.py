"""mechanical/D-4206 — flights and speed of a rotary dryer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import ROTARY_DRYER, positive

CALC_ID = "mechanical/D-4206"

FOOT = 0.3048


def _formula(v, ctx):
    d = v["diameter"]
    per_foot, divisor = v["flights_per_foot"], v["height_divisor"]
    if not 2.4 <= per_foot <= 3.0:
        ctx.warn("flight_count", "Usual shells have 2.4 to 3 flights per foot of diameter.")
    if not 8.0 <= divisor <= 12.0:
        ctx.warn("flight_height", "Flights are usually D/12 to D/8 high.")
    count = max(1, round(per_foot * d / FOOT))
    speed = v["shell_velocity"]
    if not 30.0 * FOOT - 1e-6 <= speed <= 100.0 * FOOT + 1e-6:
        ctx.warn("shell_velocity", "The rim of a rotary dryer usually moves at 9 to 30 m/min.")
    return {
        "flights": count,
        "flight_height": 1000.0 * d / divisor,
        "flight_spacing": 1000.0 * math.pi * d / count,
        "speed": speed / (math.pi * d),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer: flights and speed of the shell",
        version="1.0.0",
        summary=(
            "Number and height of the lifting flights of a rotary dryer and the speed of the shell from the "
            "velocity of its rim."
        ),
        keywords=(
            "lifting flights",
            "lifters rotary dryer",
            "flight height",
            "peripheral speed rotary dryer",
            "rpm rotary drum",
            "抄板",
            "扬料板",
            "抄板数量",
            "抄板高度",
            "转筒转速",
            "圆周速度",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the shell.", "m", "D"),
            positive(
                "shell_velocity",
                "Velocity of the rim of the shell.",
                "m/min",
                "u_r",
                required=False,
                default=18.0,
                default_reason="within the usual 15 to 30 m/min",
            ),
            positive(
                "flights_per_foot",
                "Flights per 0.3048 m of diameter.",
                "1",
                "k_f",
                required=False,
                default=3.0,
                default_reason="value of the example in the source",
            ),
            positive(
                "height_divisor",
                "Diameter of the shell over the height of a flight.",
                "1",
                "k_h",
                required=False,
                default=8.0,
                default_reason="value of the example in the source",
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("flights", "Number of flights around the shell.", "1", "n_f"),
            Output("flight_height", "Height of a flight.", "mm", "h_f"),
            Output("flight_spacing", "Distance between flights along the rim.", "mm", "s_f"),
            Output("speed", "Speed of the shell.", "rpm", "N"),
        ),
        formulas=(
            "n_f = k_f·D/0.3048, rounded to a whole number",
            "h_f = 1000·D/k_h, s_f = 1000·π·D/n_f",
            "N = u_r/(π·D)",
        ),
        assumptions=(("Rules of practice for shells of about 0.3 to 3 m with straight or bent flights in rows."),),
        limitations=(
            (
                "The best form of a flight depends on how the material flows: wet, sticky feed needs radial "
                "flights, free flowing product flights with a lip."
            ),
            (
                "The rules say nothing about the material that the flights carry; check the filling with "
                "mechanical/D-4205."
            ),
        ),
        sources=(ROTARY_DRYER,),
        related=(
            "mechanical/D-4204",
            "mechanical/D-4205",
            "mechanical/D-4207",
            "mechanical/D-4201",
        ),
        formula=_formula,
    )
)

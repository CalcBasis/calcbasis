"""mechanical/Q-4206 — priming time of a pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IDEAL_GAS, G, circle, scope_error

CALC_ID = "mechanical/Q-4206"


def _formula(v, ctx):
    lift, length = v["lift"], v["rising_length"]
    if length < lift * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rising pipe is shorter than the lift.",
            hint="Give the length along the pipe.",
        )
    weight = v["density"] * G / 1000.0  # kPa/m
    start, lowest = v["atmospheric_pressure"], v["lowest_pressure"]
    highest = (start - lowest) / weight
    if lift >= 0.999 * highest:
        raise scope_error(
            CALC_ID,
            f"the pump holds only {max(0.0, highest):.4g} m of the liquid, so it never primes.",
            "Lower the pump, use a foot valve or a better vacuum.",
        )
    pipe, extra = circle(v["pipe_diameter"]) * length, v["dry_volume"] / 1000.0
    # with x = p − p_0 falling from a to b, the integrand is (constant + linear)/x: closed form
    a, b = start - lowest, start - weight * lift - lowest
    per_height = pipe / lift
    # numerator w·(V_0 + A·L − per_height·h) + per_height·p, h = (a − x)/w, p = x + p_0
    constant = weight * (extra + pipe) - per_height * a + per_height * lowest
    slope = 2.0 * per_height
    integral = (constant * math.log(a / b) + slope * (a - b)) / weight
    share_of_lift = lift / highest
    if share_of_lift > 0.8:
        ctx.warn(
            "little_reserve", "The lift is close to the limit: small leaks or warm water keep the pump from priming."
        )
    return {
        "priming_time": 3600.0 * integral / v["air_flow"],
        "end_pressure": b + lowest,
        "air_volume": 1000.0 * (pipe + extra),
        "highest_lift": highest,
        "lift_share": share_of_lift,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Priming time of a pump",
        version="1.0.0",
        summary="Time that a self-priming pump or a vacuum pump needs to draw the water up a suction line, from the air in the line, the lift and the air flow at the falling pressure, with the pressure needed at the end.",
        keywords=(
            "priming time",
            "self-priming pump",
            "suction lift priming",
            "vacuum priming",
            "自吸时间",
            "自吸泵",
            "引水时间",
            "真空引水",
        ),
        inputs=(
            Param(
                "lift",
                "Height of the pump above the water.",
                unit="m",
                symbol="H_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_diameter",
                "Inner diameter of the suction pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rising_length",
                "Length of the rising pipe from the water to the pump.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dry_volume",
                "Further air space at the pump and in level pipes, at the height of the pump.",
                unit="L",
                symbol="V_0",
                required=False,
                default=0.0,
                default_reason="no further space",
                hard_min=0.0,
            ),
            Param(
                "air_flow",
                "Air flow of the pump at its inlet, taken as constant.",
                unit="m**3/h",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lowest_pressure",
                "Lowest absolute pressure that the pump reaches while priming.",
                unit="kPa",
                symbol="p_0",
                required=False,
                default=0.0,
                default_reason="ideal pump",
                hard_min=0.0,
            ),
            Param(
                "atmospheric_pressure",
                "Pressure on the water, absolute.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=998.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("priming_time", "Time until the water reaches the pump.", "s", "t"),
            Output("end_pressure", "Absolute pressure at the pump when the water arrives.", "kPa", "p_e"),
            Output("air_volume", "Air space at the start.", "L", "V"),
            Output("highest_lift", "Lift at which this pump would no longer prime.", "m", "H_max"),
            Output("lift_share", "Lift over the highest one.", "1", "r_H"),
        ),
        formulas=(
            "p(h) = p_a − ρ·g·h, V(h) = V_0 + A·L·(1 − h/H_s)",
            "d(p·V)/dt = −S·p·(1 − p_0/p)",
            "t = (1/S)·∫_0^H_s [ρ·g·V + A·L·p/H_s]/(p − p_0) dh",
        ),
        assumptions=(
            "The air keeps its temperature.",
            "The pipe rises evenly from the water to the pump and its lower end stays covered.",
            "The air flow falls to nothing at the lowest pressure in the way of a constant pumping speed.",
        ),
        limitations=(
            "Leaks at flanges and the seal lengthen the time or stop the priming.",
            "The vapour of warm water limits the vacuum: set the lowest pressure at least to its vapour pressure.",
        ),
        sources=(
            BALANCE,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-8301",
            "mechanical/P-337",
            "mechanical/Q-2102",
        ),
        formula=_formula,
    )
)

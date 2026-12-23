"""mechanical/K-3306 — wheel loads below an equalizer beam."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3306"


def _formula(v, ctx):
    left, right = v["left_arm"], v["right_arm"]
    base = left + right
    load, shift = v["corner_load"], v["side_load"] * v["pin_height"] / base
    loads = (load * right / base - shift, load * left / base + shift)
    wheels = (v["left_wheels"], v["right_wheels"])
    per_wheel = [value / count for value, count in zip(loads, wheels, strict=True)]
    if min(loads) < -1e-9 * load:
        ctx.warn("wheel_lifts", "One side of the equalizer lifts off the rail. The pin sits too high for this force.")
    return {
        "largest_wheel_load": max(per_wheel),
        "left_wheel_load": per_wheel[0],
        "right_wheel_load": per_wheel[1],
        "left_load": loads[0],
        "right_load": loads[1],
        "load_shift": shift,
        "uneven": 100.0 * (max(per_wheel) * sum(wheels) / load - 1.0),
        "beam_moment": max(loads[0] * left, loads[1] * right),
        "equal_arm": base * wheels[1] / sum(wheels),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equalizer beam of a crane: wheel loads",
        version="1.0.0",
        summary="Loads on the wheels on both sides of an equalizer beam from the corner load of a crane, with a force along the rail at the height of the pin, the moment in the beam and the arm that loads all wheels alike.",
        keywords=(
            "equalizer beam crane wheels",
            "balance beam bogie",
            "crane bogie wheel load",
            "corner load wheels",
            "平衡梁 轮压",
            "台车 轮压分配",
            "平衡台车",
        ),
        inputs=(
            positive("corner_load", "Load of the crane corner on the pin of the beam.", "kN", "V"),
            positive("left_arm", "From the pin to the left wheel or to the pin of the left bogie.", "m", "a_1"),
            positive("right_arm", "From the pin to the right wheel or to the pin of the right bogie.", "m", "a_2"),
            Param(
                "left_wheels",
                "Wheels on the left side, shared evenly by their own bogie.",
                unit="1",
                symbol="n_1",
                default=1,
                default_reason="one wheel",
                hard_min=1,
                hard_max=32,
                whole=True,
            ),
            Param(
                "right_wheels",
                "Wheels on the right side, shared evenly by their own bogie.",
                unit="1",
                symbol="n_2",
                default=1,
                default_reason="one wheel",
                hard_min=1,
                hard_max=32,
                whole=True,
            ),
            optional_zero(
                "side_load",
                "Force along the rail on the pin, to the right: wind, starting or braking.",
                "kN",
                "H",
                "no force along the rail",
            ),
            optional_zero(
                "pin_height",
                "Height of the pin above the line where the force leaves: the rail for driven or braked wheels, the lower pins for bogies.",
                "m",
                "h",
                "not counted",
            ),
        ),
        outputs=(
            Output("largest_wheel_load", "Largest load of one wheel.", "kN", "P_max"),
            Output("left_wheel_load", "Load of each left wheel.", "kN", "P_1"),
            Output("right_wheel_load", "Load of each right wheel.", "kN", "P_2"),
            Output("left_load", "Load of the left side.", "kN", "R_1"),
            Output("right_load", "Load of the right side.", "kN", "R_2"),
            Output("load_shift", "Load that the force along the rail moves to the right side.", "kN", "ΔR"),
            Output("uneven", "Largest wheel load above the mean wheel load.", "percent", "δ"),
            Output("beam_moment", "Largest moment in the beam, beside the pin.", "kN*m", "M"),
            Output(
                "equal_arm", "Left arm that would load all wheels alike without H, for the same length.", "m", "a_eq"
            ),
        ),
        formulas=(
            "ΔR = H·h/(a_1 + a_2)",
            "R_1 = V·a_2/(a_1 + a_2) − ΔR, R_2 = V·a_1/(a_1 + a_2) + ΔR",
            "P_1 = R_1/n_1, P_2 = R_2/n_2, P_max = max(P_1, P_2), δ = P_max·(n_1 + n_2)/V − 1",
            "M = max(R_1·a_1, R_2·a_2)",
            "a_eq = (a_1 + a_2)·n_2/(n_1 + n_2)",
        ),
        assumptions=(
            "The pins turn freely, so the beam follows the rail and the supports carry fixed shares.",
            "The bogies below share their load evenly.",
        ),
        limitations=(
            "Run the page again for each level of beams, from the top to the wheels.",
            "Friction in the pins, slope of the rail and forces across the rail are left out.",
            "The weight of the beam and the bogies is not added.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3305", "mechanical/K-3302"),
        formula=_formula,
    )
)

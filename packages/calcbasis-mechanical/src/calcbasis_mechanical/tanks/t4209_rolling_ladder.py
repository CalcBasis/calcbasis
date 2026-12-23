"""mechanical/T-4209 — rolling ladder of a floating roof: angles, travel and bending (API 650, C.3.7)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import DIAMETER, GRAVITY, OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-4209"
LEAST_ANGLE = 35.0  # degrees from the vertical


def _formula(v, ctx):
    top, low, high = v["hinge_height"], v["lowest_deck"], v["highest_deck"]
    if not low < high < top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the heights must rise from the lowest deck over the highest deck to the hinge.",
            hint="Measure all three heights from the same level, for example from the tank bottom.",
        )
    drop = top - low
    shortest = drop / math.cos(math.radians(LEAST_ANGLE))
    length = v["ladder_length"] if v["ladder_length"] is not None else shortest
    if length <= drop:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ladder of {length:.4g} m does not reach over the drop of {drop:.4g} m.",
            hint=f"Use at least {shortest:.4g} m.",
        )
    near, far = math.sqrt(length**2 - drop**2), math.sqrt(length**2 - (top - high) ** 2)
    steep = math.degrees(math.asin(near / length))
    room = v["diameter"] - 2.0 * v["hinge_offset"]
    if steep < LEAST_ANGLE * (1.0 - 1e-9):
        ctx.warn("ladder_too_steep", f"At the lowest roof the ladder stands {steep:.1f}° from the vertical, below 35°.")
    if far > room:
        ctx.warn("track_too_long", "At the highest roof the wheels would run past the far edge. Use a shorter ladder.")
    weight = v["ladder_mass"] * GRAVITY / 1000.0
    point = v["midpoint_load"]
    return {
        "used_length": length,
        "shortest_length": shortest,
        "angle_lowest": steep,
        "angle_highest": math.degrees(math.asin(far / length)),
        "wheel_lowest": near,
        "wheel_highest": far,
        "track_length": far - near,
        "room": room,
        "bending_moment": (point * length / 4.0 + weight * length / 8.0) * far / length,
        "wheel_load": (point + weight) / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rolling ladder of a floating roof",
        version="1.0.0",
        summary="Length, angles, wheel travel, bending moment and wheel load of the rolling ladder that leads from the gauger's platform to the floating roof of a storage tank, by API 650, C.3.7.",
        keywords=(
            "floating roof rolling ladder",
            "rolling ladder length and angle",
            "tank ladder runway track",
            "API 650 C.3.7 ladder",
            "浮顶转动扶梯",
            "转动浮梯长度",
            "浮梯轨道",
        ),
        inputs=(
            DIAMETER,
            positive("hinge_height", "Height of the upper hinge.", "m", "h_t"),
            optional_zero(
                "lowest_deck", "Height of the wheel at the lowest roof.", "m", "h_l", "level of the tank bottom"
            ),
            positive("highest_deck", "Height of the wheel at the highest roof.", "m", "h_u"),
            optional_zero(
                "hinge_offset",
                "Distance from the shell to the hinge, and to be kept free on the far side.",
                "m",
                "a",
                "hinge at the shell",
            ),
            positive(
                "ladder_length", "Length between hinge and wheel, if it is chosen already.", "m", "L_l", required=False
            ),
            optional_zero("ladder_mass", "Mass of the ladder.", "kg", "m_l", "own weight left out"),
            positive(
                "midpoint_load",
                "Load in the middle of the ladder.",
                "kN",
                "P",
                required=False,
                default=4.45,
                default_reason="API 650, C.3.7",
            ),
        ),
        outputs=(
            Output("used_length", "Length that the results use.", "m", "L"),
            Output("shortest_length", "Shortest length for 35° from the vertical at the lowest roof.", "m", "L_min"),
            Output("angle_lowest", "Angle from the vertical at the lowest roof.", "deg", "θ_1"),
            Output("angle_highest", "Angle from the vertical at the highest roof.", "deg", "θ_2"),
            Output("wheel_lowest", "Distance of the wheel from the hinge, lowest roof.", "m", "x_1"),
            Output("wheel_highest", "Distance of the wheel from the hinge, highest roof.", "m", "x_2"),
            Output("track_length", "Way of the wheel on its track.", "m", "Δx"),
            Output("room", "Room for the wheel across the tank.", "m", "x_a"),
            Output("bending_moment", "Largest bending moment, at the highest roof.", "kN*m", "M"),
            Output("wheel_load", "Vertical load of the wheels on the track.", "kN", "R"),
        ),
        formulas=(
            "L_min = (h_t − h_l)/cos 35°, L = L_l, or L_min where L_l is not given",
            "x_1 = √(L² − (h_t − h_l)²), x_2 = √(L² − (h_t − h_u)²), Δx = x_2 − x_1, x_a = D − 2·a",
            "θ_1 = arcsin(x_1/L), θ_2 = arcsin(x_2/L)",
            "M = (P·L/4 + m_l·g·L/8)·sin θ_2, R = (P + m_l·g)/2",
        ),
        assumptions=(
            "The ladder is straight, its weight is even over the length, and the track is level.",
            "The wheels carry only a vertical load, so the hinge carries the other half.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Wind, sideways sway of the roof and a tilted roof are not included.",
            "The moment is for the whole ladder. Each side beam carries half if both work together.",
            "The deck below the track has to carry the wheel load. Check that no pond forms there.",
        ),
        sources=(api650("Appendix C, C.3.7", "Load of 4450 N in the middle and at least 35° from the vertical."),),
        related=("mechanical/T-4201", "mechanical/T-4202", "mechanical/T-4207"),
        formula=_formula,
    )
)

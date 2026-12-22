"""Shared inputs, load cases and sources of the vacuum handling calculations.

Units inside the formulas: vacuum bar below the atmosphere, diameter mm, mass kg, force N.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._oil import positive

G = 9.81

SCHMALZ_FORCE = Source(
    title="Vacuum knowledge, system design example: theoretical holding force of a suction cup",
    publisher="J. Schmalz GmbH",
    license_status="method_cited",
    url="https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/"
    "system-design-calculation-example/theoretical-holding-force-of-a-suction-cup",
    note="Read for the three load cases, the safety factors (1.5 for smooth, dense parts, 2 and more for others), "
    "the friction coefficients and the worked example of a steel sheet of 61.33 kg.",
)
SCHMALZ_CUP = Source(
    title="Vacuum knowledge: design of the suction cup",
    publisher="J. Schmalz GmbH",
    license_status="method_cited",
    url="https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/vacuum-suction-cups/"
    "design-of-the-suction-cup",
    note="Read for the holding force F = Δp·A and the worked examples of a plastic sheet of 50 kg, which round g "
    "to 10 m/s².",
)

LOAD_CASES = {
    "lift_horizontal_face": "cups on top of a level part that is lifted",
    "move_horizontal_face": "cups on top of a level part that is moved sideways",
    "vertical_face": "cups on an upright face, or a part that is swung: friction carries the weight",
}

LOAD_CASE = Param(
    "load_case",
    "lift_horizontal_face: cups on top of a level part that is lifted. move_horizontal_face: the same part moved "
    "sideways. vertical_face: cups on an upright face, or a part that is swung upright, so that friction carries it.",
    kind="choice",
    choices=tuple(LOAD_CASES),
)
MASS = positive("mass", "Mass of the part.", "kg", "m")
ACCELERATION = Param(
    "acceleration",
    "Largest acceleration of the gripper in the direction of the load case, also at an emergency stop.",
    unit="m/s**2",
    symbol="a",
    hard_min=0.0,
    soft_max=50.0,
    range_reason="handling systems usually stay below about 5 g; check the unit",
)
FRICTION = Param(
    "friction_coefficient",
    "Friction between cup and part, needed for move_horizontal_face and vertical_face. Schmalz gives 0.5 for wood, "
    "metal, glass and stone, 0.6 for rough and 0.2 to 0.3 for wet surfaces, 0.1 to 0.3 for oily ones; test it.",
    symbol="μ",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=1.0,
    range_reason="rubber on a clean dry part rarely grips better than this",
)
CUP_COUNT = Param(
    "cup_count",
    "Number of suction cups that share the load evenly.",
    whole=True,
    symbol="z",
    hard_min=1,
)
VACUUM = Param(
    "vacuum",
    "Vacuum in the cups as pressure below the atmosphere: 0.6 bar is a vacuum of about 60 %.",
    unit="bar",
    symbol="p_u",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.01325,
    soft_max=0.9,
    range_reason="ejectors and pumps for handling reach about 0.6 to 0.9 bar",
)


def load_without_safety(calc_id: str, v) -> float:
    """Force in N the cups have to hold, perpendicular to the face, without a safety factor."""
    case, a = v["load_case"], v["acceleration"]
    if case == "lift_horizontal_face":
        return v["mass"] * (G + a)
    mu = v["friction_coefficient"]
    if mu is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: the load case {case} is carried by friction; give friction_coefficient.",
            hint="About 0.5 for dry metal, glass or wood; much less on wet or oily parts. Test the real part.",
        )
    if case == "move_horizontal_face":
        return v["mass"] * (G + a / mu)
    return v["mass"] * (G + a) / mu


def cup_area(diameter: float) -> float:
    """Area in cm² of one cup of a diameter in mm."""
    return math.pi * diameter**2 / 400.0

"""mechanical/N-6201 — duct size from the recommended air velocity."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_AIR, missing, scope_error

CALC_ID = "mechanical/N-6201"


SPEEDS = {  # lower and upper recommended and highest velocity in m/s, table 6.6.3
    "residential": {
        "main": (3.5, 4.5, 6.0),
        "branch": (3.0, 3.0, 5.0),
        "takeoff": (2.5, 2.5, 4.0),
        "fan_inlet": (3.5, 3.5, 4.5),
        "fan_outlet": (5.0, 8.0, 8.5),
    },
    "public": {
        "main": (5.0, 6.5, 8.0),
        "branch": (3.0, 4.5, 6.5),
        "takeoff": (3.0, 3.5, 6.0),
        "fan_inlet": (4.0, 4.0, 5.0),
        "fan_outlet": (6.5, 10.0, 11.0),
    },
}


def _formula(v, ctx):
    low, high, limit = SPEEDS[v["building"]][v["part"]]
    flow, width, height, round_ = v["flow"] / 3600.0, v["width"], v["height"], v["diameter"]
    if round_ is not None and (width is not None or height is not None):
        raise scope_error(CALC_ID, "a round and a rectangular duct are both given.", "Give one of them.")
    if width is not None and height is None:
        raise missing(CALC_ID, "the height of the duct is missing.", "Give width and height, or height alone.")
    area = flow / high
    out = {
        "least_area": flow / limit,
        "good_area": area,
        "round_diameter": math.sqrt(4.0 * area / math.pi),
        "lowest_recommended": low,
        "highest_recommended": high,
        "limit": limit,
    }
    speed = None
    if round_ is not None:
        speed = 4.0 * flow / (math.pi * round_**2)
    elif height is not None:
        if width is None:
            width = out["needed_width"] = area / height
        else:
            speed = flow / (width * height)
        out["aspect_ratio"] = max(width, height) / min(width, height)
        if out["aspect_ratio"] > 4.0 * (1.0 + 1e-9):
            ctx.warn("flat_duct", "The sides differ by more than 4 to 1.")
    if speed is not None:
        if speed > 100.0:
            raise scope_error(CALC_ID, f"the air would move at {speed:.0f} m/s.", "Check the flow and the size.")
        out["velocity"] = speed
        if speed > limit * (1.0 + 1e-9):
            ctx.warn("too_fast", f"The velocity is above the {limit:g} m/s allowed for this part.")
        elif speed > high * (1.0 + 1e-9):
            ctx.warn("above_recommended", f"The velocity is above the recommended {high:g} m/s but still allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Duct size from the recommended air velocity (GB 50736)",
        version="1.0.0",
        summary=(
            "Area and diameter of a duct for the air velocities of table 6.6.3 of GB 50736, for mains, branches, "
            "take-offs and fan connections in dwellings and public buildings, and a check of a given duct."
        ),
        keywords=(
            "duct velocity",
            "duct sizing",
            "recommended air velocity",
            "main duct",
            "branch duct",
            "low velocity duct",
            "rectangular duct",
            "风管风速",
            "风管尺寸",
            "推荐风速",
            "干管风速",
            "支管风速",
            "风管断面",
        ),
        inputs=(
            Param(
                "building",
                "Kind of building.",
                kind="choice",
                choices=("residential", "public"),
                default="public",
                default_reason="most air conditioning systems",
            ),
            Param(
                "part",
                "Part of the duct system.",
                kind="choice",
                choices=("main", "branch", "takeoff", "fan_inlet", "fan_outlet"),
                default="main",
                default_reason="largest ducts first",
            ),
            Param("flow", "Air flow.", unit="m**3/h", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width of a rectangular duct.",
                unit="m",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "height",
                "Height of a rectangular duct; alone to find the width.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "diameter",
                "Diameter of a round duct.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("least_area", "Least area, for the highest velocity allowed.", "m**2", "A_min"),
            Output("good_area", "Area for the upper end of the recommended range.", "m**2", "A_r"),
            Output("round_diameter", "Diameter of a round duct with this area.", "m", "D_r"),
            Output("velocity", "Velocity in the given duct.", "m/s", "v"),
            Output("needed_width", "Width for the given height and the recommended velocity.", "m", "a_r"),
            Output("aspect_ratio", "Longer side over shorter side.", "1", "r_s"),
            Output("lowest_recommended", "Lower end of the recommended range.", "m/s", "v_l"),
            Output("highest_recommended", "Upper end of the recommended range.", "m/s", "v_h"),
            Output("limit", "Highest velocity allowed.", "m/s", "v_max"),
        ),
        formulas=(
            "v_l, v_h and v_max from table 6.6.3",
            "A_min = V/(3600·v_max)",
            "A_r = V/(3600·v_h), D_r = √(4·A_r/π)",
            "v = V/(3600·a·b), or 4·V/(3600·π·D²)",
            "a_r = A_r/b",
            "r_s = longer side/shorter side",
        ),
        assumptions=("Low velocity systems for comfort; the velocities keep the noise of the air down.",),
        limitations=(
            "The sides should not differ by more than 4 to 1.",
            "Kitchen exhaust and the mains of garages may be faster, and smoke exhaust has its own limits.",
            "Then find the pressure loss with mechanical/Q-6105 and choose a standard size.",
        ),
        sources=(GB_50736_AIR,),
        related=(
            "mechanical/Q-6105",
            "mechanical/Q-6102",
            "mechanical/N-6202",
        ),
        formula=_formula,
    )
)

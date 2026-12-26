"""mechanical/Z-4406 — least slope of a chute or hopper and of its corner line."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CHUTE, VALLEY, scope_error

CALC_ID = "mechanical/Z-4406"


def _formula(v, ctx):
    least = v["wall_friction_angle"] + v["margin"]
    if least >= 90.0:
        raise scope_error(CALC_ID, "friction and margin leave no slope below 90 deg.", "Check both angles.")
    first = math.radians(v["wall_slope"])
    out = {
        "least_slope": least,
        "equal_wall_slope": math.degrees(math.atan(math.sqrt(2.0) * math.tan(math.radians(least)))),
    }
    flattest = v["wall_slope"]
    if v["next_wall_slope"] is not None:
        second = math.radians(v["next_wall_slope"])
        cot = math.hypot(math.cos(first) / math.sin(first), math.cos(second) / math.sin(second))
        flattest = math.degrees(math.atan2(1.0, cot))
        out["corner_slope"] = flattest
        out["inside_angle"] = 180.0 - math.degrees(math.acos(math.cos(first) * math.cos(second)))
    out["governing_slope"] = flattest
    out["reserve"] = flattest - v["wall_friction_angle"]
    if out["reserve"] <= 0.0:
        ctx.warn("does_not_slide", "The material does not slide on the flattest line.")
    elif flattest < least * (1.0 - 1e-12):
        ctx.warn("little_margin", "The material slides, but with less than the wanted margin.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least slope of a chute or hopper and of its corner line",
        version="1.0.0",
        summary="Least slope for sliding from the wall friction angle with a margin, the slope of the corner line between two inclined walls, and the wall slope that keeps this corner steep enough.",
        keywords=(
            "valley angle",
            "chute angle",
            "hopper corner",
            "wall friction angle",
            "material sticks in corner",
            "谷角",
            "棱线倾角",
            "溜槽倾角",
            "料斗角",
            "壁面摩擦角",
        ),
        inputs=(
            Param(
                "wall_friction_angle",
                "Wall friction angle between material and wall.",
                unit="deg",
                symbol="φ_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param("margin", "Angle added for safe flow.", unit="deg", symbol="Δφ", hard_min=0.0, hard_max=45.0),
            Param(
                "wall_slope",
                "Slope of the wall against the level.",
                unit="deg",
                symbol="α_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "next_wall_slope",
                "Slope of the wall at right angles to it; left out, a plain chute without a sloping corner.",
                unit="deg",
                symbol="α_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("least_slope", "Least slope for sliding with the margin.", "deg", "α_min"),
            Output("corner_slope", "Slope of the line in which both walls meet.", "deg", "β"),
            Output("governing_slope", "Flattest line on which material must slide.", "deg", "α_g"),
            Output("reserve", "Flattest slope less the wall friction angle.", "deg", "Δα"),
            Output(
                "equal_wall_slope",
                "Slope that two equal walls need so that their corner has the least slope.",
                "deg",
                "α_e",
            ),
            Output("inside_angle", "Angle between both walls, for the bent plate or angle in the corner.", "deg", "δ"),
        ),
        formulas=(
            "α_min = φ_w + Δφ",
            "cot² β = cot² α_1 + cot² α_2",
            "tan α_e = √2·tan α_min",
            "δ = 180° − acos(cos α_1·cos α_2)",
        ),
        assumptions=("Both walls are flat and, seen from above, meet at right angles.",),
        limitations=(
            "Material that sticks, freezes or cakes needs more than friction alone says.",
            "This is sliding on a wall, not mass flow of a bin: for that the angle also depends on the internal friction.",
        ),
        sources=(
            CHUTE,
            VALLEY,
        ),
        related=(
            "mechanical/Z-4404",
            "mechanical/Z-4408",
            "mechanical/T-9304",
        ),
        formula=_formula,
    )
)

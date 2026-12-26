"""mechanical/Y-9406 — radius from chord and height of the arc."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GEOMETRY, one_of, scope_error

CALC_ID = "mechanical/Y-9406"


def _formula(v, ctx):
    chord = v["chord"]
    side = -1.0 if v["surface"] == "convex" else 1.0
    if one_of(CALC_ID, v, ("height", "radius")) == "height":
        height = v["height"]
        if height > 0.5 * chord * (1.0 + 1e-12):
            raise scope_error(CALC_ID, "the arc is more than a half circle.", "Measure the diameter instead.")
        centre = chord**2 / (8.0 * height) + 0.5 * height
        radius = centre + side * v["foot_radius"]
        if radius <= 0.0:
            raise scope_error(CALC_ID, "the feet are larger than the arc.", "Check foot_radius and the height.")
    else:
        radius = v["radius"]
        centre = radius - side * v["foot_radius"]
        if centre < 0.5 * chord * (1.0 - 1e-12):
            raise scope_error(CALC_ID, "the feet do not reach the arc.", "Take a shorter chord.")
        root = math.sqrt(max(0.0, centre**2 - 0.25 * chord**2))
        height = 0.25 * chord**2 / (centre + root)
    angle = 2.0 * math.asin(min(1.0, chord / (2.0 * centre)))
    return {
        "arc_radius": radius,
        "arc_height": height,
        "radius_error": v["height_error"] / 1000.0 * abs(chord**2 / (8.0 * height**2) - 0.5),
        "arc_angle": math.degrees(angle),
        "arc_length": radius * angle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radius from chord and height of the arc",
        version="1.0.0",
        summary="Radius of an arc from a chord and its height, also with feet or balls of a gauge that rest on the surface, or the height that a radius gives, with the error.",
        keywords=(
            "radius measurement",
            "sagitta",
            "chord height",
            "spherometer",
            "弦高",
            "半径测量",
            "弓高弦长",
            "大圆弧半径",
        ),
        inputs=(
            Param(
                "chord",
                "Chord, or distance between the feet.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of the arc over the chord, or depth reading against a flat.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius",
                "Radius, to get the height.",
                unit="mm",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surface",
                "Side that is measured.",
                kind="choice",
                choices=("convex", "concave"),
                required=False,
                default="convex",
                default_reason="only matters with foot_radius",
            ),
            Param(
                "foot_radius",
                "Radius of the round feet.",
                unit="mm",
                symbol="r_f",
                required=False,
                default=0.0,
                default_reason="sharp feet",
                hard_min=0.0,
            ),
            Param(
                "height_error",
                "Error of the height.",
                unit="um",
                symbol="δ_h",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("arc_radius", "Radius of the surface.", "mm", "R_a"),
            Output("arc_height", "Height.", "mm", "h_a"),
            Output("radius_error", "Error of the radius from the error of the height.", "mm", "δ_R"),
            Output("arc_angle", "Angle of the arc between the feet.", "deg", "φ"),
            Output("arc_length", "Length of the arc between the points of touch.", "mm", "l_a"),
        ),
        formulas=(
            "R_c = c²/(8·h) + h/2",
            "R_a = R_c − r_f (convex), R_c + r_f (concave)",
            "δ_R = δ_h·|c²/(8·h²) − 1/2|",
            "φ = 2·asin(c/(2·R_c)), l_a = R_a·φ",
        ),
        assumptions=(
            "The surface is a true circle between the feet; the height is taken in the middle.",
            "With round feet the depth gauge was set to zero on a flat.",
        ),
        limitations=(
            "A flat arc makes the radius very sensitive to the height: use a longer chord.",
            "For a spherometer with three feet the chord is the diameter of the circle through them.",
        ),
        sources=(GEOMETRY,),
        related=(
            "mechanical/Y-9405",
            "mechanical/M-3108",
        ),
        formula=_formula,
    )
)

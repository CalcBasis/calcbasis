"""mechanical/W-26 — circular-arc weld line: length, centroid and unit-throat section properties."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._group import OWN_GEOMETRY, WELD_AS_LINE


def _formula(v, ctx):
    r = v["radius"]
    a1, a2 = math.radians(v["start_angle"]), math.radians(v["end_angle"])
    sweep = a2 - a1
    length = r * sweep
    # First moments about the centre of the arc, per unit throat.
    cx = r * r * (math.sin(a2) - math.sin(a1)) / length
    cy = r * r * (math.cos(a1) - math.cos(a2)) / length
    # Second moments about axes through the centre of the arc.
    half = (math.sin(2.0 * a2) - math.sin(2.0 * a1)) / 2.0
    ix_centre = r**3 / 2.0 * (sweep - half)
    iy_centre = r**3 / 2.0 * (sweep + half)
    ixy_centre = r**3 / 2.0 * (math.sin(a2) ** 2 - math.sin(a1) ** 2)
    ix = ix_centre - length * cy * cy
    iy = iy_centre - length * cx * cx
    return {
        "length": length,
        "centroid_x": v["centre_x"] + cx,
        "centroid_y": v["centre_y"] + cy,
        "centroid_radius": math.hypot(cx, cy),
        "unit_ix": ix,
        "unit_iy": iy,
        "unit_ixy": ixy_centre - length * cx * cy,
        "unit_polar": ix + iy,
        "unit_polar_about_centre": r**3 * sweep,
    }


_ANGLE = dict(unit="deg", hard_min=-360.0, hard_max=720.0)

register(
    Calculation(
        id="mechanical/W-26",
        name="Circular-arc weld line: section properties",
        version="1.0.0",
        summary=(
            "Length, centroid and unit-throat second moments of a weld that follows a circular arc, such as a "
            "weld part-way round a tube or bar, or the rounded corner of a weld around a hollow section. Treats "
            "the weld as a line. Use the results to add arcs to a weld group by hand with the parallel-axis "
            "rule, since mechanical/W-02 and W-03 take straight segments only; a full circle is covered by "
            "mechanical/W-17."
        ),
        keywords=(
            "arc weld segment",
            "curved weld",
            "partial circumference weld",
            "weld as a line",
            "centroid of arc",
            "section properties",
            "圆弧焊缝",
            "弧形焊缝",
            "焊缝截面特性",
        ),  # fmt: skip
        inputs=(
            Param(
                "radius",
                "Radius of the arc (weld root line).",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_angle",
                "Angle of the start of the arc, counter-clockwise from the x axis, seen from the centre.",
                symbol="θ_1",
                **_ANGLE,
            ),
            Param(
                "end_angle",
                "Angle of the end of the arc; larger than start_angle by at most 360°.",
                symbol="θ_2",
                **_ANGLE,
            ),
            Param(
                "centre_x",
                "x coordinate of the centre of the arc.",
                unit="mm",
                default=0.0,
                default_reason="Coordinates measured from the centre of the arc.",
            ),
            Param(
                "centre_y",
                "y coordinate of the centre of the arc.",
                unit="mm",
                default=0.0,
                default_reason="Coordinates measured from the centre of the arc.",
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "sweep",
                "hard",
                "end_angle must be larger than start_angle by more than 0° and at most 360°",
                lambda v: 0.0 < v["end_angle"] - v["start_angle"] <= 360.0,
                hint="Angles are counter-clockwise; a quarter circle in the first quadrant runs from 0° to 90°.",
            ),
        ),
        outputs=(
            Output("length", "Length of the arc.", "mm", "L"),
            Output("centroid_x", "x coordinate of the centroid.", "mm"),
            Output("centroid_y", "y coordinate of the centroid.", "mm"),
            Output(
                "unit_ix", "Second moment per unit throat about the centroidal axis parallel to x.", "mm**3", "I_u,x"
            ),
            Output(
                "unit_iy", "Second moment per unit throat about the centroidal axis parallel to y.", "mm**3", "I_u,y"
            ),
            Output("unit_ixy", "Product moment per unit throat about the centroidal axes.", "mm**3", "I_u,xy"),
            Output("unit_polar", "Polar moment per unit throat about the centroid.", "mm**3", "J_u"),
            Output(
                "unit_polar_about_centre", "Polar moment per unit throat about the centre of the arc, r³ · θ.", "mm**3"
            ),
            Output("centroid_radius", "Distance of the centroid from the centre of the arc.", "mm", intermediate=True),
        ),
        formulas=(
            "L = r · θ,   θ = θ_2 − θ_1 in radians",
            "centroid from the centre: x = r · (sin θ_2 − sin θ_1) / θ,   y = r · (cos θ_1 − cos θ_2) / θ",
            "about the centre: I_x = r³ / 2 · (θ − (sin 2θ_2 − sin 2θ_1) / 2),   I_y = r³ / 2 · (θ + (sin 2θ_2 − sin 2θ_1) / 2)",
            "about the centroid: I_u,x = I_x − L · y²,   I_u,y = I_y − L · x²,   J_u = I_u,x + I_u,y",
        ),
        assumptions=("The weld is a line of unit throat along the arc; its own thickness is neglected.",),
        limitations=(
            "Properties of one arc only: combine it with other segments by hand with the parallel-axis rule.",
            "Multiply by the throat thickness to get the properties of the weld section.",
        ),
        sources=(OWN_GEOMETRY, WELD_AS_LINE),
        related=("mechanical/W-02", "mechanical/W-03", "mechanical/W-17"),
        formula=_formula,
    )
)

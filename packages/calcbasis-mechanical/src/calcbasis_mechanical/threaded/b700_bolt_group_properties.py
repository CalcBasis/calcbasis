"""mechanical/B-700 — geometric properties of a bolt group (identical bolts treated as points)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._bolt_group import BOLT_GROUP_ELASTIC, BOLTS, OWN_STATICS, bolt_group

CALC_ID = "mechanical/B-700"


def _formula(v, ctx):
    group = bolt_group(v["bolts"], CALC_ID)
    c_x = max(abs(x - group.cx) for x, _ in group.points)
    c_y = max(abs(y - group.cy) for _, y in group.points)
    r_max = max(math.hypot(x - group.cx, y - group.cy) for x, y in group.points)
    out = {
        "bolt_count": float(group.count),
        "centroid_x": group.cx,
        "centroid_y": group.cy,
        "sum_y_squared": group.ix,
        "sum_x_squared": group.iy,
        "sum_xy": group.ixy,
        "polar_sum": group.j,
        "extreme_distance_x": c_x,
        "extreme_distance_y": c_y,
        "extreme_radius": r_max,
        "polar_modulus": group.j / r_max,
    }
    if c_y > 1e-12 * r_max:
        out["modulus_x"] = group.ix / c_y
    if c_x > 1e-12 * r_max:
        out["modulus_y"] = group.iy / c_x
    if group.collinear:
        ctx.warn(
            "collinear_group",
            "All bolts lie on one straight line. Such a group cannot resist a moment that would rotate the plate "
            "about that line; the modulus about that line is not returned.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolt group properties (identical bolts treated as points)",
        version="1.0.0",
        summary=(
            "Geometric properties of a pattern of identical bolts given by their positions: number of bolts, "
            "centroid, the sums Σy², Σx² and Σxy about the centroid, the polar sum Σr², the distances to the "
            "farthest bolt, and the moduli Σy²/c_y, Σx²/c_x and Σr²/r_max. Multiply by the area of one bolt to get "
            "second moments of area. These are the quantities the elastic bolt-group methods use: "
            "mechanical/B-701 for loads in the plane of the group and mechanical/B-702 for tension and bending."
        ),
        keywords=(
            "bolt group",
            "bolt pattern",
            "bolt group centroid",
            "polar moment of bolt group",
            "sum of r squared",
            "bolt group section modulus",
            "螺栓组",
            "螺栓群",
            "形心",
            "极惯性矩",
            "截面模量",
        ),
        inputs=(BOLTS,),
        outputs=(
            Output("bolt_count", "Number of bolts.", "1", "n"),
            Output("centroid_x", "x of the centroid of the group.", "mm", "x̄"),
            Output("centroid_y", "y of the centroid of the group.", "mm", "ȳ"),
            Output(
                "sum_y_squared",
                "Σ (y − ȳ)²: second moment about the centroidal x axis per unit bolt area. Resists a moment about x.",
                "mm**2",
                "I_x,u",
            ),
            Output(
                "sum_x_squared",
                "Σ (x − x̄)²: second moment about the centroidal y axis per unit bolt area. Resists a moment about y.",
                "mm**2",
                "I_y,u",
            ),
            Output(
                "sum_xy",
                "Σ (x − x̄)(y − ȳ): product of inertia per unit bolt area. Zero for a group with an axis of "
                "symmetry parallel to x or y.",
                "mm**2",
                "I_xy,u",
            ),
            Output("polar_sum", "Σ r² = Σ (x − x̄)² + Σ (y − ȳ)². Resists a moment in the plane.", "mm**2", "J_u"),
            Output("extreme_distance_x", "Largest |x − x̄| of any bolt.", "mm", "c_x"),
            Output("extreme_distance_y", "Largest |y − ȳ| of any bolt.", "mm", "c_y"),
            Output("extreme_radius", "Largest distance of any bolt from the centroid.", "mm", "r_max"),
            Output(
                "modulus_x",
                "I_x,u / c_y: a moment about x divided by this is the force on the farthest bolt (when Σxy = 0). "
                "Omitted when all bolts lie on the x axis through the centroid.",
                "mm",
                "Z_x,u",
            ),
            Output(
                "modulus_y",
                "I_y,u / c_x: a moment about y divided by this is the force on the farthest bolt (when Σxy = 0). "
                "Omitted when all bolts lie on the y axis through the centroid.",
                "mm",
                "Z_y,u",
            ),
            Output(
                "polar_modulus",
                "J_u / r_max: an in-plane moment divided by this is the shear force it puts on the farthest bolt.",
                "mm",
                "Z_p,u",
            ),
        ),
        formulas=(
            "x̄ = Σ x_i / n ;  ȳ = Σ y_i / n",
            "I_x,u = Σ (y_i − ȳ)² ;  I_y,u = Σ (x_i − x̄)² ;  I_xy,u = Σ (x_i − x̄)(y_i − ȳ)",
            "J_u = I_x,u + I_y,u = Σ r_i²",
            "Z_x,u = I_x,u / c_y ;  Z_y,u = I_y,u / c_x ;  Z_p,u = J_u / r_max",
        ),
        assumptions=(
            "All bolts have the same cross-section and stiffness, so the centroid is the plain average of the "
            "positions.",
            "Each bolt is a point: its own second moment of area is neglected against the group's.",
        ),
        limitations=(
            "Not valid for groups that mix bolt sizes or materials.",
            "Geometric properties only: no forces or strength. Use mechanical/B-701 or B-702 for bolt forces.",
        ),
        sources=(BOLT_GROUP_ELASTIC, OWN_STATICS),
        related=("mechanical/B-701", "mechanical/B-702", "mechanical/B-09", "mechanical/W-02"),
        formula=_formula,
    )
)

"""mechanical/W-02 — section properties of a weld group treated as lines."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._group import OWN_GEOMETRY, SEGMENTS, WELD_AS_LINE, line_group


def _formula(v, ctx):
    group = line_group(v["segments"], "mechanical/W-02", ctx)
    if group.collinear:
        ctx.warn(
            "collinear_group",
            "All welds lie on one straight line. Such a group has no bending stiffness about that line and very "
            "little torsional stiffness; do not rely on it to resist those moments.",
        )
    return {
        "total_length": group.length,
        "centroid_x": group.cx,
        "centroid_y": group.cy,
        "unit_inertia_x": group.ix,
        "unit_inertia_y": group.iy,
        "unit_product_of_inertia": group.ixy,
        "unit_polar_inertia": group.j,
        "extreme_distance_x": max(abs(x - group.cx) for x, _ in group.points),
        "extreme_distance_y": max(abs(y - group.cy) for _, y in group.points),
        "extreme_radius": max(math.hypot(x - group.cx, y - group.cy) for x, y in group.points),
    }


register(
    Calculation(
        id="mechanical/W-02",
        name="Weld group properties (welds treated as lines)",
        version="1.0.0",
        summary=(
            "Geometric properties of a group of straight welds treated as lines of unit throat: total length, "
            "centroid, second moments about the centroidal x and y axes, product of inertia and polar moment, "
            "plus the distances to the farthest weld point. Works for any layout given as segments (box, C, L, "
            "parallel lines, arbitrary). Multiply the unit properties by the throat thickness to get section "
            "properties in mm⁴, or use mechanical/W-03 to get stresses directly."
        ),
        keywords=(
            "weld group",
            "weld as line",
            "weld centroid",
            "polar moment",
            "unit second moment",
            "section modulus of weld",
            "weld pattern",
            "焊缝组",
            "焊缝形心",
            "极惯性矩",
            "惯性矩",
        ),
        inputs=(SEGMENTS,),
        outputs=(
            Output("total_length", "Total weld length.", "mm", "L"),
            Output("centroid_x", "x of the centroid of the weld group.", "mm", "x̄"),
            Output("centroid_y", "y of the centroid of the weld group.", "mm", "ȳ"),
            Output(
                "unit_inertia_x",
                "Unit second moment about the centroidal x axis, ∫ y² dL. Resists bending about x.",
                "mm**3",
                "I_x,u",
            ),
            Output(
                "unit_inertia_y",
                "Unit second moment about the centroidal y axis, ∫ x² dL. Resists bending about y.",
                "mm**3",
                "I_y,u",
            ),
            Output(
                "unit_product_of_inertia",
                "Unit product of inertia ∫ x·y dL about the centroid. Zero for a group with an axis of symmetry "
                "parallel to x or y.",
                "mm**3",
                "I_xy,u",
            ),
            Output("unit_polar_inertia", "Unit polar moment J_u = I_x,u + I_y,u. Resists torsion.", "mm**3", "J_u"),
            Output("extreme_distance_x", "Largest |x − x̄| of any weld point.", "mm", "c_x"),
            Output("extreme_distance_y", "Largest |y − ȳ| of any weld point.", "mm", "c_y"),
            Output("extreme_radius", "Largest distance of any weld point from the centroid.", "mm", "r_max"),
        ),
        formulas=(
            "L = Σ L_i ;  x̄ = Σ L_i · x_m,i / L ;  ȳ = Σ L_i · y_m,i / L   (x_m, y_m: segment midpoint)",
            "I_x,u = Σ L_i · [ Δy_i² / 12 + (y_m,i − ȳ)² ]",
            "I_y,u = Σ L_i · [ Δx_i² / 12 + (x_m,i − x̄)² ]",
            "I_xy,u = Σ L_i · [ Δx_i · Δy_i / 12 + (x_m,i − x̄)(y_m,i − ȳ) ]",
            "J_u = I_x,u + I_y,u",
        ),
        assumptions=(
            "Each weld is a line with no width; the throat thickness is small compared with the size of the group.",
            "The second moment of a weld about its own length axis is neglected.",
            "All welds have the same throat thickness (needed for the centroid to be purely geometric).",
        ),
        limitations=(
            "Straight segments only; approximate curved welds with short segments.",
            "Not valid for groups whose welds have different throat thicknesses.",
            "Geometric properties only: no stresses or strength. Use mechanical/W-03 for stresses.",
        ),
        sources=(WELD_AS_LINE, OWN_GEOMETRY),
        related=("mechanical/W-01", "mechanical/W-03", "mechanical/W-26"),
        formula=_formula,
    )
)

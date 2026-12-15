"""mechanical/W-100 — properties of common weld group shapes from their width and depth."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register
from calcbasis.model import Context

from ._group import OWN_GEOMETRY, WELD_AS_LINE, line_group

CALC_ID = "mechanical/W-100"

SHAPES = ("box", "two_vertical", "two_horizontal", "c_shape", "l_shape", "h_shape", "circle")


def _segments(shape: str, b: float, d: float) -> list[dict[str, float]]:
    def seg(x1, y1, x2, y2):
        return {"x1": x1, "y1": y1, "x2": x2, "y2": y2}

    if shape == "box":
        return [seg(0, 0, b, 0), seg(b, 0, b, d), seg(b, d, 0, d), seg(0, d, 0, 0)]
    if shape == "two_vertical":
        return [seg(0, 0, 0, d), seg(b, 0, b, d)]
    if shape == "two_horizontal":
        return [seg(0, 0, b, 0), seg(0, d, b, d)]
    if shape == "c_shape":
        return [seg(b, 0, 0, 0), seg(0, 0, 0, d), seg(0, d, b, d)]
    if shape == "l_shape":
        return [seg(b, 0, 0, 0), seg(0, 0, 0, d)]
    # h_shape: two horizontal welds of width b joined by a vertical weld at mid-width (I-section flange-web outline)
    return [seg(0, 0, b, 0), seg(0, d, b, d), seg(b / 2.0, 0, b / 2.0, d)]


def _circle(diameter: float) -> dict[str, float]:
    r = diameter / 2.0
    inertia = math.pi * r**3
    return {
        "total_length": math.pi * diameter,
        "centroid_x": r,
        "centroid_y": r,
        "unit_inertia_x": inertia,
        "unit_inertia_y": inertia,
        "unit_polar_inertia": 2.0 * inertia,
        "unit_modulus_x_top": inertia / r,
        "unit_modulus_x_bottom": inertia / r,
        "unit_modulus_y": inertia / r,
        "unit_polar_modulus": 2.0 * inertia / r,
    }


def _formula(v, ctx: Context):
    shape, b, d = v["shape"], v["width"], v["depth"]
    if shape == "circle":
        if b is not None:
            ctx.warn("width_not_used", "width is not used for a circle; depth is taken as the diameter.")
        return _circle(d)
    if b is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs width for the shape {shape}.",
            hint="Give width b, the horizontal dimension of the weld group (the spacing for two_vertical).",
            details={"missing": ["width"]},
        )
    group = line_group(_segments(shape, b, d), CALC_ID, ctx)
    top = max(y for _, y in group.points) - group.cy
    bottom = group.cy - min(y for _, y in group.points)
    side = max(abs(x - group.cx) for x, _ in group.points)
    r_max = max(math.hypot(x - group.cx, y - group.cy) for x, y in group.points)
    out = {
        "total_length": group.length,
        "centroid_x": group.cx,
        "centroid_y": group.cy,
        "unit_inertia_x": group.ix,
        "unit_inertia_y": group.iy,
        "unit_polar_inertia": group.j,
        "unit_polar_modulus": group.j / r_max,
    }
    if top > 0.0:
        out["unit_modulus_x_top"] = group.ix / top
    if bottom > 0.0:
        out["unit_modulus_x_bottom"] = group.ix / bottom
    if side > 0.0:
        out["unit_modulus_y"] = group.iy / side
    if shape == "l_shape":
        out["unit_product_of_inertia"] = group.ixy
        ctx.warn(
            "unsymmetric_group",
            "The L shape has no axis of symmetry: its product of inertia is not zero, so bending about x also "
            "stresses the weld as if bent about y. Use mechanical/W-03 for stresses in such a group.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weld group properties of common shapes (box, C, L, H, parallel lines, circle)",
        version="1.0.0",
        summary=(
            "Unit properties of the weld groups found in most machine and steel brackets, from the width and "
            "depth of the group: box, two vertical or two horizontal lines, C, L, H and circle. Gives the "
            "length, centroid, unit second moments, polar moment and the unit section moduli at the top, "
            "bottom and side, which turn a bending moment into force per unit length of weld. Same method as "
            "mechanical/W-02 without having to list the segments."
        ),
        keywords=(
            "weld group shapes",
            "weld as line formulas",
            "unit section modulus",
            "box weld",
            "C-shaped weld",
            "weld treated as line table",
            "焊缝组",
            "焊缝截面特性",
            "单位截面模量",
            "常见焊缝形状",
        ),
        inputs=(
            Param(
                "shape",
                "box: closed rectangle b × d. two_vertical: two lines of length d, b apart. two_horizontal: two "
                "lines of length b, d apart. c_shape: two horizontal lines b and one vertical line d joining their "
                "left ends. l_shape: one horizontal line b and one vertical line d meeting at the corner. h_shape: "
                "two horizontal lines b, d apart, joined by a vertical line at mid-width. circle: a ring of "
                "diameter d.",
                kind="choice",
                choices=SHAPES,
            ),
            Param(
                "width",
                "Width b of the group in x (the spacing of the lines for two_vertical). Not used for circle.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e5,
            ),
            Param(
                "depth",
                "Depth d of the group in y (the diameter for circle).",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e5,
            ),
        ),
        outputs=(
            Output("total_length", "Total weld length.", "mm", "L"),
            Output("centroid_x", "x of the centroid, from the left edge of the group.", "mm", "x̄"),
            Output("centroid_y", "y of the centroid, from the bottom of the group.", "mm", "ȳ"),
            Output("unit_inertia_x", "Unit second moment about the centroidal x axis.", "mm**3", "I_x,u"),
            Output("unit_inertia_y", "Unit second moment about the centroidal y axis.", "mm**3", "I_y,u"),
            Output("unit_polar_inertia", "Unit polar moment J_u = I_x,u + I_y,u.", "mm**3", "J_u"),
            Output(
                "unit_modulus_x_top",
                "I_x,u divided by the distance from the centroid to the top weld. M / S gives the force per "
                "unit length there.",
                "mm**2",
                "S_x,top",
            ),
            Output("unit_modulus_x_bottom", "I_x,u divided by the distance to the bottom weld.", "mm**2", "S_x,bot"),
            Output("unit_modulus_y", "I_y,u divided by the largest horizontal distance to a weld.", "mm**2", "S_y"),
            Output("unit_polar_modulus", "J_u divided by the distance to the farthest weld point.", "mm**2", "S_p"),
            Output("unit_product_of_inertia", "Unit product of inertia (L shape only).", "mm**3", "I_xy,u"),
        ),
        formulas=(
            "box: I_x,u = d² (3b + d) / 6 ;  J_u = (b + d)³ / 6",
            "two_vertical: I_x,u = d³ / 6 ;  J_u = d (3b² + d²) / 6 ;  two_horizontal: I_x,u = b d² / 2 ;  "
            "J_u = b (3d² + b²) / 6",
            "c_shape: x̄ = b² / (2b + d) ;  I_x,u = d² (6b + d) / 12 ;  J_u = (2b + d)³ / 12 − b² (b + d)² / (2b + d)",
            "circle: I_x,u = π r³ ;  J_u = 2π r³ ;  S = π r²",
            "S_x,top = I_x,u / (y_top − ȳ) ;  S_x,bot = I_x,u / (ȳ − y_bot) ;  S_p = J_u / r_max",
        ),
        assumptions=(
            "Each weld is a line with no width and all welds have the same throat thickness.",
            "The second moment of a weld about its own length axis is neglected.",
        ),
        limitations=(
            "Properties only. For stresses use mechanical/W-03 (any group) or W-17 (circle).",
            "Other layouts: list the segments in mechanical/W-02.",
        ),
        sources=(WELD_AS_LINE, OWN_GEOMETRY),
        related=("mechanical/W-02", "mechanical/W-03", "mechanical/W-06", "mechanical/W-17"),
        formula=_formula,
    )
)

"""mechanical/W-06 — required fillet weld size for a weld group (inverse of W-03)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._group import OWN_GEOMETRY, SEGMENTS, WELD_AS_LINE
from .w03_group_stress import evaluate, load_params

CALC_ID = "mechanical/W-06"


def _formula(v, ctx):
    # With a unit throat the stress in MPa equals the force per unit length in N/mm,
    # and every stress scales with 1 / throat, so the required throat follows directly.
    unit = evaluate(v, ctx, 1.0, CALC_ID)
    per_length = unit["max_force_per_length"]
    throat = per_length / v["allowable_stress"]
    if throat < 3.0:
        ctx.warn(
            "below_minimum_size",
            f"The calculated throat ({throat:.2f} mm) is below 3 mm. Design codes set minimum fillet sizes "
            "(by throat and by plate thickness) that govern over this result.",
        )
    extent = 2.0 * math.sqrt(unit["polar_inertia"] / unit["total_length"])
    if throat > 0.1 * extent:
        ctx.warn(
            "weld_not_thin",
            f"The calculated throat ({throat:.1f} mm) is large compared with the size of the weld group. "
            "Treating the welds as lines is then inaccurate; lengthen the welds or use another joint design.",
        )
    return {
        "required_throat": throat,
        "required_leg_size": throat * math.sqrt(2.0),
        "max_force_per_length": per_length,
        "location_x": unit["location_x"],
        "location_y": unit["location_y"],
        "total_length": unit["total_length"],
        "centroid_x": unit["centroid_x"],
        "centroid_y": unit["centroid_y"],
        "moment_x_at_centroid": unit["moment_x_at_centroid"],
        "moment_y_at_centroid": unit["moment_y_at_centroid"],
        "moment_z_at_centroid": unit["moment_z_at_centroid"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Required fillet weld size for a weld group",
        version="1.0.0",
        summary=(
            "Smallest throat thickness, and the matching equal-leg size, for which the largest stress in a fillet "
            "weld group stays at the allowable stress, for any combination of forces and moments. Inverse of "
            "mechanical/W-03 (same elastic weld-as-line method): it finds the largest force per unit length in the "
            "group and divides by the allowable stress. The result is a calculated minimum; round up to a standard "
            "size and respect code minimum sizes."
        ),
        keywords=(
            "required weld size",
            "weld sizing",
            "leg size",
            "throat thickness",
            "fillet weld design",
            "weld group",
            "eccentric load",
            "焊脚尺寸",
            "所需焊缝尺寸",
            "焊缝设计",
        ),
        inputs=(
            SEGMENTS,
            *load_params(),
            Param(
                "allowable_stress",
                "Allowable stress on the weld throat. No default: it depends on the design code, filler metal and "
                "load type. With EN 1993-1-8 the simplified-method strength from mechanical/W-04 can be used.",
                unit="MPa",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_throat", "Required effective throat thickness.", "mm", "a_req"),
            Output("required_leg_size", "Leg size of an equal-leg fillet with that throat, √2 · a_req.", "mm", "z_req"),
            Output("max_force_per_length", "Largest force per unit weld length in the group.", "N/mm", "q_max"),
            Output("location_x", "x of the weld point that governs.", "mm"),
            Output("location_y", "y of the weld point that governs.", "mm"),
            Output("total_length", "Total weld length.", "mm", "L"),
            Output("centroid_x", "x of the weld group centroid.", "mm", "x̄", intermediate=True),
            Output("centroid_y", "y of the weld group centroid.", "mm", "ȳ", intermediate=True),
            Output("moment_x_at_centroid", "Total bending moment about x at the centroid.", "N*m", intermediate=True),
            Output("moment_y_at_centroid", "Total bending moment about y at the centroid.", "N*m", intermediate=True),
            Output("moment_z_at_centroid", "Total torsional moment at the centroid.", "N*m", intermediate=True),
        ),
        formulas=(
            "q_max = largest resultant force per unit length in the group (mechanical/W-03 with unit throat)",
            "a_req = q_max / allowable stress",
            "z_req = √2 · a_req   (equal-leg fillet, fusion faces at 90°)",
        ),
        assumptions=(
            "Same as mechanical/W-03: rigid parts, elastic linear stress distribution, welds as lines of uniform "
            "throat, resultant stress on the throat regardless of direction.",
            "All welds in the group get the same size.",
        ),
        limitations=(
            "The result is not rounded and ignores minimum and maximum weld sizes set by codes and plate thickness.",
            "Not a code check and not a fatigue design.",
            "A group on one straight line cannot take bending about that line; such requests are refused.",
        ),
        sources=(WELD_AS_LINE, OWN_GEOMETRY),
        related=("mechanical/W-01", "mechanical/W-03", "mechanical/W-04", "mechanical/W-10"),
        formula=_formula,
    )
)

"""mechanical/T-3103 — level survey of a new tank foundation (API 650, 7.5.5)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650

CALC_ID = "mechanical/T-3103"
# Foundation: length of the local check in m, limit in it in mm, limit on the whole way around in mm.
RULES = {"ringwall": (9.0, 3.0, 6.0), "slab": (9.0, 3.0, 6.0), "no_ringwall": (3.0, 3.0, 13.0)}


def _formula(v, ctx):
    length, local_limit, total_limit = RULES[v["foundation"]]
    errors = [row["elevation"] - row["design_elevation"] for row in v["points"]]
    count = len(errors)
    around = math.pi * v["diameter"]
    spacing = around / count
    reach = int(length / spacing + 1e-9)
    if reach < 1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the points are {spacing:.3g} m apart, but the rule compares points within {length:g} m.",
            hint=f"Measure at least {math.ceil(around / length - 1e-9)} points, equally spaced.",
        )
    mean = sum(errors) / count
    total = max(abs(e - mean) for e in errors)
    local, where = max(
        (abs(errors[(i + k) % count] - errors[i]), -i)
        for i in range(count)
        for k in range(1, min(reach, count - 1) + 1)
    )
    use = max(local / local_limit, total / total_limit)
    if use > 1.0 + 1e-9:
        ctx.warn("out_of_tolerance", "The foundation is outside the tolerances. Level it before the shell is built.")
    return {
        "utilization": 100.0 * use,
        "largest_local_difference": local,
        "local_limit": local_limit,
        "largest_deviation": total,
        "total_limit": total_limit,
        "mean_elevation": mean,
        "point_spacing": spacing,
        "worst_point": 1.0 - where,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 level tolerance of a tank foundation",
        version="1.0.0",
        summary="Checks the measured heights around a new tank foundation against the level tolerances of API 650, 7.5.5, over a short length and over the full circumference.",
        keywords=(
            "tank foundation level tolerance",
            "API 650 7.5.5 foundation tolerance",
            "ringwall levelness",
            "level survey tank foundation",
            "储罐基础允许偏差",
            "环墙水平度",
            "基础标高复测",
        ),
        inputs=(
            DIAMETER,
            Param(
                "foundation",
                "Concrete ringwall, concrete slab, or ground without a ringwall.",
                kind="choice",
                choices=("ringwall", "slab", "no_ringwall"),
                default="ringwall",
                default_reason="the usual foundation, with the narrower limits",
            ),
            Param(
                "points",
                "Measured heights under the shell, equally spaced, in order around the tank.",
                kind="table",
                min_rows=4,
                max_rows=200,
                fields=(
                    Param("elevation", "Measured height over any fixed mark.", unit="mm", symbol="z_i"),
                    Param(
                        "design_elevation",
                        "Height that the drawing gives here, for a sloping foundation.",
                        unit="mm",
                        symbol="z_0i",
                        default=0.0,
                        default_reason="level foundation",
                    ),
                ),
            ),
        ),
        outputs=(
            Output("utilization", "Largest error over its limit.", "percent", "η"),
            Output("largest_local_difference", "Largest height difference within the short length.", "mm", "Δ_1"),
            Output("local_limit", "Limit within the short length.", "mm", "Δ_1a"),
            Output("largest_deviation", "Largest distance from the average height.", "mm", "Δ_2"),
            Output("total_limit", "Limit for the full circumference.", "mm", "Δ_2a"),
            Output("mean_elevation", "Average height.", "mm", "z_m"),
            Output("point_spacing", "Distance between two points along the shell.", "m", "s_p"),
            Output("worst_point", "Point where the largest local difference begins.", "1", "i"),
        ),
        formulas=(
            "e_i = z_i − z_0i, z_m = average of e_i, s_p = π·D/n",
            "Δ_1 = max |e_j − e_i| for points at most 9 m apart (3 m without ringwall), Δ_1a = 3 mm",
            "Δ_2 = max |e_i − z_m|, Δ_2a = 6 mm (13 mm without ringwall)",
            "η = max(Δ_1/Δ_1a, Δ_2/Δ_2a)",
        ),
        assumptions=(
            "The points are equally spaced and the list closes: the last point is next to the first.",
            "API 650 says ±3 mm in any 9 m. This is read strictly here: no two points within the length differ by more than 3 mm.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "For a slab the limits apply to the outer 0.3 m, or the width of the annular ring. The rest may be 13 mm off its design shape.",
            "For a sloping foundation API 650 measures from the high point. Here the errors are measured from their average.",
            "This is for new foundations. For settlement of a tank in service see API 653.",
        ),
        sources=(api650("7.5.5.2 and 7.5.5.3", "Level tolerances with and without a concrete ringwall."),),
        related=("mechanical/T-3101", "mechanical/T-3104", "mechanical/T-7010"),
        formula=_formula,
    )
)

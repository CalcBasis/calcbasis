"""mechanical/J-3205 — brick wall with concrete tie columns under eccentric load out of its plane (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    COMPOSITE_LIMITS,
    CONCRETE,
    LAYER_BARS,
    SCOPE,
    STRENGTH,
    composite_factor,
    eccentric_section,
    gb50003,
    overloaded,
    scope_error,
    wrong,
)

CALC_ID = "mechanical/J-3205"


def _formula(v, ctx):
    spacing, column, thick = 1000.0 * v["spacing"], v["column_width"], v["wall_thickness"]
    if column >= spacing:
        raise wrong(CALC_ID, "no brickwork is left between the tie columns.", "Check spacing and column_width.")
    slender = 1000.0 * v["effective_height"] / thick
    if slender > 28.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the ratio of {slender:.4g} is above 28.", "Use a thicker wall.")
    bar, area, edge = LAYER_BARS[v["bar_grade"]], v["face_bars"], v["bar_distance"]
    limit, useful = COMPOSITE_LIMITS[v["bar_grade"]], thick - edge
    masonry, concrete = v["strength"] * (spacing - column), CONCRETE[v["concrete"]][0] * column
    part = eccentric_section(
        CALC_ID,
        (thick, 0.0, 0.0, masonry + concrete),
        (bar * area, area, bar, limit, edge),
        v["eccentricity"],
        slender,
    )
    force = part.pop("eccentric_resistance")
    if part["compressed_depth"] <= limit * useful * (1.0 + 1e-9):
        # large eccentricity: concrete and bars on the compressed side are left out, as 8.2.8 allows
        axis = thick / 2.0 - max(v["eccentricity"], 0.05 * thick) - part["extra_eccentricity"]
        depth = axis + (axis**2 + 2.0 * bar * area * (useful - axis) / masonry) ** 0.5
        if depth > thick:
            raise scope_error(CALC_ID, "the bars are too strong for the brickwork.", "Enter a smaller area of bars.")
        force = (masonry * depth - bar * area) / 1000.0
        part["compressed_depth"], part["far_stress"] = depth, bar
    share = (1.0 / (max(spacing / column, 4.0) - 3.0)) ** 0.25
    factor = composite_factor(slender, 100.0 * 2.0 * area / (spacing * thick))
    axial = factor * (masonry * thick + share * (concrete * thick + 2.0 * bar * area)) / 1000.0
    capacity = min(force, axial)
    if spacing > 4000.0 * (1.0 + 1e-9):
        ctx.warn("wide_spacing", "Tie columns more than 4 m apart hardly help the wall.")
    return part | {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, capacity),
        "eccentric_capacity": force,
        "axial_capacity": axial,
        "relative_depth": part["compressed_depth"] / useful,
        "slenderness": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick wall with concrete tie columns under eccentric load out of its plane (GB 50003)",
        version="1.0.0",
        summary="Eccentric load that a brick wall carries together with its concrete tie columns when it bends out of its plane.",
        keywords=(
            "composite wall",
            "tie column",
            "out-of-plane bending",
            "eccentric load",
            "组合墙",
            "构造柱",
            "组合砖墙",
            "平面外",
            "偏心受压",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force on the length of wall that belongs to one tie column.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity M/N out of the plane of the wall. Less than 0.05·h counts as 0.05·h.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
            Param(
                "spacing",
                "Distance of the tie columns, the mean of both sides.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_width",
                "Width of a tie column along the wall.",
                unit="mm",
                symbol="b_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall and of the tie column.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height of the wall (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STRENGTH,
            Param(
                "concrete",
                "Grade of the concrete of the tie columns.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40"),
            ),
            Param(
                "face_bars",
                "Area of the bars in a tie column at one face of the wall; the other face has the same.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_grade",
                "Grade of the bars.",
                kind="choice",
                choices=("HPB300", "HRB335", "HRB400"),
                required=False,
                default="HRB400",
                default_reason="usual grade today",
            ),
            Param(
                "bar_distance",
                "Distance from the centre of the bars to the near face.",
                unit="mm",
                symbol="a",
                required=False,
                default=35.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Load that this part of the wall carries.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("eccentric_capacity", "Load from the equations for eccentric load.", "kN", "N_e"),
            Output("axial_capacity", "Load that it carries in its axis.", "kN", "N_0"),
            Output("compressed_depth", "Depth of the compressed part.", "mm", "x"),
            Output("relative_depth", "The same over the useful depth.", "1", "ξ"),
            Output("far_stress", "Stress of the far bars, tension positive.", "MPa", "σ_s"),
            Output("extra_eccentricity", "Additional eccentricity from the slenderness.", "mm", "e_a"),
            Output("slenderness", "Height to thickness ratio.", "1", "β"),
        ),
        formulas=(
            "small eccentricity, ξ > ξ_b: N_e = [f·(l - b_c) + f_c·b_c]·x + f_y·A_s - σ_s·A_s",
            "σ_s = 650 - 800·ξ within ±f_y, ξ = x/h_0",
            "large eccentricity: N_e = f·(l - b_c)·x - f_y·A_s",
            "x from the moments about the force, with e_N = e + e_a + h/2 - a",
            "e_a = β²·h/2200·(1 - 0.022·β), β = H_0/h, e ≥ 0.05·h",
            "N ≤ N_u = min(N_e, N_0), N_0 as in mechanical/J-3204",
        ),
        assumptions=(
            "The tie columns are cast against toothed brickwork, with ring beams at every floor.",
            "The bars at the two faces are equal.",
            "For a large eccentricity the concrete and bars on the compressed side are left out, which the code allows and which is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "Between small and large eccentricity the result steps down, because the compressed column is left out there.",
            "The code calls this method simple and on the safe side.",
            "No opening in this part of the wall.",
            "Mortar of at least M5. The rules for tie columns of 8.2.9 hold whatever the result is.",
        ),
        sources=(
            gb50003(
                "8.2.4, 8.2.5, 8.2.7, 8.2.8",
                "Equations for composite sections, with the spacing of the tie columns as the width.",
            ),
        ),
        related=(
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-3203",
            "mechanical/J-3204",
        ),
        formula=_formula,
    )
)

"""mechanical/J-3204 — brick wall with concrete tie columns in compression (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CONCRETE, SCOPE, STRENGTH, composite_factor, gb50003, scope_error, wrong

CALC_ID = "mechanical/J-3204"


def _formula(v, ctx):
    spacing, column, thick = 1000.0 * v["spacing"], v["column_width"], v["wall_thickness"]
    length = spacing - column - 1000.0 * v["opening_length"]
    if length <= 0.0:
        raise wrong(CALC_ID, "no brickwork is left between the tie columns.", "Check spacing and opening_length.")
    slender = 1000.0 * v["effective_height"] / thick
    if slender > 28.0 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the ratio of {slender:.4g} is above 28, where the table ends.", "Use a thicker wall."
        )
    ratio = v["bar_area"] / (spacing * thick)
    factor = composite_factor(slender, 100.0 * ratio)
    share = (1.0 / (max(spacing / column, 4.0) - 3.0)) ** 0.25
    masonry = v["strength"] * length * thick / 1000.0
    concrete = (CONCRETE[v["concrete"]][0] * column * thick + v["bar_strength"] * v["bar_area"]) / 1000.0
    capacity = factor * (masonry + share * concrete)
    out = {
        "capacity": capacity,
        "utilization": v["force"] / capacity,
        "stability_factor": factor,
        "column_factor": share,
        "masonry_area": length * thick / 1e6,
        "slenderness": slender,
        "bar_ratio": ratio,
        "masonry_share": factor * masonry / capacity,
    }
    if spacing > 4000.0 * (1.0 + 1e-9):
        ctx.warn("wide_spacing", "Tie columns more than 4 m apart hardly help the wall.")
    if min(column, thick) < 240.0 - 1e-9:
        ctx.warn("small_column", "Tie columns should measure at least 240 by 240 mm.")
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The force is above the capacity of the wall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Brick wall with concrete tie columns in compression (GB 50003)",
        version="1.0.0",
        summary="Axial load that a brick wall carries together with concrete tie columns at even distances.",
        keywords=(
            "composite wall",
            "tie column",
            "confined masonry",
            "concrete column",
            "axial compression",
            "组合墙",
            "构造柱",
            "组合砖墙",
            "轴心受压",
            "砌体结构",
            "GB 50003",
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
                "bar_area",
                "Area of all vertical bars in one tie column.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design compressive strength of the bars.",
                unit="MPa",
                symbol="f_y'",
                required=False,
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_length",
                "Length of the openings in this part of the wall.",
                unit="m",
                symbol="l_o",
                required=False,
                default=0.0,
                default_reason="no opening",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("capacity", "Force that this part of the wall carries.", "kN", "N_u"),
            Output("utilization", "Force over the capacity.", "1", "u"),
            Output("stability_factor", "Factor for the height to thickness ratio.", "1", "φ_com"),
            Output("column_factor", "Share of the strength of the tie column that counts.", "1", "η"),
            Output("masonry_area", "Area of the brickwork.", "m**2", "A"),
            Output("slenderness", "Height to thickness ratio.", "1", "β"),
            Output("bar_ratio", "Area of the bars over the area of the section.", "1", "ρ"),
            Output("masonry_share", "Part of the capacity that comes from the brickwork.", "1", "r_m"),
        ),
        formulas=(
            "N ≤ N_u = φ_com·[f·A + η·(f_c·A_c + f_y'·A_s)]",
            "η = [1/(l/b_c − 3)]^(1/4), l/b_c ≥ 4",
            "A = (l − b_c − l_o)·h, A_c = b_c·h",
            "φ_com from β = H_0/h and ρ = A_s/(l·h), Table 8.2.3",
        ),
        assumptions=(
            "The load acts in the axis of the wall.",
            "The tie columns are cast against toothed brickwork and tied to it, with ring beams at every floor.",
            "Below a height to thickness ratio of 8, where the table starts, the values for 8 are used.",
        ),
        limitations=(
            SCOPE,
            "Holds for brickwork with mortar of at least M5.",
            "A load beside the axis needs the bars that 8.2.8 asks for and is not covered.",
            "Not a check for earthquakes.",
        ),
        sources=(
            gb50003("8.2.3, 8.2.7, 8.2.9", "Eq. 8.2.7-1 and 8.2.7-2, Table 8.2.3, and the rules for tie columns."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1402",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)

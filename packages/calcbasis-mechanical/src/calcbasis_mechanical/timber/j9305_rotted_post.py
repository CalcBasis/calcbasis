"""mechanical/J-9305 — rotted or cracked timber post: strength left and way to repair (GB/T 50165)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import F_CK, GB_E_K, GB_WOOD, gb50005, gb50165, gb_column_factor, scope_error

CALC_ID = "mechanical/J-9305"


def _carries(v, outer: float, inner: float) -> tuple[float, float, float, float]:
    area = math.pi / 4.0 * (outer**2 - inner**2)
    slender = 4000.0 * v["effective_length"] / math.sqrt(outer**2 + inner**2)
    factor = gb_column_factor(CALC_ID, v, slender)
    return factor * v["compressive_strength"] * area / 1000.0, area, slender, factor


def _formula(v, ctx):
    outer = v["diameter"] - 2.0 * v["surface_rot"]
    if outer <= v["hollow"]:
        raise scope_error(CALC_ID, "no sound wood is left.", "Replace the post.")
    if v["rot_height"] > v["post_height"]:
        raise scope_error(CALC_ID, "the rot is higher than the post.", "Check rot_height and post_height.")
    capacity, area, slender, factor = _carries(v, outer, v["hollow"])
    foot = v["rot_height"] <= v["post_height"] / 4.0 * (1.0 + 1e-9)
    shell = (outer - v["hollow"]) / 2.0 >= 50.0 * (1.0 - 1e-9)
    patch = v["crack_depth"] <= v["diameter"] / 3.0 * (1.0 + 1e-9)
    use = v["load"] / capacity
    if use > 1.0:
        ctx.warn(
            "overloaded", "The sound wood is too weak. Prop the building now, then strengthen or replace the post."
        )
    if not foot:
        ctx.warn("rot_too_high", "The rot goes above a quarter of the height, so a new foot is not enough (7.4.4).")
    if not shell and v["hollow"] > 0.0:
        ctx.warn("thin_shell", "Less than 50 mm of sound shell are left, too little to fill the heart (7.4.5).")
    if not patch:
        ctx.warn(
            "deep_crack",
            "The crack is deeper than a third of the diameter. Check the strength and add hoops or replace the post (7.4.2).",
        )
    return {
        "utilization": use,
        "capacity": capacity,
        "share_left": capacity / _carries(v, v["diameter"], 0.0)[0],
        "area": area,
        "slenderness": slender,
        "factor": factor,
        "new_foot": float(foot),
        "filled_heart": float(shell),
        "plain_patch": float(patch),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotted or cracked timber post: strength left and way to repair (GB/T 50165)",
        version="1.0.0",
        summary="Load that an old round post still carries when its surface is rotted, its heart is hollow or it is cracked, and whether patching, a new foot or a filled heart is allowed.",
        keywords=(
            "rot",
            "decay",
            "hollow post",
            "splice",
            "new foot",
            "old post",
            "historic building",
            "木柱墩接",
            "剔补",
            "柱脚腐朽",
            "空心",
            "干缩裂缝",
            "剩余承载力",
            "timber",
            "木结构",
            "GB/T 50165",
        ),
        inputs=(
            Param("load", "Design load.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter",
                "Diameter of the post when it was sound.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surface_rot",
                "Depth of the rot around the outside.",
                unit="mm",
                symbol="d_s",
                required=False,
                default=0.0,
                default_reason="sound surface",
                hard_min=0.0,
            ),
            Param(
                "hollow",
                "Diameter of the rotted or empty heart.",
                unit="mm",
                symbol="d_i",
                required=False,
                default=0.0,
                default_reason="sound heart",
                hard_min=0.0,
            ),
            Param(
                "effective_length",
                "Effective length of the post.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("post_height", "Height of the post.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rot_height",
                "Height of the rot above the foot.",
                unit="m",
                symbol="h_r",
                required=False,
                default=0.0,
                default_reason="no rot at the foot",
                hard_min=0.0,
            ),
            Param(
                "crack_depth",
                "Depth of the deepest shrinkage crack.",
                unit="mm",
                symbol="d_c",
                required=False,
                default=0.0,
                default_reason="no crack",
                hard_min=0.0,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength, with the factors for old wood.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_WOOD,
            GB_E_K,
            F_CK,
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("capacity", "Load that the post still carries.", "kN", "N_u"),
            Output("share_left", "Capacity over that of the sound post.", "1", "η"),
            Output("area", "Area of sound wood.", "mm**2", "A_n"),
            Output("slenderness", "Slenderness of the sound wood.", "1", "λ"),
            Output("factor", "Stability factor.", "1", "φ"),
            Output(
                "new_foot",
                "1: the rot ends in the lowest quarter, so a new foot may be spliced on. 0: not allowed.",
                "1",
                "r_1",
            ),
            Output(
                "filled_heart",
                "1: at least 50 mm of sound shell are left, so the heart may be filled. 0: not allowed.",
                "1",
                "r_2",
            ),
            Output(
                "plain_patch",
                "1: the crack is not deeper than a third of the diameter, so strips and glue are enough. 0: more is needed.",
                "1",
                "r_3",
            ),
        ),
        formulas=(
            "A_n = π/4·((D - 2·d_s)² - d_i²)",
            "i = √((D - 2·d_s)² + d_i²)/4, λ = l_0/i",
            "N ≤ φ·f_c·A_n, h_r ≤ H/4, (D - 2·d_s - d_i)/2 ≥ 50 mm, d_c ≤ D/3",
        ),
        assumptions=(
            "The rot goes evenly around the post and along its whole length. A post that is only rotted at one place buckles later than this.",
            "Filling the heart is not counted as strength.",
            "Hoops and cracks do not change the strength here.",
        ),
        limitations=(
            "Follows GB/T 50165-2020 for historic buildings and GB 50005-2017 for the stability factor.",
            "Rot on one side moves the load off centre. Then use mechanical/J-6202 for the section that is left.",
            "Old wood has lower strength, see mechanical/J-9301. Measure the rot with a drill, not with the eye.",
        ),
        sources=(
            gb50165("7.4.1 to 7.4.6", "Limits for cracks, for a new foot and for filling the heart."),
            gb50005("5.1.2 to 5.1.4", "Compression strength and the stability factor."),
        ),
        related=(
            "mechanical/J-6002",
            "mechanical/J-9301",
            "mechanical/J-9304",
            "mechanical/J-9306",
        ),
        formula=_formula,
    )
)

"""mechanical/J-6004 — effective section of a tapered timber column or log (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ENDS, GB_SCOPE, effective_side, gb50005, missing, wrong

CALC_ID = "mechanical/J-6004"


def _formula(v, ctx):
    length = 1000.0 * v["length"] * v["length_factor"]
    if v["section"] == "log":
        if any(v[name] is not None for name in ("large_width", "small_depth", "large_depth")):
            raise wrong(CALC_ID, "a log takes only the diameter of its thin end.", "Leave out the other sizes.")
        width = depth = v["small_width"] + v["log_taper"] * v["length"] / 2.0
        area, root = math.pi * width**2 / 4.0, 4.0
    else:
        small, large = v["small_depth"], v["large_depth"]
        if small is None:
            raise missing(CALC_ID, "a rectangle needs small_depth.", "Give the smallest depth.")
        pairs = [(v["small_width"], v["large_width"]), (small, large)]
        if any(wide is not None and wide < low for low, wide in pairs):
            raise wrong(CALC_ID, "a largest side is below the smallest one.", "Check that they are not swapped.")
        width, depth = (effective_side(low, low if wide is None else wide, v["ends"]) for low, wide in pairs)
        area, root = width * depth, math.sqrt(12.0)
    by_width, by_depth = root * length / width, root * length / depth
    if max(by_width, by_depth) > 120.0:
        ctx.warn("slender", "The slenderness is above 120, the limit for main members.")
    return {
        "effective_width": width,
        "effective_depth": depth,
        "effective_area": area,
        "effective_length": length / 1000.0,
        "slenderness_width": by_width,
        "slenderness_depth": by_depth,
        "slenderness": max(by_width, by_depth),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective section of a tapered timber column or log (GB 50005)",
        version="1.0.0",
        summary="Turns a tapered rectangular column or a log into an even one for buckling and gives its area and slenderness.",
        keywords=(
            "tapered column",
            "effective side",
            "log",
            "slenderness",
            "变截面柱",
            "有效边长",
            "原木",
            "直径变化率",
            "长细比",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "section",
                "rectangle, or log with the diameter of its thin end.",
                kind="choice",
                choices=("rectangle", "log"),
                required=False,
                default="rectangle",
                default_reason="sawn or glued column",
            ),
            Param(
                "small_width",
                "Smallest width, or the diameter of the thin end of a log.",
                unit="mm",
                symbol="b_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_width",
                "Largest width of a rectangle.",
                unit="mm",
                symbol="b_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "small_depth",
                "Smallest depth of a rectangle.",
                unit="mm",
                symbol="h_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_depth",
                "Largest depth of a rectangle.",
                unit="mm",
                symbol="h_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ENDS,
            Param("length", "Length of the column.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length_factor",
                "Factor of the effective length, from mechanical/J-6003.",
                symbol="k_l",
                required=False,
                default=1.0,
                default_reason="pinned ends",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "log_taper",
                "Growth of the diameter of a log along its length.",
                unit="mm/m",
                symbol="c_t",
                required=False,
                default=9.0,
                default_reason="value of the standard",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width, or the diameter at the middle of a log.", "mm", "b_n"),
            Output("effective_depth", "Effective depth, for a log the same diameter.", "mm", "h_n"),
            Output("effective_area", "Area of the effective section.", "mm**2", "A"),
            Output("effective_length", "Effective length.", "m", "l_0"),
            Output("slenderness_width", "Slenderness for buckling in the direction of the width.", "1", "λ_b"),
            Output("slenderness_depth", "Slenderness for buckling in the direction of the depth.", "1", "λ_h"),
            Output("slenderness", "Larger slenderness.", "1", "λ"),
        ),
        formulas=(
            "b_n = b_min + (b_max - b_min)·(a - 0.15·(1 - b_min/b_max))",
            "a = 0.7 (fixed at the large end, or pinned with two tapers), 0.5 (pinned, one taper), 0.3 (fixed at the small end)",
            "b_n = b_min + (b_max - b_min)/3 (other supports)",
            "log: b_n = b_min + c_t·l/2",
            "λ = √12·l_0/b_n (rectangle), 4·l_0/b_n (log)",
        ),
        assumptions=(
            "A side without a largest value is even over the length.",
            "For the stability of a log the section at the middle counts.",
        ),
        limitations=(
            GB_SCOPE,
            "Check the strength at the smallest net section and the stability with the effective one: mechanical/J-6002 does both.",
        ),
        sources=(gb50005("4.3.18, 5.1.6, Table 5.1.6", "Equations 5.1.6-1 and 5.1.6-2."),),
        related=(
            "mechanical/J-6002",
            "mechanical/J-6003",
            "mechanical/J-6006",
        ),
        formula=_formula,
    )
)

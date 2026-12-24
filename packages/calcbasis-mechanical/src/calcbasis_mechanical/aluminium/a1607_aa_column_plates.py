"""mechanical/A-1607 — allowable stress of flat parts of columns (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import (
    AA_NOTE,
    COMPRESSIVE_YIELD,
    MODULUS,
    STRESS,
    STRUCTURE,
    TEMPER,
    WELDED_YIELD,
    aa1967,
    allowable,
    compare,
)
from ._en1999 import choice, positive

CALC_ID = "mechanical/A-1607"


def _formula(v, ctx):
    rule = "8" if v["part"] == "outstand" else "9"
    ratio = v["width"] / v["thickness"]
    stress, s1, s2 = allowable(rule, ratio, v, welded=v["welded_yield"])
    out = {"allowable_stress": stress, "ratio": ratio, "limit_second": s2}
    if s1 is not None:
        out["limit_first"] = s1
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local buckling stress of flat parts in aluminium columns (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive stress of flanges, legs and webs of aluminium columns against local "
            "buckling, by the 1967 US specification."
        ),
        keywords=(
            "aluminum local buckling allowable stress column flange",
            "outstanding leg b/t aluminum",
            "aluminum flat plate both edges supported compression",
            "铝合金 美标 板件局部屈曲 许用应力",
            "铝合金 外伸翼缘 宽厚比 美标",
        ),
        inputs=(
            choice(
                "part",
                ("outstand for a flange or leg held along one edge, both_edges for a plate held along both."),
                "outstand",
                "both_edges",
            ),
            positive("width", "Clear width of the part.", "mm", "b"),
            positive("thickness", "Thickness of the part.", "mm", "t"),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            WELDED_YIELD,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
            Output("ratio", "Width over thickness.", "1", "b/t"),
            Output(
                "limit_first",
                (
                    "Slenderness limit S_1. Up to it the allowable stress is constant. No value if the last formula "
                    "follows directly."
                ),
                "1",
                "S_1",
            ),
            Output("limit_second", "Slenderness limit S_2, where the last formula starts.", "1", "S_2"),
        ),
        formulas=(
            "b/t ≤ S_1: F = F_cy/(k_c·n_y), k_c = 1.12 (aged) or 1.10",
            "S_1 < b/t < S_2: F = (B_p − k·D_p·b/t)/n_u, k = 5.1 (outstand) or 1.6",
            "outstand, b/t ≥ S_2: F = π²·E/(n_u·(5.1·b/t)²)",
            "both edges, b/t ≥ S_2: F = k_2·√(B_p·E)/(n_u·1.6·b/t)",
            "U = f/F",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "Parts held along both edges may use their strength after buckling; free edges may not.",
        ),
        limitations=(
            AA_NOTE,
            "The column as a whole must also be checked (A-2301).",
            (
                "Channels, hats and other open sections with one or no axis of symmetry can twist: this needs "
                "its own check."
            ),
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 3.4.8 and 3.4.9", "Compression in flat parts of columns."),),
        related=(
            "mechanical/A-1606",
            "mechanical/A-1608",
            "mechanical/A-1614",
            "mechanical/A-2301",
        ),
        formula=_formula,
    )
)

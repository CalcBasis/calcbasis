"""mechanical/A-3204 — local buckling of beam flanges and webs (Specifications for Aluminum Structures, 1967)."""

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

CALC_ID = "mechanical/A-3204"
PARTS = {"outstand_flange": "15", "flange_both_edges": "16", "stem": "17", "web": "18", "web_with_stiffener": "19"}


def _formula(v, ctx):
    rule = PARTS[v["part"]]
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
        name="Local buckling stress of aluminium beam flanges and webs (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive stress of flanges in even compression and of webs in bending for "
            "aluminium beams, by the 1967 US specification."
        ),
        keywords=(
            "aluminum beam flange allowable stress b/t",
            "aluminum web bending h/t allowable",
            "crippling aluminum beam flange",
            "铝合金 美标 梁翼缘 腹板 许用应力",
            "铝合金 梁 板件 局部屈曲 美标",
        ),
        inputs=(
            choice(
                "part",
                (
                    "outstand_flange and flange_both_edges are in even compression. stem has its free edge in "
                    "compression, web is held along both edges, web_with_stiffener has a lengthwise stiffener at "
                    "0.4 of the depth of the compression zone (A-5303)."
                ),
                "outstand_flange",
                "flange_both_edges",
                "stem",
                "web",
                "web_with_stiffener",
            ),
            positive("width", "Clear width of the flange, or clear height of the web.", "mm", "b"),
            positive("thickness", "Thickness.", "mm", "t"),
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
            "b/t ≤ S_1: F = a·F_cy/n_y, a = 1 for flanges, 1.30 for stems and webs",
            "S_1 < b/t < S_2: F = (B − k·D·b/t)/n_y",
            "k = 5.1, 1.6 (flanges, with B_p, D_p); 3.5, 0.67, 0.29 (stem, webs, with B_b, D_b)",
            "b/t ≥ S_2: F = k_2·√(B·E)/(n_y·k·b/t)",
            "stem, b/t ≥ S_2: F = π²·E/(n_y·(3.5·b/t)²)",
            "U = f/F",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "Thin parts may show buckles at this stress; A-3210 gives the stress without them.",
            "The beam must also be checked for sideways buckling (A-3202, A-3203).",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 3.4.15 to 3.4.19", "Compression in parts of beams."),),
        related=(
            "mechanical/A-1606",
            "mechanical/A-3202",
            "mechanical/A-3208",
            "mechanical/A-3210",
            "mechanical/A-5303",
        ),
        formula=_formula,
    )
)

"""mechanical/A-3203 — tubes, solid bars and box beams (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, COMPRESSIVE_YIELD, MODULUS, STRUCTURE, TEMPER, WELDED_YIELD, aa1967, allowable, compare
from ._en1999 import choice, load, need, positive

CALC_ID = "mechanical/A-3203"


def _formula(v, ctx):
    section = v["section"]
    if section == "round_tube":
        ratio = need(v, "radius", "A round tube") / need(v, "thickness", "A round tube")
        stress, s1, s2 = allowable("12", ratio, v, tensile=v["tensile_yield"], welded=v["welded_yield"])
    elif section == "solid":
        length, depth = need(v, "length", "A solid bar"), need(v, "depth", "A solid bar")
        ratio = depth / need(v, "thickness", "A solid bar") * sqrt(length / depth)
        stress, s1, s2 = allowable("13", ratio, v, welded=v["welded_yield"])
    else:
        length, modulus = need(v, "length", "A box"), need(v, "section_modulus", "A box")
        ratio = length * modulus / need(v, "weak_inertia", "A box")
        stress, s1, s2 = allowable("14", ratio, v, welded=v["welded_yield"])
    out = {"allowable_stress": stress, "slenderness": ratio, "limit_second": s2}
    if s1 is not None:
        out["limit_first"] = s1
    if v["section_modulus"] is not None:
        out["allowable_moment"] = stress * v["section_modulus"] / 1.0e6
        if v["moment"] is not None:
            compare(ctx, out, v["moment"], out["allowable_moment"], "moment")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending compression of aluminium tubes, bars and boxes (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive bending stress of round tubes, solid rectangular bars and box beams of "
            "aluminium, by the 1967 US specification."
        ),
        keywords=(
            "aluminum round tube bending allowable stress",
            "aluminum rectangular bar lateral buckling",
            "aluminum box beam LbSc/Iy",
            "铝合金 美标 圆管 受弯 许用应力",
            "铝合金 箱形梁 实心矩形 受弯 美标",
        ),
        inputs=(
            choice(
                "section",
                (
                    "round_tube also for oval tubes, solid for a rectangular bar on edge, box for rectangular tubes "
                    "and box beams."
                ),
                "round_tube",
                "solid",
                "box",
            ),
            positive("radius", "Tube: outside radius; for an oval tube the largest.", "mm", "R_b", required=False),
            positive("thickness", "Wall thickness of the tube, or width of the solid bar.", "mm", "t", required=False),
            positive("depth", "Solid bar: depth.", "mm", "d", required=False),
            positive(
                "length",
                "Bar and box: length between side supports of the compression side.",
                "mm",
                "L_b",
                required=False,
            ),
            positive(
                "weak_inertia", "Box: second moment of area about the upright axis.", "mm**4", "I_y", required=False
            ),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            positive(
                "tensile_yield",
                "Tube: tensile yield strength, if it is below the compressive one.",
                "MPa",
                "F_ty",
                required=False,
            ),
            WELDED_YIELD,
            positive(
                "section_modulus",
                "Section modulus of the compression side; needed for a box.",
                "mm**3",
                "S_c",
                required=False,
            ),
            load("moment", "Bending moment, with section_modulus.", "kN*m", "M", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("allowable_moment", "Allowable moment.", "kN*m", "M_a"),
            Output("utilization", "Moment over allowable moment; at most 1.", "1", "U"),
            Output("slenderness", "Slenderness ratio s.", "1", "s"),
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
            "tube: s = R_b/t; solid: s = (d/t)·√(L_b/d); box: s = L_b·S_c/I_y",
            "s ≤ S_1: F = a·F_cy/n_y, a = 1.17 (tube), 1.30 (solid), 1 (box)",
            "tube: F = (B_tb − D_tb·√s)/n_y; s ≥ S_2: F as for tubes in compression (A-1614)",
            "solid: F = (B_b − 2.3·D_b·s)/n_y; s ≥ S_2: F = π²·E/(5.29·n_y·s²)",
            "box: F = (B_c − 1.6·D_c·√s)/n_y; s ≥ S_2: F = π²·E/(2.56·n_y·s)",
            "M_a = F·S_c",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "The flat parts of a box also need their local check (A-3204).",
            "The box rule takes the torsion constant as about in proportion to I_y.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(
            aa1967("Sections 3.4.12 to 3.4.14", "Compression in tubes, solid rectangular beams and box sections."),
        ),
        related=(
            "mechanical/A-1614",
            "mechanical/A-3202",
            "mechanical/A-3204",
        ),
        formula=_formula,
    )
)

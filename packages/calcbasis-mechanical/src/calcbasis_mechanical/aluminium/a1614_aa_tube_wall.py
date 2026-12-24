"""mechanical/A-1614 — allowable stress of round tube walls (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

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
from ._en1999 import bad, positive

CALC_ID = "mechanical/A-1614"


def _formula(v, ctx):
    ratio = v["radius"] / v["thickness"]
    if ratio <= 1.0:
        raise bad("The wall is as thick as the radius.", "Enter the outside radius and the wall thickness.")
    stress, s1, s2 = allowable("10", ratio, v, welded=v["welded_yield"])
    area = pi * (v["radius"] ** 2 - (v["radius"] - v["thickness"]) ** 2)
    out = {
        "allowable_stress": stress,
        "ratio": ratio,
        "limit_first": s1,
        "limit_second": s2,
        "allowable_force": stress * area / 1.0e3,
    }
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local buckling stress of round aluminium tubes (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive stress of the wall of round and oval aluminium tubes and of curved "
            "plates under axial load, by the 1967 US specification."
        ),
        keywords=(
            "aluminum round tube local buckling",
            "aluminum tube wall R/t allowable compression",
            "curved plate compression aluminum",
            "铝合金 圆管 局部屈曲 许用应力",
            "铝圆管 径厚比 美标",
        ),
        inputs=(
            positive("radius", "Outside radius; for an oval tube the largest one.", "mm", "R"),
            positive("thickness", "Wall thickness.", "mm", "t"),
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
            Output(
                "allowable_force", "Allowable axial force of a round tube against local buckling alone.", "kN", "P_a"
            ),
            Output("ratio", "Radius over thickness.", "1", "R/t"),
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
            "R/t ≤ S_1: F = F_cy/(k_c·n_y), k_c = 1.12 (aged) or 1.10",
            "S_1 < R/t < S_2: F = (B_t − D_t·√(R/t))/n_u",
            "R/t ≥ S_2: F = π²·E/(16·n_u·(R/t)·(1 + √(R/t)/35)²)",
            "S_2: where the last two formulas meet",
            "P_a = F·π·(R² − (R − t)²)",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The factor 1 + √(R/t)/35 allows for dents of normal tubes.",
        ),
        limitations=(
            AA_NOTE,
            "The tube as a column must also be checked (A-2301).",
            "Tubes welded near the section use constants of the weld strength.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 3.4.10", "Compression in curved plates and tube walls."),),
        related=(
            "mechanical/A-1607",
            "mechanical/A-2301",
            "mechanical/A-3203",
            "mechanical/A-9201",
        ),
        formula=_formula,
    )
)

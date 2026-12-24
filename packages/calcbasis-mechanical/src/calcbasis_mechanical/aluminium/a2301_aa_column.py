"""mechanical/A-2301 — allowable stress of columns (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import (
    AA_NOTE,
    COMPRESSIVE_YIELD,
    MODULUS,
    STRUCTURE,
    TEMPER,
    WELDED_YIELD,
    aa1967,
    allowable,
    compare,
)
from ._en1999 import load, positive

CALC_ID = "mechanical/A-2301"


def _formula(v, ctx):
    slender = v["length"] / v["radius_gyration"]
    stress, s1, s2 = allowable("7", slender, v, welded=v["welded_yield"])
    out = {"allowable_stress": stress, "slenderness": slender, "limit_second": s2}
    if s1 is not None:
        out["limit_first"] = s1
    if v["area"] is not None:
        out["allowable_force"] = stress * v["area"] / 1.0e3
        if v["force"] is not None:
            compare(ctx, out, v["force"], out["allowable_force"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress of aluminium columns (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive stress and force of an aluminium column from yielding, inelastic "
            "buckling or elastic buckling, by the 1967 US specification."
        ),
        keywords=(
            "aluminum column allowable stress L/r",
            "aluminum strut buckling 1967",
            "6061-T6 column 51000/(L/r)^2",
            "铝合金 美标 柱 许用应力",
            "铝合金 压杆 长细比 美标",
        ),
        inputs=(
            positive("length", "Length between points of side support; for a cantilever twice its length.", "mm", "L"),
            positive("radius_gyration", "Least radius of gyration.", "mm", "r"),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            WELDED_YIELD,
            positive("area", "Gross area of the column.", "mm**2", "A", required=False),
            load("force", "Axial compressive force, with area.", "kN", "P", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("allowable_force", "Allowable force.", "kN", "P_a"),
            Output("utilization", "Force over allowable force; at most 1.", "1", "U"),
            Output("slenderness", "Slenderness ratio.", "1", "L/r"),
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
            "L/r ≤ S_1: F = F_cy/(k_c·n_y), k_c = 1.12 (aged) or 1.10",
            "S_1 < L/r < S_2: F = (B_c − D_c·L/r)/n_u",
            "L/r ≥ S_2 = C_c: F = π²·E/(n_u·(L/r)²)",
            "P_a = F·A",
            "U = P/P_a",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The ends are taken as pinned; the factor covers normal crookedness.",
        ),
        limitations=(
            AA_NOTE,
            "Each flat or curved part must also be checked (A-1607, A-1614).",
            ("Enter welded_yield only for welds at the supported ends, within 0.05·L. For other welds use A-2305."),
            ("Open sections with one or no axis of symmetry can buckle by twisting, which this check leaves out."),
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 3.4.7", "Axial compression in columns."),),
        related=(
            "mechanical/A-1607",
            "mechanical/A-2304",
            "mechanical/A-2305",
            "mechanical/A-4201",
            "mechanical/A-2201",
        ),
        formula=_formula,
    )
)

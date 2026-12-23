"""mechanical/A-1608 — weighted average allowable stress (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._aa1967 import AA_NOTE, STRESS, aa1967, compare
from ._en1999 import positive

CALC_ID = "mechanical/A-1608"


def _formula(v, ctx):
    area = sum(row["element_area"] for row in v["elements"])
    average = sum(row["element_area"] * row["element_stress"] for row in v["elements"]) / area
    out = {
        "average_stress": average,
        "total_area": area,
        "allowable_stress": average,
        "lowest_stress": min(row["element_stress"] for row in v["elements"]),
    }
    if v["member_stress"] is not None:
        out["allowable_stress"] = min(average, v["member_stress"])
    out["allowable_force"] = out["allowable_stress"] * area / 1.0e3
    compare(ctx, out, v["stress"], out["allowable_stress"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weighted average allowable stress of thin aluminium sections (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable compressive stress of an aluminium section made of several thin parts, as the "
            "average of the parts weighted by area, by the 1967 US specification."
        ),
        keywords=(
            "weighted average allowable compressive stress aluminum",
            "thin gage aluminum section elements",
            "aluminum section several plates allowable load",
            "铝合金 美标 加权平均许用应力",
            "薄壁铝型材 加权平均 应力",
        ),
        inputs=(
            Param(
                "elements",
                "Parts of the section with their own allowable stress (A-1607, A-1614 or A-3204).",
                kind="table",
                symbol="–",
                min_rows=1,
                max_rows=30,
                fields=(
                    positive(
                        "element_area",
                        "Area of the part. For a beam flange count one sixth of the web area as well.",
                        "mm**2",
                        "A_i",
                    ),
                    positive("element_stress", "Allowable stress of the part.", "MPa", "F_i"),
                ),
            ),
            positive(
                "member_stress",
                "Allowable stress of the whole column (A-2301), as upper limit.",
                "MPa",
                "F_c",
                required=False,
            ),
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("average_stress", "Weighted average of the parts.", "MPa", "F_av"),
            Output("lowest_stress", "Smallest value of a part.", "MPa", "F_min"),
            Output("total_area", "Area of all parts.", "mm**2", "A"),
            Output("allowable_force", "Allowable axial force on these parts.", "kN", "P_a"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
        ),
        formulas=(
            "F_av = Σ(A_i·F_i)/ΣA_i",
            "F = min(F_av, F_c)",
            "P_a = F·ΣA_i",
            "U = f/F",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            (
                "Parts that work at a higher stress than their own value buckle visibly; use A-3210 if this "
                "must not happen."
            ),
        ),
        sources=(aa1967("Section 4.7.2", "Weighted average allowable compressive stress."),),
        related=(
            "mechanical/A-1607",
            "mechanical/A-1614",
            "mechanical/A-2301",
            "mechanical/A-9008",
        ),
        formula=_formula,
    )
)

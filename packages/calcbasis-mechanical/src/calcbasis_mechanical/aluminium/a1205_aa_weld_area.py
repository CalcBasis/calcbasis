"""mechanical/A-1205 — weighted stress next to welds (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, aa1967
from ._en1999 import EPS, bad, load, positive

CALC_ID = "mechanical/A-1205"


def _formula(v, ctx):
    if v["haz_area"] > v["area"] * (1.0 + EPS):
        raise bad("The area next to the weld is larger than the whole area.", "Check the two areas.")
    if v["stress_weld"] > v["stress_parent"] * (1.0 + EPS):
        raise bad("The allowable stress next to the weld is above that of the parent metal.", "Check the two stresses.")
    share = v["haz_area"] / v["area"]
    counts = share >= 0.15 * (1.0 - EPS)
    stress = v["stress_parent"] - (share * (v["stress_parent"] - v["stress_weld"]) if counts else 0.0)
    if not counts and share > 0.0:
        ctx.warn("weld_neglected", "Less than 15 % of the area lies next to welds, so the rule neglects the welds.")
    out = {"allowable_stress": stress, "haz_share": share, "allowable_force": stress * v["area"] / 1.0e3}
    if v["force"] is not None:
        out["utilization"] = v["force"] / out["allowable_force"]
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The force is above the allowable value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress of partly welded aluminium sections (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Weighted allowable stress of a cross-section that lies partly within 1 inch of a weld, by the "
            "1967 US specification for aluminium structures."
        ),
        keywords=(
            "one inch rule aluminum weld",
            "reduced strength zone weighted allowable stress",
            "aluminum welded cross section 1967",
            "铝合金 美标 焊接影响区 加权许用应力",
            "一英寸法 铝焊接",
        ),
        inputs=(
            positive("stress_parent", "Allowable stress 1 inch or more away from welds.", "MPa", "F_n"),
            positive(
                "stress_weld", "Allowable stress if the whole section were within 1 inch of a weld.", "MPa", "F_w"
            ),
            positive(
                "area",
                (
                    "Area of the section: net for tension, gross for compression. For a beam flange count the part "
                    "farther than 2·c/3 from the neutral axis."
                ),
                "mm**2",
                "A",
            ),
            load("haz_area", "Part of this area within 1 inch (25.4 mm) of a weld.", "mm**2", "A_w"),
            load("force", "Axial force, for the utilization.", "kN", "P", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress of the section.", "MPa", "F_pw"),
            Output("haz_share", "Share of the area next to welds.", "1", "A_w/A"),
            Output("allowable_force", "Allowable force.", "kN", "P_a"),
            Output("utilization", "Force over allowable force; at most 1.", "1", "U"),
        ),
        formulas=(
            "A_w/A < 0.15: F_pw = F_n",
            "A_w/A ≥ 0.15: F_pw = F_n − (A_w/A)·(F_n − F_w)",
            "P_a = F_pw·A",
            "U = P/P_a",
        ),
        assumptions=("The softened metal reaches 1 inch (25.4 mm) to each side of a weld.",),
        limitations=(
            AA_NOTE,
            ("For columns with welds away from the ends F_w must include the longer effective length: see A-2305."),
            "EN 1999 and GB 50429 use other widths of the soft zone (A-1201, A-1203).",
        ),
        sources=(aa1967("Section 7.1.4", "Section with part of its area affected by welding."),),
        related=(
            "mechanical/A-1201",
            "mechanical/A-1203",
            "mechanical/A-2305",
            "mechanical/A-6408",
        ),
        formula=_formula,
    )
)

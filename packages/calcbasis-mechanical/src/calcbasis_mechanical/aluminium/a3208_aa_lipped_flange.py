"""mechanical/A-3208 — flanges with a lip or bulb (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, COMPRESSIVE_YIELD, MODULUS, STRESS, STRUCTURE, TEMPER, aa1967, allowable, compare
from ._en1999 import EPS, bad, positive

CALC_ID = "mechanical/A-3208"


def _formula(v, ctx):
    if (v["lip_width"] is None) == (v["lip_radius"] is None):
        raise bad(
            "The lip needs one description.", "Enter lip_width for a plain lip of the same thickness, or lip_radius."
        )
    if v["lip_radius"] is not None:
        required, actual = v["width"] / 5.0, v["lip_radius"]
    else:
        required, actual = v["width"] / 3.0, v["lip_width"]
    ratio = v["width"] / v["thickness"]
    works = actual >= required * (1.0 - EPS)
    with_lip = allowable("16", ratio, v)[0]
    without = allowable("15", ratio, v)[0]
    stress = with_lip if works else without
    if not works:
        ctx.warn("lip_too_small", "The lip is too small to hold the edge. The flange counts as an outstand.")
    out = {
        "allowable_stress": stress,
        "stress_with_lip": with_lip,
        "stress_without_lip": without,
        "required_size": required,
        "size_ratio": actual / required,
        "ratio": ratio,
    }
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lips and bulbs on aluminium beam flanges (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Least size of a lip or bulb that holds the free edge of an aluminium flange, and the allowable "
            "compressive stress with and without it, by the 1967 US specification."
        ),
        keywords=(
            "aluminum flange stiffening lip size",
            "bulb stiffener outstanding flange aluminum",
            "lip width b/3 aluminum formed sheet",
            "铝合金 美标 卷边 球缘 翼缘 加劲",
            "铝型材 卷边宽度 翼缘",
        ),
        inputs=(
            positive("width", "Clear width of the flange.", "mm", "b"),
            positive("thickness", "Thickness of the flange.", "mm", "t"),
            positive("lip_width", "Clear width of a plain lip as thick as the flange.", "mm", "b_L", required=False),
            positive(
                "lip_radius",
                "Radius of gyration of a lip or bulb about the middle of the flange thickness.",
                "mm",
                "r_L",
                required=False,
            ),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("stress_with_lip", "Allowable stress when the lip holds the edge.", "MPa", "F_16"),
            Output("stress_without_lip", "Allowable stress as a plain outstand.", "MPa", "F_15"),
            Output("required_size", "Required lip width or radius of gyration.", "mm", "r_req"),
            Output("size_ratio", "Actual over required size; at least 1.", "1", "r_L/r_req"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
            Output("ratio", "Width over thickness.", "1", "b/t"),
        ),
        formulas=(
            "lip or bulb: r_L ≥ b/5",
            "plain lip of the same thickness: b_L ≥ b/3",
            "lip large enough: F as for a flange held along both edges, k = 1.6 (A-3204)",
            "lip too small: F as for an outstand, k = 5.1 (A-3204)",
            "U = f/F",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The area of the lip may count as part of the section.",
        ),
        limitations=(
            AA_NOTE,
            "The lip itself is an outstand and must not buckle first.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 4.4", "Stiffeners for outstanding flanges."),),
        related=(
            "mechanical/A-3204",
            "mechanical/A-1605",
            "mechanical/A-3202",
        ),
        formula=_formula,
    )
)

"""mechanical/A-2304 — column with thin flanges (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, COMPRESSIVE_YIELD, MODULUS, STRESS, STRUCTURE, TEMPER, aa1967, allowable, compare, factor
from ._en1999 import positive

CALC_ID = "mechanical/A-2304"


def _formula(v, ctx):
    slender = v["length"] / v["radius_gyration"]
    ratio = v["width"] / v["thickness"]
    column = allowable("7", slender, v)[0]
    plate, _, limit = allowable("9", ratio, v)
    out = {
        "column_stress": column,
        "plate_stress": plate,
        "slenderness": slender,
        "ratio": ratio,
        "limit_second": limit,
    }
    stress = min(column, plate)
    if ratio > limit and ratio > 0.6 * slender:
        n = factor("ultimate", v["structure"])
        out["reduced_stress"] = pi**2 * v["modulus"] / (n * slender ** (2.0 / 3.0) * (1.6 * ratio) ** (4.0 / 3.0))
        stress = min(stress, out["reduced_stress"])
    out["allowable_stress"] = stress
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium columns with thin flanges (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable stress of a rectangular aluminium tube or formed section whose thin flanges buckle "
            "locally and so make the column less stiff, by the 1967 US specification."
        ),
        keywords=(
            "effect of local buckling on column strength aluminum",
            "thin walled aluminum tube column",
            "aluminum formed section column reduced stress",
            "铝合金 美标 局部屈曲 柱强度 折减",
            "薄壁铝方管 柱 局部屈曲 相关",
        ),
        inputs=(
            positive("length", "Length between points of side support.", "mm", "L"),
            positive("radius_gyration", "Radius of gyration that gives the largest L/r.", "mm", "r"),
            positive("width", "Clear width of the widest flange, held along both edges.", "mm", "b"),
            positive("thickness", "Thickness of this flange.", "mm", "t"),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("column_stress", "Allowable stress of the column alone.", "MPa", "F_c"),
            Output("plate_stress", "Allowable stress of the flange alone.", "MPa", "F_p"),
            Output("reduced_stress", "Allowable stress with both effects, where the rule asks for it.", "MPa", "F_rc"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
            Output("slenderness", "Slenderness ratio.", "1", "L/r"),
            Output("ratio", "Width over thickness.", "1", "b/t"),
            Output("limit_second", "Slenderness limit S_2, where the last formula starts.", "1", "S_2"),
        ),
        formulas=(
            "F = min(F_c, F_p)",
            "b/t > S_2 and b/t > 0.6·L/r: F also ≤ F_rc",
            "F_rc = π²·E/(n_u·(L/r)^(2/3)·(1.6·b/t)^(4/3))",
            "U = f/F",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            (
                "For rectangular tubes and formed sections with flanges held along both edges. Outstands and "
                "round tubes need no such reduction."
            ),
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 4.7.4", "Effect of local buckling on column strength."),),
        related=(
            "mechanical/A-2301",
            "mechanical/A-1607",
            "mechanical/A-3210",
        ),
        formula=_formula,
    )
)

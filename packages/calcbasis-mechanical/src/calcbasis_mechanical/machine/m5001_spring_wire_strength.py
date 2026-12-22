"""mechanical/M-5001 — tensile strength of patented cold drawn spring steel wire."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-5001"
IS_4454 = Source(
    title="IS 4454 (Part 1):2001, Steel wire for mechanical springs — Patented and cold drawn unalloyed steel wire",
    publisher="Bureau of Indian Standards, 2001 (based on prEN 10270-1)",
    license_status="cite_only",
    section="notes to the table of mechanical properties",
    url="https://law.resource.org/pub/in/bis/S13/is.4454.1.2001.pdf",
    note="Read for the equations of the lowest and highest strength of each grade. They were compared with the printed table, which is not "
    "reproduced: the differences stay below 12 MPa, and near 20 MPa for grade DM below 0.2 mm.",
)
# grade: constants of the lowest and highest strength, least and largest diameter
GRADES = {
    "SL": (1720.0, 660.0, 1970.0, 750.0, 1.0, 10.0),
    "SM": (1980.0, 740.0, 2220.0, 820.0, 0.30, 20.0),
    "DM": (1980.0, 740.0, 2220.0, 820.0, 0.08, 20.0),
    "SH": (2230.0, 820.0, 2470.0, 900.0, 0.30, 20.0),
    "DH": (2230.0, 820.0, 2470.0, 900.0, 0.30, 20.0),
}


def _formula(v, ctx):
    grade, wire, shear = v["grade"], v["wire_diameter"], v["shear_stress"]
    a, b, c, e, small, large = GRADES[grade]
    if not small * (1.0 - 1e-12) <= wire <= large * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the equations of grade {grade} hold from {small:g} to {large:g} mm, not for {wire:g} mm.",
            hint="Choose another grade, or take the strength from the certificate of the wire.",
        )
    size = math.log10(wire)
    low, high = a - b * size, c - e * size
    out = {"least_strength": low, "largest_strength": high, "strength_range": high - low}
    if shear is not None:
        out["shear_share"] = shear / low
        if shear > 0.5 * low:
            ctx.warn(
                "high_shear_stress",
                "The shear stress is above half of the lowest tensile strength. Cold wound springs of this wire usually stay below it.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of cold drawn spring steel wire",
        version="1.0.0",
        summary="Lowest and highest tensile strength of patented cold drawn spring wire of the grades SL, SM, DM, SH and DH (IS 4454-1, EN "
        "10270-1) from the wire diameter.",
        keywords=(
            "spring wire strength",
            "EN 10270-1",
            "IS 4454",
            "patented cold drawn wire",
            "tensile strength of spring steel wire",
            "SM DM SH DH wire",
            "弹簧钢丝强度",
            "冷拉弹簧钢丝",
            "碳素弹簧钢丝抗拉强度",
            "弹簧丝抗拉强度",
            "琴钢丝 DH",
        ),
        inputs=(
            positive("wire_diameter", "Diameter of the wire.", "mm", "d"),
            Param(
                "grade",
                "Grade: S for static, D for dynamic load; L, M, H for low, medium and high strength.",
                kind="choice",
                choices=tuple(GRADES),
            ),
            optional("shear_stress", "Shear stress in the spring, to be compared with the strength.", "MPa", "τ"),
        ),
        outputs=(
            Output("least_strength", "Lowest tensile strength of the wire.", "MPa", "R_m,min"),
            Output("largest_strength", "Highest tensile strength of the wire.", "MPa", "R_m,max"),
            Output("strength_range", "Difference of the two.", "MPa", "ΔR_m"),
            Output("shear_share", "Shear stress over the lowest tensile strength.", "1", "τ/R_m,min"),
        ),
        formulas=(
            "SL: R_m,min = 1720 − 660·lg d, R_m,max = 1970 − 750·lg d (MPa, d in mm)",
            "SM, DM: R_m,min = 1980 − 740·lg d, R_m,max = 2220 − 820·lg d",
            "SH, DH: R_m,min = 2230 − 820·lg d, R_m,max = 2470 − 900·lg d",
        ),
        assumptions=("Wire as delivered, at room temperature.",),
        limitations=(
            "The table of the standard is binding. It rounds the values and can differ by about 1 %.",
            "Grade DH below 0.30 mm is capped in the standard and is not covered. Neither are oil-tempered and stainless wires.",
            "EN 10270-1 itself was not read; the equations come from the Indian standard that is based on its draft.",
        ),
        sources=(IS_4454,),
        related=("mechanical/M-5004", "mechanical/M-5101"),
        formula=_formula,
    )
)

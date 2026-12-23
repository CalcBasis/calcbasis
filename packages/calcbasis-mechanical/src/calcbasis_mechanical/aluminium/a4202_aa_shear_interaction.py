"""mechanical/A-4202 — shear with compression and bending (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, aa1967
from ._en1999 import EPS, load, need, positive

CALC_ID = "mechanical/A-4202"


def _formula(v, ctx):
    axial = v["axial_stress"] / need(v, "allowable_axial", "An axial stress") if v["axial_stress"] > 0.0 else 0.0
    bending = v["bending_stress"] / v["allowable_bending"]
    shear = v["shear_stress"] / v["allowable_shear"]
    out = {
        "utilization": axial + bending + shear**2,
        "axial_part": axial,
        "bending_part": bending,
        "shear_part": shear**2,
    }
    if shear > 1.0 + EPS or out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The stresses together are above the allowable value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear, compression and bending together in aluminium (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Check of an aluminium web or tube wall that carries compression, bending and shear at the same "
            "place, by the 1967 US specification."
        ),
        keywords=(
            "combined shear and bending aluminum web 1967",
            "aluminum tube torsion bending interaction",
            "fa/Fa + fb/Fb + (fs/Fs)^2",
            "铝合金 美标 剪压弯 组合",
            "铝合金 腹板 弯剪 相关 美标",
        ),
        inputs=(
            load(
                "axial_stress", "Axial compressive stress.", "MPa", "f_a", default=0.0, default_reason="No axial force."
            ),
            positive("allowable_axial", "Allowable stress for compression alone.", "MPa", "F_a", required=False),
            load("bending_stress", "Largest compressive bending stress.", "MPa", "f_b"),
            positive("allowable_bending", "Allowable stress for bending alone (A-3202 to A-3204).", "MPa", "F_b"),
            load("shear_stress", "Shear stress from torsion or transverse shear.", "MPa", "f_s"),
            positive("allowable_shear", "Allowable stress for shear alone (A-3404, A-3406).", "MPa", "F_s"),
        ),
        outputs=(
            Output("utilization", "Sum of the parts; at most 1.", "1", "U"),
            Output("axial_part", "Part of the axial force.", "1", "U_a"),
            Output("bending_part", "Part of the bending moment.", "1", "U_b"),
            Output("shear_part", "Part of the shear.", "1", "U_s"),
        ),
        formulas=("U = f_a/F_a + f_b/F_b + (f_s/F_s)² ≤ 1",),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "The growth of the moment in slender members is checked in A-4201.",
        ),
        sources=(aa1967("Section 4.3", "Combined shear, compression and bending."),),
        related=(
            "mechanical/A-4201",
            "mechanical/A-3404",
            "mechanical/A-3603",
        ),
        formula=_formula,
    )
)

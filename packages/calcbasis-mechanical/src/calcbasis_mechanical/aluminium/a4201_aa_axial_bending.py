"""mechanical/A-4201 — compression with bending (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Param, register

from ._aa1967 import AA_NOTE, MODULUS, STRUCTURE, aa1967, factor
from ._en1999 import EPS, load, outside, positive

CALC_ID = "mechanical/A-4201"


def _formula(v, ctx):
    ratio = v["center_ratio"]
    slender = v["length"] / v["radius_gyration"]
    euler_stress = pi**2 * v["modulus"] / (factor("ultimate", v["structure"]) * slender**2)
    axial = v["axial_stress"] / v["allowable_axial"]
    bending = v["bending_stress"] / v["allowable_bending"]
    if ratio >= 0.9 * (1.0 - EPS):
        weight = 1.0
    elif ratio <= 0.5 * (1.0 + EPS):
        weight = 0.0
    else:
        weight = 2.0 * ratio - 1.0
    left = 1.0 - weight * v["axial_stress"] / euler_stress
    if left <= 0.0:
        raise outside(
            CALC_ID,
            "the axial stress reaches the allowable elastic buckling stress in the plane of bending.",
            "Use a stiffer section or a shorter length.",
        )
    out = {
        "utilization": axial + bending / left,
        "axial_part": axial,
        "bending_part": bending / left,
        "amplification": 1.0 / left,
        "euler_stress": euler_stress,
    }
    if out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The sum of the stress ratios is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium members in compression and bending (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Check of an aluminium member with axial compression and bending together, with the growth of "
            "the moment by the deflection, by the 1967 US specification."
        ),
        keywords=(
            "aluminum beam column interaction 1967",
            "combined compression and bending aluminum",
            "fa/Fa + fb/Fb aluminum",
            "铝合金 美标 压弯 组合",
            "铝合金 压弯构件 许用应力 美标",
        ),
        inputs=(
            load("axial_stress", "Axial compressive stress P/A.", "MPa", "f_a"),
            positive("allowable_axial", "Allowable stress for the axial force alone (A-2301, A-1607).", "MPa", "F_a"),
            load("bending_stress", "Largest compressive bending stress.", "MPa", "f_b"),
            positive("allowable_bending", "Allowable stress for bending alone (A-3202 to A-3204).", "MPa", "F_b"),
            Param(
                "center_ratio",
                "Moment at the middle of the span over the largest moment in the span.",
                unit="1",
                symbol="M_c/M_m",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="The safe case: the largest moment is at the middle.",
            ),
            positive("length", "Length for buckling in the plane of bending.", "mm", "L"),
            positive("radius_gyration", "Radius of gyration for bending in this plane.", "mm", "r"),
            MODULUS,
            STRUCTURE,
        ),
        outputs=(
            Output("utilization", "Sum of the stress ratios; at most 1.", "1", "U"),
            Output("axial_part", "Part of the axial force.", "1", "U_a"),
            Output("bending_part", "Part of the bending moment.", "1", "U_b"),
            Output("amplification", "Growth of the bending stress.", "1", "k_m"),
            Output("euler_stress", "Allowable elastic buckling stress in the plane of bending.", "MPa", "F_ec"),
        ),
        formulas=(
            "F_ec = π²·E/(n_u·(L/r)²)",
            "M_c/M_m ≥ 0.9: U = f_a/F_a + f_b/(F_b·(1 − f_a/F_ec))",
            "M_c/M_m ≤ 0.5: U = f_a/F_a + f_b/F_b",
            "between: U = f_a/F_a + f_b/(F_b·(1 − (2·M_c/M_m − 1)·f_a/F_ec))",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "The rule jumps a little at M_c/M_m = 0.9, where the factor goes from 0.8 to 1.",
            "Shear is checked in A-4202.",
        ),
        sources=(aa1967("Section 4.1", "Combined compression and bending."),),
        related=(
            "mechanical/A-2301",
            "mechanical/A-3202",
            "mechanical/A-4202",
            "mechanical/A-4101",
        ),
        formula=_formula,
    )
)

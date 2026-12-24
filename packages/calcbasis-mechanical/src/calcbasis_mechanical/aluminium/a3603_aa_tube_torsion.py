"""mechanical/A-3603 — torsion in round tubes (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, MODULUS, SHEAR_YIELD, STRUCTURE, TEMPER, aa1967, allowable, compare
from ._en1999 import bad, load, positive

CALC_ID = "mechanical/A-3603"


def _formula(v, ctx):
    outer, t = v["radius"], v["thickness"]
    inner = outer - t
    if inner <= 0.0:
        raise bad("The wall is as thick as the radius.", "Enter the outside radius and the wall thickness.")
    ratio = 2.9 * (outer / t) ** 0.625 * (v["length"] / outer) ** 0.25
    stress, s1, s2 = allowable("20", ratio, v, v["shear_yield"], welded=v["welded_shear_yield"])
    out = {"allowable_stress": stress, "ratio": ratio, "limit_second": s2}
    if s1 is not None:
        out["limit_first"] = s1

    polar = pi / 2.0 * (outer**4 - inner**4)
    out["allowable_torque"] = stress * polar / outer / 1.0e6
    if v["torque"] is not None:
        out["stress"] = v["torque"] * 1.0e6 * outer / polar
        compare(ctx, out, v["torque"], out["allowable_torque"], "torque")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion in round aluminium tubes (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable shear stress and torque of a round aluminium tube against yielding and buckling of "
            "the wall, by the 1967 US specification."
        ),
        keywords=(
            "aluminum tube torsion allowable stress",
            "aluminum pipe torque capacity 1967",
            "torsional buckling of tube wall aluminum",
            "铝合金 美标 圆管 扭转 许用应力",
            "铝圆管 扭矩 美标",
        ),
        inputs=(
            positive("radius", "Outside radius; for an oval tube the largest one.", "mm", "R"),
            positive("thickness", "Wall thickness.", "mm", "t"),
            positive("length", "Length of the tube between rings or ends that keep it round.", "mm", "L_t"),
            SHEAR_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            positive(
                "welded_shear_yield",
                "Shear yield strength within 1 inch (25.4 mm) of a weld, only for such metal.",
                "MPa",
                "F_syw",
                required=False,
            ),
            load("torque", "Torque.", "kN*m", "T", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("allowable_torque", "Allowable torque.", "kN*m", "T_a"),
            Output("stress", "Largest shear stress, at the outside.", "MPa", "f_s"),
            Output("utilization", "Torque over allowable torque; at most 1.", "1", "U"),
            Output("ratio", "Equivalent slenderness of the wall.", "1", "h/t"),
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
            "h/t = 2.9·(R/t)^(5/8)·(L_t/R)^(1/4)",
            "h/t ≤ S_1: F = F_sy/n_y",
            "S_1 < h/t < S_2: F = (B_s − 1.25·D_s·h/t)/n_y",
            "h/t ≥ S_2: F = π²·E/(n_y·(1.25·h/t)²)",
            "f_s = T·R/J, J = π·(R⁴ − r⁴)/2, r = R − t",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "The stress formula is for round tubes. For oval tubes use only the allowable stress.",
            "With transverse shear at the same time add both stresses (A-3406).",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Section 4.2", "Torsion and shear in tubes."),),
        related=(
            "mechanical/A-3406",
            "mechanical/A-3404",
            "mechanical/A-3601",
        ),
        formula=_formula,
    )
)

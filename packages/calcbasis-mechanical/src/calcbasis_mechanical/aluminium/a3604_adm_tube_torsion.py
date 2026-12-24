"""mechanical/A-3604 — torsion of round tubes (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._adm2020 import (
    ADM_NOTE,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    TENSILE_ULTIMATE,
    TENSILE_YIELD,
    available,
    errata_may,
    lecture,
    optional_load,
    shear_stress,
)
from ._en1999 import EPS, bad, passes, positive

CALC_ID = "mechanical/A-3604"


def _formula(v, ctx):
    diameter, thickness = v["outer_diameter"], v["thickness"]
    if 2.0 * thickness >= diameter:
        raise bad("The wall is as thick as the radius of the tube.", "Enter the outer diameter and the wall.")
    if v["tensile_ultimate"] < v["tensile_yield"] * (1.0 - EPS):
        raise bad("The tensile strength is below the yield strength.", "Check the two strengths.")
    radius = (diameter - thickness) / 2.0
    ratio = radius / thickness
    slenderness = 2.9 * ratio**0.625 * (v["length"] / radius) ** 0.25
    proof, tensile = 0.6 * v["tensile_yield"], 0.6 * v["tensile_ultimate"]
    stress, first, second = shear_stress("web", slenderness, v["temper"], proof, v["modulus"])
    allowed = min(available(stress, "buckling", v["method"]), available(tensile, "rupture", v["method"]))
    polar = pi / 32.0 * (diameter**4 - (diameter - 2.0 * thickness) ** 4)
    out = {
        "available_torque": allowed * polar / (diameter / 2.0) / 1.0e6,
        "available_stress": allowed,
        "nominal_stress": stress,
        "slenderness": slenderness,
        "first_limit": first,
        "second_limit": second,
        "polar_inertia": polar,
    }
    if v["torque"] is not None:
        out["utilization"] = v["torque"] / out["available_torque"]
        passes(ctx, out["utilization"], "The tube")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of round aluminium tubes (US manual 2020)",
        version="1.0.0",
        summary=(
            "Torque that a round aluminium tube may carry with yielding, buckling of the wall and rupture, by the Aluminum "
            "Design Manual 2020."
        ),
        keywords=(
            "aluminum round tube torsion strength ADM H.2.1",
            "aluminum pipe allowable torque wall buckling",
            "2.9 (R/t)^5/8 (L/R)^1/4 aluminum",
            "铝合金 圆管 扭转 美标 2020",
            "铝管 抗扭承载力 管壁屈曲",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the tube.", "mm", "D"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("length", "Length between stiffeners around the tube, or its whole length.", "mm", "L_s"),
            TEMPER,
            TENSILE_YIELD,
            TENSILE_ULTIMATE,
            MODULUS,
            METHOD,
            optional_load("torque", "Torque in the tube.", "kN*m", "T_r"),
        ),
        outputs=(
            Output("available_torque", "Torque that the tube may carry.", "kN*m", "T_a"),
            Output("available_stress", "Shear stress that may be used.", "MPa", "F_a"),
            Output("nominal_stress", "Nominal shear stress for yielding and buckling.", "MPa", "F_s"),
            Output("slenderness", "Slenderness of the wall.", "1", "λ"),
            Output("utilization", "Torque over strength.", "1", "U"),
            Output("first_limit", "Slenderness up to which the wall yields.", "1", "λ_1", intermediate=True),
            Output("second_limit", "Slenderness from which buckling is elastic.", "1", "λ_2", intermediate=True),
            Output("polar_inertia", "Polar second moment of area.", "mm**4", "J", intermediate=True),
        ),
        formulas=(
            "R_b = (D − t)/2, λ = 2.9·(R_b/t)^(5/8)·(L_s/R_b)^(1/4)",
            "F_sy = 0.6·F_ty, F_su = 0.6·F_tu",
            "F_s = min(F_sy, B_s − 1.25·D_s·λ) for λ < λ_2; min(F_sy, π²·E/(1.25·λ)²) for λ ≥ λ_2",
            "λ_1 = (B_s − F_sy)/(1.25·D_s), λ_2 = C_s/1.25",
            "F_a = min(F_s/1.65, F_su/1.95) (asd), min(0.90·F_s, 0.75·F_su) (lrfd)",
            "J = π·(D⁴ − (D − 2·t)⁴)/32, T_a = 2·F_a·J/D",
            "U = T_r/T_a",
        ),
        assumptions=(ADM_NOTE, CONSTANTS_NOTE),
        limitations=(
            "Round tubes only. The published pages do not show the rule for rectangular tubes.",
            "Metal without welds. A seam weld along the tube softens the wall beside it.",
            "Bending, compression and shear at the same place need a combined check.",
        ),
        sources=(
            lecture("Slides 101 to 103", "Slenderness of the wall and a worked tube."),
            errata_may("Tables 2-23 and 2-24, H.2.1", "Allowable stresses for torsion."),
        ),
        related=("mechanical/A-3603", "mechanical/A-3405", "mechanical/A-4203"),
        formula=_formula,
    )
)

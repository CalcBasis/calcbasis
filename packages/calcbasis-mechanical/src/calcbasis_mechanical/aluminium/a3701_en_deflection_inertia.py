"""mechanical/A-3701 — second moment of area for the deflection of slender aluminium beams (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, PROOF, bad, en1999, load, positive

CALC_ID = "mechanical/A-3701"


def _formula(v, ctx):
    gross, least = v["inertia"], v["effective_inertia"]
    if least > gross * (1.0 + EPS):
        raise bad("The effective second moment of area is above the gross one.", "Check the two values.")
    stress = v["service_moment"] * 1.0e6 / v["compression_modulus"]
    ratio = stress / v["proof_strength"]
    if ratio > 1.0 + EPS:
        raise bad(
            "The bending stress in service is above the proof strength.",
            "Check service_moment and compression_modulus; the formula is for elastic service loads.",
        )
    serve = gross - ratio * (gross - least)
    out = {
        "service_inertia": serve,
        "deflection_factor": gross / serve,
        "service_stress": stress,
        "stress_ratio": ratio,
    }
    if v["gross_deflection"] is not None:
        out["deflection"] = v["gross_deflection"] * gross / serve
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Second moment of area for the deflection of slender aluminium beams (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Second moment of area between the gross and the effective value for the deflection of class 4 aluminium "
            "beams under service loads, by Eurocode 9."
        ),
        keywords=(
            "deflection class 4 aluminium section I ser",
            "effective inertia serviceability aluminum Eurocode 9",
            "aluminium beam deflection local buckling",
            "欧标铝合金 挠度 有效惯性矩",
            "EN 1999 第4类截面 挠度计算",
        ),
        inputs=(
            load("service_moment", "Largest bending moment under service loads.", "kN*m", "M_ser"),
            positive("compression_modulus", "Gross section modulus at the compressed edge.", "mm**3", "W_c"),
            positive("inertia", "Gross second moment of area.", "mm**4", "I_gr"),
            positive(
                "effective_inertia",
                "Second moment of area of the effective section at the ultimate limit state.",
                "mm**4",
                "I_eff",
            ),
            PROOF,
            load("gross_deflection", "Deflection worked out with the gross section.", "mm", "w_gr", required=False),
        ),
        outputs=(
            Output("service_inertia", "Second moment of area for the deflection.", "mm**4", "I_ser"),
            Output("deflection_factor", "Factor on the deflection of the gross section.", "1", "I_gr/I_ser"),
            Output("deflection", "Deflection with local buckling.", "mm", "w"),
            Output("service_stress", "Largest compressive bending stress in service.", "MPa", "σ_gr"),
            Output("stress_ratio", "Stress over proof strength.", "1", "r_σ", intermediate=True),
        ),
        formulas=(
            "σ_gr = M_ser/W_c, r_σ = σ_gr/f_o ≤ 1",
            "I_ser = I_gr − r_σ·(I_gr − I_eff)",
            "w = w_gr·I_gr/I_ser",
        ),
        assumptions=("I_ser is the same along the whole beam.",),
        limitations=(
            EN_NOTE,
            "Only for class 4 sections; for classes 1 to 3 use the gross section.",
            "Joints that give way and local plastic strain add to the deflection.",
        ),
        sources=(en1999("7.2.4", "Second moment of area for deflections."),),
        related=("mechanical/A-1605", "mechanical/A-1002", "mechanical/A-3101"),
        formula=_formula,
    )
)

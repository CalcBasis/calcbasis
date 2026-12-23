"""mechanical/A-3407 — shear buckling of thin plates (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import load, positive
from ._is8147 import IS_NOTE, MODULUS, PROOF_T, ULT, compare, is8147, no_buckling, shear_buckling

CALC_ID = "mechanical/A-3407"


def _formula(v, ctx):
    largest = 0.6 * no_buckling(v["proof_tension"], v["ultimate_strength"])
    cut = 0.85 * largest
    elastic = shear_buckling(v["depth"], v["thickness"], v["spacing"], v["modulus"])
    allowed = min(cut, elastic)
    short = v["depth"] if v["spacing"] is None else min(v["depth"], v["spacing"])
    out = {
        "allowable_stress": allowed,
        "buckling_stress": elastic,
        "stress_without_buckling": cut,
        "largest_shear": largest,
    }
    out["ratio"] = short / v["thickness"]
    out["least_thickness"] = v["thickness"] * sqrt(cut / elastic)
    out["permissible_force"] = allowed * v["depth"] * v["thickness"] / 1.0e3
    compare(ctx, out, v["shear_force"], out["permissible_force"], "shear force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear buckling of thin aluminium plates (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible average shear stress and force of a thin aluminium plate or web without "
            "stiffeners, held along its edges, by IS 8147."
        ),
        keywords=(
            "IS 8147 figure 7 permissible average shear stress",
            "aluminium thin plate shear buckling working stress",
            "aluminium web d/t shear permissible",
            "铝合金 印标 薄板 平均剪应力",
            "铝合金 IS 8147 腹板 平均剪应力",
        ),
        inputs=(
            positive("depth", "Depth of the plate in the direction of the shear force.", "mm", "d"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            positive("spacing", "Other side of the panel. Leave out for a long plate.", "mm", "b", required=False),
            PROOF_T,
            ULT,
            MODULUS,
            load("shear_force", "Shear force on the plate.", "kN", "V", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Permissible average shear stress.", "MPa", "p_q,av"),
            Output("permissible_force", "Permissible shear force.", "kN", "V_p"),
            Output("buckling_stress", "Elastic buckling stress.", "MPa", "q_e"),
            Output("stress_without_buckling", "Limit for thick plates.", "MPa", "q_0"),
            Output("largest_shear", "Permissible largest shear stress.", "MPa", "p_q"),
            Output("ratio", "Shorter side over thickness.", "1", "c/t"),
            Output("least_thickness", "Thickness from which buckling no longer matters.", "mm", "t_0"),
            Output("utilization", "Force over permissible force; at most 1.", "1", "U"),
        ),
        formulas=(
            "p_q = 0.6·(0.44·f_2t + 0.09·f_u), q_0 = 0.85·p_q",
            "q_e = k·π²·E/(12·(1 − 0.33²))·(t/c)², c = min(b, d)",
            "α = max(b, d)/c: k = 5.35 + 4/α² for α ≤ 2, k = 5.35 for α > 2",
            "p_q,av = min(q_0, q_e)",
            "V_p = p_q,av·d·t, U = V/V_p",
            "t_0 = t·√(q_0/q_e)",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "All four edges are held against moving out of the plane and can turn.",
        ),
        limitations=(
            IS_NOTE,
            (
                "The code gives only curves (figure 7). They agree with the elastic formula used here within "
                "reading accuracy."
            ),
            "Girder webs with stiffeners may use the higher stresses of figure 14 (A-5208).",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.4.2, figure 7 and F-2.3", "Shear buckling."),),
        related=(
            "mechanical/A-5208",
            "mechanical/A-3401",
            "mechanical/A-3404",
            "mechanical/A-3301",
        ),
        formula=_formula,
    )
)

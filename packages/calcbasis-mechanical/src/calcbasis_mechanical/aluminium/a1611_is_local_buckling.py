"""mechanical/A-1611 — local buckling of flat parts (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import choice, positive
from ._is8147 import AXIAL, BENDING, IS_NOTE, PROOF_C, STRESS, ULT, buckling, compare, is8147

CALC_ID = "mechanical/A-1611"
COEFFICIENTS = {
    "web_uniform": 1.6,
    "web_triangle": 1.2,
    "web_bending": 0.7,
    "flange_uniform": 5.1,
    "flange_free_edge": 4.4,
    "flange_free_bending": 3.6,
    "flange_support_edge": 2.5,
    "flange_support_bending": 1.8,
}


def _formula(v, ctx):
    coefficient = COEFFICIENTS[v["part"]]
    ratio = v["width"] / v["thickness"]
    slenderness = coefficient * ratio
    share = BENDING if v["member"] == "beam" else AXIAL
    stress, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"], share)
    out = {
        "coefficient": coefficient,
        "ratio": ratio,
        "slenderness": slenderness,
        "buckling_limit": limit,
        "first_stress": stress,
    }
    factor = 1.0
    if v["column_slenderness"] is not None and slenderness > limit and slenderness > v["column_slenderness"]:
        factor = 1.0 + (slenderness / limit - 1.0) * (1.0 - v["column_slenderness"] / slenderness)
    out["postbuckling_factor"] = factor
    out["allowable_stress"] = stress * factor
    compare(ctx, out, v["stress"], stress * factor)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local buckling of flat aluminium parts (IS 8147)",
        version="1.0.0",
        summary=(
            "Local buckling coefficient, slenderness and permissible compressive stress of webs and flanges "
            "of aluminium members, with the reserve of very thin plates, by IS 8147."
        ),
        keywords=(
            "IS 8147 local buckling coefficient m",
            "thin aluminium flange web permissible stress mb/t",
            "post-buckling thin aluminium plate",
            "铝合金 印标 局部屈曲 系数 m",
            "铝合金 IS 8147 板件 宽厚比 许用应力",
        ),
        inputs=(
            choice(
                "part",
                (
                    "Support and stress. Held along both edges: web_uniform, web_triangle (zero at one edge), "
                    "web_bending. One free edge: flange_uniform, flange_free_edge (largest at the free edge, zero "
                    "at the support), flange_free_bending (free edge compressed, support in tension), "
                    "flange_support_edge (largest at the support, zero at the free edge), flange_support_bending "
                    "(support compressed, free edge in tension)."
                ),
                "web_uniform",
                "web_triangle",
                "web_bending",
                "flange_uniform",
                "flange_free_edge",
                "flange_free_bending",
                "flange_support_edge",
                "flange_support_bending",
            ),
            positive("width", "Clear width of the part.", "mm", "b"),
            positive("thickness", "Thickness of the part.", "mm", "t"),
            choice("member", "strut for axial compression, beam for bending.", "strut", "beam"),
            PROOF_C,
            ULT,
            positive(
                "column_slenderness",
                "Slenderness l/r of the whole member as a strut, to use the reserve of very thin plates.",
                "1",
                "λ_c",
                required=False,
            ),
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("utilization", "Stress over permissible stress; at most 1.", "1", "U"),
            Output("slenderness", "Local slenderness.", "1", "λ"),
            Output("coefficient", "Local buckling coefficient.", "1", "m"),
            Output("ratio", "Width over thickness.", "1", "b/t"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("first_stress", "Permissible stress without the reserve.", "MPa", "p_1"),
            Output("postbuckling_factor", "Factor for the reserve after buckling.", "1", "k"),
        ),
        formulas=(
            "λ = m·b/t",
            "both edges held: m = 1.6 (uniform), 1.2 (zero at one edge), 0.7 (bending)",
            "one edge free, uniform: m = 5.1",
            "one edge free, compressed there: m = 4.4 (zero at the support), 3.6 (tension there)",
            ("one edge free, compressed at the support: m = 2.5 (zero at the free edge), 1.8 (tension)"),
            "λ ≤ 8: p_1 = 0.44·f_2c + 0.09·f_u (strut) or 0.14·f_u (beam)",
            "8 < λ < λ_s: straight line to p_s = 0.44·f_2c − 0.02·f_u − 15 at λ_s",
            "λ ≥ λ_s: p_1 = 3.4·10⁵/λ²",
            "λ > λ_s and λ > λ_c: k = 1 + (λ/λ_s − 1)·(1 − λ_c/λ)",
            "p = k·p_1, U = f/p",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            "The largest slenderness of all parts of the section counts.",
            ("Angles, double angles and tees need no local check: torsional buckling (A-2403) covers it."),
            "Flanges with a lip or bulb: see A-1405.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.4.1, table 12 and appendix F", "Local buckling in compression."),),
        related=(
            "mechanical/A-1405",
            "mechanical/A-1612",
            "mechanical/A-2401",
            "mechanical/A-1607",
        ),
        formula=_formula,
    )
)

"""mechanical/A-1405 — flanges stiffened by a lip or a bulb (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, positive
from ._is8147 import AXIAL, BENDING, IS_NOTE, PROOF_C, STRESS, ULT, buckling, compare, is8147

CALC_ID = "mechanical/A-1405"


def _formula(v, ctx):
    t = v["thickness"]
    size = v["size"] / t
    if v["stiffener"] == "lip":
        width = v["width"]
        share = 1.0 - size**2 / 80.0
        own = 5.1 * size
        out = {
            "slenderness_lip": own,
            "useful_size": t * sqrt(80.0 * (1.0 - 1.6 / 5.1)),
            "largest_size": 1.6 * width / 5.1,
        }
    else:
        if size < 1.0 - EPS:
            raise bad("The bulb is smaller than the thickness of the flange.", "Enter the bulb diameter as size.")
        width = v["width"] + 0.5 * t
        share = 1.0 - size**2 / 256.0
        own = 0.0
        out = {}
    web = 1.6 * width / t
    together = 5.1 * max(0.0, share) * width / t
    governing = max(web, own, together)
    stress, limit = buckling(
        governing, v["proof_compression"], v["ultimate_strength"], BENDING if v["member"] == "beam" else AXIAL
    )
    out |= {
        "slenderness_flange": web,
        "slenderness_together": together,
        "slenderness": governing,
        "slenderness_plain": 5.1 * width / t,
        "allowable_stress": stress,
        "buckling_limit": limit,
    }
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium flanges stiffened by a lip or bulb (IS 8147)",
        version="1.0.0",
        summary=(
            "Local buckling slenderness and permissible stress of a thin aluminium flange with a lip or a "
            "round bulb at its free edge, and the useful size of a lip, by IS 8147."
        ),
        keywords=(
            "aluminium flange lip size local buckling",
            "bulb edge stiffener aluminium",
            "IS 8147 lipped flange",
            "铝合金 印标 卷边 加劲 翼缘",
            "铝合金 球缘 局部屈曲 IS 8147",
        ),
        inputs=(
            choice("stiffener", "Kind of edge: lip (same thickness as the flange) or round bulb.", "lip", "bulb"),
            positive("width", "Clear width of the flange up to the lip; for a bulb up to the bulb centre.", "mm", "b"),
            positive("thickness", "Thickness of the flange and lip.", "mm", "t"),
            positive("size", "Width of the lip (outside) or diameter of the bulb.", "mm", "c"),
            choice("member", "strut for axial compression, beam for a compression flange.", "strut", "beam"),
            PROOF_C,
            ULT,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("slenderness", "Governing local slenderness.", "1", "λ"),
            Output("slenderness_flange", "Flange as a plate held along both edges.", "1", "λ_f"),
            Output("slenderness_lip", "Lip as a plate with a free edge.", "1", "λ_c"),
            Output("slenderness_together", "Flange and stiffener buckling together.", "1", "λ_fc"),
            Output("slenderness_plain", "Same flange without a stiffener.", "1", "λ_0"),
            Output(
                "useful_size",
                "Lip width from which the flange buckles like a plate held along both edges.",
                "mm",
                "c_u",
            ),
            Output("largest_size", "Lip width above which the lip itself governs.", "mm", "c_max"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("utilization", "Stress over permissible stress; at most 1.", "1", "U"),
        ),
        formulas=(
            "λ_f = 1.6·b/t (bulb: b + t/2 in place of b)",
            "λ_c = 5.1·c/t (lip only)",
            "λ_fc = 5.1·(1 − c²/(80·t²))·b/t, bulb: c²/(256·t²)",
            "λ = max(λ_f, λ_c, λ_fc)",
            "λ ≤ 8: p = 0.44·f_2c + k·f_u, k = 0.09 (strut) or 0.14 (beam)",
            "8 < λ < λ_s: straight line to p_s = 0.44·f_2c − 0.02·f_u − 15 at λ_s",
            "λ ≥ λ_s: p = 3.4·10⁵/λ²",
            "c_u = t·√(80·(1 − 1.6/5.1)), c_max = 1.6·b/5.1",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            ("c_u and c_max follow from setting the three slenderness values equal; the code does not print them."),
            (
                "The small exponents in the scan are hard to read; the squares agree with its curves for lipped "
                "channels."
            ),
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.4.1.3, 8.4.1.4 and appendix F", "Flanges reinforced with lips and bulbs."),),
        related=(
            "mechanical/A-1611",
            "mechanical/A-1612",
            "mechanical/A-1504",
        ),
        formula=_formula,
    )
)

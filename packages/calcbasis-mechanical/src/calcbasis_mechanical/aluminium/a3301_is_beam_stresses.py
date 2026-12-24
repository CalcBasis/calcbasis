"""mechanical/A-3301 — flange and web stresses of beams (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, load, need, positive
from ._is8147 import BENDING, IS_NOTE, MODULUS, PROOF_C, PROOF_T, ULT, buckling, is8147, no_buckling, shear_buckling

CALC_ID = "mechanical/A-3301"


def _formula(v, ctx):
    for part in ("tension", "compression"):
        if v[f"{part}_net"] > v[f"{part}_gross"] * (1.0 + EPS):
            raise bad(f"The effective area of the {part} flange is above its gross area.", "Check the flange areas.")
    modulus = v["moment"] * 1.0e6 / v["inertia"]
    tension = modulus * v["distance_tension"] * v["tension_gross"] / v["tension_net"]
    compression = modulus * v["distance_compression"] * v["compression_gross"] / v["compression_net"]
    allowed_tension = no_buckling(v["proof_tension"], v["ultimate_strength"], BENDING)
    allowed_compression, _ = buckling(
        v["compression_slenderness"], v["proof_compression"], v["ultimate_strength"], BENDING
    )
    out = {
        "stress_tension": tension,
        "stress_compression": compression,
        "allowable_tension": allowed_tension,
        "allowable_compression": allowed_compression,
    }
    uses = [tension / allowed_tension, compression / allowed_compression]
    if v["shear_force"] is not None:
        depth, t = need(v, "overall_depth", "The shear check"), need(v, "web_thickness", "The shear check")
        clear = v["clear_depth"] or depth
        largest = 0.6 * no_buckling(v["proof_tension"], v["ultimate_strength"])
        average = v["shear_force"] * 1.0e3 / (depth * t)
        allowed = min(0.85 * largest, shear_buckling(clear, t, None, MODULUS.default))
        out |= {
            "shear_stress": average,
            "allowable_shear": allowed,
            "web_ratio": clear / t,
            "web_limit": 590.0 / sqrt(largest),
        }
        uses.append(average / allowed)
        if out["web_ratio"] > out["web_limit"] * (1.0 + EPS):
            ctx.warn("stiffeners", "The web is so slender that the code asks for upright stiffeners (A-5208, A-5304).")
    out["utilization"] = max(uses)
    if out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "A stress is above the permissible value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending and shear stresses of aluminium beams (IS 8147)",
        version="1.0.0",
        summary=(
            "Flange stresses of an aluminium beam with holes or welds, average web shear stress and their "
            "permissible values, by IS 8147."
        ),
        keywords=(
            "IS 8147 beam permissible bending stress",
            "aluminium beam flange holes gross effective area",
            "aluminium beam web average shear stress",
            "铝合金 印标 受弯构件 许用应力",
            "铝合金 IS 8147 梁 翼缘 腹板 剪应力",
        ),
        inputs=(
            load("moment", "Bending moment.", "kN*m", "M"),
            positive("inertia", "Gross second moment of area about the neutral axis.", "mm**4", "I"),
            positive("distance_tension", "Distance from the neutral axis to the tension edge.", "mm", "y_t"),
            positive("distance_compression", "Distance from the neutral axis to the compression edge.", "mm", "y_c"),
            positive("tension_gross", "Gross area of the tension flange.", "mm**2", "A_t"),
            positive("tension_net", "Its area less all holes and the deduction for welds.", "mm**2", "A_tn"),
            positive("compression_gross", "Gross area of the compression flange.", "mm**2", "A_c"),
            positive(
                "compression_net",
                (
                    "Its area less the deduction for welds and open holes; holes filled by rivets or close-fitting "
                    "bolts stay in."
                ),
                "mm**2",
                "A_cn",
            ),
            positive(
                "compression_slenderness",
                (
                    "Larger of the slenderness for lateral buckling (A-3302) and local buckling (A-1611). Enter 1 "
                    "if neither can occur."
                ),
                "1",
                "λ",
            ),
            PROOF_T,
            PROOF_C,
            ULT,
            load("shear_force", "Shear force.", "kN", "V", required=False),
            positive(
                "overall_depth",
                "Overall depth of an extruded beam or of the web plate of a built-up beam.",
                "mm",
                "D",
                required=False,
            ),
            positive("web_thickness", "Thickness of the web.", "mm", "t", required=False),
            positive(
                "clear_depth",
                "Web depth between fillets or flange angles; leave out to use the overall depth.",
                "mm",
                "d",
                required=False,
            ),
        ),
        outputs=(
            Output("stress_tension", "Stress in the tension flange.", "MPa", "f_bt"),
            Output("stress_compression", "Stress in the compression flange.", "MPa", "f_bc"),
            Output("allowable_tension", "Permissible stress, tension side.", "MPa", "p_bt"),
            Output("allowable_compression", "Permissible stress, compression side.", "MPa", "p_bc"),
            Output("shear_stress", "Average shear stress in the web.", "MPa", "f_q"),
            Output("allowable_shear", "Permissible average shear stress of a web without stiffeners.", "MPa", "p_q,av"),
            Output("web_ratio", "Web depth over thickness.", "1", "d/t"),
            Output("web_limit", "Ratio up to which no stiffeners are needed.", "1", "C_1"),
            Output("utilization", "Largest stress over its permissible value; at most 1.", "1", "U"),
        ),
        formulas=(
            "f_bt = M·y_t/I·A_t/A_tn, f_bc = M·y_c/I·A_c/A_cn",
            "p_bt = 0.44·f_2t + 0.14·f_u",
            "p_bc from λ by the curve for bending: see A-1611",
            "f_q = V/(D·t)",
            "p_q = 0.6·(0.44·f_2t + 0.09·f_u), C_1 = 590/√p_q",
            "p_q,av = min(0.85·p_q, 5.35·π²·E/(12·(1 − 0.33²))·(t/d)²), E = 68900 N/mm²",
            "U = max(f_bt/p_bt, f_bc/p_bc, f_q/p_q,av)",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            (
                "The section is about symmetrical with a web of one thickness, so the average shear stress "
                "describes the web."
            ),
        ),
        limitations=(
            IS_NOTE,
            "Holes larger than fastener holes need a special analysis.",
            "Shear together with bending: see A-4302.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.3.2 and 8.3.3", "Beams in general."),),
        related=(
            "mechanical/A-3302",
            "mechanical/A-1611",
            "mechanical/A-4302",
            "mechanical/A-5208",
        ),
        formula=_formula,
    )
)

"""mechanical/A-9001 — compression flange of aluminium roof and wall panels (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, HARDENING, PROOF, bad, choice, gb50429, need, positive
from ._plates import THICKNESS, base_factor, effective_share, rib_factor

CALC_ID = "mechanical/A-9001"
# Kind of flange: edges held, kind of rib, number of strips between ribs.
FLANGES = {
    "between_webs": ("supported", None, 1),
    "between_webs_one_rib": ("middle_stiffened", "one_rib", 2),
    "between_webs_two_ribs": ("middle_stiffened", "two_ribs", 3),
    "one_web_with_lip": ("edge_stiffened", "lip", 1),
    "one_web": ("outstand", None, 1),
}


def _formula(v, ctx):
    plate, rib, strips = FLANGES[v["flange"]]
    thickness, hardening, proof = v["thickness"], v["hardening"], v["proof_strength"]
    ratio = v["width"] / thickness

    def share(kind, factor, size):
        return effective_share(kind, hardening, "no", proof, factor, base_factor(kind), size, other_section=True)

    if rib is None:
        if v["rib_height"] is not None:
            raise bad("This flange has no rib or lip.", "Leave out rib_height or choose another flange.")
        whole, stress, relative, limit = share(plate, 1.0, ratio)
        out = {"whole_share": whole, "critical_stress": stress, "relative_slenderness": relative, "ratio_limit": limit}
        least = whole
    else:
        height = need(v, "rib_height", "A flange with a rib or lip") / thickness
        factor = rib_factor(rib, height, ratio)
        whole, stress, relative, limit = share(plate, factor, ratio)
        strip = v["strip_width"] or v["width"] / strips
        if strip > v["width"] * (1.0 + EPS):
            raise bad("strip_width is above the width of the flange.", "Enter the flat width between two ribs.")
        part = share("supported", 1.0, strip / thickness)[0]
        own = share("outstand", 1.0, height)[0]
        least = min(whole, part, own)
        out = {
            "whole_share": whole,
            "strip_share": part,
            "rib_share": own,
            "stiffener_factor": factor,
            "critical_stress": stress,
            "relative_slenderness": relative,
            "ratio_limit": limit,
        }
    if least < 1.0:
        ctx.warn("local_buckling", f"The flange buckles locally: {100.0 * least:.0f} % of its thickness counts.")
    return {
        "effective_thickness": least * thickness,
        "effective_share": least,
        "effective_area": least * thickness * v["width"],
        "ratio": ratio,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression flange of aluminium roof panels (GB 50429)",
        version="1.0.0",
        summary=(
            "Effective thickness of the compression flange of an aluminium standing seam or trapezoidal panel by "
            "GB 50429-2007: flat, with ribs, with a lip, or with a free edge."
        ),
        keywords=(
            "aluminium roof panel flange effective width",
            "aluminum trapezoidal sheet compression flange",
            "standing seam panel ribs local buckling",
            "铝合金面板 受压翼缘 有效厚度",
            "铝合金屋面板 加劲肋",
            "铝压型板 翼缘 局部屈曲",
        ),
        inputs=(
            choice(
                "flange",
                "Flange between two webs, flat, with one rib or with two or more ribs; or flange at one web, with a "
                "lip or with a free edge.",
                *FLANGES,
            ),
            positive("width", "Flat width of the flange, over all ribs.", "mm", "b"),
            THICKNESS,
            HARDENING,
            PROOF,
            positive(
                "rib_height",
                "Equivalent height of the rib or lip, for a rib as thick as the sheet (A-1603).",
                "mm",
                "c",
                required=False,
            ),
            positive(
                "strip_width",
                "Widest flat strip between ribs and webs; the width over the number of strips if left out.",
                "mm",
                "b_s",
                required=False,
            ),
        ),
        outputs=(
            Output("effective_thickness", "Effective thickness of the flange.", "mm", "t_e"),
            Output("effective_share", "Effective over real thickness.", "1", "ρ_e"),
            Output("effective_area", "Effective area of the flange.", "mm**2", "A_fe"),
            Output("whole_share", "Share for the whole flange.", "1", "ρ_w", intermediate=True),
            Output("strip_share", "Share for one strip between ribs.", "1", "ρ_s", intermediate=True),
            Output("rib_share", "Share for the rib or lip alone.", "1", "ρ_r", intermediate=True),
            Output("stiffener_factor", "Factor for the rib or lip.", "1", "η_s", intermediate=True),
            Output("critical_stress", "Buckling stress of the whole flange.", "MPa", "σ_cr", intermediate=True),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_p", intermediate=True),
            Output("ratio", "Width over thickness.", "1", "β", intermediate=True),
            Output("ratio_limit", "Largest ratio that counts in full.", "1", "β_lim", intermediate=True),
        ),
        formulas=(
            "ρ_e = min(ρ_w, ρ_s, ρ_r), t_e = ρ_e·t, A_fe = b·t_e",
            "ρ_w = α_1/λ_p − 0.22·α_2/λ_p² ≤ 1 with η_s, α_1 and α_2 as in A-1601",
            "λ_p = √(f_02/σ_cr), σ_cr = η_s·k_0·π²·E/(12·(1 − ν²)·β²), β = b/t",
            "ρ_s: strip of width b_s held along both edges, η_s = 1",
            "ρ_r: rib of height c held along one edge, η_s = 1",
            "η_s = 1 + 0.1·(c/t − 1)² (lip), 1 + k·(c/t − 1)²/β, k = 2.5 (one rib), 4.5 (two)",
        ),
        assumptions=(
            "Even compression over the flange. No welds.",
            "The panel is not doubly symmetric, so free edges use the stricter limit of 5.2.3.",
            "With more than two ribs only the two outermost count for η_s.",
        ),
        limitations=(
            GB_NOTE,
            "A curved flange with one free edge needs a test (11.1.4).",
            "Webs follow A-1602 and A-1601 with their uneven stress.",
        ),
        sources=(
            gb50429("11.1.3 to 11.1.5 with 5.2.3, 5.2.6 and 5.2.8", "Which plate rule each kind of panel flange uses."),
        ),
        related=("mechanical/A-1601", "mechanical/A-1603", "mechanical/A-9002"),
        formula=_formula,
    )
)

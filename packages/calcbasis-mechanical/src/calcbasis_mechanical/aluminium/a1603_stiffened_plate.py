"""mechanical/A-1603 — elastic buckling of aluminium plates with a lip or ribs (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, PROOF, bad, choice, gb50429, need, positive
from ._plates import THICKNESS, WIDTH, critical, rib_factor

CALC_ID = "mechanical/A-1603"
FORMS = ("lip", "one_rib", "two_ribs", "complex_both_edges", "complex_one_edge")


def _equal_height(inertia, thickness):
    """Height c of a rib of the plate thickness with this second moment of area about the middle plane of the plate."""
    # t·c³/12 + t·c·((c + t)/2)² = inertia, which rises steadily with c
    low, high = 0.0, thickness + (4.0 * inertia / thickness) ** (1.0 / 3.0)
    for _ in range(200):
        c = (low + high) / 2.0
        if thickness * c * (c**2 / 12.0 + (c + thickness) ** 2 / 4.0) < inertia:
            low = c
        else:
            high = c
    return (low + high) / 2.0


def _formula(v, ctx):
    form, thickness = v["stiffening"], v["thickness"]
    ratio = v["width"] / thickness
    base = 0.425 if form in ("lip", "complex_one_edge") else 4.0
    plain = critical(base, ratio)
    out = {}
    if form.startswith("complex"):
        numeric = need(v, "numerical_stress", "A plate with other ribs", "Take it from a finite strip analysis.")
        if numeric < plain:
            raise bad(
                "numerical_stress is below the stress of the plate without ribs.",
                "Check the analysis: the long edges must be simply supported.",
            )
        factor = (numeric / plain) ** 0.8
    else:
        height, inertia = v["rib_height"], v["rib_inertia"]
        if (height is None) == (inertia is None):
            raise bad("Enter either rib_height or rib_inertia.", "One of the two describes the rib.")
        if height is None:
            height = _equal_height(inertia, thickness)
        if height <= thickness:
            ctx.warn("rib_too_low", "The rib is not higher than the plate is thick: it does not count.")
        factor = rib_factor(form, height / thickness, ratio)
        out["equivalent_height"] = height
    stress = factor * plain
    return {
        "stiffener_factor": factor,
        "critical_stress": stress,
        "relative_slenderness": sqrt(v["proof_strength"] / stress),
        "plain_stress": plain,
        "ratio": ratio,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium plate with a lip or ribs, elastic buckling (GB 50429)",
        version="1.0.0",
        summary=(
            "Elastic buckling stress and stiffener factor of an evenly compressed aluminium plate with an edge lip, "
            "with one or two ribs, or with other ribs from a numerical analysis, by GB 50429-2007."
        ),
        keywords=(
            "stiffened aluminium plate buckling",
            "aluminum flange lip stiffener factor",
            "intermediate stiffener aluminium web",
            "铝合金 加劲板件 临界屈曲应力",
            "加劲肋修正系数 η",
            "铝型材 边缘加劲 中间加劲",
        ),
        inputs=(
            choice(
                "stiffening",
                "Lip at the free edge, one or two evenly spaced ribs between two held edges, or other ribs.",
                *FORMS,
            ),
            WIDTH,
            THICKNESS,
            PROOF,
            positive(
                "rib_height",
                "Equivalent height of the rib from the face of the plate, for a rib as thick as the plate.",
                "mm",
                "c",
                required=False,
            ),
            positive(
                "rib_inertia",
                "Second moment of area of one rib about the middle plane of the plate, instead of the height.",
                "mm**4",
                "I_s",
                required=False,
            ),
            positive(
                "numerical_stress",
                "Critical stress of the plate with other ribs by finite elements or strips, long edges pinned.",
                "MPa",
                "σ_num",
                required=False,
            ),
        ),
        outputs=(
            Output("stiffener_factor", "Factor for the lip or the ribs, for A-1501 and A-1601.", "1", "η_s"),
            Output("critical_stress", "Elastic buckling stress for the design.", "MPa", "σ_cr"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_p"),
            Output("plain_stress", "Buckling stress of the plate without ribs.", "MPa", "σ_cr0", intermediate=True),
            Output("ratio", "Width over thickness.", "1", "β", intermediate=True),
            Output("equivalent_height", "Equivalent height of the rib.", "mm", "c_e", intermediate=True),
        ),
        formulas=(
            "σ_cr0 = k_0·π²·E/(12·(1 − ν²)·β²), β = b/t, k_0 = 4 (two edges held), 0.425 (one)",
            "lip: η_s = 1 + 0.1·(c/t − 1)²",
            "one rib: η_s = 1 + 2.5·(c/t − 1)²/β; two ribs: η_s = 1 + 4.5·(c/t − 1)²/β",
            "other ribs: η_s = (σ_num/σ_cr0)^0.8",
            "c from t·c³/12 + t·c·((c + t)/2)² = I_s",
            "σ_cr = η_s·σ_cr0, λ_p = √(f_02/σ_cr)",
        ),
        assumptions=(
            "E = 70000 MPa and ν = 0.3. Even compression over the width.",
            "The gain of a rib that is not higher than the plate is thick is taken as zero.",
            "With more than two ribs, keep the two outermost ones and leave the others out.",
        ),
        limitations=(
            GB_NOTE,
            "The strips between the ribs and the rib itself can buckle on their own: check each one with A-1601 and "
            "use the smallest effective thickness.",
            "For uneven stress the code asks for a numerical analysis, or for leaving out the ribs.",
        ),
        sources=(gb50429("5.2.6 to 5.2.8 and figure 5.2.6, with commentary", "Buckling stress and stiffener factor."),),
        related=("mechanical/A-1501", "mechanical/A-1601", "mechanical/A-9001"),
        formula=_formula,
    )
)

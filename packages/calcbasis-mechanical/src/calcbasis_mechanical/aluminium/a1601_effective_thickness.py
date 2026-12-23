"""mechanical/A-1601 — effective thickness of aluminium plates in compression (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, HARDENING, PROOF, choice, gb50429
from ._plates import (
    BUCKLING,
    FREE,
    FREE_FACTORS,
    HELD_FACTORS,
    PLATE,
    STIFFENER,
    THICKNESS,
    WELDED,
    WIDTH,
    base_factor,
    critical,
    limit,
)

CALC_ID = "mechanical/A-1601"


def _formula(v, ctx):
    plate, hardening = v["plate"], v["hardening"]
    factor = v["buckling_factor"] or base_factor(plate)
    ratio = v["width"] / v["thickness"]
    most = limit(plate, hardening, v["welded"], v["proof_strength"], v["stiffener_factor"], factor)
    stress = critical(v["stiffener_factor"] * factor, ratio)
    relative = sqrt(v["proof_strength"] / stress)
    table = FREE_FACTORS if plate in FREE else HELD_FACTORS
    one, two = table[hardening][v["welded"] == "yes"]
    share = 1.0
    if ratio > most * (1.0 + EPS):
        share = min(1.0, one / relative - 0.22 * two / relative**2)
        if plate in FREE and v["section_symmetry"] == "other":
            share = min(share, 1.0 / relative**2)
    if share < 1.0:
        ctx.warn("local_buckling", f"The plate buckles locally: {100.0 * share:.0f} % of its thickness counts.")
    return {
        "effective_thickness": share * v["thickness"],
        "effective_share": share,
        "effective_area": share * v["thickness"] * v["width"],
        "critical_stress": stress,
        "relative_slenderness": relative,
        "ratio": ratio,
        "ratio_limit": most,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective thickness of aluminium plates in compression (GB 50429)",
        version="1.0.0",
        summary=(
            "Thickness that counts of a slender flange or web plate of an aluminium section after local buckling by "
            "GB 50429-2007, for alloys with weak and strong hardening, welded or not."
        ),
        keywords=(
            "effective thickness aluminium",
            "aluminum local buckling effective section",
            "slender aluminium plate compression",
            "铝合金 有效厚度",
            "铝合金受压板件 局部屈曲",
            "铝型材 有效截面",
        ),
        inputs=(
            PLATE,
            HARDENING,
            WELDED,
            PROOF,
            WIDTH,
            THICKNESS,
            choice(
                "section_symmetry",
                "Section with two axes of symmetry, or any other section such as a channel or an angle.",
                "double",
                "other",
            ),
            STIFFENER,
            BUCKLING,
        ),
        outputs=(
            Output("effective_thickness", "Thickness that counts.", "mm", "t_e"),
            Output("effective_share", "Effective over real thickness.", "1", "ρ_e"),
            Output("effective_area", "Effective area of the plate, all of it in compression.", "mm**2", "A_pe"),
            Output("critical_stress", "Elastic buckling stress of the plate.", "MPa", "σ_cr", intermediate=True),
            Output("relative_slenderness", "Relative slenderness of the plate.", "1", "λ_p", intermediate=True),
            Output("ratio", "Width-to-thickness ratio.", "1", "β", intermediate=True),
            Output("ratio_limit", "Largest ratio of a fully effective plate.", "1", "β_lim", intermediate=True),
        ),
        formulas=(
            "σ_cr = η_s·k·π²·E/(12·(1 − ν²)·(b/t)²), λ_p = √(f_02/σ_cr)",
            "ρ_e = α_1/λ_p − 0.22·α_2/λ_p² ≤ 1; ρ_e = 1 for b/t ≤ β_lim",
            "one edge held and section not doubly symmetric: also ρ_e ≤ 1/λ_p²",
            "both edges held: α_1/α_2 = 1.0/1.0 (weak), 0.9/0.9 (strong); welded 0.9/0.9, 0.8/0.7",
            "one edge held: α_1/α_2 = 0.96/1.0 (weak), 0.9/0.9 (strong); welded 0.9/0.9, 0.77/0.68",
            "t_e = ρ_e·t, A_pe = b·t_e",
        ),
        assumptions=(
            "E = 70000 MPa, ν = 0.3; k = 4 or 0.425 for even compression if no buckling factor is given.",
            "The corners of the section stay fully effective.",
        ),
        limitations=(
            GB_NOTE,
            "In bending only the part in compression gets the smaller thickness, and the neutral axis moves: repeat "
            "the section properties until they settle.",
            "Plates with ribs or a lip also need a check of the parts between them and of the ribs; the smallest "
            "thickness counts.",
        ),
        sources=(
            gb50429("5.2.1 to 5.2.4 and table 5.2.3", "Effective thickness, elastic buckling stress and coefficients."),
        ),
        related=("mechanical/A-1501", "mechanical/A-1602", "mechanical/A-1604"),
        formula=_formula,
    )
)

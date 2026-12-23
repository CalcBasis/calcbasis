"""mechanical/A-2205 — factor for a weld across an aluminium member (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    FLEXURAL,
    GAMMA_1,
    GAMMA_2,
    LATERAL,
    PROOF,
    ULTIMATE,
    across_factor,
    bad,
    check_strengths,
    choice,
    en1999,
    load,
    positive,
    reduction,
)

CALC_ID = "mechanical/A-2205"
CURVES = {
    "flexural_class_A": FLEXURAL["A"],
    "flexural_class_B": FLEXURAL["B"],
    "lateral_class_1_2": LATERAL["class_1_2"],
    "lateral_class_3_4": LATERAL["class_3_4"],
}


def _formula(v, ctx):
    check_strengths(v)
    length, distance = v["buckling_length"], v["distance"]
    if distance > length * (1.0 + EPS):
        raise bad("The section lies beyond the buckling length.", "Measure distance from the nearest end.")
    local = 1.0
    if v["weakening"] != "none":
        if v["strength_factor"] is None:
            raise bad("strength_factor is missing.", "Enter ρ_u, ρ_o or A_net/A as described there.")
        strength = v["proof_strength"] if v["weakening"] == "long_weld" else v["ultimate_strength"]
        partial = v["gamma_m1"] if v["weakening"] == "long_weld" else v["gamma_m2"]
        local = min(1.0, v["strength_factor"] * strength / partial / (v["proof_strength"] / v["gamma_m1"]))
    curve = CURVES[v["mode"]]
    relative = v["relative_slenderness"]
    softened = relative * sqrt(local)
    chi = reduction(softened, *curve)
    factor = across_factor(chi, local, distance, length)
    return {
        "local_factor": local,
        "member_factor": factor,
        "product": factor * chi,
        "reduction_factor": chi,
        "softened_slenderness": softened,
        "reduction_without_weld": reduction(relative, *curve),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Factor for a weld or holes across an aluminium member (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Factors of Eurocode 9 for buckling of an aluminium column or beam with a weld or holes at one place: a "
            "weak spot near a pinned end harms less than one at the middle."
        ),
        keywords=(
            "omega x factor localized weld aluminium",
            "transverse weld aluminum column buckling",
            "weld at midspan or end aluminium strut EN 1999",
            "欧标铝合金 横向焊缝 屈曲系数",
            "EN 1999 局部焊缝 位置 系数",
        ),
        inputs=(
            choice(
                "mode", "Buckling mode: flexural with the buckling class, or lateral with the section class.", *CURVES
            ),
            positive(
                "relative_slenderness", "Relative slenderness without the weak spot (A-2202 or A-3102).", "1", "λ_r"
            ),
            choice(
                "weakening",
                "weld if the soft zone is no longer than the least width of the member, long_weld if it is longer, "
                "holes for bolt holes or cut-outs, none for a plain section away from the peak of the buckled shape.",
                "weld",
                "long_weld",
                "holes",
                "none",
            ),
            positive(
                "strength_factor",
                "ρ_u for weld, ρ_o for long_weld (A-1203), net over gross area for holes.",
                "1",
                "ρ",
                hard_max=1.0,
                required=False,
            ),
            load(
                "distance",
                "Distance from the checked section to a pinned end or point of contraflexure of the buckled shape.",
                "mm",
                "x_s",
            ),
            positive("buckling_length", "Buckling length.", "mm", "l_c"),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("local_factor", "Factor on the strength at the weak spot.", "1", "ω_0"),
            Output("member_factor", "Factor in the buckling check.", "1", "ω_x"),
            Output("product", "Factor times reduction factor, on the plain resistance.", "1", "ω_x·χ_w"),
            Output("reduction_factor", "Reduction factor at the weak spot.", "1", "χ_w"),
            Output("softened_slenderness", "Relative slenderness at the weak spot.", "1", "λ_w", intermediate=True),
            Output("reduction_without_weld", "Reduction factor without the weak spot.", "1", "χ", intermediate=True),
        ),
        formulas=(
            "ω_0 = (ρ·f_u/γ_M2)/(f_o/γ_M1) ≤ 1 (weld, holes), ω_0 = ρ (long weld), 1 (none)",
            "λ_w = λ_r·√ω_0, χ_w from λ_w with the curve of A-2202 or A-3102",
            "ω_x = ω_0/(χ_w + (1 − χ_w)·sin(π·x_s/l_c))",
        ),
        assumptions=(
            "If the soft metal covers only a part of the section, such as one flange, the whole section counts as soft.",
        ),
        limitations=(
            EN_NOTE,
            "Also check the member at its most stressed place without the weak spot.",
            "For a cantilever x_s is measured from the free end, and l_c is its buckling length.",
        ),
        sources=(
            en1999("6.3.3.3 to 6.3.3.5 and figure 6.14", "Factors for local welds, local holes and checked sections."),
        ),
        related=("mechanical/A-1203", "mechanical/A-2203", "mechanical/A-4103"),
        formula=_formula,
    )
)

"""mechanical/A-2203 — flexural buckling resistance of aluminium struts (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    ACROSS,
    CLASS,
    EN_NOTE,
    EPS,
    FLEXURAL,
    GAMMA_1,
    PROOF,
    RHO_O,
    YOUNG,
    across_factor,
    bad,
    choice,
    en1999,
    load,
    need,
    optional,
    passes,
    positive,
    reduction,
    weld_kappa,
)

CALC_ID = "mechanical/A-2203"


def _formula(v, ctx):
    area, counted = v["area"], v["effective_area"] or v["area"]
    if counted > area * (1.0 + EPS):
        raise bad("The effective area is above the gross area.", "Check the two areas.")
    length = v["buckling_length"]
    relative = length / v["radius_of_gyration"] / pi * sqrt(counted / area * v["proof_strength"] / YOUNG)
    curve = FLEXURAL[v["buckling_class"]]
    chi = reduction(relative, *curve)
    soft = v["haz_area"]
    if soft > area * (1.0 + EPS):
        raise bad("The soft area is above the gross area.", "Check haz_area.")
    kappa = 1.0
    if soft > 0.0:
        kappa = weld_kappa(
            v["buckling_class"], relative, soft, area, need(v, "haz_proof_factor", "A member with lengthwise welds")
        )
    squash = counted * v["proof_strength"] / v["gamma_m1"] / 1.0e3
    side = 0.4 if v["connection"] == "one_side" else 1.0
    resistance = side * kappa * chi * squash
    out = {}
    if v["local_weld_factor"] is not None:
        distance = v["weld_distance"]
        if distance is not None and distance > length * (1.0 + EPS):
            raise bad("The weld lies beyond the buckling length.", "Measure weld_distance from the nearest end.")
        local = v["local_weld_factor"]
        chi_weld = reduction(relative * sqrt(local), *curve)
        factor = across_factor(chi_weld, local, distance, length)
        at_weld = side * factor * chi_weld * squash
        out = {"weld_factor": factor, "resistance_at_weld": at_weld}
        resistance = min(resistance, at_weld)
    use = v["force"] / resistance
    passes(ctx, use, "The strut")
    return {
        "utilization": use,
        "resistance": resistance,
        "reduction_factor": chi,
        "relative_slenderness": relative,
        "lengthwise_weld_factor": kappa,
        **out,
        "squash_resistance": squash,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buckling resistance of aluminium struts (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of an aluminium strut to flexural buckling by Eurocode 9, with the loss from welds along or "
            "across the member and from a connection on one side only."
        ),
        keywords=(
            "aluminium column buckling resistance Eurocode 9",
            "aluminum strut EN 1999 Nb,Rd",
            "kappa factor longitudinal weld aluminium column",
            "欧标铝合金 受压构件 屈曲承载力",
            "EN 1999 铝柱 稳定 焊接系数",
        ),
        inputs=(
            load("force", "Design compression force.", "kN", "N_Ed"),
            positive("buckling_length", "Buckling length (A-2202).", "mm", "L_cr"),
            positive("radius_of_gyration", "Radius of gyration of the gross section.", "mm", "i"),
            positive("area", "Gross area.", "mm**2", "A"),
            positive(
                "effective_area",
                "Effective area of a class 4 section, for local buckling only (A-1605).",
                "mm**2",
                "A_eff",
                required=False,
            ),
            CLASS,
            PROOF,
            load(
                "haz_area",
                "Area of the soft zones of welds along the member.",
                "mm**2",
                "A_haz",
                default=0.0,
                default_reason="No welds along the member.",
            ),
            optional(RHO_O),
            *ACROSS,
            choice(
                "connection",
                "one_side for a single-bay strut held by one leg, web or flange, if it buckles out of the plane of the "
                "joined part.",
                "centred",
                "one_side",
                default="centred",
                default_reason="The force acts at the centroid.",
            ),
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Buckling resistance.", "kN", "N_b,Rd"),
            Output("reduction_factor", "Reduction factor for buckling.", "1", "χ"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_r"),
            Output("lengthwise_weld_factor", "Factor for welds along the member.", "1", "κ"),
            Output("weld_factor", "Factor for the weld across the member.", "1", "ω_x"),
            Output("resistance_at_weld", "Buckling resistance at that weld.", "kN", "N_w,Rd"),
            Output("squash_resistance", "Resistance without buckling.", "kN", "N_c", intermediate=True),
        ),
        formulas=(
            "λ_r = L_cr/(i·π)·√(A_eff·f_o/(A·E)), χ as in A-2202, N_c = A_eff·f_o/γ_M1",
            "class A: κ = 1 − (1 − r_A)·10^(−λ_r) − (0.05 + 0.1·r_A)·λ_r^(1.3·(1 − λ_r))",
            "r_A = 1 − A_haz·(1 − ρ_o)/A",
            "class B: κ = 1 + 0.04·(4·λ_r)^(0.5 − λ_r) − 0.22·λ_r^(1.4·(1 − λ_r)), 1 for λ_r ≤ 0.2",
            "weld across: χ_w from λ_r·√ω_0, ω_x = ω_0/(χ_w + (1 − χ_w)·sin(π·x_s/L_cr))",
            "N_b,Rd = k_c·min(κ·χ, ω_x·χ_w)·N_c, k_c = 0.4 (one side), 1 (centred)",
        ),
        assumptions=(
            "E = 70000 MPa.",
            "Without a place for the weld across the member, ω_x = ω_0, on the safe side.",
        ),
        limitations=(
            EN_NOTE,
            "Open sections can twist as they buckle. Check them with A-2204 as well.",
            "The soft zone of a weld across the member must not be longer than the least width of the member. "
            "Otherwise use the factor on the proof strength as ω_0.",
        ),
        sources=(en1999("6.3.1.1 to 6.3.1.5, 6.3.3.3 and table 6.5", "Buckling resistance and factors for welds."),),
        related=("mechanical/A-2202", "mechanical/A-2204", "mechanical/A-2205"),
        formula=_formula,
    )
)

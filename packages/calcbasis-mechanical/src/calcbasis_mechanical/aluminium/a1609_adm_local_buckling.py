"""mechanical/A-1609 — local buckling strength of plate elements (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    CONSTANTS_NOTE,
    ELEMENTS,
    METHOD,
    MODULUS,
    TEMPER,
    available,
    element_stress,
    errata_2015,
    errata_may,
    optional_load,
    round_stress,
)
from ._en1999 import bad, choice, need, passes, positive

CALC_ID = "mechanical/A-1609"
KINDS = (*(kind for kind in ELEMENTS if not kind.startswith("direct")), "round", "round_bending")


def _web_factor(ratio):
    """m of B.5.5.1 for the ratio of the stresses at the two edges, compression positive."""
    if ratio >= 1.0:
        raise bad("Both edges carry the same compression.", "Use the element both_edges.")
    return 1.15 + ratio / 2.0 if ratio > -1.0 else 1.3 / (1.0 - ratio)


def _formula(v, ctx):
    kind, width, thickness = v["element"], v["width"], v["thickness"]
    ratio, web = width / thickness, None
    if kind == "web_bending":
        web = _web_factor(v["edge_ratio"])
    if kind.startswith("round"):
        stress, first, second, branch = round_stress(
            kind, ratio, v["temper"], v["compressive_yield"], v["modulus"], CALC_ID
        )
        slenderness = sqrt(ratio)
    else:
        slenderness = ratio
        if kind == "middle_stiffener":
            why = "An element with a stiffener at its middle"
            area = need(v, "stiffener_area", why)
            inertia = need(v, "stiffener_inertia", why)
            slenderness = (
                4.62
                * ratio
                * sqrt(
                    (1.0 + area / (width * thickness)) / (1.0 + sqrt(1.0 + 10.67 * inertia / (width * thickness**3)))
                )
            )
        stress, first, second, branch = element_stress(
            kind, slenderness, v["temper"], v["compressive_yield"], v["modulus"], web
        )
        if kind == "middle_stiffener":
            part = element_stress("both_edges", ratio, v["temper"], v["compressive_yield"], v["modulus"])[0]
            if part < stress:
                stress = part
                ctx.warn("strip_governs", "The strip between the stiffener and the edge buckles first.")
    out = {
        "available_stress": available(stress, "buckling", v["method"]),
        "nominal_stress": stress,
        "slenderness": slenderness,
        "first_limit": first,
        "second_limit": second,
        "branch": branch,
        "share_of_yield": stress / v["compressive_yield"],
    }
    factor = ELEMENTS[kind][1] if kind in ELEMENTS else None
    if web is not None:
        factor = out["web_factor"] = web
    if factor is not None:
        out["elastic_stress"] = pi**2 * v["modulus"] / (factor * slenderness) ** 2
    if v["stress"] is not None:
        out["utilization"] = v["stress"] / out["available_stress"]
        passes(ctx, out["utilization"], "The plate")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local buckling strength of aluminium plate elements (US manual 2020)",
        version="1.0.0",
        summary=(
            "Strength of a flange, web, stiffened plate or round wall in compression or bending, with the yield, inelastic "
            "and buckled ranges of the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum local buckling strength ADM 2020 B.5.4",
            "aluminum element slenderness b/t limits lambda1 lambda2",
            "6061-T6 flange web allowable compressive stress",
            "铝合金 美标 局部屈曲强度 2020",
            "铝合金 板件 宽厚比 许用应力 美标",
        ),
        inputs=(
            choice(
                "element",
                "Element. In uniform compression: one_edge (flange), one_edge_elastic (flange of a column that buckles about "
                "an axis without symmetry), both_edges (web, wall of a box), middle_stiffener, round (tube). In bending: "
                "web_bending, free_edge_bending (free edge in compression), stiffened_web_bending (stiffener at 0.4 of the "
                "compressed part), round_bending.",
                *KINDS,
            ),
            positive(
                "width",
                "Clear width of the plate, or radius at mid-thickness of a round wall. With a stiffener at the middle: from "
                "the stiffener to the edge.",
                "mm",
                "b",
            ),
            positive("thickness", "Thickness.", "mm", "t"),
            TEMPER,
            COMPRESSIVE_YIELD,
            MODULUS,
            Param(
                "edge_ratio",
                "For web_bending: stress at the other edge over the largest compression, negative for tension.",
                unit="1",
                symbol="ψ",
                hard_min=-10.0,
                hard_max=1.0,
                default=-1.0,
                default_reason="Web of a beam that is bent about its middle.",
            ),
            positive("stiffener_area", "For middle_stiffener: area of the stiffener.", "mm**2", "A_s", required=False),
            positive(
                "stiffener_inertia",
                "For middle_stiffener: second moment of area of the stiffener with half of each strip beside it.",
                "mm**4",
                "I_o",
                required=False,
            ),
            METHOD,
            optional_load("stress", "Largest compression in the plate.", "MPa", "f"),
        ),
        outputs=(
            Output("available_stress", "Stress that may be used.", "MPa", "F_a"),
            Output("nominal_stress", "Nominal strength.", "MPa", "F_c"),
            Output("slenderness", "Slenderness: b/t, for round walls the root of it.", "1", "λ"),
            Output("first_limit", "Slenderness up to which the first range holds.", "1", "λ_1"),
            Output("second_limit", "Slenderness from which the last range holds.", "1", "λ_2"),
            Output("branch", "Range: 1 yielding, 2 inelastic buckling, 3 elastic or after buckling.", "1", "n"),
            Output("elastic_stress", "Elastic buckling stress, for the check with member buckling.", "MPa", "F_e"),
            Output("utilization", "Stress over available stress.", "1", "U"),
            Output("share_of_yield", "Nominal strength over yield strength.", "1", "r", intermediate=True),
            Output("web_factor", "Factor of a web in bending.", "1", "m", intermediate=True),
        ),
        formulas=(
            "λ = b/t; sqrt(b/t) (round); 4.62·(b/t)·sqrt((1 + A_s/(b·t))/(1 + sqrt(1 + 10.67·I_o/(b·t^3)))) (stiffener)",
            "F_c = s·F_cy for λ ≤ λ_1; B − k·D·λ for λ_1 < λ < λ_2",
            "F_c = k_2·sqrt(B·E)/(k·λ) or π²·E/(k·λ)² for λ ≥ λ_2",
            "λ_1 = (B − s·F_cy)/(k·D); λ_2 = k_1·B/(k·D) or C/k",
            "k = 5, 1.6, 1, m, 3.5 or 0.29; s = 1 (compression), 1.5 (bending)",
            "m = 1.15 + ψ/2 for ψ > −1; 1.3/(1 − ψ) for ψ ≤ −1",
            "F_c = π²·E/(16·λ²·(1 + λ/35)²) for λ ≥ λ_2 (round)",
            "F_c = B_tb − D_tb·λ for λ ≤ λ_1 (round, bending)",
            "F_e = π²·E/(k·λ)²",
            "F_a = F_c/1.65 (asd), 0.90·F_c (lrfd)",
            "U = f/F_a, r = F_c/F_cy",
        ),
        assumptions=(
            ADM_NOTE,
            CONSTANTS_NOTE,
            "k_1 = 0.35 and k_2 = 2.27 for aged tempers in compression, otherwise 0.50 and 2.04.",
        ),
        limitations=(
            "Metal without welds. For welds along the plate use A-1206.",
            "Flanges with a lip at the edge are not covered.",
            "The last range counts on strength after buckling, so waves may show. For a smooth look keep below F_e.",
            "The longitudinal stiffener of a web must also be stiff enough.",
        ),
        sources=(
            errata_2015("B.5.4.1, B.5.4.2, B.5.5.2 to B.5.5.4", "Ranges and limits."),
            errata_may("B.5.4.4, B.5.4.5, B.5.5.1, tables 2-23 and 2-24", "Corrected ranges and allowable stresses."),
        ),
        related=("mechanical/A-1606", "mechanical/A-1610", "mechanical/A-2302", "mechanical/A-3205"),
        formula=_formula,
    )
)

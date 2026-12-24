"""mechanical/A-2405 — welded struts (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, load, need, positive
from ._is8147 import IS_NOTE, PROOF_C, ULT, WELDED, buckling, compare, haz_curve, is8147, no_buckling

CALC_ID = "mechanical/A-2405"


def _formula(v, ctx):
    slenderness = v["effective_length"] / v["radius_of_gyration"]
    plain, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"])
    welded = v["welded_stress"]
    if welded > no_buckling(v["proof_compression"], v["ultimate_strength"]) * (1.0 + EPS):
        raise bad("The permissible stress near welds is above that of the parent metal.", "Check welded_stress.")
    soft = min(plain, haz_curve(slenderness, welded))
    out = {"slenderness": slenderness, "plain_stress": plain, "softened_stress": soft, "buckling_limit": limit}
    if v["condition"] == "annealed" or v["welds"] == "near_ends":
        stress = plain
        if v["condition"] != "annealed":
            ctx.warn("free_ends", "The effective length must treat the welded ends as free to turn.")
    elif v["welds"] == "symmetric_lengthwise":
        share = need(v, "haz_area", "A strut with lengthwise welds") / v["area"]
        if share > 1.0 + EPS:
            raise bad("The softened area is larger than the whole section.", "Check haz_area and area.")
        out["haz_share"] = share
        stress = plain - share * (plain - soft)
    else:
        stress = soft
    out["allowable_stress"] = stress
    out["permissible_load"] = stress * v["area"] / 1.0e3
    compare(ctx, out, v["force"], out["permissible_load"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Welded aluminium struts, permissible load (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible stress and load of aluminium struts with lengthwise or crosswise welds that soften "
            "the metal, by the simple rules of IS 8147."
        ),
        keywords=(
            "IS 8147 welded strut permissible stress",
            "welded aluminium column heat affected zone buckling",
            "aluminium strut transverse weld reduction",
            "铝合金 印标 焊接压杆",
            "铝合金 IS 8147 纵向焊缝 横向焊缝 压杆",
        ),
        inputs=(
            choice(
                "welds",
                (
                    "symmetric_lengthwise (soft zones symmetric about both main axes), other_lengthwise (over a "
                    "tenth of the length or more), crosswise (butt welds or attachments), near_ends (all welds "
                    "within a tenth of the length from the ends)."
                ),
                "symmetric_lengthwise",
                "other_lengthwise",
                "crosswise",
                "near_ends",
            ),
            positive("effective_length", "Effective length; with near_ends take the ends as free to turn.", "mm", "l"),
            positive("radius_of_gyration", "Radius of gyration for this axis.", "mm", "r"),
            positive("area", "Gross area of the section.", "mm**2", "A"),
            PROOF_C,
            ULT,
            WELDED,
            load(
                "haz_area",
                "Softened area in the section, for symmetric_lengthwise (A-1207).",
                "mm**2",
                "A_h",
                required=False,
            ),
            choice(
                "condition",
                "hardened for heat-treated or work-hardened alloys, annealed for the O and M conditions.",
                "hardened",
                "annealed",
                default="hardened",
                default_reason="The common structural alloys are heat-treated.",
            ),
            load("force", "Compressive force.", "kN", "P", required=False),
        ),
        outputs=(
            Output("permissible_load", "Permissible load.", "kN", "P_c"),
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("plain_stress", "Permissible stress without welds.", "MPa", "p_c"),
            Output("softened_stress", "Permissible stress if all metal were softened.", "MPa", "p_wc"),
            Output("haz_share", "Softened share of the section.", "1", "n"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("utilization", "Force over permissible load; at most 1.", "1", "U"),
        ),
        formulas=(
            "λ = l/r, p_c from the curve of A-2401",
            "p_wc = p_wt for λ ≤ 8, then a straight line to p_wt/3 at λ_w = √(3.4·10⁵/(p_wt/3))",
            "λ ≥ λ_w: p_wc = 3.4·10⁵/λ²",
            "symmetric lengthwise welds: p = p_c − n·(p_c − p_wc), n = A_h/A",
            "other lengthwise and crosswise welds: p = p_wc",
            "welds near the ends, or O and M conditions: p = p_c",
            "P_c = p·A, U = P/P_c",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            "The rules are approximate; tests or research results can give more.",
            "p_wc is never taken above p_c.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.2.8", "Welded struts."),),
        related=(
            "mechanical/A-2401",
            "mechanical/A-1207",
            "mechanical/A-2305",
        ),
        formula=_formula,
    )
)

"""mechanical/A-2401 — axially loaded struts (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, positive
from ._is8147 import IS_NOTE, PROOF_C, ULT, buckling, compare, is8147

CALC_ID = "mechanical/A-2401"


def _formula(v, ctx):
    column = v["effective_length"] / v["radius_of_gyration"]
    kinds = {"column": column, "torsional": v["torsional_slenderness"] or 0.0, "local": v["local_slenderness"] or 0.0}
    slenderness = max(kinds.values())
    stress, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"])
    out = {
        "column_slenderness": column,
        "slenderness": slenderness,
        "allowable_stress": stress,
        "buckling_limit": limit,
    }
    out["column_stress"] = buckling(column, v["proof_compression"], v["ultimate_strength"])[0]
    largest = 120.0 if v["side_loads"] == "yes" else 180.0
    if column > largest * (1.0 + EPS):
        ctx.warn("too_slender", f"The slenderness is above the limit of {largest:.0f} for this member.")
    out["permissible_load"] = stress * v["area"] / 1.0e3
    compare(ctx, out, v["force"], out["permissible_load"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium struts in axial compression, permissible load (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible stress and load of an aluminium strut from its slenderness for column, torsional "
            "and local buckling, by the curves of IS 8147."
        ),
        keywords=(
            "IS 8147 strut permissible compressive stress",
            "aluminium column buckling permissible stress curve",
            "aluminium strut slenderness l/r working stress",
            "铝合金 印标 轴心压杆 许用应力",
            "铝合金 IS 8147 压杆 长细比",
        ),
        inputs=(
            positive("effective_length", "Effective length for the axis that governs (A-2402).", "mm", "l"),
            positive("radius_of_gyration", "Radius of gyration for this axis.", "mm", "r"),
            positive("area", "Gross area of the section.", "mm**2", "A"),
            PROOF_C,
            ULT,
            positive(
                "torsional_slenderness",
                "Slenderness for torsional buckling from A-2403, for thin open sections.",
                "1",
                "λ_t",
                required=False,
            ),
            positive("local_slenderness", "Local slenderness from A-1611, for thin parts.", "1", "λ_l", required=False),
            choice(
                "side_loads",
                "yes if shock, vibration or side loads can occur; the slenderness limit is then lower.",
                "no",
                "yes",
                default="no",
                default_reason="Common struts in buildings.",
            ),
            load("force", "Compressive force.", "kN", "P", required=False),
        ),
        outputs=(
            Output("permissible_load", "Permissible load.", "kN", "P_c"),
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("slenderness", "Governing slenderness.", "1", "λ"),
            Output("column_slenderness", "Slenderness for column buckling.", "1", "λ_c"),
            Output("column_stress", "Permissible stress for column buckling alone.", "MPa", "p_1"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("utilization", "Force over permissible load; at most 1.", "1", "U"),
        ),
        formulas=(
            "λ_c = l/r, λ = max(λ_c, λ_t, λ_l)",
            "λ ≤ 8: p = 0.44·f_2c + 0.09·f_u",
            "8 < λ < λ_s: straight line to p_s = 0.44·f_2c − 0.02·f_u − 15 at λ_s",
            "λ ≥ λ_s: p = 3.4·10⁵/λ²",
            "P_c = p·A, U = P/P_c",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            ("The load acts through the centroid; the member has no welds, or is of an alloy in the O or M condition."),
        ),
        limitations=(
            IS_NOTE,
            "The curves do not apply to extruded round tubes and hollow sections thicker than 75 mm.",
            "Struts connected by one leg: see A-2404. Welded struts: see A-2405.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.2.2, 8.2.3, figure 1 and appendix F", "Axially loaded struts."),),
        related=(
            "mechanical/A-2402",
            "mechanical/A-2403",
            "mechanical/A-2404",
            "mechanical/A-2405",
            "mechanical/A-2301",
        ),
        formula=_formula,
    )
)

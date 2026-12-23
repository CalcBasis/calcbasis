"""mechanical/A-2404 — struts connected by one leg and double struts (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, need, positive
from ._is8147 import IS_NOTE, PROOF_C, ULT, buckling, compare, is8147

CALC_ID = "mechanical/A-2404"


def _formula(v, ctx):
    slenderness = v["effective_length"] / v["radius_of_gyration"]
    stress, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"])
    out = {"slenderness": slenderness, "buckling_limit": limit, "axial_stress": stress}
    if v["arrangement"] == "single":
        stress *= 0.4
    else:
        gap, radius = need(v, "connection_spacing", "A double strut"), need(v, "component_radius", "A double strut")
        part = gap / radius
        largest = 0.7 * slenderness
        stress = min(stress, buckling(part, v["proof_compression"], v["ultimate_strength"])[0])
        out |= {"component_slenderness": part, "largest_spacing": largest * radius}
        if part > largest * (1.0 + EPS):
            ctx.warn("spacing", "The connections between the two parts are too far apart.")
        if gap > v["effective_length"] / 3.0 * (1.0 + EPS):
            ctx.warn("connections", "At least two connections between the ends, at equal distances, are needed.")
    if v["torsional_slenderness"] is not None:
        twist = buckling(v["torsional_slenderness"], v["proof_compression"], v["ultimate_strength"])[0]
        out["torsional_stress"] = twist
        stress = min(stress, twist)
    out["allowable_stress"] = stress
    out["permissible_load"] = stress * v["area"] / 1.0e3
    compare(ctx, out, v["force"], out["permissible_load"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium struts connected by one leg, and double struts (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible load of a single aluminium angle, channel or tee connected on one side of a "
            "gusset, and of two parts back to back with their connection spacing, by IS 8147."
        ),
        keywords=(
            "IS 8147 single angle strut 0.4 pc",
            "aluminium double angle strut back to back spacing",
            "eccentrically loaded aluminium angle strut",
            "铝合金 印标 单角 偏心压杆",
            "铝合金 IS 8147 背靠背 双肢压杆",
        ),
        inputs=(
            choice(
                "arrangement",
                (
                    "single for one angle, web-connected channel or tee on one side of the gusset; double for two "
                    "of them on both sides."
                ),
                "single",
                "double",
            ),
            positive(
                "effective_length",
                "Length of the strut: for single the actual length L, for double the effective length.",
                "mm",
                "L",
            ),
            positive(
                "radius_of_gyration",
                (
                    "Radius of gyration: for single about the axis parallel to the gusset, for double the one that "
                    "gives the largest slenderness."
                ),
                "mm",
                "r",
            ),
            positive("area", "Gross area of the strut, all parts.", "mm**2", "A"),
            PROOF_C,
            ULT,
            positive("connection_spacing", "Distance between connections of the two parts.", "mm", "s", required=False),
            positive("component_radius", "Least radius of gyration of one part.", "mm", "r_1", required=False),
            positive(
                "torsional_slenderness", "Slenderness for torsional buckling from A-2403.", "1", "λ_t", required=False
            ),
            load("force", "Compressive force.", "kN", "P", required=False),
        ),
        outputs=(
            Output("permissible_load", "Permissible load.", "kN", "P_c"),
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("slenderness", "Slenderness of the strut.", "1", "λ"),
            Output("axial_stress", "Permissible stress at this slenderness for an axial load.", "MPa", "p_c"),
            Output("torsional_stress", "Permissible stress for torsional buckling.", "MPa", "p_t"),
            Output("component_slenderness", "Slenderness of one part between connections.", "1", "λ_1"),
            Output("largest_spacing", "Largest spacing of the connections.", "mm", "s_max"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
            Output("utilization", "Force over permissible load; at most 1.", "1", "U"),
        ),
        formulas=(
            "λ = L/r, p_c from the curve of A-2401",
            "single: p = min(0.4·p_c, p_t)",
            "double: λ_1 = s/r_1 ≤ 0.7·λ, s_max = 0.7·λ·r_1",
            "double: p = min(p_c, p_c at λ_1, p_t)",
            "P_c = p·A, U = P/P_c",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "A single strut has one bay. For torsional buckling its eccentricity may be ignored.",
        ),
        limitations=(
            IS_NOTE,
            (
                "Double struts need at least two connections between the ends, with two fasteners each if the "
                "legs are 100 mm wide or more."
            ),
            "Other eccentric struts: see A-4301.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.2.4", "Eccentrically loaded struts."),),
        related=(
            "mechanical/A-2401",
            "mechanical/A-2403",
            "mechanical/A-2004",
            "mechanical/A-2504",
        ),
        formula=_formula,
    )
)

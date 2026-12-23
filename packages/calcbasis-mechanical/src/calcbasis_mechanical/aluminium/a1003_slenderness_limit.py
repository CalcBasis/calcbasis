"""mechanical/A-1003 — largest slenderness of aluminium members (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, choice, gb50429, passes, positive

CALC_ID = "mechanical/A-1003"
LIMIT = {
    "column_or_truss_compression": 150.0,
    "truss_web_half_loaded": 200.0,
    "bracing_compression": 200.0,
    "long_truss_chord_compression": 100.0,
    "long_truss_web_compression": 150.0,
    "space_frame_compression": 150.0,
    "truss_tension": 350.0,
    "bracing_tension": 400.0,
    "tension_with_reversal": 250.0,
    "long_truss_tension": 300.0,
    "space_frame_tension": 350.0,
    "space_frame_tension_at_support": 300.0,
    "single_layer_shell_tension": 300.0,
}


def _formula(v, ctx):
    limit = LIMIT[v["member"]]
    length, radius = v["effective_length"] * 1.0e3, v["radius_of_gyration"]
    slenderness = length / radius
    passes(ctx, slenderness / limit, "The slenderness")
    return {
        "utilization": slenderness / limit,
        "slenderness": slenderness,
        "allowable_slenderness": limit,
        "smallest_radius": length / limit,
        "longest_length": limit * radius / 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Largest slenderness of aluminium members (GB 50429)",
        version="1.0.0",
        summary=(
            "Slenderness of an aluminium member against the allowable value of GB 50429-2007 for columns, truss "
            "members, bracing, space frames and single-layer shells, in compression or tension."
        ),
        keywords=(
            "aluminium slenderness limit",
            "aluminum member maximum slenderness ratio",
            "space frame member slenderness aluminium",
            "铝合金 容许长细比",
            "铝合金网架杆件 长细比",
            "铝合金受压构件 长细比限值",
        ),
        inputs=(
            choice("member", "Kind of member and force. A long truss spans 60 m or more.", *LIMIT),
            positive("effective_length", "Buckling length of the member.", "m", "l_0"),
            positive("radius_of_gyration", "Radius of gyration about the same axis.", "mm", "i"),
        ),
        outputs=(
            Output("utilization", "Slenderness over the allowable value.", "1", "U"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("allowable_slenderness", "Allowable slenderness.", "1", "λ_lim"),
            Output("smallest_radius", "Smallest radius of gyration for this length.", "mm", "i_min"),
            Output("longest_length", "Longest buckling length for this section.", "m", "l_max"),
        ),
        formulas=("λ = l_0/i, U = λ/λ_lim", "i_min = l_0/λ_lim, l_max = λ_lim·i"),
        assumptions=(
            "Static loads.",
            "truss_web_half_loaded is a truss web member that carries at most half of its resistance.",
        ),
        limitations=(
            GB_NOTE,
            "Tie rods that are tightened are free from the limit for tension members.",
            "A single angle uses its smallest radius of gyration. Crossed angles that are joined at the crossing may "
            "use the radius parallel to a leg for buckling out of the plane.",
            "The limit does not replace the check of the buckling strength.",
        ),
        sources=(gb50429("4.5.4 to 4.5.6, tables 4.5.4 to 4.5.6-2", "Allowable slenderness and notes."),),
        related=("mechanical/A-2101", "mechanical/A-2102"),
        formula=_formula,
    )
)

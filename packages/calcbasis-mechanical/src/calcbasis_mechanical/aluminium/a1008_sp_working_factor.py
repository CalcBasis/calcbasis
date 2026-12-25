"""mechanical/A-1008 — working condition factor and slenderness limit of SP 128.13330."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, passes, positive
from ._sp128 import SP_NOTE, sp128

CALC_ID = "mechanical/A-1008"
LIMITS = {  # tables 33 (as amended in 2024) and 34
    "truss_chord": 100.0,
    "truss_web": 120.0,
    "main_column": 100.0,
    "secondary_column": 120.0,
    "bracing": 150.0,
    "cladding": 100.0,
    "cladding_one_sided": 70.0,
    "tension": 300.0,
}
FACTORS = {  # table 6
    "other": 1.0,
    "tank": 0.80,
    "column_permanent_load": 0.90,
    "flat_truss_web": 0.75,
    "single_angle_wide_leg": 0.75,
    "single_angle_one_bolt": 0.60,
    "single_angle_narrow_leg": 0.60,
}
COMPRESSED = (
    "column_permanent_load",
    "flat_truss_web",
    "single_angle_wide_leg",
    "single_angle_one_bolt",
    "single_angle_narrow_leg",
)
STOCKY = 50.0
UNSYMMETRIC = 0.7


def _formula(v, ctx):
    if v["member"] == "tension" and v["working_case"] in COMPRESSED:
        raise bad("This working case is for members in compression.", "Use other for a member in tension.")
    slenderness = v["effective_length"] / v["radius_of_gyration"]
    limit = LIMITS[v["member"]]
    if v["section_symmetry"] == "unsymmetrical" and v["member"] != "tension":
        limit *= UNSYMMETRIC
    factor = FACTORS[v["working_case"]]
    if v["working_case"] == "flat_truss_web" and slenderness <= STOCKY * (1.0 + EPS):
        factor = 0.90
    use = slenderness / limit
    passes(ctx, use, "The slenderness")
    return {
        "working_factor": factor,
        "slenderness": slenderness,
        "slenderness_limit": limit,
        "utilization": use,
        "least_radius": v["effective_length"] / limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Working condition factor and slenderness limit of aluminium members (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Working condition factor γ_c and the largest slenderness that SP 128.13330.2016 allows for a member, with the "
            "check of the slenderness."
        ),
        keywords=(
            "SP 128.13330 working condition factor aluminium",
            "SP 128 limiting slenderness aluminium table 33",
            "Russian aluminium code slenderness limit",
            "коэффициент условий работы алюминий СП 128",
            "предельная гибкость алюминиевые конструкции",
            "俄标 铝合金 工作条件系数",
            "俄罗斯规范 铝结构 极限长细比",
        ),
        inputs=(
            choice(
                "member",
                "Member: truss_chord (also end posts and end diagonals that carry a support reaction), truss_web, main_column, "
                "secondary_column (also lattice of columns), bracing (also other unloaded members), cladding, "
                "cladding_one_sided (end and corner mullions) or tension.",
                *LIMITS,
            ),
            positive("effective_length", "Effective length for the checked direction.", "mm", "l_ef"),
            positive("radius_of_gyration", "Radius of gyration for the same direction.", "mm", "i"),
            choice(
                "section_symmetry",
                "Whether the section is symmetrical about the line of the load.",
                "symmetrical",
                "unsymmetrical",
                default="symmetrical",
                default_reason="The limits of the table are for such sections.",
            ),
            choice(
                "working_case",
                "Row of table 6: tank (shells and bottoms), column_permanent_load (columns of buildings with at least 80 % "
                "permanent load), flat_truss_web (compressed web members of plane trusses), single_angle_wide_leg (space "
                "lattice, angle fixed by one leg, the wider one, with welds or two bolts), single_angle_one_bolt (the same "
                "with one bolt), single_angle_narrow_leg (compressed angle fixed by one leg, the narrower one if they "
                "differ) or other.",
                *FACTORS,
                default="other",
                default_reason="Members that the table does not name.",
            ),
        ),
        outputs=(
            Output("working_factor", "Working condition factor.", "1", "γ_c"),
            Output("slenderness", "Slenderness of the member.", "1", "λ"),
            Output("slenderness_limit", "Largest slenderness allowed.", "1", "λ_u"),
            Output("utilization", "Slenderness over the limit.", "1", "U"),
            Output("least_radius", "Least radius of gyration for this length.", "mm", "i_min", intermediate=True),
        ),
        formulas=(
            "λ = l_ef/i",
            "λ_u = 100, 120, 150, 70 or 300 by the member; 0.7·λ_u for unsymmetrical sections in compression",
            "γ_c = 0.60 to 1.0 by the working case; flat_truss_web: 0.90 for λ ≤ 50, 0.75 above",
            "i_min = l_ef/λ_u",
            "U = λ/λ_u",
        ),
        assumptions=(SP_NOTE, "The limits in compression are those of the amended table 33."),
        limitations=(
            "The slenderness of tension members is checked in the vertical plane only.",
            "The factors for single angles do not apply to the connections at the nodes, nor to space lattices with "
            "triangular lacing and struts.",
            "The temperature factor and the reduction for long loading in hot conditions are separate.",
        ),
        sources=(sp128("4.3, table 6; 8.4, tables 33 and 34", "Working condition factors and slenderness limits."),),
        related=("mechanical/A-2005", "mechanical/A-2505", "mechanical/A-1003"),
        formula=_formula,
    )
)

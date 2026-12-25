"""mechanical/A-2505 — built-up aluminium columns to SP 128.13330."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import bad, choice, load, need, outside, passes, positive
from ._sp128 import SP_NOTE, SP_YOUNG, STRENGTH, relative, sp128

CALC_ID = "mechanical/A-2505"
BATTEN_LIMIT = 1.4
LACING_LIMIT = 2.7
SHARE = {"two_branches": 0.5, "four_angles": 0.5, "three_sided": 0.8}


def _formula(v, ctx):
    whole, branch = v["slenderness"], v["branch_slenderness"]
    spacing, panel, kind = v["branch_spacing"], v["panel_length"], v["section_type"]
    factor = relative(v["design_strength"])
    battens = v["connection"] == "battens"
    if battens:
        stiffness = (
            need(v, "branch_inertia", "A battened column")
            * spacing
            / (need(v, "batten_inertia", "A battened column") * panel)
        )
        planes = 2.0 if kind == "four_angles" else 1.0
        extra = 0.82 * planes * (1.0 + stiffness) * branch**2
    else:
        diagonal = need(v, "diagonal_length", "A laced column")
        if diagonal <= spacing:
            raise bad("The diagonal is not longer than the distance between the branches.", "Check the two lengths.")
        alpha = 10.0 * diagonal**3 / (spacing**2 * panel)
        weight = {"two_branches": 1.0, "four_angles": 2.0, "three_sided": 0.67}[kind]
        extra = weight * alpha * need(v, "area", "A laced column") / need(v, "diagonal_area", "A laced column")
    effective = sqrt(whole**2 + extra)
    limit = BATTEN_LIMIT if battens else min(LACING_LIMIT, effective * factor)
    out = {
        "effective_slenderness": effective,
        "relative_slenderness": effective * factor,
        "branch_relative": branch * factor,
        "branch_limit": limit,
        "branch_utilization": branch * factor / limit,
    }
    out["stiffness_ratio" if battens else "lacing_factor"] = stiffness if battens else alpha
    passes(ctx, out["branch_utilization"], "The single branch between its connections")
    if v["force"] is not None:
        ratio = SP_YOUNG / v["design_strength"]
        if ratio >= 4000.0:
            raise outside(CALC_ID, "the design strength is too low for formula (12).", "Check the design strength.")
        shear = 4.2e-6 * (4000.0 - ratio) * v["force"] / need(v, "buckling_factor", "The shear force of the lacing")
        part = shear * SHARE[kind]
        out["fictitious_shear"], out["plane_shear"] = shear, part
        if battens:
            out["batten_force"] = part * panel / spacing
            out["batten_moment"] = part * panel / 2.0e3
        else:
            out["diagonal_force"] = (0.5 if v["lacing"] == "crossed" else 1.0) * part * diagonal / spacing
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Built-up aluminium column with battens or lacing (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Effective slenderness of an aluminium column of two, three or four branches by SP 128.13330.2016, the limit for "
            "a single branch, and the forces in the battens or diagonals."
        ),
        keywords=(
            "SP 128.13330 built-up aluminium column battens lacing",
            "effective slenderness latticed aluminium column Russian code",
            "приведенная гибкость сквозного стержня алюминий СП 128",
            "планки решетка условная поперечная сила алюминий",
            "俄标 铝合金 格构柱 换算长细比",
            "俄罗斯规范 铝结构 缀板 缀条 剪力",
        ),
        inputs=(
            choice(
                "section_type",
                "Section: two_branches (type 1), four_angles (type 2, the same battens or lacing on all four sides) or "
                "three_sided (type 3, equal sides).",
                "two_branches",
                "four_angles",
                "three_sided",
            ),
            choice("connection", "What joins the branches.", "battens", "lacing"),
            positive(
                "slenderness",
                "Slenderness of the whole column as if solid: about the free axis for two branches, the larger one for the "
                "other types.",
                "1",
                "λ",
            ),
            positive(
                "branch_slenderness",
                "Slenderness of one branch between the inner edges of the battens, or between the nodes of the lacing.",
                "1",
                "λ_b",
            ),
            positive("branch_spacing", "Distance between the axes of the branches.", "mm", "b"),
            positive(
                "panel_length", "Distance between battens, centre to centre, or length of a lacing panel.", "mm", "l_b"
            ),
            STRENGTH,
            positive(
                "branch_inertia",
                "With battens: second moment of area of one branch about its own axis.",
                "mm**4",
                "I_b",
                required=False,
            ),
            positive(
                "batten_inertia", "Second moment of area of one batten in its plane.", "mm**4", "I_s", required=False
            ),
            positive("area", "With lacing: area of the whole section.", "mm**2", "A", required=False),
            positive(
                "diagonal_area",
                "With lacing: area of the diagonals cut in the planes across the axis (crossed lacing: both diagonals of a "
                "plane). For a three-sided column the area in one face.",
                "mm**2",
                "A_d",
                required=False,
            ),
            choice(
                "lacing",
                "Lacing: triangular or crossed.",
                "triangular",
                "crossed",
                default="triangular",
                default_reason="The usual single lacing.",
            ),
            positive(
                "diagonal_length",
                "With lacing: length of one diagonal from branch axis to branch axis.",
                "mm",
                "d",
                required=False,
            ),
            load("force", "Design compression, for the forces in battens or diagonals.", "kN", "N", required=False),
            positive(
                "buckling_factor",
                "Buckling factor φ of the column in the plane of the battens or lacing, for the effective slenderness (A-2406).",
                "1",
                "φ",
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("effective_slenderness", "Effective slenderness for the check of the whole column.", "1", "λ_ef"),
            Output("relative_slenderness", "The same as relative slenderness.", "1", "λ_r"),
            Output("branch_relative", "Relative slenderness of one branch.", "1", "λ_rb"),
            Output("branch_limit", "Largest value for the branch.", "1", "λ_u"),
            Output("branch_utilization", "Branch slenderness over its limit.", "1", "U_b"),
            Output("stiffness_ratio", "Stiffness of the branch over that of the batten.", "1", "n", intermediate=True),
            Output("lacing_factor", "Factor for the give of the lacing.", "1", "α", intermediate=True),
            Output("fictitious_shear", "Shear force for the battens or lacing.", "kN", "Q_f"),
            Output("plane_shear", "Its share in one plane.", "kN", "Q_s"),
            Output("batten_force", "Shear force in one batten.", "kN", "F_s"),
            Output("batten_moment", "Moment at the end of one batten.", "kN*m", "M_s"),
            Output("diagonal_force", "Force in one diagonal.", "kN", "N_d"),
        ),
        formulas=(
            "n = I_b·b/(I_s·l_b)",
            "α = 10·d³/(b²·l_b)",
            "λ_ef = sqrt(λ² + 0.82·k·(1 + n)·λ_b²), k = 2 for four angles, otherwise 1 (battens)",
            "λ_ef = sqrt(λ² + k·α·A/A_d), k = 1, 2 or 0.67 for two, four or three branches (lacing)",
            "λ_r = λ_ef·sqrt(R/E), λ_rb = λ_b·sqrt(R/E), E = 70 000 N/mm²",
            "λ_u = 1.4 (battens), min(2.7, λ_r) (lacing); U_b = λ_rb/λ_u",
            "Q_f = 4.2·10⁻⁶·(4000 − E/R)·N/φ",
            "Q_s = 0.5·Q_f, 0.8·Q_f for three sides",
            "F_s = Q_s·l_b/b, M_s = Q_s·l_b/2",
            "N_d = Q_s·d/b (triangular), 0.5·Q_s·d/b (crossed)",
        ),
        assumptions=(
            SP_NOTE,
            "At least six panels over the length of the column.",
            "Four angles: a square column with the same members on all sides.",
        ),
        limitations=(
            "It gives no strength of the column. Take φ for the effective slenderness from A-2406 and check N/(φ·A·R·γ_c).",
            "In crossed lacing with struts the shortening of the branches adds force to the diagonals. That part is not included.",
            "Bending of the column is not covered.",
        ),
        sources=(sp128("7.2.2 to 7.2.9, table 14, formulas (6) to (15)", "Columns of several branches."),),
        related=("mechanical/A-2406", "mechanical/A-1008", "mechanical/A-2502"),
        formula=_formula,
    )
)

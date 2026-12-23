"""mechanical/K-4305 — bracket forces of a wall jib crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4305"


def _formula(v, ctx):
    spacing = v["bracket_spacing"]
    load = v["load_mass"] * GRAVITY * v["dynamic_factor"]
    hoist, jib = v["hoist_mass"] * GRAVITY, v["jib_mass"] * GRAVITY
    centre = v["jib_centre"] if v["jib_centre"] is not None else v["reach"] / 2.0
    vertical = load + hoist + jib
    moment = (load + hoist) * v["reach"] + jib * centre
    couple = moment / spacing
    side = v["side_force"]
    side_top = side * v["side_height"] / spacing
    result = {
        "bracket_force": couple,
        "vertical_force": vertical,
        "moment": moment,
        "top_side_force": side_top,
        "bottom_resultant": (couple**2 + vertical**2) ** 0.5,
    }
    if v["column_height"] is not None:
        total, low = v["column_height"], v["lower_bracket"]
        if low is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: column_height needs lower_bracket.",
                hint="Enter the height of the lower bracket above the foot of the column.",
            )
        if low + spacing > total * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the upper bracket lies above the top of the column.",
                hint="Check column_height, lower_bracket and bracket_spacing.",
            )
        whole = moment + vertical * v["column_offset"]
        ends = whole / total
        below = ends * low
        above = ends * (total - low - spacing)
        result |= {
            "column_moment": max(below, abs(below - vertical * v["column_offset"]), above),
            "column_reaction": ends,
        }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wall jib crane: bracket forces and column moment",
        version="1.0.0",
        summary="Horizontal and vertical forces that a wall-mounted jib crane puts on its two brackets, and the bending moment that it adds in the building column behind it.",
        keywords=(
            "wall jib crane reaction",
            "wall mounted jib crane bracket force",
            "jib crane force on building column",
            "jib crane top bracket pull",
            "壁式 悬臂吊 支座反力",
            "墙壁吊 柱 附加弯矩",
            "悬臂起重机 上下支座",
        ),
        inputs=(
            positive("reach", "From the pivot line to the load at the end of the jib.", "m", "R"),
            positive("bracket_spacing", "Height between the upper and the lower bracket.", "m", "h"),
            positive("load_mass", "Rated load.", "t", "m_Q"),
            Param(
                "dynamic_factor",
                "Factor for hoisting on the load.",
                unit="1",
                symbol="φ",
                default=1.0,
                default_reason="static load",
                hard_min=1.0,
                hard_max=3.0,
            ),
            optional_zero("hoist_mass", "Mass of hoist and trolley.", "t", "m_h", "not counted"),
            positive("jib_mass", "Mass of the jib.", "t", "m_j"),
            positive(
                "jib_centre",
                "Centre of the jib mass from the pivot line.",
                "m",
                "r_j",
                required=False,
                default_reason="half of the reach",
            ),
            optional_zero("side_force", "Horizontal force at the end of the jib, along it.", "kN", "F_h", "none"),
            optional_zero(
                "side_height", "Height of this force above the lower bracket.", "m", "h_F", "at the lower bracket"
            ),
            positive(
                "column_height", "Column between its hinged ends, for the column moment.", "m", "H_c", required=False
            ),
            positive("lower_bracket", "Lower bracket above the foot of the column.", "m", "z", required=False),
            optional_zero(
                "column_offset",
                "From the centre line of the column to the pivot line.",
                "m",
                "e",
                "on the centre line",
            ),
        ),
        outputs=(
            Output("bracket_force", "Horizontal force on each bracket: pull at the top, push below.", "kN", "H"),
            Output("vertical_force", "Vertical force on the bracket that carries the weight.", "kN", "V"),
            Output("moment", "Moment about the pivot line.", "kN*m", "M"),
            Output("top_side_force", "Part of the horizontal force that the upper bracket carries.", "kN", "H_t"),
            Output("bottom_resultant", "Force on the lower bracket if it carries the weight.", "kN", "R_b"),
            Output("column_moment", "Largest moment in the column.", "kN*m", "M_c"),
            Output("column_reaction", "Horizontal force at both ends of the column.", "kN", "H_e"),
        ),
        formulas=(
            "V = (φ·m_Q + m_h + m_j)·g",
            "M = (φ·m_Q + m_h)·g·R + m_j·g·r_j",
            "H = M/h, H_t = F_h·h_F/h, R_b = √(H² + V²)",
            "H_e = (M + V·e)/H_c",
            "M_c = max(H_e·z, |H_e·z − V·e|, H_e·(H_c − z − h))",
        ),
        assumptions=(
            "The brackets are hinges. One of them carries the whole weight, here the lower one.",
            "The column is hinged at both ends and the jib points straight away from it.",
        ),
        limitations=(
            "With the jib along the wall the same moment pulls the brackets sideways. The column then bends about its other axis.",
            "Add the axial force and the moments that the building already gives.",
            "Bolts, bracket plates and local bending of the column flange are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9101", "mechanical/B-35"),
        formula=_formula,
    )
)

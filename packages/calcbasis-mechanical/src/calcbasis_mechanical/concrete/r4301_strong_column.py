"""mechanical/R-4301 — Design moments of frame columns in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    GRADES,
    SCOPE,
    gb50010,
    gb50011,
)
from ._column import (
    CORNER,
    INTENSITY,
    REAL,
    SYSTEM,
    strict_frame,
)

CALC_ID = "mechanical/R-4301"
JOINT = {"frame": {"two": 1.5, "three": 1.3, "four": 1.2}, "other": {"one": 1.4, "two": 1.2, "three": 1.1, "four": 1.1}}
FOOT = {"one": 1.7, "two": 1.5, "three": 1.3, "four": 1.2}


def _formula(v, ctx):
    grade = v["seismic_grade"]
    corner = 1.1 if v["corner"] == "yes" else 1.0
    upper, lower = v["upper_moment"], v["lower_moment"]
    if v["place"] == "foot":
        if lower is not None or v["beam_moments"] is not None or v["real_beam_moments"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at the foot only upper_moment counts.",
                hint="It is the moment of the column just above the footing.",
            )
        factor = FOOT[grade] if v["system"] == "frame" else 1.0
        if v["system"] != "frame":
            ctx.warn("no_factor_at_foot", "The code raises the moment at the foot only in structures of frames alone.")
        return {"upper_design": factor * corner * upper, "factor": factor, "corner_factor": corner}
    if lower is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a joint needs lower_moment, the moment of the column below it.",
            hint="For the foot of the column set place to foot.",
        )
    total = upper + lower
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both column moments are zero.",
            hint="Take them from the analysis with the earthquake.",
        )
    strict = strict_frame(v)
    if v["light_or_top"] == "yes":
        factor, needed = 1.0, total
    else:
        name = "real_beam_moments" if strict else "beam_moments"
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this case needs {name}.",
                hint=REAL
                if strict
                else "Sum of the design moments of the beams left and right of the joint, turning the same way.",
            )
        factor = 1.2 if strict else JOINT[v["system"]][grade]
        needed = factor * v[name]
        if total > needed:
            ctx.warn("analysis_governs", "The moments of the analysis are larger than this rule and are kept.")
            needed = total
    return {
        "upper_design": corner * needed * upper / total,
        "lower_design": corner * needed * lower / total,
        "joint_sum": needed,
        "factor": factor,
        "corner_factor": corner,
        "raise_factor": corner * needed / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design moments of frame columns in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Moments at the ends of concrete frame columns that keep the column stronger than the beams at a joint, and the raised moment at the foot of the ground storey, to GB/T 50010, 11.4.1, 11.4.2 and 11.4.5.",
        keywords=(
            "strong column weak beam",
            "capacity design",
            "column moment",
            "joint",
            "强柱弱梁",
            "柱端弯矩增大系数",
            "底层柱",
            "角柱",
            "框架节点",
            "抗震等级",
            "GB 50010",
            "GB 50011",
        ),
        inputs=(
            GRADES,
            SYSTEM,
            INTENSITY,
            Param(
                "place",
                "joint: a joint of beams and columns. foot: the lower end of a column of the ground storey.",
                kind="choice",
                choices=("joint", "foot"),
                default="joint",
                default_reason="most ends lie at a joint",
            ),
            not_negative(
                "upper_moment",
                "Moment of the column above the joint, at its lower end, from the analysis with the earthquake.",
                "kN*m",
                "M_u",
            ),
            not_negative(
                "lower_moment", "Moment of the column below the joint, at its upper end.", "kN*m", "M_l", False
            ),
            positive(
                "beam_moments",
                "Larger sum of the design moments of the beams left and right of the joint, clockwise or anticlockwise. Grade one: a smaller moment of the other sign counts as 0.",
                "kN*m",
                "S_b",
                False,
            ),
            positive(
                "real_beam_moments",
                "Larger sum of the real strengths of these beam ends, for grade one in a frame structure or at intensity 9.",
                "kN*m",
                "S_bua",
                False,
            ),
            Param(
                "light_or_top",
                "yes: the joint is at the roof, or the axial force ratio of the column is below 0.15. Then nothing is raised.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary joint",
            ),
            CORNER,
        ),
        outputs=(
            Output(
                "upper_design", "Design moment at the lower end of the column above, or at the foot.", "kN*m", "M_ud"
            ),
            Output("lower_design", "Design moment at the upper end of the column below.", "kN*m", "M_ld"),
            Output("joint_sum", "Sum of both before the factor for corner columns.", "kN*m", "S_c"),
            Output("factor", "Factor of the code.", "1", "η_c"),
            Output("corner_factor", "Factor for corner columns.", "1", "k_c"),
            Output("raise_factor", "Design moment over the moment of the analysis.", "1", "k_M"),
        ),
        formulas=(
            "S_c = η_c·S_b, but at least M_u + M_l",
            "M_ud = k_c·S_c·M_u/(M_u + M_l), M_ld = k_c·S_c·M_l/(M_u + M_l)",
            "frames alone: η_c = 1.5, 1.3, 1.2 for grades two, three, four",
            "frames with walls: η_c = 1.4, 1.2, 1.1, 1.1 for grades one to four",
            "grade one in a frame structure or at intensity 9: S_c = 1.2·S_bua",
            "foot of the ground storey, frames alone: M_ud = k_c·η_c·M_u, η_c = 1.7, 1.5, 1.3, 1.2",
            "k_c = 1.1 for corner columns, else 1.0",
        ),
        assumptions=("The sum is split between the two columns as in the analysis.",),
        limitations=(
            SCOPE,
            "Joints of transfer beams and transfer columns have their own rules (11.4.1, 11.4.4).",
            "For grade one in frames the beams count with their real bars and the slab bars beside them.",
            "The ground storey is the first one above the footing or the basement.",
        ),
        sources=(
            gb50010("11.4.1, 11.4.2, 11.4.5", "Factors at joints, at the foot and for corner columns."),
            gb50011("6.2.2, 6.2.3, 6.2.6", "The same rules in the seismic code."),
        ),
        related=(
            "mechanical/R-4302",
            "mechanical/R-4104",
            "mechanical/L-8116",
        ),
        formula=_formula,
    )
)

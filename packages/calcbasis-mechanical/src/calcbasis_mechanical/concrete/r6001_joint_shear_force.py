"""mechanical/R-6001 — Design shear force in a beam-column joint (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)
from ._column import INTENSITY, SYSTEM

CALC_ID = "mechanical/R-6001"
# factor on the moments of the beams: a structure of frames alone, and frames beside walls
FACTORS = {"frame": {"one": 1.50, "two": 1.35, "three": 1.20}, "other": {"one": 1.35, "two": 1.20, "three": 1.10}}


def _formula(v, ctx):
    grade, left, right = v["seismic_grade"], v["left_moment"], v["right_moment"]
    strict = grade == "one" and (v["system"] == "frame" or v["intensity_9"] == "yes")
    height, arm = v["beam_height"], v["effective_depth"] - v["compression_cover"]
    if v["effective_depth"] >= height or arm <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must lie between compression_cover and beam_height.",
            hint="Check the sizes of the beam.",
        )
    if grade == "one" and left < 0.0 and right < 0.0:
        total = max(-left, -right)
        ctx.warn(
            "smaller_moment_dropped",
            "Both moments pull the top of the beams, so grade one takes the smaller one as zero.",
        )
    else:
        total = abs(left - right)
    if total == 0.0 and v["real_moment"] is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two moments cancel.",
            hint="In sidesway one beam end has tension at the top (negative) and the other at the bottom (positive).",
        )
    if strict and v["real_moment"] is not None:
        factor, moment = 1.15, v["real_moment"]
    else:
        factor, moment = FACTORS[v["system"]][grade], total
        if strict:
            ctx.warn(
                "use_real_strength",
                "This frame needs 1.15 times the moments that the beams can carry with their real bars. Give real_moment.",
            )
    pull = factor * moment * 1e6 / arm
    column = 0.0
    if v["top_floor"] == "no":
        if v["column_distance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a joint below the top floor needs column_distance.",
                hint="About the mean height of the storeys above and below.",
            )
        free = v["column_distance"] * 1000.0 - height
        if free <= arm:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: column_distance is too short for this beam.",
                hint="Enter it in metres, from mid-height of the lower column to mid-height of the upper one.",
            )
        column = factor * moment * 1e6 / free
    return {
        "joint_shear": (pull - column) / 1000.0,
        "factor": factor,
        "moment_sum": moment,
        "bar_force": pull / 1000.0,
        "column_shear": column / 1000.0,
        "lever_arm": arm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design shear force in a beam-column joint (GB/T 50010)",
        version="1.0.0",
        summary="Horizontal shear force in the core of a concrete frame joint in an earthquake, from the moments at the ends of the beams, for grades one to three to GB/T 50010, 11.6.2.",
        keywords=(
            "beam-column joint",
            "joint core",
            "frame joint",
            "joint shear demand",
            "strong joint",
            "梁柱节点",
            "节点核心区",
            "节点剪力设计值",
            "剪力增大系数",
            "强节点",
            "GB 50010",
        ),
        inputs=(
            Param(
                "seismic_grade",
                "Seismic grade of the frame, one is the strictest (mechanical/L-8116).",
                kind="choice",
                choices=("one", "two", "three"),
            ),
            SYSTEM,
            INTENSITY,
            Param(
                "left_moment",
                "Moment at the end of the left beam in this load case. Positive: tension at the bottom, negative: tension at the top.",
                unit="kN*m",
                symbol="M_l",
            ),
            Param(
                "right_moment",
                "Moment at the end of the right beam, with the same signs. 0: no beam on this side.",
                unit="kN*m",
                symbol="M_r",
                default=0.0,
                default_reason="a joint at the edge of the frame",
            ),
            positive(
                "real_moment",
                "Sum of the moments that both beam ends can carry with their real bars and characteristic strengths, over 0.75 (for grade one frames).",
                "kN*m",
                "M_bua",
                False,
            ),
            positive("beam_height", "Height of the beams. Mean of both sides if they differ.", "mm", "h_b"),
            positive(
                "effective_depth", "Effective depth of the beams. Mean of both sides if they differ.", "mm", "h_b0"
            ),
            positive(
                "compression_cover", "Distance from the compressed edge of the beam to its bars there.", "mm", "a'_s"
            ),
            Param(
                "top_floor",
                "yes: the joint at the top of the building, without a column above.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most joints have a column above",
            ),
            positive(
                "column_distance",
                "Distance between the points of zero moment in the columns above and below. Not needed at the top floor.",
                "m",
                "H_c",
                False,
            ),
        ),
        outputs=(
            Output("joint_shear", "Design shear force in the joint core.", "kN", "V_j"),
            Output("factor", "Factor on the moments.", "1", "η_jb"),
            Output("moment_sum", "Sum of the beam moments that counts.", "kN*m", "M_s"),
            Output("bar_force", "Force that the beam bars bring into the joint.", "kN", "T_b"),
            Output(
                "column_shear", "Shear force of the column, which acts against it. Zero at the top floor.", "kN", "V_c"
            ),
            Output("lever_arm", "Lever arm of the beam bars.", "mm", "z_b"),
        ),
        formulas=(
            "V_j = T_b − V_c, T_b = η_jb·M_s/z_b, z_b = h_b0 − a'_s",
            "V_c = η_jb·M_s/(H_c − h_b), at the top floor V_c = 0",
            "M_s = |M_l − M_r|; grade one with both moments negative: the larger one alone",
            "η_jb = 1.50, 1.35, 1.20 for grades one to three in a structure of frames alone, 1.35, 1.20, 1.10 for frames beside walls",
            "grade one, frames alone or intensity 9: η_jb = 1.15 and M_s = M_bua",
        ),
        assumptions=(
            "The beams yield before the joint does. The factor keeps the joint stronger than the bars that pull on it.",
        ),
        limitations=(
            SCOPE,
            "Joints of grade four need no check, only the ties of R-6004.",
            "Check both directions of the earthquake, and both ways in each direction.",
            "Joints with transfer columns follow the same rule in the storeys between.",
        ),
        sources=(gb50010("11.6.1, 11.6.2", "Shear force in the joint core and the factors."),),
        related=(
            "mechanical/R-6002",
            "mechanical/R-6004",
            "mechanical/R-4301",
            "mechanical/R-2801",
        ),
        formula=_formula,
    )
)

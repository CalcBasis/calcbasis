"""mechanical/R-6007 — Beam-column joint in an earthquake (IS 13920)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is13920,
)

CALC_ID = "mechanical/R-6007"
# strength over √f_ck, by the faces that beams hold
HELD = {"four": 1.5, "three": 1.2, "other": 1.0}


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, min(fy, 500.0), CALC_ID)
    if fy > 550.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: IS 13920 allows bars up to grade 550.", hint="Enter the yield strength in MPa."
        )
    beam, across, along = v["beam_width"], v["column_width"], v["column_depth"]
    first, second = 1.25 * fy * v["top_steel"], 1.25 * fy * v["bottom_steel"]
    if v["column_shear"] is not None:
        if v["beam_moments"] is not None or v["storey_height"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give column_shear, or beam_moments with storey_height, not both.",
                hint="Leave one of them out.",
            )
        column = v["column_shear"] * 1e3
    elif v["beam_moments"] is not None and v["storey_height"] is not None:
        column = 1.4 * v["beam_moments"] * 1e6 / (v["storey_height"] * 1e3)
    elif v["beam_moments"] is None and v["storey_height"] is None:
        column = 0.0
        ctx.warn("no_column_shear", "Without the column shear the joint shear is too high, which is safe.")
    else:
        raise CalcError(
            "missing_input", f"{CALC_ID}: beam_moments and storey_height go together.", hint="Give both, or neither."
        )
    demand = first + second - column
    if demand <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column shear is larger than the force of the beam bars.",
            hint="Check the units: kN, kN*m and m.",
        )
    width = min(across, beam + 0.5 * along)
    if beam > across:
        ctx.warn("wide_beam", "The beam is wider than the column. Only the width of the column is used, which is safe.")
    strength = HELD[v["held_faces"]] * math.sqrt(f)
    area = width * along
    stress = demand / area
    if stress > strength * (1.0 + 1e-9):
        ctx.warn(
            "too_weak",
            "The joint is too weak in shear. Make the column larger or use stronger concrete. More ties do not count.",
        )
    result = {
        "joint_shear": demand / 1e3,
        "capacity": strength * area / 1e3,
        "utilization": 100.0 * stress / strength,
        "stress": stress,
        "strength": strength,
        "joint_width": width,
        "joint_area": area,
        "bar_force": (first + second) / 1e3,
        "column_part": column / 1e3,
    }
    if v["bar_diameter"] is not None:
        result["least_depth"] = 20.0 * v["bar_diameter"]
        if along < 20.0 * v["bar_diameter"] * (1.0 - 1e-9):
            ctx.warn(
                "column_too_shallow",
                "Beam bars that go through the joint need a column at least 20 bar diameters deep.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam-column joint in an earthquake (IS 13920)",
        version="1.0.0",
        summary="Shear in the joint of a special moment frame, its strength by the number of beams around it, and the least column depth for the beam bars, to IS 13920:2016, clause 9.",
        keywords=(
            "beam-column joint",
            "joint shear",
            "special moment frame",
            "ductile detailing",
            "confined joint",
            "IS 13920",
            "印度规范",
            "梁柱节点",
            "节点抗剪",
        ),
        inputs=(
            positive("top_steel", "Area of the top bars of the beam on one side.", "mm**2", "A_1"),
            zero(
                "bottom_steel",
                "Area of the bottom bars of the beam on the other side. 0: no beam there.",
                "mm**2",
                "A_2",
                "a joint at the edge of the frame",
            ),
            BAR_STRENGTH,
            CUBE_STRENGTH,
            positive("beam_width", "Width of the beam.", "mm", "b_b"),
            positive("column_width", "Side of the column across the beam.", "mm", "b_c"),
            positive("column_depth", "Side of the column along the beam.", "mm", "h_c"),
            Param(
                "held_faces",
                "Faces of the joint that beams hold.",
                kind="choice",
                choices=("four", "three", "other"),
                default="other",
                default_reason="the safe choice",
            ),
            not_negative("column_shear", "Shear force of the column, if it is known.", "kN", "V_c", False),
            positive(
                "beam_moments",
                "Sum of the design moments that the beam ends can carry, one hogging and one sagging.",
                "kN*m",
                "ΣM",
                False,
            ),
            positive("storey_height", "Height of the storey, for the column shear.", "m", "h_st", False),
            positive(
                "bar_diameter", "Diameter of the thickest beam bar that goes through the joint.", "mm", "d_b", False
            ),
        ),
        outputs=(
            Output("joint_shear", "Horizontal shear force in the joint.", "kN", "V_j"),
            Output("capacity", "Shear strength.", "kN", "V_u"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("stress", "Shear stress.", "MPa", "τ_j"),
            Output("strength", "Shear stress that the joint can take.", "MPa", "τ_c"),
            Output("joint_width", "Effective width of the joint.", "mm", "b_j"),
            Output("joint_area", "Effective area.", "mm**2", "A_ej"),
            Output("bar_force", "Force of the beam bars.", "kN", "T"),
            Output("column_part", "Shear force of the column, which acts against it.", "kN", "V_k"),
            Output("least_depth", "Least depth of the column for bars that go through.", "mm", "h_min"),
        ),
        formulas=(
            "V_j = T − V_k, T = 1.25·f_yk·(A_1 + A_2)",
            "V_k = V_c, or V_k = 1.4·ΣM/h_st",
            "τ_j = V_j/A_ej, A_ej = b_j·h_c, b_j = min(b_c, b_b + 0.5·h_c)",
            "τ_c = 1.5·√f_ck with beams on four faces, 1.2·√f_ck on three, 1.0·√f_ck for others",
            "V_u = τ_c·A_ej, η = V_j/V_u",
            "h_min = 20·d_b",
        ),
        assumptions=("The beam bars reach 1.25 times their yield strength while hinges form at the beam ends.",),
        limitations=(
            SCOPE_IS,
            "Ties do not raise this strength, but they are still needed: links as at the column ends (7.6), at most 150 mm apart. Half of them are enough if beams cover at least 75 % of each of the four faces.",
            "Check both directions of the earthquake.",
            "The columns must also be stronger than the beams, see 7.2.",
        ),
        sources=(
            is13920("9.1.1, 9.1.2, 9.1.3, amendment 2", "Shear in the joint, its strength and width."),
            is13920("7.5, 9.2.1", "Column shear when the beams yield, and ties in the joint."),
        ),
        related=(
            "mechanical/R-6001",
            "mechanical/R-6006",
            "mechanical/R-5507",
        ),
        formula=_formula,
    )
)

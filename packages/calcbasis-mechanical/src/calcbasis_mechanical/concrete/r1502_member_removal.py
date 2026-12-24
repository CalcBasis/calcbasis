"""mechanical/R-1502 — Beam after a column was removed: loads and strength (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    STIRRUP_STEEL,
    above_c50,
    gb50010,
    jgj3,
    statics,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-1502"
FCK = {
    "C20": 13.4,
    "C25": 16.7,
    "C30": 20.1,
    "C35": 23.4,
    "C40": 26.8,
    "C45": 29.6,
    "C50": 32.4,
    "C55": 35.5,
    "C60": 38.5,
    "C65": 41.5,
    "C70": 44.5,
    "C75": 47.4,
    "C80": 50.2,
}  # Table 4.1.3-1


def _formula(v, ctx):
    b, h0, grade = v["width"], v["effective_depth"], v["concrete"]
    factor = 2.0 if v["next_to_removed"] == "yes" else 1.0
    relief = 0.67 if v["place"] == "inner_beam" else 1.0
    quasi = v["quasi_factor"]
    moment = factor * (v["dead_moment"] + quasi * v["live_moment"]) + 0.2 * v["wind_moment"]
    shear = factor * (v["dead_shear"] + quasi * v["live_shear"]) + 0.2 * v["wind_shear"]
    steel = 1.25 * STEEL[v["steel"]][0]
    crushed = above_c50(grade, 1.0, 0.94) * FCK[grade]
    x = steel * v["bars"] / (crushed * b)
    if x > 0.55 * h0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stress block is {x / h0:.3g} of the effective depth. The concrete would crush first.",
            hint="Take a larger section or count fewer bars.",
        )
    bending = steel * v["bars"] * (h0 - x / 2.0) / 1e6
    ties = STEEL[v["stirrup_steel"]][0] * v["stirrups"] / v["stirrup_spacing"] * h0
    cutting = (0.7 * CONCRETE[grade][2] * b * h0 + ties) / 1e3
    result = {
        "moment": relief * moment,
        "moment_strength": bending,
        "moment_utilization": 100.0 * relief * moment / bending,
        "shear": relief * shear,
        "shear_strength": cutting,
        "shear_utilization": 100.0 * relief * shear / cutting,
        "dynamic_factor": factor,
        "relief_factor": relief,
    }
    result["utilization"] = max(result["moment_utilization"], result["shear_utilization"])
    if result["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "too_weak",
            "The beam fails after the loss. Make it stronger, or design the removed member for the side load of 3.12.6.",
        )
    face, length = v["face_width"], v["member_height"]
    if (face is None) != (length is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the side load needs face_width and member_height.",
            hint="Give both, or leave both out.",
        )
    if face is not None:
        line = 80.0 * face / 1e3
        result.update({"side_load": line, "side_moment": line * length**2 / 8.0, "side_shear": line * length / 2.0})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam after a column was removed: loads and strength (JGJ 3)",
        version="1.0.0",
        summary="Moment and shear force of a beam in the rest of a tall building after one member was taken out, against its strength with characteristic values, and the side load of 80 kPa for a member that may not fail, to JGJ 3, 3.12.",
        keywords=(
            "progressive collapse",
            "member removal method",
            "dynamic factor",
            "accidental load",
            "tall building",
            "key element",
            "80 kPa",
            "抗连续倒塌",
            "拆除构件方法",
            "剩余结构",
            "竖向荷载动力放大系数",
            "侧向偶然作用",
            "JGJ 3",
        ),
        inputs=(
            Param(
                "place",
                "inner_beam: a horizontal member away from the edge of the plan. other: all other members.",
                kind="choice",
                choices=("inner_beam", "other"),
            ),
            Param(
                "next_to_removed",
                "Does the beam touch the vertical member that was removed?",
                kind="choice",
                choices=("yes", "no"),
            ),
            not_negative(
                "dead_moment",
                "Moment from the dead load in the structure without the removed member, characteristic value.",
                "kN*m",
                "M_G",
            ),
            not_negative("live_moment", "Moment from the live load, characteristic value.", "kN*m", "M_Q"),
            zero(
                "wind_moment", "Moment from the wind load, characteristic value.", "kN*m", "M_w", "no moment from wind"
            ),
            not_negative("dead_shear", "Shear force from the dead load.", "kN", "V_G"),
            not_negative("live_shear", "Shear force from the live load.", "kN", "V_Q"),
            zero("wind_shear", "Shear force from the wind load.", "kN", "V_w", "no shear from wind"),
            Param(
                "quasi_factor",
                "Factor for the lasting part of the live load, from the load code.",
                unit="1",
                symbol="ψ_q",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("effective_depth", "Effective depth.", "mm", "h_0"),
            positive("bars", "Bars on the side in tension.", "mm**2", "A_s"),
            positive("stirrups", "Area of all stirrup legs in one section.", "mm**2", "A_sv"),
            positive("stirrup_spacing", "Spacing of the stirrups.", "mm", "s"),
            CONCRETE_GRADE,
            BARS,
            STIRRUP_STEEL,
            positive(
                "face_width",
                "Width of the member that may not fail, with cladding fixed to it, for the side load.",
                "mm",
                "b_c",
                False,
            ),
            positive("member_height", "Clear height of that member.", "m", "H_c", False),
        ),
        outputs=(
            Output("utilization", "Larger one of both checks.", "percent", "η"),
            Output("moment", "Moment to carry, β·S_d.", "kN*m", "M_d"),
            Output("moment_strength", "Bending strength.", "kN*m", "M_R"),
            Output("moment_utilization", "Check of the moment.", "percent", "η_M"),
            Output("shear", "Shear force to carry, β·S_d.", "kN", "V_d"),
            Output("shear_strength", "Shear strength.", "kN", "V_R"),
            Output("shear_utilization", "Check of the shear force.", "percent", "η_V"),
            Output("dynamic_factor", "Factor on the vertical loads.", "1", "η_d"),
            Output("relief_factor", "Factor on the effect.", "1", "β"),
            Output("side_load", "Side load on the member that may not fail.", "kN/m", "q_A"),
            Output("side_moment", "Its moment with hinged ends.", "kN*m", "M_A"),
            Output("side_shear", "Its shear force with hinged ends.", "kN", "V_A"),
        ),
        formulas=(
            "R_d ≥ β·S_d, S_d = η_d·(S_G + ψ_q·S_Q) + 0.2·S_w",
            "η_d = 2 next to the removed member, otherwise 1; β = 0.67 for inner beams, otherwise 1",
            "M_R = 1.25·f_yk·A_s·(h_0 − x/2), x = 1.25·f_yk·A_s/(α_1·f_ck·b)",
            "V_R = 0.7·f_tk·b·h_0 + f_yvk·A_sv/s·h_0",
            "q_A = 80 kPa·b_c, M_A = q_A·H_c²/8, V_A = q_A·H_c/2",
        ),
        assumptions=(
            "The forces come from an elastic static analysis of the structure without the removed member (3.12.3).",
            "The bars on the compressed side are not counted.",
            "Beam under an even load, without a large point load near the support.",
        ),
        limitations=(
            SCOPE_WALL,
            "For the member under the side load use S_d = S_G + 0.6·S_Q + S_A and its usual design strength (3.12.6). The calculation gives only the part S_A.",
            "Remove one member at a time: columns at the edge, inner columns of the bottom storey, and web members of transfer trusses.",
            "The upper limit of the shear force of the section is a separate check (R-2101).",
        ),
        sources=(
            jgj3("3.12.1 to 3.12.6", "Removal of members, loads, strengths and the side load."),
            gb50010(
                "6.2.10, 6.3.4, Tables 4.1.3-1, 4.1.3-2 and 4.2.2-1",
                "Bending and shear strength, characteristic strengths.",
            ),
            statics,
        ),
        related=(
            "mechanical/R-1501",
            "mechanical/R-1503",
            "mechanical/R-2002",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)

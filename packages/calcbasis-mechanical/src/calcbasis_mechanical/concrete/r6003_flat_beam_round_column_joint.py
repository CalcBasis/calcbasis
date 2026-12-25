"""mechanical/R-6003 — Joints of wide flat beams and of round columns in earthquakes (GB/T 50011)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STIRRUP_STEEL,
    crushing,
    stirrup_strength,
)
from ._wall import GAMMA

CALC_ID = "mechanical/R-6003"


def _formula(v, ctx):
    arm = v["effective_depth"] - v["compression_cover"]
    if arm <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be above compression_cover.",
            hint="Check the sizes of the beam.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fyv = stirrup_strength(v["stirrup_steel"])
    strict = v["intensity_9"] == "yes"
    side, wide = v["column_size"], v["beam_width"]
    ties = v["tie_legs"] * math.pi * v["tie_diameter"] ** 2 / 4.0 * fyv * arm / v["spacing"]
    shear = v["shear"] * 1000.0
    if v["kind"] == "round_column":
        if wide < 0.4 * side * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the beam is narrower than 0.4 times the column.",
                hint="D.3.1 has no joint area for such narrow beams.",
            )
        if v["hoop_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: round_column needs hoop_diameter.",
                hint="Diameter of the round hoops in the joint. They have the same spacing as the ties.",
            )
        area = 0.8 * side**2 if wide >= side / 2.0 else 0.8 * side * (wide + side / 2.0)
        held = 1.0 if v["held"] == "no" else (1.25 if strict else 1.5)
        limit = 0.30 * held * crushing(v["concrete"]) * fc * area
        axial = min(v["force"] * 1000.0, 0.5 * fc * math.pi * side**2 / 4.0)
        concrete = (1.2 if strict else 1.5) * held * ft * area
        axial_part = 0.0 if strict else 0.05 * held * axial / side**2 * area
        hoops = 1.57 * fyv * math.pi * v["hoop_diameter"] ** 2 / 4.0 * arm / v["spacing"]
        strength = min(concrete + axial_part + hoops + ties, limit)
        result = {
            "section_limit": limit / GAMMA / 1000.0,
            "capacity": strength / GAMMA / 1000.0,
            "utilization": 100.0 * GAMMA * shear / strength,
            "joint_area": area,
            "beam_factor": held,
        }
        bad = GAMMA * shear > strength * (1.0 + 1e-9)
    else:
        deep = v["column_depth"] if v["column_depth"] is not None else side
        if wide <= side:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the beam is not wider than the column.",
                hint="Use R-6002 for ordinary joints.",
            )
        if v["share_inside"] is None or v["outer_legs"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: flat_beam needs share_inside and outer_legs.",
                hint="Share of the top bars within the column (R-2902), and the tie legs of the joint beside the column.",
            )
        share = v["share_inside"] / 100.0
        held = 1.0 if v["held"] == "no" else (1.25 if strict else 1.5)
        joint = (wide + side) / 2.0
        limit = 0.30 * crushing(v["concrete"]) * fc * joint * deep
        axial = min(v["force"] * 1000.0, 0.5 * fc * side * deep)
        factor = 0.9 if strict else 1.1
        inner = factor * held * ft * side * deep + (0.0 if strict else 0.05 * held * axial) + ties
        outer = factor * ft * (joint - side) * deep + ties * v["outer_legs"] / v["tie_legs"]
        use = max(share * GAMMA * shear / inner, (1.0 - share) * GAMMA * shear / outer, GAMMA * shear / limit)
        result = {
            "section_limit": limit / GAMMA / 1000.0,
            "capacity": v["shear"] / use,
            "utilization": 100.0 * use,
            "inner_capacity": inner / GAMMA / 1000.0,
            "outer_capacity": outer / GAMMA / 1000.0,
            "inner_shear": share * v["shear"],
            "outer_shear": (1.0 - share) * v["shear"],
            "joint_area": joint * deep,
            "beam_factor": held,
        }
        bad = use > 1.0 + 1e-9
        if share <= 0.6:
            ctx.warn("too_few_bars_inside", "More than 60 % of the top bars should pass through the column (D.2.3).")
    if GAMMA * shear > limit * (1.0 + 1e-9):
        ctx.warn(
            "joint_too_small",
            "The joint would crush, whatever the ties. Make the column larger or use stronger concrete.",
        )
    elif bad:
        ctx.warn("too_weak", "The shear force is above the strength of the joint.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Joints of wide flat beams and of round columns in earthquakes (GB/T 50011)",
        version="1.0.0",
        summary="Shear limit and shear strength of the joint between a wide flat beam and a column, inside and outside the column, or between a beam and a round column, to GB/T 50011, D.2 and D.3.",
        keywords=(
            "beam-column joint",
            "flat beam",
            "round column",
            "joint shear",
            "earthquake",
            "GB 50011",
            "扁梁节点",
            "圆柱节点",
            "节点核芯区",
            "受剪承载力",
            "框架节点",
        ),
        inputs=(
            Param(
                "kind",
                "flat_beam: a beam that is wider than its rectangular column. round_column: a beam at a round column.",
                kind="choice",
                choices=("flat_beam", "round_column"),
            ),
            positive("shear", "Design shear force of the joint, from R-6001.", "kN", "V_j"),
            positive("beam_width", "Width of the beam.", "mm", "b_b"),
            positive(
                "column_size", "Side of the column across the beam, or the diameter of a round column.", "mm", "b_c"
            ),
            positive(
                "column_depth",
                "Side of a rectangular column along the beam. Left out, the column is square.",
                "mm",
                "h_c",
                False,
            ),
            positive(
                "effective_depth", "Effective depth of the beams. Mean of both sides if they differ.", "mm", "h_b0"
            ),
            positive(
                "compression_cover", "Distance from the compressed edge of the beam to its bars there.", "mm", "a'_s"
            ),
            CONCRETE_GRADE,
            zero(
                "force",
                "Smallest axial compression at the foot of the column above, with the earthquake. Enter 0 for tension.",
                "kN",
                "N",
                "the safe choice",
            ),
            Param(
                "held",
                "Do beams on all four sides hold the joint, as D.1.3 asks?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="edge and corner joints",
            ),
            Param(
                "intensity_9",
                "Does the site have intensity 9?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most places have less",
            ),
            STIRRUP_STEEL,
            positive("tie_diameter", "Diameter of the straight ties in the joint.", "mm", "d_v"),
            Param(
                "tie_legs",
                "Tie legs along the beam within the column.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="one closed tie",
            ),
            positive(
                "outer_legs",
                "Tie legs along the beam in the joint beside the column, both sides together.",
                "1",
                "n_o",
                False,
            ),
            positive("spacing", "Spacing of the ties.", "mm", "s"),
            positive("hoop_diameter", "Diameter of the round hoops of a round column.", "mm", "d_h", False),
            Param(
                "share_inside",
                "Share of the top bars of a flat beam that lies within the column.",
                unit="percent",
                symbol="p_1",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
        ),
        outputs=(
            Output("capacity", "Shear strength of the joint.", "kN", "V_u"),
            Output("utilization", "Shear force over the strength.", "percent", "η"),
            Output("section_limit", "Largest shear force of the joint.", "kN", "V_max"),
            Output("inner_capacity", "Strength of the part within the column.", "kN", "V_ui"),
            Output("inner_shear", "Shear force of this part.", "kN", "V_i"),
            Output("outer_capacity", "Strength of the part beside the column.", "kN", "V_uo"),
            Output("outer_shear", "Shear force of this part.", "kN", "V_o"),
            Output("joint_area", "Area of the joint that counts for the limit.", "mm**2", "A_j"),
            Output("beam_factor", "Factor for beams on all sides.", "1", "η_j"),
        ),
        formulas=(
            "flat_beam: b_j = (b_b + b_c)/2, A_j = b_j·h_c, V_max = 0.30·β_c·f_c·A_j/γ_RE",
            "V_i = p_1·V_j, V_o = (1 − p_1)·V_j",
            "V_ui = (1.1·η_j·f_t·b_c·h_c + 0.05·η_j·N + f_yv·n·(π·d_v²/4)·z/s)/γ_RE",
            "V_uo = (1.1·f_t·(b_j − b_c)·h_c + f_yv·n_o·(π·d_v²/4)·z/s)/γ_RE",
            "round_column: A_j = 0.8·b_c² for b_b ≥ b_c/2, else 0.8·b_c·(b_b + b_c/2)",
            "V_max = 0.30·η_j·β_c·f_c·A_j/γ_RE",
            "V_u = (1.5·η_j·f_t·A_j + 0.05·η_j·N·A_j/b_c² + (1.57·f_yv·π·d_h²/4 + f_yv·n·π·d_v²/4)·z/s)/γ_RE ≤ V_max",
            "intensity 9: 0.9 for 1.1, 1.2 for 1.5, no part of N",
            "z = h_b0 − a'_s, γ_RE = 0.85, η = V_j/V_u",
            "flat_beam: η = max(V_i/V_ui, V_o/V_uo, V_j/V_max), V_u = V_j/η",
        ),
        assumptions=(
            "The shear force splits between the inside and the outside of the column like the top bars.",
            "The part of the flat beam beside the column counts with half of its extra width, as in the mean width for the limit.",
        ),
        limitations=(
            "The rules of GB/T 50011 for frames that must resist earthquakes. Its 2024 revision is used.",
            "The axis of the beam meets the axis of the column.",
            "The limit of a flat beam joint leaves out the help of beams on four sides, which is on the safe side.",
            "N counts up to 0.5·f_c times the area of the column.",
            "The factor β_c for concrete above C50 comes from GB/T 50010.",
        ),
        sources=(
            gb50011("D.2.2 and D.2.3", "Joints of wide flat beams."),
            gb50011("D.3.1 and D.3.2", "Joints of round columns."),
            gb50011("D.1.3 and D.1.4", "Rules of ordinary joints that D.2 builds on."),
        ),
        related=(
            "mechanical/R-6001",
            "mechanical/R-6002",
            "mechanical/R-2902",
        ),
        formula=_formula,
    )
)

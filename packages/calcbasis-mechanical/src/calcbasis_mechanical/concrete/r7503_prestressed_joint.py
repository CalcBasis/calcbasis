"""mechanical/R-7503 — Joint of a prestressed frame in an earthquake (JGJ/T 140)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    crushing,
    need_together,
    stirrup_strength,
)
from .r7501_prestressed_seismic_beam import jgj140

CALC_ID = "mechanical/R-7503"


def _formula(v, ctx):
    b, h = v["column_width"], v["column_depth"]
    arm = v["effective_depth"] - v["compression_cover"]
    if arm <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be above compression_cover.",
            hint="Check the sizes of the beam.",
        )
    beam = v["beam_width"]
    width = (b if beam >= b / 2.0 else min(beam + 0.5 * h, b)) - v["duct_width"]
    if width <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ducts leave no joint.",
            hint="duct_width is the sum of the widths of the ducts side by side, in mm.",
        )
    middle = v["held"] == "yes"
    held = 1.5 if middle else 1.0
    fc, ft, _ = CONCRETE[v["concrete"]]
    fyv = stirrup_strength(v["stirrup_steel"])
    force = min(v["force"] * 1000.0, 0.5 * fc * b * h)
    limit = 0.30 * held * crushing(v["concrete"]) * fc * width * h
    concrete = 1.1 * held * ft * width * h
    axial = 0.05 * held * force * width / b
    helps = middle and v["tendons_in_middle"] == "yes" and v["force"] > 0.0
    tendons = 0.4 * v["prestress_force"] * 1000.0 if helps else 0.0
    if v["prestress_force"] > 0.0 and not helps:
        ctx.warn(
            "prestress_not_counted",
            "The prestress counts only in inner joints with beams on four sides, an axial compression and tendons in the middle third of the beam.",
        )
    shear = v["shear"] * 1000.0
    lacking = max(0.85 * shear - concrete - axial - tendons, 0.0) / (fyv * arm)
    result = {
        "section_limit": limit / 850.0,
        "needed_ties": 1000.0 * lacking,
        "concrete_part": concrete / 850.0,
        "axial_part": axial / 850.0,
        "prestress_part": tendons / 850.0,
        "joint_width": width,
        "beam_factor": held,
    }
    if shear > limit / 0.85 * (1.0 + 1e-9):
        ctx.warn(
            "joint_too_small",
            "The joint would crush, whatever the ties. Make the column larger or use stronger concrete.",
        )
    if need_together(
        CALC_ID, "Give area and spacing of the ties, or neither.", tie_area=v["tie_area"], spacing=v["spacing"]
    ):
        ties = fyv * v["tie_area"] * arm / v["spacing"]
        strength = min(concrete + axial + tendons + ties, limit) / 0.85
        result.update(
            {"tie_part": ties / 850.0, "capacity": strength / 1000.0, "utilization": 100.0 * shear / strength}
        )
        if shear > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The shear force is above the strength of the joint.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Joint of a prestressed frame in an earthquake (JGJ/T 140)",
        version="1.0.0",
        summary="Shear strength of a beam-column joint with tendons that pass through it: limit of the section, share of the concrete, the axial force, the ties and the prestress, and the needed ties, to JGJ/T 140, 4.3.8.",
        keywords=(
            "prestressed frame",
            "beam-column joint",
            "joint core",
            "joint shear",
            "tendons in the joint",
            "ducts",
            "预应力框架",
            "梁柱节点",
            "节点核心区",
            "受剪承载力",
            "预应力孔道",
            "JGJ/T 140",
        ),
        inputs=(
            positive("shear", "Design shear force of the joint (mechanical/R-6001).", "kN", "V_j"),
            positive("column_width", "Side of the column across the beam.", "mm", "b_c"),
            positive("column_depth", "Side of the column along the beam.", "mm", "h_c"),
            positive("beam_width", "Width of the beam.", "mm", "b_b"),
            zero(
                "duct_width",
                "Widths of all ducts side by side in the joint. They are taken off the width.",
                "mm",
                "b_d",
                "no ducts",
            ),
            positive(
                "effective_depth", "Effective depth of the beams. Mean of both sides if they differ.", "mm", "h_b0"
            ),
            positive("compression_cover", "From the pressed edge of the beam to its bars there.", "mm", "a'_s"),
            CONCRETE_GRADE,
            zero(
                "force",
                "Smallest axial compression at the foot of the column above. Enter 0 for tension.",
                "kN",
                "N",
                "the safe choice",
            ),
            not_negative("prestress_force", "Effective force of the tendons through the joint.", "kN", "N_pe"),
            Param(
                "held",
                "yes: inner joint, cast slab, beams on all four sides at least half as wide as the column, cross beams at least 3/4 as high as the higher beam.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="edge joints and joints with slim beams",
            ),
            Param(
                "tendons_in_middle",
                "yes: the tendons pass in the middle third of the height of the beam.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="draped tendons near the top",
            ),
            Param(
                "stirrup_steel",
                "Grade of the ties. At most 360 MPa count for shear.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            positive("tie_area", "Area of all tie legs along the beam in one layer.", "mm**2", "A_svj", False),
            positive("spacing", "Spacing of the layers of ties.", "mm", "s", False),
        ),
        outputs=(
            Output("section_limit", "Largest shear force that the joint can take at all.", "kN", "V_max"),
            Output("needed_ties", "Area of all legs that is needed for each metre of height.", "mm**2/m", "a_n"),
            Output("capacity", "Shear strength. Only with ties.", "kN", "V_u"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("concrete_part", "Share of the concrete.", "kN", "V_c"),
            Output("axial_part", "Share of the axial force.", "kN", "V_N"),
            Output("prestress_part", "Share of the prestress.", "kN", "V_p"),
            Output("tie_part", "Share of the ties.", "kN", "V_s"),
            Output("joint_width", "Width of the joint that counts.", "mm", "b_j"),
            Output("beam_factor", "Factor for beams on four sides.", "1", "η_j"),
        ),
        formulas=(
            "V_u = min(V_c + V_N + V_p + V_s, V_max), η = V_j/V_u, γ_RE = 0.85",
            "V_max = 0.30·β_c·η_j·f_c·b_j·h_c/γ_RE",
            "V_c = 1.1·η_j·f_t·b_j·h_c/γ_RE, V_N = 0.05·η_j·N·(b_j/b_c)/γ_RE with N ≤ 0.5·f_c·b_c·h_c",
            "V_p = 0.4·N_pe/γ_RE for inner joints with tendons in the middle third, else 0",
            "V_s = f_yv·A_svj·(h_b0 − a'_s)/(s·γ_RE)",
            "b_j = b_c for b_b ≥ b_c/2, else min(b_b + 0.5·h_c, b_c), less b_d",
            "a_n = max[γ_RE·V_j − γ_RE·(V_c + V_N + V_p), 0]/[f_yv·(h_b0 − a'_s)]",
        ),
        assumptions=(
            "Beam and column share one axis.",
            "A sloping strut of concrete, the ties and the tendons carry the shear force together.",
        ),
        limitations=(
            "Follows JGJ/T 140-2019, with the width of the joint from GB 50011, Appendix D. No newer edition was found in December 2026; check before use.",
            "The code asks to take the ducts into account but gives no rule. We take their widths off the width of the joint.",
            "The special rules for intensity 9 and grade one are not covered.",
            "The ties must also meet mechanical/R-6004.",
        ),
        sources=(
            jgj140("4.3.8", "Strength of the joint."),
            jgj140("3.2.8", "Prestress and ducts in the joint."),
            gb50011("Appendix D", "Width of the joint."),
        ),
        related=(
            "mechanical/R-6001",
            "mechanical/R-6002",
            "mechanical/R-6004",
        ),
        formula=_formula,
    )
)

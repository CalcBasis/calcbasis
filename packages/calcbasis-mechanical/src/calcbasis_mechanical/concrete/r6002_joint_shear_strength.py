"""mechanical/R-6002 — Shear strength of a beam-column joint (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    crushing,
    gb50010,
    need_together,
    stirrup_strength,
    weak_concrete,
)
from ._column import INTENSITY

CALC_ID = "mechanical/R-6002"


def _formula(v, ctx):
    bc, hc, bb = v["column_width"], v["column_depth"], v["beam_width"]
    off, arm = v["offset"], v["effective_depth"] - v["compression_cover"]
    if arm <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be above compression_cover.",
            hint="Check the sizes of the beam.",
        )
    if off > bc / 4.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the beam lies more than a quarter of the column width off its centre.",
            hint="The code has no joint width for this. Move the beam, or make it wider with haunches.",
        )
    if off > 0.0:
        width = min(bb + 0.5 * hc, 0.5 * bb + 0.5 * bc + 0.25 * hc - off, bc)
    else:
        width = bc if bb >= bc / 2.0 else min(bb + 0.5 * hc, bc)
    strict = v["intensity_9"] == "yes"
    held = 1.0
    if v["held"] == "yes":
        held = 1.25 if strict else 1.50
        if off > 0.0:
            held = 1.0
            ctx.warn(
                "not_held",
                "The factor for beams on four sides needs beams that meet the centre of the column, so 1.0 is used.",
            )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fyv = stirrup_strength(v["stirrup_steel"])
    force = min(v["force"] * 1000.0, 0.5 * fc * bc * hc)
    limit = 0.3 * held * crushing(v["concrete"]) * fc * width * hc
    concrete = (0.9 if strict else 1.1) * held * ft * width * hc
    axial = 0.0 if strict else 0.05 * held * force * width / bc
    shear = v["shear"] * 1000.0
    lacking = max(0.85 * shear - concrete - axial, 0.0) / (fyv * arm)
    result = {
        "section_limit": limit / 850.0,
        "joint_width": width,
        "beam_factor": held,
        "concrete_part": concrete / 850.0,
        "axial_part": axial / 850.0,
        "needed_ties": 1000.0 * lacking,
    }
    if shear > limit / 0.85 * (1.0 + 1e-9):
        ctx.warn(
            "joint_too_small",
            "The joint would crush, whatever the ties. Make the column larger or use stronger concrete.",
        )
    if need_together(
        CALC_ID,
        "Give the diameter and the number of the legs, or neither.",
        tie_diameter=v["tie_diameter"],
        tie_legs=v["tie_legs"],
    ):
        layer = v["tie_legs"] * math.pi * v["tie_diameter"] ** 2 / 4.0
        if lacking > 0.0:
            result["largest_spacing"] = layer / lacking
        if v["spacing"] is not None:
            ties = fyv * layer * arm / v["spacing"]
            strength = min(concrete + axial + ties, limit) / 0.85
            result.update(
                {"tie_part": ties / 850.0, "capacity": strength / 1000.0, "utilization": 100.0 * shear / strength}
            )
            if shear > strength * (1.0 + 1e-9):
                ctx.warn("too_weak", "The shear force is above the strength of the joint.")
    elif v["spacing"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: spacing needs tie_diameter and tie_legs.",
            hint="Leave spacing out to get the ties that are needed.",
        )
    weak_concrete(v["concrete"], v["stirrup_steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a beam-column joint (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of the core of a joint between concrete beams and a rectangular column in an earthquake: limit of the section, share of the concrete and the axial force, and the ties, to GB/T 50010, 11.6.3 and 11.6.4.",
        keywords=(
            "beam-column joint",
            "joint core",
            "frame joint",
            "joint shear strength",
            "joint ties",
            "梁柱节点",
            "节点核心区",
            "节点受剪承载力",
            "节点箍筋",
            "正交梁约束",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force of the joint, from R-6001.", "kN", "V_j"),
            positive("column_width", "Side of the column across the beam.", "mm", "b_c"),
            positive("column_depth", "Side of the column along the beam.", "mm", "h_c"),
            positive("beam_width", "Width of the beam.", "mm", "b_b"),
            zero(
                "offset",
                "Distance between the axis of the beam and the axis of the column.",
                "mm",
                "e_0",
                "beam and column share one axis",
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
                "yes: cast slab, beams on all four sides at least half as wide as the column, cross beams at least 3/4 as high as the higher beam.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="edge and corner joints, and joints with slim beams",
            ),
            INTENSITY,
            Param(
                "stirrup_steel",
                "Grade of the ties. At most 360 MPa count for shear (4.2.3).",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            positive("tie_diameter", "Diameter of the ties in the joint.", "mm", "d_v", False),
            positive("tie_legs", "Number of legs along the beam within the width of the joint.", "1", "n", False),
            positive("spacing", "Spacing of the ties, if it is known.", "mm", "s", False),
        ),
        outputs=(
            Output("section_limit", "Largest shear force that the joint can take at all.", "kN", "V_max"),
            Output("needed_ties", "Area of all legs that is needed for each metre of height.", "mm**2/m", "a_n"),
            Output(
                "largest_spacing",
                "Largest spacing of the given ties for this shear force. Left out if the concrete is enough.",
                "mm",
                "s_n",
            ),
            Output("capacity", "Shear strength. Only with spacing.", "kN", "V_u"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("concrete_part", "Share of the concrete.", "kN", "V_cj"),
            Output("axial_part", "Share of the axial force.", "kN", "V_N"),
            Output("tie_part", "Share of the ties.", "kN", "V_s"),
            Output("joint_width", "Width of the joint that counts.", "mm", "b_j"),
            Output("beam_factor", "Factor for beams on four sides.", "1", "η_j"),
        ),
        formulas=(
            "V_u = min(V_cj + V_N + V_s, V_max), η = V_j/V_u, γ_RE = 0.85",
            "V_max = 0.3·η_j·β_c·f_c·b_j·h_c/γ_RE",
            "V_cj = 1.1·η_j·f_t·b_j·h_c/γ_RE, V_N = 0.05·η_j·N·(b_j/b_c)/γ_RE with N ≤ 0.5·f_c·b_c·h_c",
            "intensity 9: V_cj with 0.9 for 1.1, V_N = 0",
            "V_s = f_yv·A_v·(h_b0 − a'_s)/(s·γ_RE), A_v = n·π·d_v²/4",
            "b_j = b_c for b_b ≥ b_c/2, else min(b_b + 0.5·h_c, b_c)",
            "e_0 > 0: b_j = min(b_b + 0.5·h_c, 0.5·b_b + 0.5·b_c + 0.25·h_c − e_0, b_c)",
            "η_j = 1.50 (1.25 at intensity 9) for beams on four sides under a cast slab, else 1.0",
            "a_n = max(γ_RE·(V_j − V_cj − V_N), 0)/(f_yv·(h_b0 − a'_s)), s_n = A_v/a_n",
        ),
        assumptions=("A sloping strut of concrete and the ties carry the shear force together.",),
        limitations=(
            SCOPE,
            "For rectangular columns. Round columns and beams wider than the column have rules of their own.",
            "The ties must also meet R-6004.",
            "The strengths of beams and columns are checked apart from this.",
        ),
        sources=(
            gb50010("11.6.3, 11.6.4", "Limit of the section and strength of the joint."),
            gb50010("11.1.6", "Factor 0.85 for joints in shear."),
        ),
        related=(
            "mechanical/R-6001",
            "mechanical/R-6004",
            "mechanical/R-6005",
            "mechanical/R-4303",
        ),
        formula=_formula,
    )
)

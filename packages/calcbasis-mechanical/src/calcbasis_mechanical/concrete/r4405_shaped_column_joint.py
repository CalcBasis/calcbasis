"""mechanical/R-4405 — Joints of frames with specially shaped columns (JGJ 149)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)
from ._shaped import GAMMA_SHAPED, QUAKE, SCOPE_SHAPED, TIES, between, jgj149, limbs

CALC_ID = "mechanical/R-4405"
# tables 5.3.2-1, 5.3.2-2 and 5.3.4-1
BY_AXIAL = ((0.3, 1.00), (0.4, 0.98), (0.5, 0.95), (0.6, 0.90), (0.7, 0.88), (0.8, 0.86), (0.9, 0.84))
BY_DEPTH = ((600.0, 1.00), (700.0, 0.90), (800.0, 0.85), (900.0, 0.80), (1000.0, 0.75))
STEPS = (0.0, 300.0, 400.0, 500.0, 600.0, 700.0)
CROSSING = {
    "l": (1.00, 1.05, 1.10, 1.10, 1.10, 1.10),
    "t": (1.00, 1.25, 1.30, 1.35, 1.40, 1.40),
    "cross": (1.00, 1.40, 1.45, 1.50, 1.55, 1.55),
}
FIBRES = {"none": 1.0, "polypropylene": 1.1, "steel": 1.2}


def _formula(v, ctx):
    hc, bc, bf, hf = v["limb_length"], v["limb_thickness"], v["cross_length"], v["cross_thickness"]
    limbs(CALC_ID, ctx, ((hc, bc), (bf, hf)))
    if hc > 1000.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the limb is {hc:.4g} mm long. Table 5.3.2-2 ends at 1000 mm.",
            hint="Use a shorter limb.",
        )
    fc, ft = CONCRETE[v["concrete"]][:2]
    quake = v["seismic"] == "yes"
    area = bc * hc + hf * (bf - bc)
    ratio = 1000.0 * v["force"] / (fc * area)
    if ratio > 0.9 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force ratio is {ratio:.3g}. Table 5.3.2-1 ends at 0.9.",
            hint="Use a larger column.",
        )
    table = tuple(zip(STEPS, CROSSING[v["shape"]], strict=True))
    if bf >= hc and hf >= bc:
        crossing = between(table, hc - bc)
    elif bf >= hc:
        crossing = 1.0 + (between(table, hc - hf) - 1.0) * hf / bc
    elif hf >= bc:
        crossing = 1.0 + (between(table, bf - bc) - 1.0) * bf / hc
    else:
        crossing = 1.0 + (between(table, bf - hf) - 1.0) * bf * hf / (bc * hc)
    axial = between(BY_AXIAL, ratio) if quake else 1.0
    depth = between(BY_DEPTH, hc)
    fibre = FIBRES[v["fibres"]]
    gamma = GAMMA_SHAPED if quake else 1.0
    helped = fibre * axial * crossing * depth * bc * hc / 1000.0
    top = (0.21 if quake else 0.26) * helped * fc / gamma
    if v["beam_depth"] <= v["top_cover"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: top_cover must be below beam_depth.",
            hint="beam_depth is the effective depth of the beams.",
        )
    concrete = (1.1 if quake else 1.38) * (1.0 + 0.3 * min(ratio, 0.3)) * helped * ft / gamma
    bars = v["tie_legs"] * math.pi * v["tie_diameter"] ** 2 / 4.0 / v["tie_spacing"]
    ties = stirrup_strength(v["stirrup_steel"]) * bars * (v["beam_depth"] - v["top_cover"]) / gamma / 1000.0
    strength = min(concrete + ties, top)
    use = 100.0 * v["shear"] / strength
    if v["shear"] > top * (1.0 + 1e-9):
        ctx.warn("section_too_small", "The shear force is above the limit of the joint. More ties do not help.")
    elif use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The joint is too weak. Use more ties, fibres or a larger column.")
    return {
        "utilization": use,
        "strength": strength,
        "section_limit": top,
        "concrete_part": concrete,
        "tie_part": ties,
        "crossing_factor": crossing,
        "axial_factor": axial,
        "depth_factor": depth,
        "axial_ratio": ratio,
        "area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Joints of frames with specially shaped columns (JGJ 149)",
        version="1.0.0",
        summary="Shear strength of the joint between frame beams and an L-, T- or cross-shaped column, with the help of the crossing limb, the axial force, the ties and fibres, to JGJ 149.",
        keywords=(
            "beam-column joint",
            "specially shaped column",
            "joint shear",
            "crossing limb",
            "fibre concrete",
            "ties",
            "异形柱节点",
            "核心区受剪",
            "正交肢影响系数",
            "梁柱节点",
            "纤维混凝土",
            "JGJ 149",
        ),
        inputs=(
            Param("shape", "Shape of the column section.", kind="choice", choices=("l", "t", "cross")),
            positive("shear", "Shear force in the joint, design value (5.3.5).", "kN", "V_j"),
            not_negative(
                "force",
                "Axial compression at the foot of the column above, design value. Enter 0 for tension.",
                "kN",
                "N",
            ),
            positive(
                "limb_length",
                "Length of the limb in the direction of the beams, the whole side of the section.",
                "mm",
                "h_c",
            ),
            positive("limb_thickness", "Thickness of this limb.", "mm", "b_c"),
            positive(
                "cross_length",
                "Length of the crossing limb, the whole side. For T and cross only the symmetric part counts.",
                "mm",
                "b_f",
            ),
            positive("cross_thickness", "Thickness of the crossing limb.", "mm", "h_f"),
            positive("beam_depth", "Effective depth of the beams, the mean of both sides.", "mm", "h_b0"),
            Param(
                "top_cover",
                "Distance from the edge of the beam to the centre of its bars under compression.",
                unit="mm",
                symbol="a'_s",
                default=40.0,
                default_reason="one layer of bars",
                hard_min=15.0,
                hard_max=120.0,
            ),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            *TIES,
            Param(
                "fibres",
                "Fibres in the concrete of the joint: polypropylene 0.1 % or steel 1 % by volume.",
                kind="choice",
                choices=("none", "polypropylene", "steel"),
                default="none",
                default_reason="plain concrete",
            ),
            QUAKE,
        ),
        outputs=(
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("strength", "Shear strength of the joint.", "kN", "V_u"),
            Output("section_limit", "Limit of the section.", "kN", "V_max"),
            Output("concrete_part", "Part of the concrete.", "kN", "V_t"),
            Output("tie_part", "Part of the ties.", "kN", "V_s"),
            Output("crossing_factor", "Factor of the crossing limb.", "1", "ζ_v"),
            Output("axial_factor", "Factor of the axial force ratio.", "1", "ζ_N"),
            Output("depth_factor", "Factor of the depth of the joint.", "1", "ζ_h"),
            Output("axial_ratio", "Axial force ratio.", "1", "μ_N"),
            Output("area", "Area of the column section.", "mm**2", "A"),
        ),
        formulas=(
            "V_u = min(V_t + V_s, V_max), b_j = b_c, h_j = h_c, γ_RE = 0.85 with an earthquake, otherwise 1",
            "V_max = 0.26·α·ζ_v·ζ_h·f_c·b_j·h_j; with an earthquake 0.21·α·ζ_N·ζ_v·ζ_h·f_c·b_j·h_j/γ_RE",
            "V_t = 1.38·α·(1 + 0.3·N/(f_c·A))·ζ_v·ζ_h·f_t·b_j·h_j; with an earthquake 1.1·α·ζ_N·(…)/γ_RE; N ≤ 0.3·f_c·A",
            "V_s = f_yv·A_svj/s·(h_b0 − a'_s)/γ_RE",
            "ζ_v from Table 5.3.4-1; with unequal limbs 1 + (ζ_v − 1)·h_f/b_c, 1 + (ζ_v − 1)·b_f/h_c or 1 + (ζ_v − 1)·b_f·h_f/(b_c·h_c)",
            "α = 1, with polypropylene fibres 1.1, with steel fibres 1.2",
        ),
        assumptions=(
            "The beams are as wide as the limb or stand out by less than 50 mm on each side.",
            "Beams that cross the joint do not help.",
        ),
        limitations=(
            SCOPE_SHAPED,
            "Z-shaped columns, and T-shaped columns in the direction of their flange, are not covered.",
            "The shear force V_j with an earthquake must have the factor η_jb of 5.3.5.",
            "The last values of the table of the crossing limb are also used for longer limbs.",
        ),
        sources=(
            jgj149("5.3.2 to 5.3.4", "Limit, strength and factors of the joint."),
            gb50010("4.1.4 and 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-6001",
            "mechanical/R-6002",
            "mechanical/R-4403",
        ),
        formula=_formula,
    )
)

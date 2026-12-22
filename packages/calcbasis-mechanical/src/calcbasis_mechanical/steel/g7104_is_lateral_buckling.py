"""mechanical/G-7104 — laterally unbraced cold-formed beams, IS 801:1975."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._is801 import KSC, NOTE_LOADS, POS, SP_6_5, E, is_801, yield_param

CALC_ID = "mechanical/G-7104"


def _formula(v, ctx):
    fy, modulus = v["yield_strength"] / KSC, v["section_modulus"]
    ratio = v["end_moment_ratio"]
    cb = 1.0 if ratio is None else min(2.3, 1.75 + 1.05 * ratio + 0.3 * ratio**2)
    shape = v["depth"] * v["flange_inertia"] / modulus
    parameter = v["unbraced_length"] ** 2 / shape
    k = 1.0 if v["section_type"] == "i_or_channel" else 0.5
    euler = k * math.pi**2 * E * cb
    lower, upper = 0.36 * euler / fy, 1.8 * euler / fy
    if parameter <= lower:
        lateral = 0.6 * fy
    elif parameter < upper:
        lateral = min(0.6 * fy, 2.0 / 3.0 * fy - fy**2 * parameter / (5.4 * euler))
    else:
        lateral = 0.6 * euler / parameter
    allowed = lateral
    if v["flange_allowable_stress"] is not None:
        allowed = min(allowed, v["flange_allowable_stress"] / KSC)
    effective = modulus if v["effective_modulus"] is None else v["effective_modulus"]
    out = {
        "allowable_stress": allowed * KSC,
        "allowable_moment": allowed * KSC * effective / 1e6,
        "full_stress_length": math.sqrt(lower * shape),
        "lateral_buckling_stress": lateral * KSC,
        "lateral_parameter": parameter,
        "lower_limit": lower,
        "upper_limit": upper,
        "bending_coefficient": cb,
    }
    if v["moment"] is not None:
        out["utilization"] = v["moment"] / out["allowable_moment"]
        if out["utilization"] > 1.0:
            ctx.warn("moment_exceeded", "The moment is above the allowable moment.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral buckling of cold-formed beams (IS 801)",
        version="1.0.0",
        summary=(
            "Allowable bending stress and moment of a laterally unbraced cold-formed I-, channel or Z-beam, and the "
            "brace spacing that keeps the full stress, by the Indian standard IS 801:1975, which follows the 1968 AISI "
            "specification."
        ),
        keywords=(
            "IS 801 laterally unbraced beam",
            "cold-formed purlin lateral buckling",
            "Z purlin allowable bending stress",
            "brace spacing light gauge beam",
            "channel beam lateral torsional buckling allowable stress",
            "冷弯型钢 侧扭屈曲 檩条",
            "IS 801 受弯 侧向支撑间距",
        ),
        inputs=(
            Param(
                "section_type",
                "i_or_channel: I-section symmetrical about its web, or symmetrical channel. z: point-symmetric Z.",
                kind="choice",
                choices=("i_or_channel", "z"),
            ),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **POS),
            Param(
                "section_modulus",
                "Section modulus of the full section for the compression fibre, bending about the axis perpendicular to "
                "the web.",
                unit="mm^3",
                symbol="S_xc",
                **POS,
            ),
            Param(
                "flange_inertia",
                "Moment of inertia of the compression part of the section about the axis of the whole section parallel "
                "to the web. Half of I_y for equal flanges.",
                unit="mm^4",
                symbol="I_yc",
                **POS,
            ),
            Param("unbraced_length", "Distance between lateral braces.", unit="mm", symbol="L", **POS),
            yield_param(),
            Param(
                "end_moment_ratio",
                "Smaller over larger end moment M_1/M_2 of the unbraced length, positive for reverse curvature. Leave it "
                "out if a moment within the length is larger than both, or if axial compression acts as well; C_b is "
                "then 1.",
                symbol="M_1/M_2",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "flange_allowable_stress",
                "Allowable stress of an unstiffened compression flange, from mechanical/G-7101.",
                unit="MPa",
                symbol="F_c",
                required=False,
                **POS,
            ),
            Param(
                "effective_modulus",
                "Section modulus with effective widths, for the allowable moment. Left out, S_xc is used.",
                unit="mm^3",
                symbol="S_e",
                required=False,
                **POS,
            ),
            Param("moment", "Largest bending moment.", unit="kN*m", symbol="M", required=False, **POS),
        ),
        outputs=(
            Output("allowable_moment", "Allowable bending moment.", "kN*m", "M_a"),
            Output("allowable_stress", "Allowable compressive bending stress.", "MPa", "F_b"),
            Output("utilization", "Moment over allowable moment.", "1", "U"),
            Output("full_stress_length", "Largest brace spacing with 0.6 F_y.", "mm", "L_0"),
            Output("lateral_buckling_stress", "Stress limit of lateral buckling alone.", "MPa", "F_bL"),
            Output("lateral_parameter", "L²·S_xc/(d·I_yc).", "1", "λ_b", intermediate=True),
            Output("lower_limit", "Parameter up to which 0.6 F_y holds.", "1", "λ_1", intermediate=True),
            Output("upper_limit", "Parameter from which buckling is elastic.", "1", "λ_2", intermediate=True),
            Output("bending_coefficient", "Bending coefficient.", "1", "C_b", intermediate=True),
        ),
        formulas=(
            "λ_b = L²·S_xc/(d·I_yc)",
            "λ_1 = 0.36·π²·E·C_b/F_y",
            "λ_2 = 1.8·π²·E·C_b/F_y",
            "F_b = (2/3)·F_y − F_y²·λ_b/(5.4·π²·E·C_b)",
            "F_b = 0.6·π²·E·C_b/λ_b",
            "C_b = 1.75 + 1.05·(M_1/M_2) + 0.3·(M_1/M_2)² ≤ 2.3",
        ),
        assumptions=(
            "The first formula for F_b applies between λ_1 and λ_2, the second from λ_2 on.",
            "For a Z-section all four constants with π²E are halved.",
            "C_b = 1 is used where a moment within the length is larger than the end moments. The code prints that the "
            "ratio M_1/M_2 is then one, which would give 2.3; it also says that C_b = 1 is always conservative.",
            NOTE_LOADS,
        ),
        limitations=(
            "Not for multiple-web decks, U-, box or closed sections, or curved members.",
            "Brace forces, web crippling and shear are separate checks.",
            "This is the allowable stress method of 1975, not the current AISI S100.",
        ),
        sources=(is_801("6.1, 6.3"), SP_6_5),
        related=("mechanical/G-7101", "mechanical/G-7109", "mechanical/G-7110", "mechanical/G-7010"),
        formula=_formula,
    )
)

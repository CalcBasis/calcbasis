"""mechanical/G-4402 — lateral bracing of beams, AISC 360 appendix 6.3.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4402"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_APP6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, appendix 6 (Member stability bracing), "
    "section 6.3.1 (Lateral bracing of beams)",
    publisher="AISC",
    license_status="method_cited",
    note="Panel bracing: V_br = 0.01·(M_r·C_d/h_o) and β_br = (1/φ)·(4·M_r·C_d/(L_br·h_o)). Point bracing: "
    "P_br = 0.02·(M_r·C_d/h_o) and β_br = (1/φ)·(10·M_r·C_d/(L_br·h_o)). φ = 0.75 (LRFD); Ω = 2.00 replaces "
    "1/φ for ASD. C_d = 1.0, or 2.0 for the brace closest to the inflection point of a beam in reverse "
    "curvature. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)

KINDS = {"panel": (0.01, 4.0), "point": (0.02, 10.0)}


def _formula(v, ctx):
    if v["bracing_type"] not in KINDS:
        raise CalcError("invalid_value", "bracing_type must be panel or point.", hint="Use 'panel' or 'point'.")
    if v["design_basis"] not in ("LRFD", "ASD"):
        raise CalcError("invalid_value", "design_basis must be LRFD or ASD.", hint="Use 'LRFD' or 'ASD'.")
    factor = 1.0 / 0.75 if v["design_basis"] == "LRFD" else 2.0
    strength_coeff, stiffness_coeff = KINDS[v["bracing_type"]]
    flange_force = v["required_moment"] * 1.0e3 * v["curvature_factor"] / v["flange_centroid_distance"]
    strength = strength_coeff * flange_force
    stiffness = factor * stiffness_coeff * flange_force / (v["unbraced_length"] * 1000.0)
    out = {"required_strength": strength, "required_stiffness": stiffness, "flange_force": flange_force}
    if v["provided_stiffness"] is not None:
        out["stiffness_utilization"] = stiffness / v["provided_stiffness"]
        if out["stiffness_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "brace_stiffness_insufficient",
                f"The brace provides {v['provided_stiffness']:.2f} kN/mm; {stiffness:.2f} kN/mm is required.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral bracing of beams: required strength and stiffness (AISC 360 appendix 6.3.1)",
        version="1.0.0",
        summary=(
            "Strength and stiffness that a lateral brace needs in order to hold the compression flange of a "
            "beam, by AISC 360 appendix 6.3.1. The flange force is taken as M_r·C_d/h_o. Panel bracing needs "
            "1 % of it and a stiffness of 4 times it over L_br; point bracing needs 2 % and 10 times."
        ),
        keywords=(
            "AISC 360",
            "beam bracing",
            "lateral bracing",
            "stability bracing",
            "brace stiffness",
            "compression flange brace",
            "appendix 6",
            "nodal bracing",
            "美标",
            "梁侧向支撑",
            "支撑刚度",
            "支撑力",
            "受压翼缘支撑",
        ),
        inputs=(
            Param(
                "bracing_type",
                "panel (formerly relative) or point (formerly nodal) bracing.",
                kind="choice",
                choices=("panel", "point"),
            ),
            Param(
                "required_moment",
                "Required flexural strength of the beam within the braced panel or at the brace.",
                unit="kN*m",
                symbol="M_r",
                **_POS,
            ),
            Param("flange_centroid_distance", "Distance between flange centroids.", unit="mm", symbol="h_o", **_POS),
            Param("unbraced_length", "Unbraced length between brace points.", unit="m", symbol="L_br", **_POS),
            Param(
                "curvature_factor",
                "1.0, or 2.0 for the brace closest to the inflection point of a beam bent in reverse curvature.",
                unit="1",
                symbol="C_d",
                default=1.0,
                default_reason="single curvature",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param(
                "provided_stiffness",
                "Stiffness that the brace provides, in the lateral direction at the compression flange. Optional.",
                unit="kN/mm",
                symbol="β_act",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "required_strength", "Required shear (panel) or axial (point) strength of the bracing.", "kN", "P_br"
            ),
            Output("required_stiffness", "Required stiffness of the bracing.", "kN/mm", "β_br"),
            Output("stiffness_utilization", "β_br/β_act, when the provided stiffness is given.", "1"),
            Output("flange_force", "M_r·C_d/h_o.", "kN", intermediate=True),
        ),
        formulas=(
            "panel bracing: V_br = 0.01·(M_r·C_d/h_o),   β_br = (1/φ)·(4·M_r·C_d/(L_br·h_o))",
            "point bracing: P_br = 0.02·(M_r·C_d/h_o),   β_br = (1/φ)·(10·M_r·C_d/(L_br·h_o))",
            "φ = 0.75 (LRFD);   ASD: Ω = 2.00 in place of 1/φ",
        ),
        assumptions=(
            "The brace is attached near the compression flange and acts perpendicular to the beam.",
            "L_br is not less than the unbraced length the beam needs to develop M_r.",
        ),
        limitations=(
            "Torsional bracing (cross-frames, diaphragms) follows appendix 6.3.2, not this calculation.",
            "Both flanges need bracing near an inflection point; an inflection point is not a brace point.",
        ),
        sources=(AISC_APP6,),
        related=("mechanical/G-4401", "mechanical/G-3001", "mechanical/G-4405"),
        formula=_formula,
    )
)

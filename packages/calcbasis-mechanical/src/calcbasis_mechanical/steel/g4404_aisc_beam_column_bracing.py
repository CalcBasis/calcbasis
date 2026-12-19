"""mechanical/G-4404 — lateral bracing of beam-columns, AISC 360 appendix 6.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g4401_aisc_column_bracing import KINDS as COLUMN_KINDS
from .g4401_aisc_column_bracing import stiffness_factor
from .g4402_aisc_beam_bracing import KINDS as BEAM_KINDS

CALC_ID = "mechanical/G-4404"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_APP6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, appendix 6 (Member stability bracing), "
    "section 6.4 (Beam-column bracing)",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 6.4 (a), (b), (d); equations A-6-1 to A-6-8 of sections 6.2 and 6.3.1",
    note="The axial part follows 6.2 and the flexural part 6.3. Panel bracing: required strength = A-6-1 + A-6-5 "
    "= 0.005·P_r + 0.01·M_r·C_d/h_o, required stiffness = A-6-2 + A-6-6 = (1/φ)·(2·P_r + 4·M_r·C_d/h_o)/L_br. "
    "Point bracing: A-6-3 + A-6-7 = 0.01·P_r + 0.02·M_r·C_d/h_o and A-6-4 + A-6-8 = (1/φ)·(8·P_r + "
    "10·M_r·C_d/h_o)/L_br, with L_br the actual unbraced length (the 'need not be taken less than' provisions of "
    "6.2.2 and 6.3.1b do not apply). φ = 0.75 (LRFD); Ω = 2.00 replaces 1/φ for ASD. Torsional bracing for "
    "flexure (6.4(c)) is combined to suit the actual details. When both flanges are in compression, both need "
    "lateral bracing or a combination of lateral and torsional bracing (6.4(d)). Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    kind = v["bracing_type"]
    if kind not in COLUMN_KINDS:
        raise CalcError("invalid_value", "bracing_type must be panel or point.", hint="Use 'panel' or 'point'.")
    factor = stiffness_factor(v["design_basis"])
    length = v["unbraced_length"] * 1000.0
    col_s, col_k = COLUMN_KINDS[kind]
    beam_s, beam_k = BEAM_KINDS[kind]
    flange_force = v["required_moment"] * 1.0e3 * v["curvature_factor"] / v["flange_centroid_distance"]
    out = {
        "flange_force": flange_force,
        "axial_strength": col_s * v["required_axial"],
        "flexure_strength": beam_s * flange_force,
        "axial_stiffness": factor * col_k * v["required_axial"] / length,
        "flexure_stiffness": factor * beam_k * flange_force / length,
    }
    out["required_strength"] = out["axial_strength"] + out["flexure_strength"]
    out["required_stiffness"] = out["axial_stiffness"] + out["flexure_stiffness"]
    if v["provided_stiffness"] is not None:
        out["stiffness_utilization"] = out["required_stiffness"] / v["provided_stiffness"]
        if out["stiffness_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "brace_stiffness_insufficient",
                f"The brace provides {v['provided_stiffness']:.2f} kN/mm; {out['required_stiffness']:.2f} kN/mm "
                "is required.",
            )
    if v["provided_strength"] is not None:
        out["strength_utilization"] = out["required_strength"] / v["provided_strength"]
        if out["strength_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "brace_strength_insufficient",
                f"The brace provides {v['provided_strength']:.2f} kN; {out['required_strength']:.2f} kN is required.",
            )
    if v["both_flanges_compressed"] == "yes":
        ctx.warn(
            "both_flanges_compressed",
            "Axial force and bending put both flanges in compression: brace both flanges laterally, or restrain "
            "both by lateral plus torsional bracing (appendix 6.4(d)).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam-column bracing: required strength and stiffness (AISC 360 appendix 6.4)",
        version="1.0.0",
        summary=(
            "Strength and stiffness that a lateral brace needs in order to hold a member carrying both axial "
            "compression and bending, by AISC 360 appendix 6.4. The column part (appendix 6.2) and the beam part "
            "(appendix 6.3.1) are each worked out and added, for panel or point bracing, with the actual unbraced "
            "length."
        ),
        keywords=(
            "AISC 360",
            "beam-column bracing",
            "beam column brace",
            "stability bracing",
            "brace stiffness",
            "appendix 6",
            "lateral bracing",
            "point bracing",
            "panel bracing",
            "美标",
            "压弯构件支撑",
            "梁柱支撑",
            "支撑刚度",
            "支撑力",
            "侧向支撑要求",
        ),
        inputs=(
            Param(
                "bracing_type",
                "panel (formerly relative) or point (formerly nodal) bracing.",
                kind="choice",
                choices=("panel", "point"),
            ),
            Param(
                "required_axial",
                "Required axial compression of the member within the panel or next to the brace.",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
            ),
            Param(
                "required_moment",
                "Required flexural strength of the member within the panel or next to the brace.",
                unit="kN*m",
                symbol="M_r",
                hard_min=0.0,
            ),
            Param("flange_centroid_distance", "Distance between flange centroids.", unit="mm", symbol="h_o", **_POS),
            Param(
                "unbraced_length",
                "Actual unbraced length between brace points.",
                unit="m",
                symbol="L_br",
                **_POS,
            ),
            Param(
                "curvature_factor",
                "1.0, or 2.0 for the brace closest to the inflection point of a member bent in reverse curvature.",
                unit="1",
                symbol="C_d",
                default=1.0,
                default_reason="single curvature",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param(
                "both_flanges_compressed",
                "Do axial force and bending together put both flanges in compression?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="one flange in tension",
            ),
            Param(
                "provided_stiffness",
                "Stiffness that the brace provides. Optional.",
                unit="kN/mm",
                symbol="β_act",
                required=False,
                **_POS,
            ),
            Param(
                "provided_strength",
                "Available strength of the brace. Optional.",
                unit="kN",
                symbol="R_act",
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
            Output("strength_utilization", "P_br over the provided strength, when given.", "1"),
            Output("axial_strength", "Axial part of the strength (A-6-1 or A-6-3).", "kN", intermediate=True),
            Output("flexure_strength", "Flexural part of the strength (A-6-5 or A-6-7).", "kN", intermediate=True),
            Output("axial_stiffness", "Axial part of the stiffness (A-6-2 or A-6-4).", "kN/mm", intermediate=True),
            Output("flexure_stiffness", "Flexural part of the stiffness (A-6-6 or A-6-8).", "kN/mm", intermediate=True),
            Output("flange_force", "M_r·C_d/h_o.", "kN", intermediate=True),
        ),
        formulas=(
            "panel: V_br = 0.005·P_r + 0.01·M_r·C_d/h_o",
            "panel: β_br = (1/φ)·(2·P_r + 4·M_r·C_d/h_o)/L_br",
            "point: P_br = 0.01·P_r + 0.02·M_r·C_d/h_o",
            "point: β_br = (1/φ)·(8·P_r + 10·M_r·C_d/h_o)/L_br",
            "φ = 0.75 (LRFD);   ASD: Ω = 2.00 in place of 1/φ",
        ),
        assumptions=(
            "The brace acts laterally near the compression flange, perpendicular to the member.",
            "L_br is the actual unbraced length, as appendix 6.4(b) requires for beam-columns.",
        ),
        limitations=(
            "Torsional bracing for the flexural part (appendix 6.4(c)) is not combined here; see G-4403.",
            "This follows the 2016 edition; AISC 360-22 was not read, so check the edition your project uses.",
        ),
        sources=(AISC_APP6,),
        related=("mechanical/G-4401", "mechanical/G-4402", "mechanical/G-4403"),
        formula=_formula,
    )
)

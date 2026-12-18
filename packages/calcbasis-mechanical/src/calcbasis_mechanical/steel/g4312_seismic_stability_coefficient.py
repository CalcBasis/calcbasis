"""mechanical/G-4312 — seismic stability coefficient θ for P-delta effects, ASCE 7 section 12.8.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4312"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

ASCE_7 = Source(
    title="ASCE/SEI 7, Minimum Design Loads and Associated Criteria for Buildings and Other Structures, "
    "section 12.8.7 (P-delta effects)",
    publisher="ASCE",
    license_status="method_cited",
    note="θ = P_x·Δ·I_e/(V_x·h_sx·C_d). P-delta effects need not be considered where θ ≤ 0.10. θ shall not "
    "exceed θ_max = 0.5/(β·C_d) ≤ 0.25. Between the two, displacements and member forces are multiplied by "
    "1.0/(1 − θ). Method cited; text not reproduced. Written from memory of the 2010 and 2016 editions.",
)


def _formula(v, ctx):
    theta = (
        v["vertical_load"]
        * v["design_drift"]
        * v["importance_factor"]
        / (v["story_shear"] * v["story_height"] * 1000.0 * v["deflection_amplification"])
    )
    theta_max = min(0.5 / (v["shear_ratio"] * v["deflection_amplification"]), 0.25)
    out = {"stability_coefficient": theta, "limit": theta_max, "utilization": theta / theta_max}
    if theta > theta_max * (1.0 + 1e-9):
        ctx.warn(
            "potentially_unstable",
            f"θ = {theta:.3f} is above θ_max = {theta_max:.3f}: the structure is potentially unstable and has "
            "to be redesigned.",
        )
    elif theta > 0.10 + 1e-12:
        out["amplifier"] = 1.0 / (1.0 - theta)
        ctx.warn(
            "p_delta_required",
            f"θ = {theta:.3f} is above 0.10: P-delta effects have to be included; displacements and member "
            f"forces may be multiplied by {out['amplifier']:.3f}.",
        )
    else:
        out["amplifier"] = 1.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic stability coefficient θ for P-delta effects (ASCE 7 12.8.7)",
        version="1.0.0",
        summary=(
            "Stability coefficient of a story under seismic design forces by ASCE 7 section 12.8.7: "
            "θ = P_x·Δ·I_e/(V_x·h_sx·C_d). At 0.10 or less P-delta effects may be ignored; above "
            "θ_max = 0.5/(β·C_d), capped at 0.25, the structure has to be redesigned; in between, forces and "
            "displacements are amplified by 1/(1 − θ)."
        ),
        keywords=(
            "ASCE 7",
            "stability coefficient",
            "theta",
            "P-delta",
            "seismic drift",
            "12.8.7",
            "story drift",
            "theta max",
            "抗震",
            "稳定系数",
            "重力二阶效应",
            "层间位移",
            "二阶效应判别",
        ),
        inputs=(
            Param(
                "vertical_load",
                "Total vertical design load at and above the level, with load factors not above 1.0.",
                unit="kN",
                symbol="P_x",
                **_POS,
            ),
            Param(
                "design_drift", "Design story drift Δ (already amplified by C_d/I_e).", unit="mm", symbol="Δ", **_POS
            ),
            Param("story_shear", "Seismic shear force acting between the two levels.", unit="kN", symbol="V_x", **_POS),
            Param("story_height", "Story height below the level.", unit="m", symbol="h_sx", **_POS),
            Param(
                "deflection_amplification",
                "Deflection amplification factor of the seismic system.",
                unit="1",
                symbol="C_d",
                **_POS,
            ),
            Param(
                "importance_factor",
                "Seismic importance factor.",
                unit="1",
                symbol="I_e",
                default=1.0,
                default_reason="risk category I or II",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "shear_ratio",
                "Ratio of shear demand to shear capacity of the story.",
                unit="1",
                symbol="β",
                default=1.0,
                default_reason="conservative value allowed by the standard",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("stability_coefficient", "Stability coefficient of the story.", "1", "θ"),
            Output("utilization", "θ/θ_max.", "1"),
            Output("limit", "Largest value allowed, 0.5/(β·C_d) but not above 0.25.", "1", "θ_max", intermediate=True),
            Output("amplifier", "1/(1 − θ) where 0.10 < θ ≤ θ_max, otherwise 1.", "1", intermediate=True),
        ),
        formulas=(
            "θ = P_x·Δ·I_e/(V_x·h_sx·C_d)",
            "θ_max = 0.5/(β·C_d) ≤ 0.25",
            "0.10 < θ ≤ θ_max: multiply displacements and member forces by 1/(1 − θ)",
        ),
        assumptions=("Δ is the design story drift from the elastic drift times C_d/I_e, at the centre of mass.",),
        limitations=(
            "Where P-delta is already in an automated analysis, the limit θ_max still applies, with θ divided by (1 + θ).",
            "Written from memory of the standard; check the edition in force.",
        ),
        sources=(ASCE_7,),
        related=("mechanical/G-4302", "mechanical/G-4305", "mechanical/G-4306"),
        formula=_formula,
    )
)

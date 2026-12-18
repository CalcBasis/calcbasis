"""mechanical/G-4401 — lateral bracing of columns, AISC 360 appendix 6.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4401"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_APP6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, appendix 6 (Member stability bracing), "
    "section 6.2 (Column bracing)",
    publisher="AISC",
    license_status="method_cited",
    note="Panel bracing: V_br = 0.005·P_r and β_br = (1/φ)·(2·P_r/L_br) (LRFD) or Ω·(2·P_r/L_br) (ASD). Point "
    "bracing: P_br = 0.01·P_r and β_br = (1/φ)·(8·P_r/L_br) or Ω·(8·P_r/L_br). φ = 0.75, Ω = 2.00. Method "
    "cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)

KINDS = {"panel": (0.005, 2.0), "point": (0.01, 8.0)}


def stiffness_factor(design_basis):
    """1/φ for LRFD or Ω for ASD."""
    if design_basis == "LRFD":
        return 1.0 / 0.75
    if design_basis == "ASD":
        return 2.0
    raise CalcError("invalid_value", "design_basis must be LRFD or ASD.", hint="Use 'LRFD' or 'ASD'.")


def _formula(v, ctx):
    if v["bracing_type"] not in KINDS:
        raise CalcError("invalid_value", "bracing_type must be panel or point.", hint="Use 'panel' or 'point'.")
    strength_coeff, stiffness_coeff = KINDS[v["bracing_type"]]
    factor = stiffness_factor(v["design_basis"])
    length = v["unbraced_length"] * 1000.0
    strength = strength_coeff * v["required_axial"]
    stiffness = factor * stiffness_coeff * v["required_axial"] / length
    out = {"required_strength": strength, "required_stiffness": stiffness}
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
        name="Column bracing: required strength and stiffness (AISC 360 appendix 6.2)",
        version="1.0.0",
        summary=(
            "Strength and stiffness that a brace needs in order to hold a column at a brace point, by AISC 360 "
            "appendix 6.2. Panel bracing (a diagonal or shear panel between adjacent brace points) needs 0.5 % "
            "of the column force and 2·P_r/L_br of stiffness; point bracing (an independent brace at one "
            "point) needs 1 % and 8·P_r/L_br. The stiffness is divided by φ = 0.75 or multiplied by Ω = 2.00."
        ),
        keywords=(
            "AISC 360",
            "column bracing",
            "stability bracing",
            "brace stiffness",
            "brace strength",
            "nodal bracing",
            "relative bracing",
            "appendix 6",
            "美标",
            "柱侧向支撑",
            "支撑刚度",
            "支撑力",
            "稳定支撑",
        ),
        inputs=(
            Param(
                "bracing_type",
                "panel: controls the movement of one brace point relative to the next (formerly relative "
                "bracing); point: controls one point without reference to the others (formerly nodal bracing).",
                kind="choice",
                choices=("panel", "point"),
            ),
            Param(
                "required_axial",
                "Required axial strength of the column within the braced panel or at the brace.",
                unit="kN",
                symbol="P_r",
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Unbraced length of the column between brace points.",
                unit="m",
                symbol="L_br",
                **_POS,
            ),
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param(
                "provided_stiffness",
                "Stiffness that the brace provides, perpendicular to the column. Optional.",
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
        ),
        formulas=(
            "panel bracing: V_br = 0.005·P_r,   β_br = (1/φ)·(2·P_r/L_br)",
            "point bracing: P_br = 0.01·P_r,   β_br = (1/φ)·(8·P_r/L_br)",
            "φ = 0.75 (LRFD);   ASD: Ω = 2.00 in place of 1/φ",
        ),
        assumptions=(
            "The brace is perpendicular to the column; for an inclined brace resolve its strength and stiffness.",
            "L_br is not less than the length the column needs to develop P_r; a longer effective length may be used when the brace spacing is closer than needed.",
        ),
        limitations=(
            "These forces are in addition to those from lateral loads when a second-order analysis without member imperfections is used.",
            "Beam-columns need the sum of column and beam bracing requirements (G-4402).",
        ),
        sources=(AISC_APP6,),
        related=("mechanical/G-4402", "mechanical/G-2101", "mechanical/G-4303"),
        formula=_formula,
    )
)

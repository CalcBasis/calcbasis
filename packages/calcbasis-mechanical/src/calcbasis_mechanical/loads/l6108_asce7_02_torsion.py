"""mechanical/L-6108 — accidental torsion and its amplification, ASCE 7-02 9.5.5.5.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6108"


def _formula(v, ctx):
    warn_edition(ctx)
    accidental = 0.05 * v["dimension"] * v["force"]
    inherent = v["eccentricity"] * v["force"]
    ax = 1.0
    out = {}
    if v["max_displacement"] is not None or v["other_displacement"] is not None:
        if v["max_displacement"] is None or v["other_displacement"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the amplification needs the displacements of both ends.",
                hint="Give max_displacement and other_displacement, or neither.",
            )
        big = max(v["max_displacement"], v["other_displacement"])
        mean = (v["max_displacement"] + v["other_displacement"]) / 2.0
        ratio = big / mean
        out["displacement_ratio"] = ratio
        if ratio > 1.2 * (1.0 + 1e-9):
            kind = (
                "extreme torsional irregularity (1b)" if ratio > 1.4 * (1.0 + 1e-9) else "torsional irregularity (1a)"
            )
            ctx.warn("irregular", f"The displacement ratio shows {kind}, if it also holds for the storey drifts.")
            if v["design_category"] in ("C", "D", "E", "F"):
                ax = min((ratio / 1.2) ** 2, 3.0)
    amplified = ax * accidental
    return {
        "design_torsion": inherent + amplified,
        "design_torsion_opposite": inherent - amplified,
        "accidental_torsion": accidental,
        "inherent_torsion": inherent,
        "amplification": ax,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Accidental torsion and amplification factor A_x (ASCE 7-02)",
        version="1.0.0",
        summary="Inherent and accidental torsional moment of a storey under seismic force to ASCE 7-02, with 5 percent eccentricity and the amplification factor A_x for torsional irregularity.",
        keywords=(
            "ASCE 7-02",
            "accidental torsion",
            "5 percent eccentricity",
            "torsional amplification factor Ax",
            "torsional irregularity",
            "美标地震",
            "偶然扭转",
            "扭转放大系数",
            "扭转不规则",
        ),
        inputs=(
            Param(
                "force",
                "Seismic force or storey shear.",
                unit="kN",
                symbol="F_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dimension",
                "Dimension of the building across the force.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Distance between the centres of mass and rigidity across the force.",
                unit="m",
                symbol="e",
                default=0.0,
                default_reason="Symmetric building.",
                hard_min=0.0,
            ),
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "max_displacement",
                "Displacement of one end of the floor, with accidental torsion.",
                unit="mm",
                symbol="δ_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_displacement",
                "Displacement of the other end of the floor.",
                unit="mm",
                symbol="δ_min",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_torsion", "Torsional moment, accidental part added.", "kN*m", "M_t+"),
            Output("design_torsion_opposite", "Torsional moment, accidental part subtracted.", "kN*m", "M_t-"),
            Output("accidental_torsion", "Accidental torsional moment before amplification.", "kN*m", "M_ta"),
            Output("inherent_torsion", "Torsional moment from the position of the mass.", "kN*m", "M_t0"),
            Output("amplification", "Torsional amplification factor.", "1", "A_x"),
            Output("displacement_ratio", "Largest over average displacement.", "1", "δ_max/δ_avg"),
        ),
        formulas=(
            "M_ta = 0.05 B F_x, M_t0 = e F_x",
            "A_x = (δ_max/(1.2 δ_avg))², 1 ≤ A_x ≤ 3, categories C to F with δ_max/δ_avg > 1.2",
            "M_t = M_t0 ± A_x M_ta",
        ),
        assumptions=("The diaphragm is rigid or semirigid.",),
        limitations=(
            "Light-frame construction needs no amplification.",
            "The irregularity itself is defined with storey drifts; the ratio here uses displacements of the level.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.5.5.2, Eq. 9.5.5.5.2, Table 9.5.2.3.2 types 1a and 1b",
                "Torsional moments, amplification factor and the definition of torsional irregularity.",
            ),
        ),
        related=(
            "mechanical/L-6106",
            "mechanical/L-6109",
        ),
        formula=_formula,
    )
)

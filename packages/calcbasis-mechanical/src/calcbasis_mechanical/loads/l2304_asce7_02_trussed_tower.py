"""mechanical/L-2304 — force coefficients of trussed towers, ASCE 7-02 Figure 6-22."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2304"


def tower_coefficient(section, solidity):
    if section == "square":
        return 4.0 * solidity**2 - 5.9 * solidity + 4.0
    return 3.4 * solidity**2 - 4.7 * solidity + 3.4


def _formula(v, ctx):
    warn_edition(ctx)
    solid = v["flat_area"] + v["round_area"]
    if solid <= 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the tower face has no members.", hint="Give flat_area, round_area or both."
        )
    if solid > v["gross_area"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the members are larger than the gross area of the face.",
            hint="Give the areas of one face of the segment; the gross area is its outline.",
        )
    e = solid / v["gross_area"]
    if e > 0.7:
        ctx.warn(
            "dense_face",
            "The solidity exceeds 0.7, where Figure 6-21 for open frames ends; compare the coefficients for solid shapes.",
        )
    cf = tower_coefficient(v["section"], e)
    rounded = min(0.51 * e**2 + 0.57, 1.0)
    diagonal = min(1.0 + 0.75 * e, 1.2) if v["section"] == "square" else 1.0
    base = v["velocity_pressure"] * v["gust_factor"] * cf
    force = base * (v["flat_area"] + rounded * v["round_area"])
    return {
        "solidity": e,
        "force_coefficient": cf,
        "round_member_factor": rounded,
        "diagonal_factor": diagonal,
        "force": force,
        "force_diagonal": force * diagonal,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on a trussed tower segment (ASCE 7-02)",
        version="1.0.0",
        summary="Force coefficient and wind force of a segment of a square or triangular trussed tower to ASCE 7-02 Figure 6-22, with the factors for round members and for wind along the diagonal.",
        keywords=(
            "ASCE 7-02",
            "trussed tower wind",
            "lattice tower force coefficient",
            "solidity ratio",
            "round member factor",
            "diagonal wind tower",
            "美标风荷载",
            "格构塔架风荷载",
            "塔架填充率",
            "圆形构件折减",
        ),
        inputs=(
            Param("section", "Plan shape of the tower.", kind="choice", choices=("square", "triangle")),
            Param(
                "gross_area",
                "Gross area of one face of the segment, by its outline.",
                unit="m^2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flat_area",
                "Projected solid area of angles and other flat-sided members in that face.",
                unit="m^2",
                symbol="A_flat",
                hard_min=0.0,
            ),
            Param(
                "round_area",
                "Projected solid area of round members in that face.",
                unit="m^2",
                symbol="A_round",
                default=0.0,
                default_reason="No round members.",
                hard_min=0.0,
            ),
            Param(
                "velocity_pressure",
                "Velocity pressure at the centre of the segment (mechanical/L-2007).",
                unit="kN/m^2",
                symbol="q_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gust_factor",
                "Gust effect factor (mechanical/L-2008 or L-2009).",
                symbol="G",
                default=0.85,
                default_reason="Value of 6.5.8.1 for rigid structures.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("force", "Wind force on the segment, wind normal to a face.", "kN", "F"),
            Output(
                "force_diagonal",
                "Wind force along the diagonal of a square tower; equal to the force above for a triangle.",
                "kN",
                "F_d",
            ),
            Output("force_coefficient", "Force coefficient, on the solid area of one face.", "1", "C_f"),
            Output("solidity", "Solid over gross area of one face.", "1", "ε"),
            Output("round_member_factor", "Factor for round members.", "1", "k_r"),
            Output("diagonal_factor", "Factor for wind along the diagonal.", "1", "k_d"),
        ),
        formulas=(
            "ε = (A_flat + A_round)/A_g",
            "C_f = 4.0 ε² − 5.9 ε + 4.0 (square), 3.4 ε² − 4.7 ε + 3.4 (triangle)",
            "k_r = 0.51 ε² + 0.57 ≤ 1.0, k_d = 1 + 0.75 ε ≤ 1.2 (square)",
            "F = q_z G C_f (A_flat + k_r A_round), F_d = k_d F",
        ),
        assumptions=("The coefficient covers all faces of the tower, but uses the solid area of one face.",),
        limitations=(
            "Ladders, cables, antennas and ice are extra loads.",
            "The force must reach the minimum of mechanical/L-2108.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.13, Eq. 6-25, Figure 6-22",
                "Force coefficients of trussed towers and the factors of notes 3 and 4.",
            ),
        ),
        related=(
            "mechanical/L-2007",
            "mechanical/L-2008",
            "mechanical/L-2108",
        ),
        formula=_formula,
    )
)

"""mechanical/L-6012 — index force and minimum tie forces, ASCE 7-02 9.5.3 and 9.5.2.6.1.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6012"


def _formula(v, ctx):
    warn_edition(ctx)
    out = {"base_force": 0.01 * v["total_weight"]}
    if v["level_weight"] is not None:
        out["level_force"] = 0.01 * v["level_weight"]
    if v["portion_weight"] is not None:
        out["tie_coefficient"] = max(0.133 * v["s_ds"], 0.05)
        out["tie_force"] = out["tie_coefficient"] * v["portion_weight"]
    if v["beam_reaction"] is not None:
        out["beam_connection_force"] = 0.05 * v["beam_reaction"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Index force of 1 % of the weight and tie forces for design category A (ASCE 7-02)",
        version="1.0.0",
        summary="Lateral index force of 1 % of the weight for buildings in Seismic Design Category A to ASCE 7-02, with the minimum tie force between parts of a structure and the minimum beam connection force.",
        keywords=(
            "ASCE 7-02",
            "index force analysis",
            "0.01 W",
            "seismic design category A",
            "0.133 SDS",
            "tie force",
            "structural integrity",
            "minimum lateral force",
            "美标地震",
            "最小侧向力",
            "整体性拉结力",
        ),
        inputs=(
            Param(
                "total_weight",
                "Effective seismic weight of the building (mechanical/L-6102).",
                unit="kN",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "level_weight",
                "Weight of one level.",
                unit="kN",
                symbol="w_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "portion_weight",
                "Weight of the smaller part that is tied to the rest of the structure.",
                unit="kN",
                symbol="w_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_reaction",
                "Dead plus live load reaction of a beam, girder or truss.",
                unit="kN",
                symbol="R_DL",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("base_force", "Sum of the index forces of all levels.", "kN", "V"),
            Output("level_force", "Index force at the level.", "kN", "F_x"),
            Output("tie_force", "Tie force of the smaller part.", "kN", "F_t"),
            Output("tie_coefficient", "Tie force over weight.", "1", "F_t/w_p"),
            Output("beam_connection_force", "Smallest strength of the beam connection along the beam.", "kN", "F_c"),
        ),
        formulas=(
            "F_x = 0.01 w_x at all levels at the same time, V = 0.01 W",
            "F_t = max(0.133 S_DS, 0.05) w_p",
            "F_c = 0.05 R_DL",
        ),
        assumptions=("The building is fixed at the base and loaded in each of two directions separately.",),
        limitations=(
            "The index force alone is permitted only in Seismic Design Category A; the tie and connection forces hold for all categories.",
            "Tie forces need not exceed what the structure can deliver to the connection.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.3, 9.5.2.6.1.1, Table 9.5.2.5.1, Eq. 9.5.3-1", "Index force, tie force and beam connection force."
            ),
        ),
        related=(
            "mechanical/L-6008",
            "mechanical/L-6102",
        ),
        formula=_formula,
    )
)

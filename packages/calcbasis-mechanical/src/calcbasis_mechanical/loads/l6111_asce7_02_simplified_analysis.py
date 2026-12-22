"""mechanical/L-6111 — simplified seismic analysis, ASCE 7-02 9.5.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6111"


def _formula(v, ctx):
    warn_edition(ctx)
    limit = 3 if v["light_frame"] == "yes" else 2
    if v["design_category"] != "A" and (v["seismic_use_group"] != "I" or v["storeys"] > limit):
        ctx.warn(
            "not_permitted",
            f"Outside category A the simplified procedure is only for Seismic Use Group I and up to {limit} storeys here.",
        )
    coefficient = 1.2 * v["s_ds"] / v["response_factor"]
    out = {"base_shear": coefficient * v["weight"], "response_coefficient": coefficient}
    if v["level_weight"] is not None:
        out["level_force"] = coefficient * v["level_weight"]
    if v["storey_height"] is not None:
        out["design_drift"] = 0.01 * v["storey_height"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Simplified seismic analysis of low buildings (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic base shear and level forces by the simplified analysis procedure of ASCE 7-02 for low buildings, V = 1.2 S_DS W/R, with a check that the procedure is permitted.",
        keywords=(
            "ASCE 7-02",
            "simplified analysis procedure",
            "1.2 SDS W / R",
            "low-rise building earthquake",
            "light-frame",
            "美标地震",
            "简化分析法",
            "低层建筑地震力",
        ),
        inputs=(
            Param(
                "weight",
                "Effective seismic weight (mechanical/L-6102).",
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
                "response_factor",
                "Response modification factor R of the system, from Table 9.5.2.2.",
                symbol="R",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "seismic_use_group",
                "Seismic use group (mechanical/L-6008).",
                kind="choice",
                choices=("I", "II", "III"),
                default="I",
                default_reason="Ordinary building.",
            ),
            Param("storeys", "Number of storeys.", symbol="N", whole=True, hard_min=1, hard_max=100),
            Param(
                "light_frame",
                "Light-framed construction.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Not light-framed.",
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
                "storey_height",
                "Height of the storey.",
                unit="mm",
                symbol="h_sx",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("base_shear", "Seismic base shear.", "kN", "V"),
            Output("response_coefficient", "Base shear over weight.", "1", "V/W"),
            Output("level_force", "Force at the level.", "kN", "F_x"),
            Output("design_drift", "Design storey drift taken without closer analysis.", "mm", "Δ"),
        ),
        formulas=(
            "V = 1.2 S_DS W/R",
            "F_x = 1.2 S_DS w_x/R",
            "Δ = 0.01 h_sx without a closer analysis",
        ),
        assumptions=("The building is fixed at the base.",),
        limitations=(
            "The importance factor does not appear, because outside category A the procedure is only for Seismic Use Group I.",
            "Later editions replaced this procedure by one with other factors.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.4, Table 9.5.2.5.1, Eq. 9.5.4.1 and 9.5.4.2",
                "Simplified base shear, level forces, drift and limits of use.",
            ),
        ),
        related=(
            "mechanical/L-6104",
            "mechanical/L-6102",
        ),
        formula=_formula,
    )
)

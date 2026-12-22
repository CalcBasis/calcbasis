"""mechanical/L-6208 — diaphragm design force, ASCE 7-02 9.5.2.6.4.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6208"


def _formula(v, ctx):
    warn_edition(ctx)
    rows = v["levels_above"]
    ratio = sum(r["force"] for r in rows) / sum(r["weight"] for r in rows)
    w, base = v["diaphragm_weight"], v["s_ds"] * v["importance_factor"] * v["diaphragm_weight"]
    raw = ratio * w
    force = min(max(raw, 0.2 * base), 0.4 * base)
    if raw < 0.2 * base:
        ctx.warn("lower_limit", "The lower limit 0.2 S_DS I w governs.")
    elif raw > 0.4 * base:
        ctx.warn("upper_limit", "The upper limit 0.4 S_DS I w governs.")
    return {
        "diaphragm_force": force + v["transfer_force"],
        "calculated_force": raw,
        "lower_limit": 0.2 * base,
        "upper_limit": 0.4 * base,
        "force_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic design force of a floor diaphragm (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic design force F_px of a floor or roof diaphragm to ASCE 7-02 for design category D and higher, from the storey forces and weights above, with its limits.",
        keywords=(
            "ASCE 7-02",
            "diaphragm design force",
            "Fpx",
            "floor diaphragm seismic",
            "0.2 SDS I wpx",
            "0.4 SDS I wpx",
            "美标地震",
            "楼盖隔板设计力",
            "楼板地震力",
        ),
        inputs=(
            Param(
                "levels_above",
                "The level itself and all levels above it.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    Param(
                        "force",
                        "Seismic force at the level (mechanical/L-6106).",
                        unit="kN",
                        symbol="F_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "weight",
                        "Seismic weight of the level.",
                        unit="kN",
                        symbol="w_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "diaphragm_weight",
                "Weight tributary to the diaphragm.",
                unit="kN",
                symbol="w_px",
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
                "importance_factor",
                "Occupancy importance factor (mechanical/L-6008).",
                symbol="I",
                default=1.0,
                default_reason="Seismic Use Group I.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "transfer_force",
                "Force that the diaphragm transfers between offset vertical elements.",
                unit="kN",
                symbol="F_tr",
                default=0.0,
                default_reason="No offset vertical elements.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("diaphragm_force", "Design force of the diaphragm.", "kN", "F_px"),
            Output("calculated_force", "Force before the limits and the transfer force.", "kN", "F_px0"),
            Output("lower_limit", "Lower limit.", "kN", "F_px,min"),
            Output("upper_limit", "Upper limit.", "kN", "F_px,max"),
            Output("force_ratio", "Forces over weights from the level up.", "1", "ΣF/Σw"),
        ),
        formulas=(
            "F_px = (Σ F_i/Σ w_i) w_px, i from the level to the top",
            "0.2 S_DS I w_px ≤ F_px ≤ 0.4 S_DS I w_px",
            "plus the transfer force",
        ),
        assumptions=("The forces and weights belong to the same direction and the same levels.",),
        limitations=(
            "The rule is that of Seismic Design Category D, which also holds for E and F.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.2.6.4.4, Eq. 9.5.2.6.4.4", "Diaphragm force, limits and transfer forces."),),
        related=(
            "mechanical/L-6106",
            "mechanical/L-6004",
        ),
        formula=_formula,
    )
)

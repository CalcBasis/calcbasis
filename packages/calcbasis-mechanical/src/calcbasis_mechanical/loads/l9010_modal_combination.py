"""mechanical/L-9010 — combination of modal responses by SRSS, CQC and absolute sum."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._dynamics import derivation
from ._en_seismic import en1998_1
from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-9010"


def correlation(ratio: float, a: float, b: float) -> float:
    """ρ of two modes with period ratio T_k/T_j and damping a (mode j) and b (mode k)."""
    top = 8.0 * math.sqrt(a * b) * (a + ratio * b) * ratio**1.5
    bottom = (1.0 - ratio**2) ** 2 + 4.0 * a * b * ratio * (1.0 + ratio**2) + 4.0 * (a * a + b * b) * ratio**2
    return top / bottom


def _formula(v, ctx):
    rows, zeta = v["modes"], v["damping_ratio"]
    effects = [r["response"] for r in rows]
    periods = [r["period"] for r in rows]
    total, closest, coefficient = 0.0, 0.0, 0.0
    for j, tj in enumerate(periods):
        total += effects[j] ** 2
        for k in range(j + 1, len(rows)):
            rho = correlation(periods[k] / tj, zeta, zeta)
            total += 2.0 * rho * effects[j] * effects[k]
            coefficient = max(coefficient, rho)
            closest = max(closest, min(periods[k], tj) / max(periods[k], tj))
    if closest > 0.9 * (1.0 + 1e-9):
        ctx.warn(
            "modes_not_independent",
            "Two periods are closer than T_j = 0.9 T_i: use the CQC value, not SRSS (EN 1998-1 4.3.3.3.2).",
        )
    return {
        "cqc_response": math.sqrt(max(total, 0.0)),
        "srss_response": math.sqrt(sum(e * e for e in effects)),
        "absolute_sum": sum(abs(e) for e in effects),
        "closest_period_ratio": closest,
        "largest_correlation": coefficient,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Combination of modal responses: SRSS, CQC and absolute sum",
        version="1.0.0",
        summary="Combined value of one action effect from several vibration modes by the square root of the sum of squares, the complete quadratic combination and the absolute sum, with the check for closely spaced modes.",
        keywords=(
            "SRSS",
            "CQC",
            "complete quadratic combination",
            "modal combination",
            "modal correlation coefficient",
            "response spectrum analysis",
            "振型组合",
            "完全二次型组合",
            "平方和开方",
            "振型耦联系数",
            "密集振型",
        ),
        inputs=(
            Param(
                "modes",
                "One row for each mode.",
                kind="table",
                fields=(
                    Param("response", "Effect of the mode with its sign, all in the same unit."),
                    Param("period", "Period of the mode.", unit="s", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "damping_ratio",
                "Damping ratio, the same for all modes.",
                symbol="ζ",
                hard_max=0.5,
                default=0.05,
                default_reason="Reference damping of most design spectra.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cqc_response", "Complete quadratic combination, in the unit of the input.", "1", "E_CQC"),
            Output("srss_response", "Square root of the sum of squares.", "1", "E_SRSS"),
            Output("absolute_sum", "Sum of the absolute values, an upper bound.", "1", "E_ABS"),
            Output(
                "closest_period_ratio", "Largest ratio of a shorter to a longer period; 0 for one mode.", "1", "T_j/T_i"
            ),
            Output(
                "largest_correlation", "Largest correlation coefficient of two modes; 0 for one mode.", "1", "ρ_max"
            ),
        ),
        formulas=(
            "E_SRSS = √(Σ E_i²)",
            "E_CQC = √(Σ_j Σ_k ρ_jk E_j E_k)",
            "ρ_jk = 8 √(ζ_j ζ_k) (ζ_j + r ζ_k) r^1.5/[(1 − r²)² + 4 ζ_j ζ_k r (1 + r²) + 4 (ζ_j² + ζ_k²) r²], r = T_k/T_j",
            "E_ABS = Σ |E_i|",
        ),
        assumptions=("The responses are peak values of the same effect in each mode.",),
        limitations=(
            "Combine the effect itself, such as a storey drift, not the quantities it is computed from.",
            "The combined value has no sign.",
        ),
        sources=(
            gb50011(
                "5.2.3, expressions (5.2.3-5) and (5.2.3-6)",
                "Complete quadratic combination and its coupling coefficient; the commentary gives about 0.27 for a period ratio of 0.85 and 5 % damping.",
            ),
            en1998_1(
                "4.3.3.3.2, expressions (4.15) and (4.16)",
                "Modes are independent when T_j ≤ 0.9 T_i; then SRSS applies.",
            ),
            derivation("Absolute sum", "all modal peaks at the same time and with the same sign."),
        ),
        related=(
            "mechanical/L-7108",
            "mechanical/L-8104",
            "mechanical/L-9008",
        ),
        formula=_formula,
    )
)

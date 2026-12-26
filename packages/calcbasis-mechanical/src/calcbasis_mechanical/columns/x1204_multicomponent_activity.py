"""mechanical/X-1204 — activity coefficients of several components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, scope_error, value_error
from ._mixture import NRTL, WILSON, activity, pair_table

CALC_ID = "mechanical/X-1204"


def _formula(v, ctx):
    x = [row["fraction"] for row in v["components"]]
    whole, n = sum(x), len(x)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    x = [z / whole for z in x]
    gammas, missing = activity(CALC_ID, v, n)
    logs = gammas(x)
    if max(map(abs, logs)) > 50.0:
        raise scope_error(CALC_ID, "the constants give activity coefficients beyond any mixture.", "Check them.")
    if missing:
        ctx.warn("missing_pairs", f"{missing} pairs have no constants and count as ideal.")
    out = {f"gamma_{i}": math.exp(log) for i, log in enumerate(logs, 1)}
    out["excess_energy"] = sum(z * log for z, log in zip(x, logs, strict=True))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Activity coefficients of a multicomponent mixture: NRTL and Wilson",
        version="1.0.0",
        summary=(
            "Activity coefficients in a liquid mixture of up to 6 substances from the binary constants of the "
            "NRTL or the Wilson equation, with the excess Gibbs energy."
        ),
        keywords=(
            "NRTL equation",
            "NRTL activity coefficient",
            "Wilson equation multicomponent",
            "activity coefficients ternary mixture",
            "non-random two-liquid model",
            "multicomponent activity coefficient",
            "excess Gibbs energy mixture",
            "NRTL 方程",
            "NRTL 活度系数",
            "多组分活度系数",
            "三元混合物活度系数",
            "威尔逊方程多组分",
            "非随机双液体模型",
        ),
        inputs=(
            Param(
                "model",
                "Equation for the excess Gibbs energy. constant_ij and constant_ji are τ_ij and τ_ji for nrtl, Λ_ij and Λ_ji for wilson.",
                kind="choice",
                choices=("nrtl", "wilson"),
            ),
            Param(
                "components",
                "Composition of the liquid; the order numbers the components.",
                kind="table",
                min_rows=2,
                max_rows=6,
                fields=(fraction("fraction", "Mole fraction in the liquid.", "x_i"),),
            ),
            pair_table(6),
        ),
        outputs=(
            *(Output(f"gamma_{i}", f"Activity coefficient of component {i}.", "1", f"γ_{i}") for i in range(1, 7)),
            Output("excess_energy", "Excess Gibbs energy over R·T.", "1", "g_E"),
        ),
        formulas=(
            "NRTL: G_ij = exp(−α_ij·τ_ij)",
            (
                "ln γ_i = Σ_j(τ_ji·G_ji·x_j)/Σ_k(G_ki·x_k) + Σ_j{x_j·G_ij/Σ_k(G_kj·x_k)·[τ_ij − "
                "Σ_m(x_m·τ_mj·G_mj)/Σ_k(G_kj·x_k)]}"
            ),
            "Wilson: ln γ_i = 1 − ln Σ_j(x_j·Λ_ij) − Σ_k[x_k·Λ_ki/Σ_j(x_j·Λ_kj)]",
            "g_E = Σ x_i·ln γ_i",
        ),
        assumptions=(
            (
                "The constants belong to the temperature of the mixture; you give them as τ and Λ, already calculated "
                "from their energies."
            ),
            "Only pairs interact: no constants for three components at once.",
        ),
        limitations=(
            (
                "Constants from different sources use different definitions of i and j; test them with one known "
                "binary point."
            ),
            (
                "The Wilson equation cannot describe two liquid phases; NRTL can, but this calculation does not look "
                "for them."
            ),
            "A missing pair is taken as ideal, and that is rarely true for polar substances.",
        ),
        sources=(
            NRTL,
            WILSON,
        ),
        related=(
            "mechanical/X-1203",
            "mechanical/X-1401",
            "mechanical/X-1403",
            "mechanical/X-1301",
        ),
        formula=_formula,
    )
)

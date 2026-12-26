"""mechanical/X-1204 — activity coefficients of several components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import fraction, positive, scope_error, value_error

CALC_ID = "mechanical/X-1204"


NRTL = Source(
    title="Local compositions in thermodynamic excess functions for liquid mixtures",
    publisher="H. Renon, J. M. Prausnitz, AIChE Journal 14, 135-144",
    year=1968,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690140124",
    note="Equation checked against the documentation of the open-source library thermo.",
)
WILSON = Source(
    title="Vapor-liquid equilibrium. XI. A new expression for the excess free energy of mixing",
    publisher="G. M. Wilson, Journal of the American Chemical Society 86, 127-130",
    year=1964,
    license_status="method_cited",
    url="https://doi.org/10.1021/ja01056a002",
    note="Equation checked against the documentation of the open-source library thermo.",
)


def _nrtl(x, c, alpha):
    n = range(len(x))
    g = [[math.exp(-alpha[i][j] * c[i][j]) for j in n] for i in n]
    below = [sum(g[k][j] * x[k] for k in n) for j in n]
    mean = [sum(x[m] * c[m][j] * g[m][j] for m in n) / below[j] for j in n]
    return [mean[i] + sum(x[j] * g[i][j] / below[j] * (c[i][j] - mean[j]) for j in n) for i in n]


def _wilson(x, c):
    n = range(len(x))
    rows = [sum(x[j] * c[i][j] for j in n) for i in n]
    return [1.0 - math.log(rows[i]) - sum(x[k] * c[k][i] / rows[k] for k in n) for i in n]


def _formula(v, ctx):
    x = [row["fraction"] for row in v["components"]]
    whole, n, wilson = sum(x), len(x), v["model"] == "wilson"
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    x = [z / whole for z in x]
    c = [[1.0 if wilson else 0.0] * n for _ in x]
    alpha = [[0.0] * n for _ in x]
    seen = set()
    for row in v["pairs"]:
        i, j = round(row["first"]) - 1, round(row["second"]) - 1
        if i == j or max(i, j) >= n or (min(i, j), max(i, j)) in seen:
            raise value_error(
                CALC_ID,
                f"the pair {i + 1}-{j + 1} does not fit the table of components or comes twice.",
                "first and second are the row numbers of two different components.",
            )
        seen.add((min(i, j), max(i, j)))
        if wilson and min(row["constant_ij"], row["constant_ji"]) <= 0.0:
            raise value_error(
                CALC_ID, "the constants of Wilson are positive.", "Enter Λ_ij and Λ_ji, not the energies."
            )
        c[i][j], c[j][i] = row["constant_ij"], row["constant_ji"]
        alpha[i][j] = alpha[j][i] = row["nonrandomness"]
    logs = _wilson(x, c) if wilson else _nrtl(x, c, alpha)
    if max(map(abs, logs)) > 50.0:
        raise scope_error(CALC_ID, "the constants give activity coefficients beyond any mixture.", "Check them.")
    if len(seen) < n * (n - 1) // 2:
        ctx.warn("missing_pairs", f"{n * (n - 1) // 2 - len(seen)} pairs have no constants and count as ideal.")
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
            Param(
                "pairs",
                "Binary constants. A pair that is missing counts as ideal.",
                kind="table",
                min_rows=1,
                max_rows=15,
                fields=(
                    positive("first", "Number i of the first component.", "1", "i", whole=True, hard_max=6.0),
                    positive("second", "Number j of the second component.", "1", "j", whole=True, hard_max=6.0),
                    Param("constant_ij", "Constant τ_ij or Λ_ij.", symbol="c_ij", hard_min=-50.0, hard_max=50.0),
                    Param("constant_ji", "Constant τ_ji or Λ_ji.", symbol="c_ji", hard_min=-50.0, hard_max=50.0),
                    Param(
                        "nonrandomness",
                        "Constant α_ij of NRTL; not used by Wilson.",
                        symbol="α_ij",
                        default=0.3,
                        default_reason="usual value for NRTL",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
            ),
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

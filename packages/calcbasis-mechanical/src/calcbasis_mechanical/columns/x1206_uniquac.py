"""mechanical/X-1206 — activity coefficients by UNIQUAC."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import ZERO, fraction, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-1206"


UNIQUAC = Source(
    title="Statistical thermodynamics of liquid mixtures: a new expression for the excess Gibbs energy of partly or completely miscible systems",
    publisher="D. S. Abrams, J. M. Prausnitz, AIChE Journal 21, 116-128",
    year=1975,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690210115",
    note="Equation checked against the documentation of the open-source library thermo.",
)


def _formula(v, ctx):
    rows, t = v["components"], v["temperature"] + ZERO
    if t < 50.0:
        raise scope_error(CALC_ID, "there are no liquid mixtures at this temperature.", "Check the temperature.")
    whole, n = sum(row["fraction"] for row in rows), range(len(rows))
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    x = [row["fraction"] / whole for row in rows]
    r, q = [row["volume"] for row in rows], [row["surface"] for row in rows]
    a = [[0.0] * len(rows) for _ in n]
    seen = set()
    for row in v["pairs"]:
        i, j = round(row["first"]) - 1, round(row["second"]) - 1
        if i == j or max(i, j) >= len(rows) or (min(i, j), max(i, j)) in seen:
            raise value_error(
                CALC_ID,
                f"the pair {i + 1}-{j + 1} does not fit the table of components or comes twice.",
                "first and second are the row numbers of two different components.",
            )
        seen.add((min(i, j), max(i, j)))
        a[i][j], a[j][i] = row["energy_ij"], row["energy_ji"]
    if max(abs(z) for row in a for z in row) / t > 50.0:
        raise scope_error(CALC_ID, "the constants are too large for any mixture.", "Their unit is kelvin.")
    tau = [[math.exp(-z / t) for z in row] for row in a]
    size, face = sum(z * w for z, w in zip(r, x, strict=True)), sum(z * w for z, w in zip(q, x, strict=True))
    theta = [q[i] * x[i] / face for i in n]
    below = [sum(theta[k] * tau[k][j] for k in n) for j in n]
    parts, logs = [], []
    for i in n:
        u, w = r[i] / size, q[i] / face
        parts.append(math.log(u) + 1.0 - u - 5.0 * q[i] * (math.log(u / w) + 1.0 - u / w))
        logs.append(parts[i] + q[i] * (1.0 - math.log(below[i]) - sum(theta[j] * tau[i][j] / below[j] for j in n)))
    if max(map(abs, logs)) > 50.0:
        raise scope_error(CALC_ID, "the constants give activity coefficients beyond any mixture.", "Check them.")
    missing = len(rows) * (len(rows) - 1) // 2 - len(seen)
    if missing:
        ctx.warn("missing_pairs", f"{missing} pairs have no constants and count as 0.")
    out = {f"gamma_{i}": math.exp(log) for i, log in enumerate(logs, 1)}
    out.update({f"size_part_{i}": part for i, part in enumerate(parts, 1)})
    out["excess_energy"] = sum(z * log for z, log in zip(x, logs, strict=True))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Activity coefficients of a multicomponent mixture: UNIQUAC",
        version="1.0.0",
        summary=(
            "Activity coefficients in a liquid mixture of up to 6 substances from the size and surface of the "
            "molecules and the binary constants of UNIQUAC, split into the part of size and the part of energy."
        ),
        keywords=(
            "UNIQUAC equation",
            "UNIQUAC activity coefficient",
            "combinatorial and residual part",
            "r and q parameters",
            "universal quasichemical",
            "UNIQUAC 方程",
            "UNIQUAC 活度系数",
            "组合项 剩余项",
            "体积参数 面积参数",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            Param(
                "components",
                "Composition of the liquid; the order numbers the components.",
                kind="table",
                min_rows=2,
                max_rows=6,
                fields=(
                    fraction("fraction", "Mole fraction in the liquid.", "x_i"),
                    positive("volume", "Volume parameter.", "1", "r_i", hard_max=200.0),
                    positive("surface", "Surface parameter.", "1", "q_i", hard_max=200.0),
                ),
            ),
            Param(
                "pairs",
                "Binary constants. A pair that is missing counts as 0.",
                kind="table",
                min_rows=1,
                max_rows=15,
                fields=(
                    positive("first", "Number i of the first component.", "1", "i", whole=True, hard_max=6.0),
                    positive("second", "Number j of the second component.", "1", "j", whole=True, hard_max=6.0),
                    Param(
                        "energy_ij",
                        "Constant a_ij, with τ_ij = exp(−a_ij/T).",
                        unit="K",
                        symbol="a_ij",
                        hard_min=-10000.0,
                        hard_max=20000.0,
                    ),
                    Param(
                        "energy_ji",
                        "Constant a_ji, with τ_ji = exp(−a_ji/T).",
                        unit="K",
                        symbol="a_ji",
                        hard_min=-10000.0,
                        hard_max=20000.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("gamma_1", "Activity coefficient of component 1.", "1", "γ_1"),
            Output("gamma_2", "Activity coefficient of component 2.", "1", "γ_2"),
            Output("gamma_3", "Activity coefficient of component 3.", "1", "γ_3"),
            Output("gamma_4", "Activity coefficient of component 4.", "1", "γ_4"),
            Output("gamma_5", "Activity coefficient of component 5.", "1", "γ_5"),
            Output("gamma_6", "Activity coefficient of component 6.", "1", "γ_6"),
            Output("size_part_1", "Part of size of ln γ_1.", "1", "c_1"),
            Output("size_part_2", "Part of size of ln γ_2.", "1", "c_2"),
            Output("size_part_3", "Part of size of ln γ_3.", "1", "c_3"),
            Output("size_part_4", "Part of size of ln γ_4.", "1", "c_4"),
            Output("size_part_5", "Part of size of ln γ_5.", "1", "c_5"),
            Output("size_part_6", "Part of size of ln γ_6.", "1", "c_6"),
            Output("excess_energy", "Excess Gibbs energy over RT.", "1", "g_E"),
        ),
        formulas=(
            "τ_ij = exp(−a_ij/T), τ_ii = 1",
            "φ_i = r_i·x_i/Σ_j r_j·x_j, θ_i = q_i·x_i/Σ_j q_j·x_j",
            "u_i = r_i/Σ_j r_j·x_j, w_i = q_i/Σ_j q_j·x_j",
            "c_i = ln u_i + 1 − u_i − 5·q_i·[ln(u_i/w_i) + 1 − u_i/w_i]",
            "S_j = Σ_k θ_k·τ_kj",
            "ln γ_i = c_i + q_i·[1 − ln S_i − Σ_j θ_j·τ_ij/S_j]",
            "g_E = Σ x_i·ln γ_i",
        ),
        assumptions=(
            "The coordination number is 10, as in all published constants.",
            "The constants a_ij hold near the temperature at which they were fitted.",
        ),
        limitations=(
            (
                "Tables differ in sign and unit: some give τ = exp(a/T), some energies in J/mol or cal/mol. Convert "
                "them before use, and check one known point."
            ),
            "Constants fitted to vapour-liquid data describe two liquid phases poorly, and the other way round.",
            "UNIQUAC is not the group method UNIFAC, which needs its tables of groups.",
        ),
        sources=(UNIQUAC,),
        related=(
            "mechanical/X-1201",
            "mechanical/X-1203",
            "mechanical/X-1204",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)

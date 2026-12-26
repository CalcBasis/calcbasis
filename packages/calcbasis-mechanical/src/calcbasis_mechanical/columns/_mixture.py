"""Activity coefficients of several components from binary constants (NRTL and Wilson), and the boiling of the mixture."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import positive, scope_error, value_error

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


def nrtl(x, c, alpha):
    n = range(len(x))
    g = [[math.exp(-alpha[i][j] * c[i][j]) for j in n] for i in n]
    below = [sum(g[k][j] * x[k] for k in n) for j in n]
    mean = [sum(x[m] * c[m][j] * g[m][j] for m in n) / below[j] for j in n]
    return [mean[i] + sum(x[j] * g[i][j] / below[j] * (c[i][j] - mean[j]) for j in n) for i in n]


def wilson(x, c):
    n = range(len(x))
    rows = [sum(x[j] * c[i][j] for j in n) for i in n]
    return [1.0 - math.log(rows[i]) - sum(x[k] * c[k][i] / rows[k] for k in n) for i in n]


def pair_table(size: int, **kwargs) -> Param:
    return Param(
        "pairs",
        "Binary constants. A pair that is missing counts as ideal.",
        kind="table",
        min_rows=1,
        max_rows=size * (size - 1) // 2,
        fields=(
            positive("first", "Number i of the first component.", "1", "i", whole=True, hard_max=float(size)),
            positive("second", "Number j of the second component.", "1", "j", whole=True, hard_max=float(size)),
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
        **kwargs,
    )


def activity(calc_id: str, v, n: int):
    """The function that gives ln γ for mole fractions, and the number of pairs without constants."""
    is_wilson = v["model"] == "wilson"
    c = [[1.0 if is_wilson else 0.0] * n for _ in range(n)]
    alpha = [[0.0] * n for _ in range(n)]
    seen = set()
    for row in v["pairs"] or ():
        i, j = round(row["first"]) - 1, round(row["second"]) - 1
        if i == j or max(i, j) >= n or (min(i, j), max(i, j)) in seen:
            raise value_error(
                calc_id,
                f"the pair {i + 1}-{j + 1} does not fit the table of components or comes twice.",
                "first and second are the row numbers of two different components.",
            )
        seen.add((min(i, j), max(i, j)))
        if is_wilson and min(row["constant_ij"], row["constant_ji"]) <= 0.0:
            raise value_error(
                calc_id, "the constants of Wilson are positive.", "Enter Λ_ij and Λ_ji, not the energies."
            )
        c[i][j], c[j][i] = row["constant_ij"], row["constant_ji"]
        alpha[i][j] = alpha[j][i] = row["nonrandomness"]
    missing = n * (n - 1) // 2 - len(seen)
    return (lambda x: wilson(x, c)) if is_wilson else (lambda x: nrtl(x, c, alpha)), missing


def boil(calc_id: str, logs, curves, x: list[float], pressure: float, t: float) -> tuple[float, list[float]]:
    """Boiling temperature of a liquid and its vapour, by Newton's method from the estimate t."""
    parts = [(z, math.exp(min(log, 50.0)) if z > 0.0 else 1.0, f) for z, log, f in zip(x, logs(x), curves, strict=True)]
    for _ in range(100):
        partial = [z * g * f.pressure(t) if z > 0.0 else 0.0 for z, g, f in parts]
        whole = sum(partial)
        slope = sum(p * f.slope(t) for p, f in zip(partial, curves, strict=True) if p > 0.0) / whole
        step = max(-30.0, min(30.0, math.log(pressure / whole) / slope))
        t += step
        if abs(step) < 1e-10:
            break
    else:
        raise scope_error(calc_id, "no boiling temperature was found.", "Check the constants and the pressure.")
    return t, [p / whole for p in partial]


def unstable(logs, x: list[float]) -> bool:
    """Whether a liquid of three components splits in two at once: its Gibbs energy is not convex at x."""
    if min(x) < 1e-6:
        return False
    h = 1e-6

    def slope(a, b):
        up = [a, b, 1.0 - a - b]
        log = logs(up)
        return [math.log(up[i]) + log[i] - math.log(up[2]) - log[2] for i in (0, 1)]

    a, b = x[0], x[1]
    da = [(p - q) / (2 * h) for p, q in zip(slope(a + h * a, b), slope(a - h * a, b), strict=True)]
    db = [(p - q) / (2 * h) for p, q in zip(slope(a, b + h * b), slope(a, b - h * b), strict=True)]
    return da[0] < 0.0 or da[0] * db[1] - da[1] * db[0] < 0.0

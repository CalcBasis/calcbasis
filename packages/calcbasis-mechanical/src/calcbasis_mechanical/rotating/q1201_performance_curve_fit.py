"""mechanical/Q-1201 — parabola through the points of a pump or fan curve."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LEAST_SQUARES, scope_error

CALC_ID = "mechanical/Q-1201"


def solve(matrix, right):
    """Gauss elimination with pivoting for a small system."""
    n = len(right)
    rows = [list(row) + [b] for row, b in zip(matrix, right, strict=True)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(rows[r][i]))
        rows[i], rows[pivot] = rows[pivot], rows[i]
        for r in range(i + 1, n):
            f = rows[r][i] / rows[i][i]
            rows[r] = [a - f * b for a, b in zip(rows[r], rows[i], strict=True)]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (rows[i][n] - sum(rows[i][k] * x[k] for k in range(i + 1, n))) / rows[i][i]
    return x


def fit(points, powers):
    """Least squares coefficients of the given powers of x, computed with x scaled to its largest value."""
    scale = max(x for x, _ in points)
    basis = [[(x / scale) ** p for p in powers] for x, _ in points]
    normal = [[sum(b[i] * b[j] for b in basis) for j in range(len(powers))] for i in range(len(powers))]
    right = [sum(b[i] * y for b, (_, y) in zip(basis, points, strict=True)) for i in range(len(powers))]
    return [c / scale**p for c, p in zip(solve(normal, right), powers, strict=True)]


def _distinct(points, least, what):
    top = max(x for x, _ in points)
    if len({round(x / top, 6) if top else 0.0 for x, _ in points}) < least:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {what} needs at least {least} different flows.",
            hint="Spread the points over the range of the pump.",
        )


def _formula(v, ctx):
    points = [(r["flow"], r["head"]) for r in v["head_points"]]
    _distinct(points, 3, "head_points")
    a0, a1, a2 = fit(points, (0, 1, 2))

    def head(q):
        return a0 + a1 * q + a2 * q * q

    gaps = [h - head(q) for q, h in points]
    mean = sum(h for _, h in points) / len(points)
    spread = sum((h - mean) ** 2 for _, h in points)
    out = {
        "shutoff_head": a0,
        "linear_coefficient": a1,
        "quadratic_coefficient": a2,
        "largest_deviation": max(abs(g) for g in gaps),
    }
    if spread > 0.0:
        out["determination"] = max(0.0, 1.0 - sum(g * g for g in gaps) / spread)
    # A small positive coefficient is scatter; count a rise of more than 0.5 % of the shut-off head.
    if a1 > 0.0 and (a2 >= 0.0 or a1 * a1 / (-4.0 * a2) > 0.005 * a0):
        ctx.warn("rising_curve", "The fitted head rises with the flow near zero flow; such a pump can hunt.")
    if v["flow"] is not None:
        if not min(q for q, _ in points) <= v["flow"] <= max(q for q, _ in points):
            ctx.warn(
                "outside_points", "The flow lies outside the measured points; the parabola is only extended there."
            )
        out["head"] = head(v["flow"])
    if v["efficiency_points"] is not None:
        eta = [(r["flow"], r["efficiency"]) for r in v["efficiency_points"]]
        _distinct(eta, 2, "efficiency_points")
        b1, b2 = fit(eta, (1, 2))
        if b1 <= 0.0 or b2 >= 0.0 or -b1 * b1 / (4.0 * b2) > 1.0:
            raise scope_error(
                CALC_ID,
                "the efficiency points do not form a curve with a peak below 100 %.",
                "Give points on both sides of the best flow.",
            )
        best = -b1 / (2.0 * b2)
        out.update(best_flow=best, best_efficiency=-b1 * b1 / (4.0 * b2), head_at_best=head(best))
        if best > max(q for q, _ in eta):
            ctx.warn("peak_outside_points", "The best flow lies beyond the measured points of the efficiency.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Parabola through the points of a pump or fan curve",
        version="1.0.0",
        summary="Least squares parabola through measured points of head over flow, with the head at zero flow, the scatter, and the best efficiency point when points of the efficiency are given as well.",
        keywords=(
            "pump curve fit",
            "least squares pump curve",
            "quadratic pump curve",
            "best efficiency point from test",
            "curve coefficients",
            "性能曲线拟合",
            "最小二乘",
            "扬程曲线方程",
            "最高效率点",
            "曲线系数",
        ),
        inputs=(
            Param(
                "head_points",
                "Points of the head curve, at least three different flows.",
                kind="table",
                fields=(
                    Param("flow", "Flow of the point.", unit="m**3/h", hard_min=0.0),
                    Param("head", "Head at that flow.", unit="m", hard_min=0.0),
                ),
                min_rows=3,
                max_rows=50,
            ),
            Param(
                "efficiency_points",
                "Points of the efficiency curve, at least two different flows above zero.",
                kind="table",
                fields=(
                    Param("flow", "Flow of the point.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "efficiency", "Efficiency at that flow.", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0
                    ),
                ),
                min_rows=2,
                max_rows=50,
                required=False,
            ),
            Param(
                "flow",
                "Flow at which the fitted head is wanted.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shutoff_head", "Fitted head at zero flow.", "m", "a_0"),
            Output("linear_coefficient", "Coefficient of the flow.", "hour/m**2", "a_1"),
            Output("quadratic_coefficient", "Coefficient of the square of the flow.", "hour**2/m**5", "a_2"),
            Output("largest_deviation", "Largest distance of a point from the parabola.", "m", "δ_max"),
            Output("determination", "Share of the scatter that the parabola explains.", "1", "R_2"),
            Output("head", "Fitted head at the given flow.", "m", "H"),
            Output("best_flow", "Flow of the best efficiency.", "m**3/h", "Q_b"),
            Output("best_efficiency", "Best efficiency of the fitted curve.", "1", "η_b"),
            Output("head_at_best", "Fitted head at the best flow.", "m", "H_b"),
        ),
        formulas=(
            "H = a_0 + a_1·Q + a_2·Q²",
            "Σ(H_i − H(Q_i))² = min",
            "R_2 = 1 − Σ(H_i − H(Q_i))²/Σ(H_i − H_m)²",
            "η = b_1·Q + b_2·Q², Q_b = −b_1/(2·b_2), η_b = −b_1²/(4·b_2)",
        ),
        assumptions=(
            "The head follows a parabola in the flow and the efficiency a parabola through zero.",
            "All points weigh the same.",
        ),
        limitations=(
            "Curves of axial and mixed flow pumps with a saddle do not fit a parabola. Look at the largest deviation.",
        ),
        sources=(LEAST_SQUARES,),
        related=(
            "mechanical/P-341",
            "mechanical/Q-2003",
            "mechanical/Q-2004",
        ),
        formula=_formula,
    )
)

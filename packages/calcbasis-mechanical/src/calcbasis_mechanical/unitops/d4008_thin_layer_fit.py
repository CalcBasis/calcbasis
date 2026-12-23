"""mechanical/D-4008 — constants of thin layer models from test data."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LEAST_SQUARES, THIN_LAYER, scope_error

CALC_ID = "mechanical/D-4008"


def _error(points, model) -> float:
    return math.sqrt(sum((m - model(t)) ** 2 for t, m in points) / len(points))


def _formula(v, ctx):
    x0, xe = v["initial_moisture"], v["equilibrium_moisture"]
    if x0 <= xe:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the moisture at the start must be above the equilibrium.",
            hint="Both are kg of water per kg of dry solid.",
        )
    points = []
    for r in v["readings"]:
        m = (r["moisture"] - xe) / (x0 - xe)
        if 0.0 < m < 1.0 and r["time"] > 0.0:
            points.append((r["time"], m))
    if len(points) < 3:
        raise scope_error(
            CALC_ID,
            "fewer than three readings lie between the start and the equilibrium.",
            "Leave out the start; check the equilibrium moisture.",
        )
    if len(points) < len(v["readings"]):
        ctx.warn("left_out", f"{len(v['readings']) - len(points)} readings at or outside the ends were left out.")
    n = len(points)
    newton = -sum(t * math.log(m) for t, m in points) / sum(t * t for t, _ in points)
    # Page: ln(-ln M) = ln k + n·ln t
    xs, ys = [math.log(t) for t, _ in points], [math.log(-math.log(m)) for _, m in points]
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    # Henderson and Pabis: ln M = ln a - k·t
    us, ws = [t for t, _ in points], [math.log(m) for _, m in points]
    mu, mw = sum(us) / n, sum(ws) / n
    suu = sum((u - mu) ** 2 for u in us)
    if sxx < 1e-9 or suu < 1e-9 * mu**2:
        raise scope_error(CALC_ID, "the readings were all taken at the same time.", "Give different times.")
    exponent = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    log_page = my - exponent * mx
    if exponent <= 0.0 or abs(log_page) > 200.0:
        raise scope_error(CALC_ID, "the moisture does not fall with the time.", "Check the readings.")
    page = math.exp(log_page)
    slope = -sum((u - mu) * (w - mw) for u, w in zip(us, ws, strict=True)) / suu
    log_start = mw + slope * mu
    if slope <= 0.0 or log_start > 200.0:
        raise scope_error(CALC_ID, "the moisture does not fall with the time.", "Check the readings.")
    start = math.exp(log_start)
    errors = [
        _error(points, lambda t: math.exp(-newton * t)),
        _error(points, lambda t: math.exp(-page * t**exponent)),
        _error(points, lambda t: start * math.exp(-slope * t)),
    ]
    mean = sum(m for _, m in points) / n
    spread = sum((m - mean) ** 2 for _, m in points) / n
    best = errors.index(min(errors))
    return {
        "newton_k": newton,
        "newton_error": errors[0],
        "page_k": page,
        "page_n": exponent,
        "page_error": errors[1],
        "henderson_k": slope,
        "henderson_a": start,
        "henderson_error": errors[2],
        "best_model": best + 1,
        "best_fit_quality": 1.0 - errors[best] ** 2 / spread if spread > 0.0 else 0.0,
        "half_time": (math.log(2.0) / page) ** (1.0 / exponent),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fit of thin layer drying models to test data",
        version="1.0.0",
        summary=(
            "Constants of the models of Newton, Page and Henderson-Pabis from moistures measured over the time, "
            "with the error of each and the one that fits best."
        ),
        keywords=(
            "drying model regression",
            "Page model constants",
            "moisture ratio fit",
            "root mean square error",
            "drying constant",
            "薄层干燥拟合",
            "干燥常数",
            "模型参数回归",
            "拟合优度",
        ),
        inputs=(
            Param(
                "readings",
                "Moisture over the time, without the start.",
                symbol="X_i",
                kind="table",
                fields=(
                    Param("time", "Time since the start.", unit="hour", hard_min=0.0),
                    Param("moisture", "Moisture, kg of water per kg of dry solid.", unit="1", hard_min=0.0),
                ),
                min_rows=3,
                max_rows=200,
            ),
            Param(
                "initial_moisture", "Moisture at the start, per kg of dry solid.", unit="1", symbol="X_0", hard_min=0.0
            ),
            Param(
                "equilibrium_moisture",
                "Moisture in balance with the air, per kg of dry solid.",
                unit="1",
                symbol="X_e",
                required=False,
                default=0.0,
                default_reason="far below the moisture of the product",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("newton_k", "Constant k of the Newton model.", "1/hour", "k_N"),
            Output("newton_error", "Root mean square error of the moisture ratio with it.", "1", "E_N"),
            Output("page_k", "Constant k of the Page model, with the time in hours.", "1", "k_P"),
            Output("page_n", "Exponent of the Page model.", "1", "n_P"),
            Output("page_error", "Root mean square error with it.", "1", "E_P"),
            Output("henderson_k", "Constant k of the Henderson-Pabis model.", "1/hour", "k_H"),
            Output("henderson_a", "Factor a of the Henderson-Pabis model.", "1", "a_H"),
            Output("henderson_error", "Root mean square error with it.", "1", "E_H"),
            Output("best_model", "Model with the least error: 1 Newton, 2 Page, 3 Henderson-Pabis.", "1", "n_b"),
            Output("best_fit_quality", "Coefficient of determination of that model.", "1", "R_2"),
            Output("half_time", "Time to half of the moisture ratio with the Page model.", "hour", "t_h"),
        ),
        formulas=(
            "M_i = (X_i − X_e)/(X_0 − X_e)",
            "Newton: k_N = −Σ t_i·ln M_i/Σ t_i²",
            "Page: ln(−ln M) = ln k_P + n_P·ln t, by least squares",
            "Henderson and Pabis: ln M = ln a_H − k_H·t, by least squares",
            "E = [Σ (M_i − M(t_i))²/N]^(1/2), n_b = model with the least E",
            "R_2 = 1 − E²·N/Σ (M_i − M_m)²",
            "t_h = (ln 2/k_P)^(1/n_P)",
        ),
        assumptions=(
            ("The readings come from one test with the same air."),
            ("The lines are fitted to the logarithms, the errors are taken from the moisture ratio itself."),
        ),
        limitations=(
            (
                "The logarithm gives readings near the equilibrium much weight, so an error in the equilibrium "
                "moisture shifts the constants."
            ),
            ("A fit of the moisture ratio itself gives slightly other constants."),
        ),
        sources=(
            THIN_LAYER,
            LEAST_SQUARES,
        ),
        related=(
            "mechanical/D-4007",
            "mechanical/D-4009",
            "mechanical/D-4005",
        ),
        formula=_formula,
    )
)

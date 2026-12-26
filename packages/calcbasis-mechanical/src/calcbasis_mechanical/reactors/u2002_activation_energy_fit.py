"""mechanical/U-2002 — activation energy from rate constants."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_CONSTANT, LECTURE_RATES, ZERO, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-2002"


def _formula(v, ctx):
    x = [1.0 / (r["temperature"] + ZERO) for r in v["measurements"]]
    y = [math.log(r["rate_constant"]) for r in v["measurements"]]
    n = len(x)
    if max(x) - min(x) < 1e-9 * max(x):
        raise CalcError("invalid_value", f"{CALC_ID}: all tests have the same temperature.", hint="Vary it.")
    xm, ym = sum(x) / n, sum(y) / n
    sxx = sum((a - xm) ** 2 for a in x)
    slope = sum((a - xm) * (b - ym) for a, b in zip(x, y, strict=True)) / sxx
    level = ym - slope * xm
    rest = [b - level - slope * a for a, b in zip(x, y, strict=True)]
    square, spread = sum(e * e for e in rest), sum((b - ym) ** 2 for b in y)
    if slope >= 0.0:
        ctx.warn(
            "rate_falls", "The rate constant does not rise with temperature, so the activation energy is not positive."
        )
    out = {
        "activation_energy": -slope * GAS_CONSTANT / 1000.0,
        "log_pre_exponential": level,
        "r_squared": 1.0 - square / spread if spread > 0.0 else 1.0,
        "worst_deviation": max(abs(math.expm1(e)) for e in rest),
    }
    if abs(level) < 700.0:
        out["pre_exponential"] = math.exp(level)
    if n > 2:
        out["standard_error"] = math.sqrt(square / ((n - 2) * sxx)) * GAS_CONSTANT / 1000.0
    if v["target_temperature"] is not None:
        inverse = 1.0 / (v["target_temperature"] + ZERO)
        log = level + slope * inverse
        if abs(log) > 700.0:
            raise scope_error(CALC_ID, "the target is too far from the tests.", "Choose a nearer temperature.")
        out["rate_constant_target"] = math.exp(log)
        if not min(x) <= inverse <= max(x):
            ctx.warn("extrapolation", "The target temperature lies outside the tests.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Activation energy from rate constants at several temperatures",
        version="1.0.0",
        summary=(
            "Activation energy and pre-exponential factor by a straight line through ln k over 1/T, from two or "
            "more measured rate constants, with the fit, the standard error and the rate constant at another "
            "temperature."
        ),
        keywords=(
            "activation energy from data",
            "Arrhenius plot",
            "ln k versus 1/T",
            "linear regression rate constant",
            "two point activation energy",
            "活化能拟合",
            "阿伦尼乌斯图",
            "速率常数回归",
            "动力学数据处理",
            "指前因子拟合",
        ),
        inputs=(
            Param(
                "measurements",
                "Measured rate constants. All in the same unit, entered as numbers.",
                kind="table",
                min_rows=2,
                max_rows=50,
                fields=(
                    temperature("temperature", "Temperature of the test.", "t_i"),
                    positive("rate_constant", "Rate constant as a number.", "1", "k_i"),
                ),
            ),
            temperature(
                "target_temperature", "Temperature for which the rate constant is wanted.", "t_x", required=False
            ),
        ),
        outputs=(
            Output("activation_energy", "Activation energy.", "kJ/mol", "E_a"),
            Output("pre_exponential", "Pre-exponential factor, in the unit of the rate constants.", "1", "A"),
            Output("log_pre_exponential", "Natural logarithm of the pre-exponential factor.", "1", "B"),
            Output("r_squared", "Coefficient of determination of the line.", "1", "r_2"),
            Output(
                "standard_error", "Standard error of the activation energy, with three points or more.", "kJ/mol", "s_E"
            ),
            Output(
                "worst_deviation",
                "Largest deviation of a measured rate constant from the line, as a share.",
                "1",
                "d_m",
            ),
            Output("rate_constant_target", "Rate constant at the target temperature.", "1", "k_x"),
        ),
        formulas=(
            "x_i = 1/T_i, y_i = ln k_i",
            "b = Σ(x_i − x_m)·(y_i − y_m)/Σ(x_i − x_m)², E_a = −b·R",
            "B = y_m − b·x_m, A = e^B",
            "s_E = R·√{Σ(y_i − B − b·x_i)²/[(N − 2)·Σ(x_i − x_m)²]}",
            "r_2 = 1 − Σ(y_i − B − b·x_i)²/Σ(y_i − y_m)²",
            "k_x = exp(B + b/T_x)",
        ),
        assumptions=("Every point has the same relative error, since the line is fitted to ln k.",),
        limitations=(
            "Two points always give a perfect line; the error is then unknown.",
            (
                "A bend in the plot shows a change of the mechanism or diffusion in the catalyst. Then fit the two "
                "branches one by one."
            ),
        ),
        sources=(
            LECTURE_RATES,
            own("Straight line by least squares", "Ordinary linear regression of ln k over 1/T."),
        ),
        related=(
            "mechanical/U-2001",
            "mechanical/U-2004",
        ),
        formula=_formula,
    )
)

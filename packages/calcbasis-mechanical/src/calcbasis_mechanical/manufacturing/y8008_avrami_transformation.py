"""mechanical/Y-8008 — isothermal transformation by the Avrami equation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_AVRAMI, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-8008"


POINTS = ("first_time", "first_share", "second_time", "second_share")


def _formula(v, ctx):
    if any(v[n] == 100.0 for n in ("first_share", "second_share", "wanted_share")):
        raise scope_error(CALC_ID, "the equation reaches 100 % only after endless time.", "Use 99 %.")
    if v["exponent"] is not None or v["characteristic_time"] is not None:
        need(CALC_ID, v, ("exponent", "characteristic_time"), "a given curve")
        reject_unused(CALC_ID, v, POINTS, "a given curve")
        n, tau = v["exponent"], v["characteristic_time"]
    else:
        need(CALC_ID, v, POINTS, "a curve without exponent")
        a = -math.log1p(-v["first_share"] / 100.0)
        b = -math.log1p(-v["second_share"] / 100.0)
        if v["first_time"] == v["second_time"] or (b - a) * (v["second_time"] - v["first_time"]) <= 0.0:
            raise scope_error(CALC_ID, "the share must grow with the time.", "Check the two points.")
        n = math.log(b / a) / math.log(v["second_time"] / v["first_time"])
        tau = v["first_time"] / a ** (1.0 / n)
    if not 0.1 <= n <= 10.0:
        raise scope_error(CALC_ID, f"an exponent of {n:.3g} has no physical meaning.", "Usual values are 1 to 4.")

    def reach(percent: float) -> float:
        return tau * (-math.log1p(-percent / 100.0)) ** (1.0 / n)

    out = {
        "used_exponent": n,
        "used_time": tau,
        "start_time": reach(1.0),
        "half_time": reach(50.0),
        "finish_time": reach(99.0),
    }
    if v["time"] is not None:
        out["share"] = -100.0 * math.expm1(-math.exp(min(700.0, n * math.log(v["time"] / tau))))
    if v["wanted_share"] is not None:
        out["time_for_share"] = reach(v["wanted_share"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Isothermal transformation by the Avrami equation",
        version="1.0.0",
        summary="Share transformed over the time at a constant temperature, with the exponent and the characteristic time from two measured points or given.",
        keywords=(
            "Avrami",
            "isothermal transformation",
            "TTT",
            "recrystallisation kinetics",
            "JMAK",
            "等温转变",
            "转变分数",
            "Avrami 指数",
            "再结晶",
        ),
        inputs=(
            Param(
                "first_time",
                "Time of the first point.",
                unit="s",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_share",
                "Share transformed then.",
                unit="percent",
                symbol="f_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "second_time",
                "Time of the second point.",
                unit="s",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_share",
                "Share transformed then.",
                unit="percent",
                symbol="f_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param("exponent", "Avrami exponent.", symbol="n", required=False, hard_min=0.0, hard_min_exclusive=True),
            Param(
                "characteristic_time",
                "Characteristic time, at which 63.2 % is transformed.",
                unit="s",
                symbol="τ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time",
                "Time at which the share is wanted.",
                unit="s",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_share",
                "Share for which the time is wanted.",
                unit="percent",
                symbol="f_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("used_exponent", "Exponent used.", "1", "n_u"),
            Output("used_time", "Characteristic time used.", "s", "τ_u"),
            Output("start_time", "Time to 1 %.", "s", "t_s"),
            Output("half_time", "Time to 50 %.", "s", "t_50"),
            Output("finish_time", "Time to 99 %.", "s", "t_f"),
            Output("share", "Share at the time given.", "percent", "f"),
            Output("time_for_share", "Time to the share wanted.", "s", "t_w"),
        ),
        formulas=(
            "f = 1 − exp(−(t/τ)^n)",
            "n = ln(ln(1 − f_2)/ln(1 − f_1))/ln(t_2/t_1)",
            "t_w = τ·(−ln(1 − f_w))^(1/n)",
        ),
        assumptions=(
            "Constant temperature from the start.",
            "The share counts what can transform at this temperature, not always the whole steel.",
        ),
        limitations=(
            "Two points fix the curve but do not test it; use more points and compare.",
            "Not for cooling without the rule of additivity.",
        ),
        sources=(NPTEL_AVRAMI,),
        related=(
            "mechanical/Y-8006",
            "mechanical/Y-8001",
        ),
        formula=_formula,
    )
)

"""mechanical/X-2003 — ideal stages in closed form."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error
from ._moebius import stages_between
from ._stages import minimum_reflux

CALC_ID = "mechanical/X-2003"


SMOKER = own(
    "Stages along a straight operating line",
    "One stage is a ratio of linear functions of the liquid content; its two fixed points give the number of stages "
    "in closed form. The result is known as the equation of Smoker (1938).",
)


def _formula(v, ctx):
    a, r, q = v["relative_volatility"], v["reflux_ratio"], v["feed_quality"]
    feed, top, bottom = v["feed_fraction"], v["distillate_fraction"], v["bottoms_fraction"]
    if not bottom < feed < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    least = minimum_reflux(CALC_ID, a, feed, top, q)
    if r <= least * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the reflux must be above the least one, {least:.4g}.", "Raise the reflux.")
    if r + q <= 0.0:
        raise scope_error(CALC_ID, "no liquid is left below the feed.", "Raise the reflux.")
    x = (feed * (r + 1.0) - (1.0 - q) * top) / (r + q)
    y = (r * x + top) / (r + 1.0)
    if not bottom < x < top:
        raise scope_error(CALC_ID, "the operating lines do not cross between the products.", "Check the feed quality.")
    slope = (y - bottom) / (x - bottom)
    upper = stages_between(CALC_ID, a, r / (r + 1.0), top / (r + 1.0), top, x)
    lower = stages_between(CALC_ID, a, slope, bottom * (1.0 - slope), x, bottom)
    if r < 1.02 * least:
        ctx.warn("near_minimum", "The reflux is within 2 % of the least one: the stages react to any small change.")
    return {
        "minimum_reflux": least,
        "least_stages": math.log(top * (1.0 - bottom) / (bottom * (1.0 - top))) / math.log(a),
        "upper_stages": upper,
        "lower_stages": lower,
        "stages": upper + lower,
        "crossing": x,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ideal stages of a binary column in closed form (Smoker)",
        version="1.0.0",
        summary=(
            "Number of ideal stages above and below the feed for a constant relative volatility, from one formula "
            "and not tray by tray, so that high purities and hundreds of stages are no problem."
        ),
        keywords=(
            "Smoker equation",
            "analytical number of stages",
            "close boiling mixture stages",
            "ideal stages without McCabe-Thiele",
            "superfractionator stages",
            "Smoker 方程",
            "理论板数 解析解",
            "难分离物系 理论板数",
            "高纯度 精馏 板数",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light component, constant.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction("distillate_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottoms_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            positive("reflux_ratio", "Reflux over distillate.", "1", "R", hard_max=1e5),
            Param(
                "feed_quality",
                "Liquid share of the feed: 1 for boiling liquid, 0 for saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=-2.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("least_stages", "Ideal stages at total reflux.", "1", "N_m"),
            Output("upper_stages", "Ideal stages above the feed.", "1", "N_R"),
            Output("lower_stages", "Ideal stages below the feed, the reboiler included.", "1", "N_S"),
            Output("stages", "All ideal stages, the reboiler included.", "1", "N"),
            Output("crossing", "Liquid content where the operating lines cross.", "1", "x_c"),
        ),
        formulas=(
            "x_c = [x_F·(R + 1) − (1 − q)·x_D]/(R + q), y_c = (R·x_c + x_D)/(R + 1)",
            "above the feed: s = R/(R + 1), b = x_D/(R + 1); below: s = (y_c − x_W)/(x_c − x_W), b = x_W·(1 − s)",
            "k < l: roots of (α − 1)·s·x² − [α − (α − 1)·b − s]·x + b = 0",
            "β = [s + (α − 1)·s·l]/[s + (α − 1)·s·k]",
            "n(x_0, x_1) = ln{(x_0 − k)·(l − x_1)/[(l − x_0)·(x_1 − k)]}/ln β",
            "N_R = n(x_D, x_c), N_S = n(x_c, x_W), N = N_R + N_S",
            "N_m = ln{x_D·(1 − x_W)/[x_W·(1 − x_D)]}/ln α",
            "R_m = (x_D − y_p)/(y_p − x_p), pinch at the feed",
        ),
        assumptions=(
            "Constant relative volatility and constant molar flows.",
            "Total condenser with reflux at its boiling point; feed on the best stage.",
        ),
        limitations=(
            "The stages are not whole numbers; round up and divide by the tray efficiency.",
            "For equilibrium curves that are not hyperbolas use mechanical/X-2008 or mechanical/X-2010.",
        ),
        sources=(SMOKER,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-2008",
            "mechanical/X-2011",
            "mechanical/X-2012",
        ),
        formula=_formula,
    )
)

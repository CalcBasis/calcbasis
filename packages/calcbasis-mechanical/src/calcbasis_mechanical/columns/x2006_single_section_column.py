"""mechanical/X-2006 — column with one section only."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, scope_error, value_error
from ._moebius import stages_between
from ._stages import liquid, vapor

CALC_ID = "mechanical/X-2006"


SINGLE = own(
    "Balance of a column with one operating line",
    "Component balances of a column without reflux or without reboiler, with the closed form of the stage count.",
)


def _formula(v, ctx):
    a, feed, pure, d = v["relative_volatility"], v["feed_fraction"], v["product_fraction"], v["overhead_share"]
    if v["section"] == "stripping":
        if pure >= feed:
            raise value_error(CALC_ID, "the bottoms must hold less than the feed.", "Check the contents.")
        limit = (feed - pure) / (vapor(a, feed) - pure)
        if d <= limit * (1.0 + 1e-9):
            raise scope_error(CALC_ID, f"the overhead share must be above {limit:.4g}.", "Boil up more.")
        other = (feed - (1.0 - d) * pure) / d
        top, bottom = other, pure
        stages = stages_between(CALC_ID, a, 1.0 / d, -(1.0 - d) * pure / d, feed, pure)
    else:
        if pure <= feed:
            raise value_error(CALC_ID, "the distillate must hold more than the feed.", "Check the contents.")
        end = liquid(a, feed)
        limit = (feed - end) / (pure - end)
        if d >= limit * (1.0 - 1e-9):
            raise scope_error(CALC_ID, f"the overhead share must be below {limit:.4g}.", "Take off less.")
        other = (feed - d * pure) / (1.0 - d)
        top, bottom = pure, other
        stages = stages_between(CALC_ID, a, 1.0 - d, d * pure, pure, other)
    return {
        "limit_share": limit,
        "stages": stages,
        "other_fraction": other,
        "light_recovery": d * top / feed,
        "heavy_recovery": (1.0 - d) * (1.0 - bottom) / (1.0 - feed),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column with a stripping or a rectifying section only",
        version="1.0.0",
        summary=(
            "Ideal stages, products and recovery of a column that is fed at the top and has only a reboiler, or "
            "that is fed with vapour at the bottom and has only a condenser."
        ),
        keywords=(
            "stripping column stages",
            "rectifying column only",
            "enriching column",
            "column fed at the top",
            "column without rectifying section",
            "提馏塔 理论板数",
            "只有提馏段",
            "只有精馏段",
            "塔顶进料",
            "回收塔 精馏",
        ),
        inputs=(
            Param(
                "section",
                "stripping: boiling feed on the top stage, reboiler below; rectifying: vapour feed below the lowest stage, condenser above.",
                kind="choice",
                choices=("stripping", "rectifying"),
            ),
            Param(
                "relative_volatility",
                "Relative volatility of the light component, constant.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction(
                "product_fraction",
                "Mole fraction of the light component in the pure product: the bottoms of a stripping, the distillate of a rectifying column.",
                "x_P",
            ),
            inner_fraction("overhead_share", "Overhead product over feed, in moles.", "d"),
        ),
        outputs=(
            Output(
                "limit_share",
                "Overhead share with endless stages: the least one for stripping, the largest one for rectifying.",
                "1",
                "d_m",
            ),
            Output("stages", "Ideal stages, the reboiler of a stripping column included.", "1", "N"),
            Output("other_fraction", "Mole fraction of the light component in the other product.", "1", "x_O"),
            Output("light_recovery", "Part of the light component that leaves at the top.", "1", "φ_L"),
            Output("heavy_recovery", "Part of the heavy component that leaves at the bottom.", "1", "φ_H"),
        ),
        formulas=(
            ("stripping: x_O = [x_F − (1 − d)·x_P]/d, d_m = (x_F − x_P)/(y_F − x_P), y_F = α·x_F/[1 + (α − 1)·x_F]"),
            "rectifying: x_O = (x_F − d·x_P)/(1 − d), d_m = (x_F − x_e)/(x_P − x_e), x_e = x_F/[α − (α − 1)·x_F]",
            "stripping: y = x/d − (1 − d)·x_P/d from x_F to x_P",
            "rectifying: y = (1 − d)·x + d·x_P from x_P to x_O",
            "N from the closed form of mechanical/X-2003 along that line",
            "φ_L = d·x_top/x_F, φ_H = (1 − d)·(1 − x_bottom)/(1 − x_F)",
        ),
        assumptions=(
            "Constant relative volatility and constant molar flows.",
            "The feed is at its boiling point for stripping and at its dew point for rectifying.",
        ),
        limitations=(
            "Only one of the two products can be pure.",
            "With a cold feed a stripping column needs more vapour than counted here.",
        ),
        sources=(SINGLE,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-2003",
            "mechanical/X-2005",
            "mechanical/X-2012",
        ),
        formula=_formula,
    )
)

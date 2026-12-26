"""mechanical/X-2012 — products of an existing column."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, own, positive, scope_error, value_error
from ._stages import liquid

CALC_ID = "mechanical/X-2012"


RATING = own(
    "Stage by stage calculation of a column with given stages",
    "Derived from the balances around both ends of the column with constant molar flows; the composition of the "
    "distillate is found so that the last stage delivers the bottoms of the overall balance.",
)


def _formula(v, ctx):
    a, xf, q, r = v["relative_volatility"], v["feed"], v["feed_quality"], v["reflux_ratio"]
    share, count, inlet = v["distillate_share"], round(v["stages"]), round(v["feed_stage"])
    if count < 2 or inlet > count:
        raise value_error(
            CALC_ID,
            "the column needs two stages or more and the feed on one of them.",
            "The reboiler is the last stage.",
        )
    vapor_flow, liquid_flow = (r + 1.0) * share - (1.0 - q), r * share + q
    if vapor_flow <= 0.0:
        raise scope_error(CALC_ID, "no vapour is left below the feed.", "Raise the reflux ratio.")

    def run(xd):
        """Excess of the last liquid over the bottoms of the balance, and the liquid on the feed stage."""
        xb = (xf - share * xd) / (1.0 - share)
        y, at_feed = xd, xd
        for n in range(1, count + 1):
            x = liquid(a, y)
            if n == inlet:
                at_feed = x
            if n < inlet:
                y = (r * x + xd) / (r + 1.0)
            else:
                y = (liquid_flow * x - (1.0 - share) * xb) / vapor_flow
            if n < count and not 0.0 < y < 1.0:
                return (1.0 if y >= 1.0 else -1.0), at_feed
        return x - xb, at_feed

    limit = min(1.0, xf / share)
    xd = bisect(lambda x: run(x)[0], xf, limit)
    xb = max((xf - share * xd) / (1.0 - share), 0.0)
    if xf / share < 1.0 and xd > 0.98 * limit:
        ctx.warn("balance_limit", "The balance limits the purity, not the stages: take less distillate.")
    return {
        "distillate": xd,
        "bottoms": xb,
        "light_recovery": share * xd / xf,
        "heavy_recovery": (1.0 - share) * (1.0 - xb) / (1.0 - xf),
        "feed_stage_liquid": run(xd)[1],
        "boilup": vapor_flow,
        "limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Products of an existing column from its stages and reflux",
        version="1.0.0",
        summary=(
            "Composition of distillate and bottoms that a column with a given number of ideal stages, feed stage "
            "and reflux ratio delivers from a feed of two components."
        ),
        keywords=(
            "rating of a distillation column",
            "column performance calculation",
            "product purity from number of stages",
            "effect of reflux on purity",
            "operating column simulation binary",
            "feed stage location effect",
            "精馏塔核算",
            "操作型计算",
            "由板数求产品组成",
            "回流比对纯度的影响",
            "进料位置影响",
            "二元精馏操作计算",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light to the heavy component.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            inner_fraction("feed", "Mole fraction of the light component in the feed.", "x_F"),
            Param(
                "feed_quality",
                "Liquid share of the feed: 1 for boiling liquid, 0 for saturated vapour, above 1 if subcooled.",
                symbol="q",
                hard_min=0.0,
                hard_max=5.0,
                default=1.0,
                default_reason="feed at its boiling point",
            ),
            positive(
                "stages",
                "Ideal stages, with the reboiler as the last one. Real trays times efficiency, plus one.",
                "1",
                "N",
                whole=True,
                hard_max=1000.0,
            ),
            positive(
                "feed_stage",
                "Stage that takes the feed, counted from the top.",
                "1",
                "n_F",
                whole=True,
                hard_max=1000.0,
            ),
            positive("reflux_ratio", "Reflux ratio.", "1", "R", hard_max=1e6),
            inner_fraction("distillate_share", "Distillate over feed, in moles.", "d_F"),
        ),
        outputs=(
            Output("distillate", "Mole fraction of the light component in the distillate.", "1", "x_D"),
            Output("bottoms", "Mole fraction of the light component in the bottoms.", "1", "x_B"),
            Output("light_recovery", "Share of the light component that reaches the distillate.", "1", "φ_L"),
            Output("heavy_recovery", "Share of the heavy component that stays in the bottoms.", "1", "φ_H"),
            Output(
                "feed_stage_liquid", "Mole fraction of the light component in the liquid on the feed stage.", "1", "x_n"
            ),
            Output("boilup", "Vapour from the reboiler over the feed, in moles.", "1", "v_F"),
            Output("limit", "Highest mole fraction of the distillate that the balance allows.", "1", "x_Dm"),
        ),
        formulas=(
            "y = α·x/[1 + (α − 1)·x], x = y/[α − (α − 1)·y]",
            "x_B = (x_F − d_F·x_D)/(1 − d_F)",
            "y_1 = x_D; for n < n_F: y_{n+1} = (R·x_n + x_D)/(R + 1)",
            "for n ≥ n_F: y_{n+1} = [(R·d_F + q)·x_n − (1 − d_F)·x_B]/v_F, v_F = (R + 1)·d_F − (1 − q)",
            "x_D so that x_N = x_B",
            "φ_L = d_F·x_D/x_F, φ_H = (1 − d_F)·(1 − x_B)/(1 − x_F)",
            "x_Dm = min(1, x_F/d_F)",
        ),
        assumptions=(
            (
                "Constant relative volatility and constant molar flows; total condenser that returns boiling liquid; "
                "partial reboiler."
            ),
            "The column can carry the flows: no flooding, no weeping.",
        ),
        limitations=(
            (
                "The distillate share decides at least as much as the reflux: if it is above x_F, the distillate "
                "cannot be pure, however many stages there are."
            ),
            "Azeotropes and strongly bent equilibrium curves are outside the method.",
            "The efficiency of the trays changes with the load, and with it the number of ideal stages.",
        ),
        sources=(RATING,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-2005",
            "mechanical/X-7301",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)

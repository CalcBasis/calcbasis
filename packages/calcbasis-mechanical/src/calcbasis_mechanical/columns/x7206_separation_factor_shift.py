"""mechanical/X-7206 — products after a change of operation."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import bisect, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-7206"


FACTOR = own(
    "Balance with a constant separation factor",
    "The ratio of the odds in both products is kept; with the balance it gives both contents.",
)


def _formula(v, ctx):
    top, bottom, feed = v["distillate_fraction"], v["bottoms_fraction"], v["feed_fraction"]
    if bottom >= top:
        raise value_error(CALC_ID, "the distillate must hold more than the bottoms.", "Exchange the two.")
    s = v["separation_change"] * top * (1.0 - bottom) / ((1.0 - top) * bottom)
    if s <= 1.0 + 1e-9:
        raise scope_error(CALC_ID, "nothing would be separated any more.", "Check the change.")

    def above(x):
        return s * x / (1.0 + (s - 1.0) * x)

    share = v["distillate_share"]
    if share is None:
        low = top / (s - (s - 1.0) * top)
        if not low < feed < top:
            raise scope_error(CALC_ID, "this feed cannot give the same distillate.", "Give the share.")
        share = (feed - low) / (top - low)
    x = bisect(lambda x: share * above(x) + (1.0 - share) * x - feed, 0.0, feed)
    y = above(x)
    if min(x, 1.0 - y) <= 1e-15:
        raise scope_error(CALC_ID, "a product would be pure beyond any meaning.", "Check the contents.")
    out = {
        "separation_factor": s,
        "distillate_share_used": share,
        "new_distillate": y,
        "new_bottoms": x,
        "light_recovery": share * y / feed,
        "sensitivity": -(y - x) / (share + (1.0 - share) * x * (1.0 - x) / (y * (1.0 - y))),
    }
    wanted = v["wanted_bottoms"]
    if wanted is not None:
        if not wanted < feed < above(wanted):
            raise scope_error(CALC_ID, "no share gives these bottoms with this feed.", "Raise the separation.")
        out.update(needed_share=(feed - wanted) / (above(wanted) - wanted), needed_distillate=above(wanted))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column in operation: how the products shift with feed and draw",
        version="1.0.0",
        summary=(
            "New contents of distillate and bottoms when the feed content, the share of distillate or the "
            "separation of a running column changes, and the share of distillate for a wanted purity."
        ),
        keywords=(
            "separation factor column",
            "effect of distillate rate on purity",
            "product shift feed composition",
            "column operation what if",
            "分离因子 精馏塔",
            "采出率 纯度 影响",
            "进料组成变化 产品纯度",
            "操作变化 估算",
        ),
        inputs=(
            inner_fraction("distillate_fraction", "Light component in the distillate now.", "x_D"),
            inner_fraction("bottoms_fraction", "Light component in the bottoms now.", "x_W"),
            inner_fraction("feed_fraction", "Light component in the feed after the change.", "z_F"),
            inner_fraction(
                "distillate_share",
                "Distillate over feed after the change; without it the share that keeps the distillate.",
                "d",
                required=False,
            ),
            positive(
                "separation_change",
                "Separation factor after the change over that before.",
                "1",
                "f_S",
                default=1.0,
                default_reason="same reflux and trays",
                hard_max=1e6,
            ),
            inner_fraction(
                "wanted_bottoms",
                "Light component wanted in the bottoms, for the share it needs.",
                "x_w",
                required=False,
            ),
        ),
        outputs=(
            Output("separation_factor", "Separation factor after the change.", "1", "S"),
            Output("distillate_share_used", "Distillate over feed.", "1", "d_u"),
            Output("new_distillate", "Light component in the distillate after the change.", "1", "x_1"),
            Output("new_bottoms", "Light component in the bottoms after the change.", "1", "x_2"),
            Output("light_recovery", "Part of the light component in the distillate.", "1", "φ_L"),
            Output("sensitivity", "Change of the distillate content for each unit of the share.", "1", "k_D"),
            Output("needed_share", "Distillate over feed for the wanted bottoms.", "1", "d_w"),
            Output("needed_distillate", "Light component in the distillate then.", "1", "x_3"),
        ),
        formulas=(
            "S = f_S·x_D·(1 − x_W)/[(1 − x_D)·x_W]",
            "z_F = d_u·x_1 + (1 − d_u)·x_2",
            "x_1 = S·x_2/[1 + (S − 1)·x_2]",
            "φ_L = d_u·x_1/z_F",
            "k_D = −(x_1 − x_2)/{d_u + (1 − d_u)·x_2·(1 − x_2)/[x_1·(1 − x_1)]}",
            "x_3 = S·x_w/[1 + (S − 1)·x_w], d_w = (z_F − x_w)/(x_3 − x_w)",
        ),
        assumptions=(
            (
                "The separation factor stays the same when only the draw or the feed changes: a rule that holds well "
                "for small changes."
            ),
            "Two components.",
        ),
        limitations=(
            "It hides the move of the feed stage and flooding.",
            ("More reflux raises the separation factor; take the change from two test runs or from mechanical/X-2012."),
            "Near pure products the contents react by powers of ten.",
        ),
        sources=(FACTOR,),
        related=(
            "mechanical/X-2001",
            "mechanical/X-2012",
            "mechanical/X-3208",
            "mechanical/X-7301",
        ),
        formula=_formula,
    )
)

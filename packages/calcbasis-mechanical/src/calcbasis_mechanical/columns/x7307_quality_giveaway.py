"""mechanical/X-7307 — purity above the specification."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, own, positive, scope_error, value_error
from ._moebius import stages_between
from ._stages import minimum_reflux

CALC_ID = "mechanical/X-7307"


GIVEAWAY = own(
    "Reflux for fixed stages",
    "The stages of a binary column in closed form, solved for the reflux ratio at both purities.",
)


def _reflux(a, n, feed, top, bottom):
    least = minimum_reflux(CALC_ID, a, feed, top, 1.0)

    def stages(r):
        slope = (r * feed + top) / (r + 1.0)
        slope = (slope - bottom) / (feed - bottom)
        upper = stages_between(CALC_ID, a, r / (r + 1.0), top / (r + 1.0), top, feed)
        return upper + stages_between(CALC_ID, a, slope, bottom * (1.0 - slope), feed, bottom)

    fewest = math.log(top * (1.0 - bottom) / (bottom * (1.0 - top))) / math.log(a)
    if n <= fewest * 1.0001:
        raise scope_error(
            CALC_ID,
            f"a purity of {top:.6g} needs more than {fewest:.4g} stages even at total reflux.",
            "Check stages and purity.",
        )
    low, high = math.log(1e-7), math.log(1e7)
    if stages(least * (1.0 + math.exp(low))) < n:
        return least
    if stages(least * (1.0 + math.exp(high))) > n:
        raise scope_error(CALC_ID, "the stages do only at nearly total reflux.", "Check stages and purity.")
    return least * (1.0 + math.exp(bisect(lambda u: n - stages(least * (1.0 + math.exp(u))), low, high, 80)))


def _formula(v, ctx):
    feed, bottom = v["feed_fraction"], v["bottoms_fraction"]
    now, need = v["present_purity"], v["needed_purity"]
    if not bottom < feed < min(now, need):
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    first, second = (_reflux(v["relative_volatility"], v["stages"], feed, top, bottom) for top in (now, need))
    d1, d2 = ((feed - bottom) / (top - bottom) for top in (now, need))
    v1, v2 = (first + 1.0) * d1, (second + 1.0) * d2
    if need >= now:
        ctx.warn("no_giveaway", "The column does not run above the needed purity: the savings are negative or zero.")
    out = {
        "present_reflux": first,
        "needed_reflux": second,
        "present_vapor": v1,
        "needed_vapor": v2,
        "vapor_saving": 100.0 * (1.0 - v2 / v1),
        "more_distillate": 100.0 * (d2 / d1 - 1.0),
    }
    if v["feed"] is not None:
        out["distillate_gain"] = v["feed"] * (d2 - d1)
        if v["heat_of_vaporization"] is not None:
            out["heat_saving"] = v["feed"] * (v1 - v2) * v["heat_of_vaporization"] / 3.6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Purity above the specification: heat and product given away by a column",
        version="1.0.0",
        summary=(
            "Reflux, vapour and distillate of a column with fixed stages at the purity it runs now and at the "
            "purity that is needed, and what the difference costs."
        ),
        keywords=(
            "quality giveaway distillation",
            "product purity over specification",
            "over-purification energy",
            "reflux reduction savings",
            "column optimization energy purity",
            "产品质量富余",
            "质量过剩 能耗",
            "产品纯度 超标 节能",
            "降低回流比 节能",
            "卡边操作",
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
            positive("stages", "Ideal stages, the reboiler included.", "1", "N", hard_max=300.0),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction("present_purity", "Light component in the distillate as the column runs now.", "x_1"),
            inner_fraction("needed_purity", "Light component in the distillate that is needed.", "x_2"),
            inner_fraction("bottoms_fraction", "Light component in the bottoms, kept constant.", "x_W"),
            positive("feed", "Flow of the feed.", "kmol/h", "F", required=False),
            positive("heat_of_vaporization", "Heat of vaporization of the mixture.", "kJ/mol", "h_v", required=False),
        ),
        outputs=(
            Output("present_reflux", "Reflux ratio now.", "1", "R_1"),
            Output("needed_reflux", "Reflux ratio for the needed purity.", "1", "R_2"),
            Output("present_vapor", "Vapour over feed now.", "1", "v_1"),
            Output("needed_vapor", "Vapour over feed for the needed purity.", "1", "v_2"),
            Output("vapor_saving", "Vapour saved.", "%", "δ_v"),
            Output("more_distillate", "Additional distillate over the present one.", "%", "δ_D"),
            Output("heat_saving", "Heat saved.", "kW", "Q_s"),
            Output("distillate_gain", "Additional distillate.", "kmol/h", "D_g"),
        ),
        formulas=(
            "N(R, x_D): ideal stages from mechanical/X-2003, boiling feed on the best stage",
            "R_1: N(R_1, x_1) = N, R_2: N(R_2, x_2) = N",
            "D_i/F = (x_F − x_W)/(x_i − x_W)",
            "v_i = (R_i + 1)·D_i/F",
            "δ_v = 100·(1 − v_2/v_1), δ_D = 100·(D_2/D_1 − 1)",
            "Q_s = F·(v_1 − v_2)·h_v, D_g = D_2 − D_1",
        ),
        assumptions=(
            (
                "Two components with a constant relative volatility and constant molar flows; the feed is a boiling "
                "liquid."
            ),
            (
                "The number of ideal stages does not change with the load, and the feed enters at the best stage in "
                "both cases."
            ),
        ),
        limitations=(
            (
                "Keep a margin for the swings of the control: the average may only come as close to the limit as the "
                "swings are small."
            ),
            "If the column is near flooding, the saved vapour can also be used for more feed.",
        ),
        sources=(GIVEAWAY,),
        related=(
            "mechanical/X-2003",
            "mechanical/X-2012",
            "mechanical/X-7206",
            "mechanical/X-2013",
        ),
        formula=_formula,
    )
)

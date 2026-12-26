"""mechanical/X-2111 — first check of a separation by distillation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, value_error
from ._stages import minimum_reflux

CALC_ID = "mechanical/X-2111"


SCREEN = own(
    "Least stages and least reflux of two components",
    "Equation of Fenske, and operating lines that meet on the equilibrium curve at a boiling feed.",
)


def _formula(v, ctx):
    feed, top, bottom = v["feed_fraction"], v["distillate_fraction"], v["bottoms_fraction"]
    if not bottom < feed < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    factor = top * (1.0 - bottom) / ((1.0 - top) * bottom)
    share = (feed - bottom) / (top - bottom)

    def look(a):
        least = minimum_reflux(CALC_ID, a, feed, top, 1.0)
        return math.log(factor) / math.log(a), least, (v["reflux_factor"] * least + 1.0) * share

    stages, reflux, vapor = look(v["relative_volatility"])
    out = {"separation_factor": factor, "least_stages": stages, "minimum_reflux": reflux, "vapor_per_feed": vapor}
    if v["heat_of_vaporization"] is not None:
        out["heat_per_feed"] = vapor * v["heat_of_vaporization"]
    if v["relative_volatility"] < 1.05:
        ctx.warn(
            "very_close",
            "Relative volatility below 1.05: look at extractive distillation, crystallization or adsorption.",
        )
    elif v["relative_volatility"] < 1.2:
        ctx.warn("close", "Relative volatility below 1.2: many stages and much heat; compare with a solvent.")
    if v["changed_volatility"] is not None:
        other = look(v["changed_volatility"])
        out.update(changed_least_stages=other[0], changed_minimum_reflux=other[1], changed_vapor_per_feed=other[2])
        out["vapor_saving"] = 100.0 * (1.0 - other[2] / vapor)
        if other[2] >= vapor:
            ctx.warn("no_gain", "The changed volatility saves no vapour.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Is distillation the right way? Stages and vapour from the relative volatility, with and without a solvent"
        ),
        version="1.0.0",
        summary=(
            "Least stages, least reflux and vapour to be raised for a two-component separation, and the same with "
            "the relative volatility that a solvent or another pressure would give."
        ),
        keywords=(
            "is distillation suitable",
            "relative volatility screening",
            "close boiling mixture",
            "entrainer benefit",
            "when to use extractive distillation",
            "是否适合精馏",
            "分离系数 初判",
            "近沸点混合物 分离",
            "夹带剂 效果 初判",
            "相对挥发度 接近1",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility as it is.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "changed_volatility",
                "Relative volatility with a solvent or at another pressure.",
                symbol="α_S",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction("distillate_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottoms_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            Param(
                "reflux_factor",
                "Reflux over the least reflux.",
                symbol="f_R",
                default=1.2,
                default_reason="a value to start with",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            positive("heat_of_vaporization", "Heat of vaporization of the mixture.", "kJ/mol", "h_v", required=False),
        ),
        outputs=(
            Output("separation_factor", "Separation factor of the two products.", "1", "S_F"),
            Output("least_stages", "Least ideal stages.", "1", "N_m"),
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("vapor_per_feed", "Vapour raised for each mole of feed.", "1", "v_F"),
            Output("heat_per_feed", "Heat for each mole of feed.", "kJ/mol", "q_F"),
            Output("changed_least_stages", "Least ideal stages with the changed volatility.", "1", "N_mS"),
            Output("changed_minimum_reflux", "Least reflux ratio with the changed volatility.", "1", "R_mS"),
            Output("changed_vapor_per_feed", "Vapour for each mole of feed with the changed volatility.", "1", "v_S"),
            Output("vapor_saving", "Vapour saved by the change.", "%", "δ_v"),
        ),
        formulas=(
            "S_F = x_D·(1 − x_W)/[(1 − x_D)·x_W]",
            "N_m = ln S_F/ln α",
            "R_m = (x_D − y_F)/(y_F − x_F), y_F = α·x_F/[1 + (α − 1)·x_F]",
            "D/F = (x_F − x_W)/(x_D − x_W)",
            "v_F = (f_R·R_m + 1)·D/F, q_F = v_F·h_v",
            "N_mS, R_mS, v_S: the same with α_S, δ_v = 100·(1 − v_S/v_F)",
        ),
        assumptions=(
            (
                "Two components with a constant relative volatility and constant molar flows; the feed is a boiling "
                "liquid."
            ),
            "The changed volatility is meant without counting the solvent.",
        ),
        limitations=(
            (
                "Only a first look. The heat to warm the solvent and the second column that recovers it are not in "
                "these numbers."
            ),
            (
                "Below a relative volatility of about 1.05 ordinary distillation is seldom the best way. Above about "
                "1.5 a solvent hardly pays."
            ),
            (
                "Azeotropes: if the volatility passes 1 between the products, no column of this kind works. See "
                "mechanical/X-1213."
            ),
        ),
        sources=(SCREEN,),
        related=(
            "mechanical/X-2003",
            "mechanical/X-2306",
            "mechanical/X-1213",
            "mechanical/S-4011",
        ),
        formula=_formula,
    )
)

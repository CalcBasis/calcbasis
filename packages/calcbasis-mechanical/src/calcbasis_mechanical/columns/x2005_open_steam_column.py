"""mechanical/X-2005 — distillation with live steam in the bottom."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error
from ._stages import liquid, minimum_reflux

CALC_ID = "mechanical/X-2005"


OPEN_STEAM = own(
    "Material balance of a column with live steam and stage by stage calculation",
    "Derived from the balances of moles and of the light component around both ends of the column, with constant molar "
    "flows. The lower operating line meets the axis at the composition of the bottoms.",
)


def _formula(v, ctx):
    a, xf, xd, xb, q = v["relative_volatility"], v["feed"], v["distillate"], v["bottoms"], v["feed_quality"]
    if not xb < xf < xd:
        raise value_error(
            CALC_ID, "the light component must rise from bottoms over feed to distillate.", "Check the mole fractions."
        )
    least = minimum_reflux(CALC_ID, a, xf, xd, q)
    reflux = v["reflux_ratio"] if v["reflux_ratio"] is not None else v["reflux_factor"] * least
    if reflux <= least * (1.0 + 1e-9):
        raise value_error(CALC_ID, f"the reflux ratio must be above the minimum of {least:.4g}.", "Give more reflux.")
    top = (xf - q * xb) / (xd + reflux * xb)
    steam, water = (reflux + 1.0) * top - (1.0 - q), reflux * top + q
    if top <= 0.0 or steam <= 0.0:
        raise scope_error(CALC_ID, "the balance leaves no distillate or no steam.", "Check feed quality and bottoms.")
    cross = (xd / (reflux + 1.0) + water * xb / steam) / (water / steam - reflux / (reflux + 1.0))
    x = previous = y = xd
    stages = feed_stage = 0
    while x > xb:
        previous, x = x, liquid(a, y)
        stages += 1
        if not feed_stage and x <= cross:
            feed_stage = stages
        y = water * (x - xb) / steam if feed_stage else (reflux * x + xd) / (reflux + 1.0)
        if stages >= 1000:
            raise scope_error(CALC_ID, "more than 1000 stages.", "Raise the reflux ratio or lower the purities.")
    return {
        "stages": stages,
        "stages_exact": stages - 1 + (previous - xb) / (previous - x),
        "feed_stage": feed_stage or stages,
        "minimum_reflux": least,
        "reflux": reflux,
        "steam_ratio": steam,
        "distillate_share": top,
        "bottoms_share": water,
        "recovery": top * xd / xf,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Distillation of an aqueous mixture with live steam: stages and steam",
        version="1.0.0",
        summary=(
            "Ideal stages of a column that is heated by steam blown into the bottom instead of a reboiler, with "
            "the steam, the products and the light component that is lost with the diluted bottoms."
        ),
        keywords=(
            "open steam distillation",
            "live steam distillation column",
            "direct steam injection column",
            "McCabe-Thiele open steam",
            "steam stripping alcohol from water",
            "beer column stages",
            "直接蒸汽加热精馏",
            "直接水蒸气加热",
            "塔底通蒸汽",
            "酒精提浓塔",
            "废水汽提精馏",
            "理论板数",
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
            inner_fraction("feed", "Mole fraction of the light component in the feed; the rest is water.", "x_F"),
            inner_fraction("distillate", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction(
                "bottoms", "Mole fraction of the light component in the water that leaves at the bottom.", "x_B"
            ),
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
                "reflux_ratio", "Reflux ratio to use; without it reflux_factor applies.", "1", "R", required=False
            ),
            positive(
                "reflux_factor",
                "Reflux ratio over the minimum, used without reflux_ratio.",
                "1",
                "f_R",
                default=1.3,
                default_reason="a starting value; compare several",
            ),
        ),
        outputs=(
            Output("stages", "Ideal stages, rounded up.", "1", "N"),
            Output("stages_exact", "Ideal stages with the share of the last one.", "1", "N_x"),
            Output("feed_stage", "Stage that takes the feed, counted from the top.", "1", "n_F"),
            Output("minimum_reflux", "Least reflux ratio, with endless stages.", "1", "R_min"),
            Output("reflux", "Reflux ratio used.", "1", "R_u"),
            Output("steam_ratio", "Steam over feed, in moles.", "1", "s_F"),
            Output("distillate_share", "Distillate over feed, in moles.", "1", "d_F"),
            Output("bottoms_share", "Water at the bottom over feed, in moles.", "1", "b_F"),
            Output("recovery", "Share of the light component of the feed that reaches the distillate.", "1", "φ"),
        ),
        formulas=(
            "y = α·x/[1 + (α − 1)·x], x = y/[α − (α − 1)·y]",
            "q·x_p + (1 − q)·y_p = x_F, y_p = y(x_p), R_min = (x_D − y_p)/(y_p − x_p)",
            "R_u = R or f_R·R_min",
            "d_F = (x_F − q·x_B)/(x_D + R_u·x_B)",
            "b_F = R_u·d_F + q, s_F = (R_u + 1)·d_F − (1 − q)",
            "above the feed: y_{n+1} = (R_u·x_n + x_D)/(R_u + 1)",
            "below the feed: y_{n+1} = b_F·(x_n − x_B)/s_F",
            "y_1 = x_D, steps until x_N ≤ x_B; feed on the stage n_F where the lines cross",
            "φ = d_F·x_D/x_F",
        ),
        assumptions=(
            ("Water is the heavy component; the steam is saturated and pure, and condenses to the same molar flow."),
            "Constant relative volatility and constant molar flows; total condenser that returns boiling liquid.",
            "The feed enters on the best stage.",
        ),
        limitations=(
            (
                "Alcohols and water form curved equilibrium lines and azeotropes: the relative volatility then "
                "changes along the column, and this gives an estimate at most."
            ),
            "Superheated steam and heat losses change the flows a little.",
            "Real trays follow with the efficiency in mechanical/S-4010.",
        ),
        sources=(OPEN_STEAM,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-2012",
            "mechanical/S-4010",
            "mechanical/X-6303",
        ),
        formula=_formula,
    )
)

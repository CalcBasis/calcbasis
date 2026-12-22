"""mechanical/S-4012 — binary distillation stage by stage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, positive

CALC_ID = "mechanical/S-4012"


def _formula(v, ctx):
    a, xf, xd, xb, q = v["relative_volatility"], v["feed"], v["distillate"], v["bottoms"], v["feed_quality"]
    if not xb < xf < xd:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the light component must rise from bottoms over feed to distillate.",
            hint="All three are mole fractions of the more volatile component.",
        )

    def vapor(x: float) -> float:
        return a * x / (1.0 + (a - 1.0) * x)

    def liquid(y: float) -> float:
        return y / (a - (a - 1.0) * y)

    # Pinch: where the feed line crosses the equilibrium curve.
    low, high = 0.0, 1.0
    for _ in range(200):
        x = 0.5 * (low + high)
        if q * x + (1.0 - q) * vapor(x) < xf:
            low = x
        else:
            high = x
    pinch, pinch_vapor = 0.5 * (low + high), vapor(0.5 * (low + high))
    if xd <= pinch_vapor:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a single flash reaches this distillate; no column is needed. No result is returned.",
            hint="Check the purities and the feed quality.",
        )
    minimum = (xd - pinch_vapor) / (pinch_vapor - pinch)
    reflux = v["reflux_ratio"] if v["reflux_ratio"] is not None else v["reflux_factor"] * minimum
    if reflux <= minimum * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the reflux ratio must be above the minimum of {minimum:.4g}.",
            hint="Usual columns run at 1.05 to 1.5 times the minimum.",
        )
    share = (xf - xb) / (xd - xb)
    up_liquid, up_vapor = reflux * share, (reflux + 1.0) * share
    down_liquid, down_vapor = up_liquid + q, up_vapor - (1.0 - q)
    if down_vapor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no vapour is left below the feed. No result is returned.",
            hint="The feed carries more vapour than the column needs; raise the reflux ratio.",
        )
    # Liquid mole fraction at which the two operating lines meet.
    cross = (share * xd + (1.0 - share) * xb * up_vapor / down_vapor) / (
        down_liquid * up_vapor / down_vapor - up_liquid
    )
    y, stages, feed_stage = xd, 0, 0
    x = previous = xd
    while x > xb:
        previous, x = x, liquid(y)
        stages += 1
        if not feed_stage and x <= cross:
            feed_stage = stages
        if feed_stage:
            y = (down_liquid * x - (1.0 - share) * xb) / down_vapor
        else:
            y = (up_liquid * x + share * xd) / up_vapor
        if stages >= 1000:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: more than 1000 stages. No result is returned.",
                hint="Raise the reflux ratio or lower the purities.",
            )
    exact = stages - 1 + (previous - xb) / (previous - x)
    return {
        "stages": stages,
        "stages_exact": exact,
        "feed_stage": feed_stage or stages,
        "minimum_reflux": minimum,
        "reflux": reflux,
        "minimum_stages": math.log(xd / (1.0 - xd) * (1.0 - xb) / xb) / math.log(a),
        "distillate_share": share,
        "boilup": down_vapor / (1.0 - share),
    }


register(
    Calculation(
        id=CALC_ID,
        name="McCabe-Thiele stages of a two-component column",
        version="1.0.0",
        summary=(
            "Ideal stages of a distillation column for two components, stepped off between the operating lines "
            "and the equilibrium curve as in the McCabe-Thiele diagram. With the feed stage, the minimum reflux "
            "and the boil-up."
        ),
        keywords=(
            "McCabe-Thiele",
            "binary distillation stages",
            "operating line",
            "number of theoretical plates",
            "q line",
            "minimum reflux binary",
            "feed stage",
            "图解法精馏",
            "理论板数",
            "逐板计算",
            "二元精馏",
            "操作线",
            "进料热状态",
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
            Param(
                "feed", "Mole fraction of the light component in the feed.", symbol="x_F", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "distillate",
                "Mole fraction of the light component in the distillate.",
                symbol="x_D",
                hard_min=0.0,
                hard_max=0.999999,
            ),
            Param(
                "bottoms",
                "Mole fraction of the light component in the bottoms.",
                symbol="x_B",
                hard_min=0.000001,
                hard_max=1.0,
            ),
            Param(
                "feed_quality",
                "Liquid share of the feed: 1 for boiling liquid, 0 for saturated vapour, above 1 if subcooled.",
                symbol="q",
                required=False,
                default=1.0,
                default_reason="feed at its boiling point",
                hard_min=0.0,
                hard_max=5.0,
            ),
            positive(
                "reflux_ratio", "Reflux ratio to use; without it reflux_factor applies.", "1", "R", required=False
            ),
            positive(
                "reflux_factor",
                "Reflux ratio over the minimum, used without reflux_ratio.",
                "1",
                "f_R",
                required=False,
                default=1.3,
                default_reason="middle of the usual range of 1.05 to 1.5",
            ),
        ),
        outputs=(
            Output("stages", "Ideal stages, reboiler included, rounded up.", "1", "N"),
            Output("stages_exact", "Ideal stages with the share of the last one.", "1", "N_x"),
            Output("feed_stage", "Stage that takes the feed, counted from the top.", "1", "n_F"),
            Output("minimum_reflux", "Least reflux ratio, with endless stages.", "1", "R_min"),
            Output("reflux", "Reflux ratio used.", "1", "R_u"),
            Output("minimum_stages", "Least number of stages, at total reflux.", "1", "N_min"),
            Output("distillate_share", "Distillate over feed, in moles.", "1", "x_P"),
            Output("boilup", "Vapour from the reboiler over the bottoms.", "1", "x_V"),
        ),
        formulas=(
            "y = α·x/[1 + (α − 1)·x], x = y/[α − (α − 1)·y]",
            "q·x_p + (1 − q)·y_p = x_F, y_p = y(x_p), R_min = (x_D − y_p)/(y_p − x_p)",
            "R_u = R or f_R·R_min, x_P = (x_F − x_B)/(x_D − x_B)",
            "above the feed: y_{n+1} = (R_u·x_n + x_D)/(R_u + 1)",
            "below the feed: y_{n+1} = [(R_u·x_P + q)·x_n − (1 − x_P)·x_B]/V_s, V_s = (R_u + 1)·x_P − (1 − q)",
            "y_1 = x_D, steps until x_N ≤ x_B; feed on the stage n_F where the lines cross",
            "N_x = N − 1 + (x_{N−1} − x_B)/(x_{N−1} − x_N), N_min = ln{x_D·(1 − x_B)/[x_B·(1 − x_D)]}/ln α",
            "x_V = V_s/(1 − x_P)",
        ),
        assumptions=(
            (
                "Constant relative volatility and constant molar flows; total condenser that returns boiling "
                "liquid; partial reboiler."
            ),
            ("The feed enters on the best stage."),
        ),
        limitations=(
            ("Azeotropes and strongly bent equilibrium curves are outside the method."),
            ("Real trays follow with the efficiency in mechanical/S-4010."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-4011",
            "mechanical/S-4010",
            "mechanical/S-4013",
        ),
        formula=_formula,
    )
)

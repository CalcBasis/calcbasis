"""mechanical/X-4011 — operating range of a packed column between wetting and flooding."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-4011"


RANGE = own(
    "Limits of the load of a packed column",
    "At a constant ratio of the flows the gas velocity and the liquid load are proportional to the load.",
)


def _formula(v, ctx):
    share = v["gas_velocity"] / v["flooding_velocity"]
    high = v["highest_flooding"] / share
    wet = v["least_liquid_load"] / v["liquid_load"]
    low = wet
    if v["distributor_high"] is not None:
        high = min(high, v["distributor_high"])
    if v["distributor_low"] is not None:
        low = max(low, v["distributor_low"])
    if high < 1.0:
        ctx.warn("above_limit", "The design itself lies above the limit for flooding.")
    if low > 1.0:
        ctx.warn("too_dry", "The design itself does not wet the packing.")
    if high <= low:
        raise scope_error(CALC_ID, "the lowest load is not below the highest one.", "Change diameter or packing.")
    out = {"flooding_share": share, "highest_load": high, "lowest_load": low, "turndown": high / low}
    if v["distributor_low"]:
        out["least_reflux_factor"] = max(1.0, wet / v["distributor_low"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Operating range of a packed column: highest and lowest load",
        version="1.0.0",
        summary=(
            "How far the load of a packed column can go up and down when gas and liquid change together: limited "
            "at the top by flooding and the distributor, at the bottom by the wetting of the packing and the "
            "distributor."
        ),
        keywords=(
            "turndown packed column",
            "operating range packing",
            "minimum wetting rate turndown",
            "packed column maximum load",
            "distributor turndown",
            "填料塔操作弹性",
            "填料塔操作范围",
            "最小润湿速率",
            "负荷上限 下限",
            "分布器弹性",
        ),
        inputs=(
            positive("gas_velocity", "Gas velocity over the empty column in the design.", "m/s", "u_V"),
            positive("flooding_velocity", "Gas velocity at flooding with the same ratio of the flows.", "m/s", "u_F"),
            Param(
                "highest_flooding",
                "Highest gas velocity over the one at flooding that is allowed.",
                symbol="f_m",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive("liquid_load", "Liquid load in the design, flow over cross-section.", "m/h", "B"),
            positive("least_liquid_load", "Least liquid load that still wets the packing.", "m/h", "B_m"),
            Param(
                "distributor_low",
                "Lowest load of the liquid distributor over its design load.",
                symbol="l_d",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "distributor_high",
                "Highest load of the liquid distributor over its design load.",
                symbol="h_d",
                hard_min=1.0,
                hard_max=10.0,
                required=False,
            ),
        ),
        outputs=(
            Output("flooding_share", "Gas velocity of the design over the one at flooding.", "1", "f"),
            Output("highest_load", "Highest load over the design load.", "1", "l_1"),
            Output("lowest_load", "Lowest load over the design load.", "1", "l_2"),
            Output("turndown", "Highest over lowest load.", "1", "r_T"),
            Output(
                "least_reflux_factor",
                "Factor on the liquid alone that keeps the packing wet at the lowest load of the distributor.",
                "1",
                "r_L",
            ),
        ),
        formulas=(
            "f = u_V/u_F",
            "l_1 = min(f_m/f, h_d)",
            "l_2 = max(B_m/B, l_d)",
            "r_T = l_1/l_2",
            "r_L = max[1, B_m/(B·l_d)]",
        ),
        assumptions=("Gas and liquid change in the same ratio, so that the velocity at flooding stays the same.",),
        limitations=(
            "The separation can fail before the hydraulics does; a low liquid load needs more height.",
            (
                "Get the velocity at flooding from mechanical/X-4002 or mechanical/S-4102 and the least liquid load "
                "from mechanical/S-4106."
            ),
        ),
        sources=(RANGE,),
        related=(
            "mechanical/S-4101",
            "mechanical/S-4102",
            "mechanical/S-4106",
            "mechanical/S-4109",
            "mechanical/X-4002",
        ),
        formula=_formula,
    )
)

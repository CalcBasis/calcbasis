"""mechanical/X-2011 — stages at the pure end of a column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2011"


TRACES = own(
    "Stage by stage balance of a trace component",
    "Linear difference equation of the impurity along the operating line, solved in closed form as by Kremser.",
)


def _formula(v, ctx):
    a, s, first, last = v["relative_volatility"], v["flow_ratio"], v["start_content"], v["end_content"]
    if last >= first:
        raise value_error(CALC_ID, "the product must hold less than the start.", "Exchange the two contents.")
    rest = last / first
    if v["end"] == "bottom":
        limit, factor = (a - rest) / (1.0 - rest), a / s
        if not 1.0 < s < limit:
            raise scope_error(CALC_ID, f"below the feed the ratio lies between 1 and {limit:.4g}.", "Check the flows.")
        goal = 0.0 if s == a else last * (1.0 - s) / (a - s)
    else:
        limit, factor = max((1.0 - a * rest) / (a * (1.0 - rest)), 0.0), a * s
        if not limit < s < 1.0:
            raise scope_error(CALC_ID, f"above the feed the ratio lies between {limit:.4g} and 1.", "Check the flows.")
        goal = 0.0 if factor == 1.0 else last * a * (1.0 - s) / (1.0 - factor)
    if abs(factor - 1.0) < 1e-9:
        gain = last * (s - 1.0) / a if v["end"] == "bottom" else last * a * (1.0 - s)
        raise scope_error(CALC_ID, f"each stage only takes off {gain:.4g}.", "Change the flow ratio a little.")
    stages = math.log((first - goal) / (last - goal)) / math.log(factor)
    out = {"stripping_factor": factor, "stages": stages, "limit_flow_ratio": limit}
    if factor > 1.0:
        out["stages_per_decade"] = math.log(10.0) / math.log(factor)
    if first > 0.02:
        ctx.warn("not_thin", "Above 2 % the straight equilibrium line is only rough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extra stages for high purity at one end of a column (Kremser)",
        version="1.0.0",
        summary=(
            "Ideal stages that bring an impurity from a low content down to traces at the top or the bottom of a "
            "column, where the drawing of the steps can no longer be read."
        ),
        keywords=(
            "high purity distillation stages",
            "trace impurity stages",
            "Kremser extension McCabe-Thiele",
            "ppm purity column",
            "stages for traces",
            "高纯度 理论板数",
            "痕量杂质 精馏",
            "Kremser 接续",
            "ppm 纯度 塔板",
        ),
        inputs=(
            Param(
                "end",
                "End of the column: light traces at the bottom or heavy traces at the top.",
                kind="choice",
                choices=("bottom", "top"),
            ),
            Param(
                "relative_volatility",
                "Relative volatility of the light component, constant.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            positive("flow_ratio", "Liquid over vapour in this section, in moles.", "1", "s", hard_max=1000.0),
            Param(
                "start_content",
                "Mole fraction of the impurity in the liquid where the count starts.",
                symbol="x_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
            Param(
                "end_content",
                "Mole fraction of the impurity in the product.",
                symbol="x_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
        ),
        outputs=(
            Output(
                "stripping_factor",
                "Factor by which one stage thins the impurity when much more than the product content is left.",
                "1",
                "S",
            ),
            Output("stages", "Ideal stages from the start content to the product.", "1", "N"),
            Output("stages_per_decade", "Ideal stages for each further power of ten.", "1", "N_d"),
            Output("limit_flow_ratio", "Flow ratio at which the stages become endless.", "1", "s_m"),
        ),
        formulas=(
            "bottom: S = α/s, s > 1",
            "top: S = α·s, s < 1",
            "bottom: k = x_2·(1 − s)/(α − s); top: k = x_2·α·(1 − s)/(1 − α·s)",
            "N = ln[(x_1 − k)/(x_2 − k)]/ln S",
            "N_d = ln 10/ln S",
            "bottom: s_m = (α − r)/(1 − r), top: s_m = (1 − α·r)/[α·(1 − r)], r = x_2/x_1",
        ),
        assumptions=(
            "The impurity is so thin that its equilibrium is a straight line.",
            ("Constant molar flows; at the bottom the reboiler counts as a stage, at the top the condenser is total."),
        ),
        limitations=(
            "Start at a content of 1 % or less: at 10 % the straight line is several percent off.",
            "A dead corner, a leak or a reaction sets the real limit of purity.",
        ),
        sources=(TRACES,),
        related=(
            "mechanical/S-4108",
            "mechanical/X-2003",
            "mechanical/X-2012",
        ),
        formula=_formula,
    )
)

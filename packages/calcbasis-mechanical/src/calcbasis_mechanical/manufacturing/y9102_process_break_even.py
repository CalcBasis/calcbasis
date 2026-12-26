"""mechanical/Y-9102 — break-even quantity of two processes."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_COST, scope_error

CALC_ID = "mechanical/Y-9102"


def _formula(v, ctx):
    fixed = v["first_fixed"] - v["second_fixed"]
    variable = v["second_variable"] - v["first_variable"]
    out = {}
    if fixed * variable > 0.0:
        parts = fixed / variable
        out["break_even"] = parts
        out["cost_there"] = v["first_fixed"] / parts + v["first_variable"]
    elif v["planned_parts"] is None:
        raise scope_error(CALC_ID, "one process is cheaper at every number.", "Give planned_parts to compare them.")
    else:
        ctx.warn("no_break_even", "One process is at least as cheap at every number of parts.")
    if v["planned_parts"] is not None:
        n = v["planned_parts"]
        gain = fixed - variable * n
        out["first_cost"] = v["first_fixed"] / n + v["first_variable"]
        out["second_cost"] = v["second_fixed"] / n + v["second_variable"]
        out["cheaper"] = 0 if gain == 0.0 else (1 if gain < 0.0 else 2)
        out["saving"] = abs(gain)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Break-even quantity of two processes",
        version="1.0.0",
        summary="Number of parts at which two processes cost the same, the cheaper process and the saving at a planned number.",
        keywords=(
            "break even",
            "process selection",
            "breakeven quantity",
            "cost comparison",
            "盈亏平衡",
            "临界批量",
            "工艺方案比较",
            "经济性",
        ),
        inputs=(
            Param("first_fixed", "Fixed cost of the first process.", symbol="F_1", hard_min=0.0),
            Param("first_variable", "Cost per part in the first process.", symbol="V_1", hard_min=0.0),
            Param("second_fixed", "Fixed cost of the second process.", symbol="F_2", hard_min=0.0),
            Param("second_variable", "Cost per part in the second process.", symbol="V_2", hard_min=0.0),
            Param("planned_parts", "Planned number of parts.", symbol="N", required=False, hard_min=1.0, whole=True),
        ),
        outputs=(
            Output("break_even", "Number of parts with equal cost.", "1", "N_e"),
            Output("cost_there", "Cost per part at this number.", "1", "k_e"),
            Output("first_cost", "Cost per part of the first process at the planned number.", "1", "k_1"),
            Output("second_cost", "Cost per part of the second process at the planned number.", "1", "k_2"),
            Output("cheaper", "Cheaper process at the planned number, 1 or 2; 0 when equal.", "1", "i"),
            Output("saving", "Money saved over all planned parts.", "1", "ΔK"),
        ),
        formulas=(
            "N_e = (F_1 − F_2)/(V_2 − V_1)",
            "k_i = F_i/N + V_i",
            "ΔK = |K_1 − K_2|",
        ),
        assumptions=(
            "Both processes make parts of equal use.",
            "Cost rises on a straight line with the number.",
        ),
        limitations=(
            "Lead time, quality and later changes of the design are not in the numbers.",
            "Around the break-even both cost nearly the same; uncertain inputs move it far.",
        ),
        sources=(MIT_COST,),
        related=(
            "mechanical/Y-9101",
            "mechanical/Y-9103",
            "mechanical/Y-7403",
        ),
        formula=_formula,
    )
)

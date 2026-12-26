"""mechanical/Y-5206 — draw coefficients and number of draws."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SJTU_DRAW, scope_error

CALC_ID = "mechanical/Y-5206"


def _formula(v, ctx):
    total = v["cup_diameter"] / v["blank_diameter"]
    if total >= 1.0:
        raise scope_error(CALC_ID, "the cup is not smaller than the blank.", "Check the diameters.")
    third = v["third_limit"] if v["third_limit"] is not None else v["second_limit"]
    later = v["later_limit"] if v["later_limit"] is not None else third
    limits, product = [], 1.0
    while product > total * (1.0 + 1e-9):
        limits.append((v["first_limit"], v["second_limit"], third)[len(limits)] if len(limits) < 3 else later)
        product *= limits[-1]
        if len(limits) > 30:
            raise scope_error(CALC_ID, "this needs more than 30 draws.", "Check the diameters and the limits.")
    count = len(limits)
    reserve = (total / product) ** (1.0 / count)
    diameters = [v["blank_diameter"]]
    for limit in limits:
        diameters.append(diameters[-1] * limit * reserve)
    if any(limit * reserve >= 1.0 for limit in limits):
        ctx.warn("weak_draw", "At least one draw hardly changes the diameter: spread the steps by hand.")
    out = {
        "total_coefficient": total,
        "draws": count,
        "limit_product": product,
        "reserve": reserve,
        "first_diameter": diameters[1],
        "before_last_diameter": diameters[-2],
    }
    if count >= 2:
        out["second_diameter"] = diameters[2]
    if count >= 3:
        out["third_diameter"] = diameters[3]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Draw coefficients and number of draws",
        version="1.0.0",
        summary="Number of draws from blank to cup with the limiting coefficient of each draw, and diameters that load every draw to the same share of its limit.",
        keywords=(
            "number of draws",
            "draw coefficient",
            "redraw",
            "limiting draw ratio",
            "拉深系数",
            "拉深次数",
            "极限拉深系数",
            "再拉深",
        ),
        inputs=(
            Param(
                "blank_diameter", "Diameter of the blank.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "cup_diameter",
                "Mean diameter of the finished cup.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_limit",
                "Smallest coefficient of the first draw for this sheet and relative thickness, from a table.",
                symbol="m_1",
                hard_max=0.95,
                hard_min=0.3,
            ),
            Param(
                "second_limit", "Smallest coefficient of the second draw.", symbol="m_2", hard_max=0.98, hard_min=0.3
            ),
            Param(
                "third_limit",
                "Smallest coefficient of the third draw; leave out for the value before.",
                symbol="m_3",
                required=False,
                hard_max=0.98,
                hard_min=0.3,
            ),
            Param(
                "later_limit",
                "Smallest coefficient of the fourth and later draws; leave out for the value before.",
                symbol="m_4",
                required=False,
                hard_max=0.98,
                hard_min=0.3,
            ),
        ),
        outputs=(
            Output("total_coefficient", "Cup diameter over blank diameter.", "1", "m"),
            Output("draws", "Number of draws.", "1", "n"),
            Output("limit_product", "Product of the limits of these draws.", "1", "m_lim"),
            Output("reserve", "Factor by which every coefficient lies above its limit.", "1", "k"),
            Output("first_diameter", "Diameter after the first draw.", "mm", "d_1"),
            Output("second_diameter", "Diameter after the second draw.", "mm", "d_2"),
            Output("third_diameter", "Diameter after the third draw.", "mm", "d_3"),
            Output("before_last_diameter", "Diameter before the last draw.", "mm", "d_v"),
        ),
        formulas=(
            "m = d/D",
            "m_1·m_2·…·m_n ≤ m",
            "k = (m/(m_1·…·m_n))^(1/n)",
            "d_i = k·m_i·d_(i−1), d_0 = D",
        ),
        assumptions=(
            "Round cups without a flange.",
            "The limits hold for the sheet, its relative thickness and the radii of the tools.",
        ),
        limitations=(
            "The limits come from tables of the steel or tool maker and must be entered. For mild steel with a thickness of 1.1 % of the blank the source uses 0.53, 0.76, 0.79 and 0.81.",
            "Annealing between the draws allows smaller coefficients in the later draws.",
        ),
        sources=(SJTU_DRAW,),
        related=(
            "mechanical/Y-5201",
            "mechanical/Y-5203",
            "mechanical/Y-5207",
        ),
        formula=_formula,
    )
)

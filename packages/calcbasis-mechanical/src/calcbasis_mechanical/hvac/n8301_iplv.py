"""mechanical/N-8301 — IPLV of chillers."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50189_COLD

CALC_ID = "mechanical/N-8301"


def _formula(v, ctx):
    full, high, half, low = v["cop_100"], v["cop_75"], v["cop_50"], v["cop_25"]
    middle = 0.328 * high + 0.397 * half
    value = 0.012 * full + middle + 0.263 * low
    out = {"iplv": value, "ratio_to_full": value / full, "middle_share": middle / value}
    if v["required_iplv"] is not None:
        out["utilization"] = v["required_iplv"] / value
        if value < v["required_iplv"]:
            ctx.warn("iplv_below_limit", "The integrated part load value is below the one asked for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Integrated part load value (IPLV) of chillers (GB 50189-2015)",
        version="1.0.0",
        summary=(
            "Integrated part load value of an electric chiller from its coefficients of performance at 100, 75, "
            "50 and 25 % load with the weights of GB 50189-2015."
        ),
        keywords=(
            "IPLV",
            "integrated part load value",
            "chiller part load efficiency",
            "part load COP",
            "NPLV",
            "综合部分负荷性能系数",
            "部分负荷性能",
            "冷水机组能效",
            "IPLV计算公式",
        ),
        inputs=(
            Param("cop_100", "Coefficient of performance at 100 % load.", symbol="COP_A", hard_min=0.1, hard_max=30.0),
            Param("cop_75", "Coefficient of performance at 75 % load.", symbol="COP_B", hard_min=0.1, hard_max=30.0),
            Param("cop_50", "Coefficient of performance at 50 % load.", symbol="COP_C", hard_min=0.1, hard_max=30.0),
            Param("cop_25", "Coefficient of performance at 25 % load.", symbol="COP_D", hard_min=0.1, hard_max=30.0),
            Param(
                "required_iplv",
                "Least value asked for by a code or a contract.",
                symbol="IPLV_r",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
        ),
        outputs=(
            Output("iplv", "Integrated part load value.", "1", "IPLV"),
            Output("ratio_to_full", "Integrated value over the value at full load.", "1", "r_A"),
            Output("middle_share", "Share of the points at 75 and 50 % load in the result.", "1", "s_BC"),
            Output("utilization", "Value asked for over the value reached.", "1", "u"),
        ),
        formulas=(
            "IPLV = 0.012·COP_A + 0.328·COP_B + 0.397·COP_C + 0.263·COP_D",
            "r_A = IPLV/COP_A",
            "s_BC = (0.328·COP_B + 0.397·COP_C)/IPLV",
            "u = IPLV_r/IPLV",
        ),
        assumptions=(
            (
                "Cooling water enters the condenser at 30, 26, 23 and 19 °C at 100, 75, 50 and 25 % load. For "
                "air-cooled chillers the dry bulb is 35, 31.5, 28 and 24.5 °C."
            ),
            "The coefficients are for these conditions, with 7 °C chilled water.",
        ),
        limitations=(
            (
                "The value is for one chiller. It does not give the energy use of a plant with several chillers, "
                "which run at higher load."
            ),
            (
                "The older weights 2.3, 41.5, 46.1 and 10.1 % of the 2005 edition give another value. The weights of "
                "the American standard differ too. Compare only values with the same weights."
            ),
            "The limits of the code depend on type, size and climate zone and are not given here.",
        ),
        sources=(GB_50189_COLD,),
        related=(
            "mechanical/N-8309",
            "mechanical/N-8310",
        ),
        formula=_formula,
    )
)

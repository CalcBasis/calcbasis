"""mechanical/Q-1108 — payback and present value of an energy saving investment."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PRESENT_VALUE, annuity, bisect, scope_error

CALC_ID = "mechanical/Q-1108"


def _formula(v, ctx):
    cost, years, growth = v["investment"], v["years"], v["saving_escalation"]
    saving = v["energy_saved"] * v["energy_price"] + v["other_saving"]
    if saving <= 0.0:
        raise scope_error(CALC_ID, "nothing is saved per year.", "The extra cost eats the saving; there is no payback.")
    worth = saving * annuity(v["interest"], growth, years)
    out = {
        "simple_payback": cost / saving,
        "net_present_value": worth - cost,
        "annual_saving": saving,
        "largest_investment": worth,
    }
    x = (1.0 + growth) / (1.0 + v["interest"])
    if math.isclose(x, 1.0, rel_tol=1e-12):
        out["discounted_payback"] = cost / saving
    else:
        rest = 1.0 - cost * (1.0 - x) / (saving * x)
        if rest > 0.0:
            out["discounted_payback"] = math.log(rest) / math.log(x)
    if saving * annuity(0.0, growth, years) > cost:
        low, high = 0.0, 1.0
        while saving * annuity(high, growth, years) > cost and high < 1e9:
            high *= 2.0
        out["internal_rate"] = bisect(lambda r: cost - saving * annuity(r, growth, years), low, high)
    if worth < cost:
        ctx.warn("not_paid_back", "The savings with interest do not pay the investment within the years given.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Payback and present value of an energy saving investment",
        version="1.0.0",
        summary="Simple payback, payback with interest, net present value and internal rate of return of money spent to save electricity on a pump, fan or compressor.",
        keywords=(
            "payback period",
            "net present value",
            "internal rate of return",
            "energy saving investment",
            "discounted payback",
            "回收期",
            "净现值",
            "内部收益率",
            "节能改造",
            "投资回收",
        ),
        inputs=(
            Param(
                "investment", "Money spent now, in any currency.", symbol="C_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("energy_saved", "Electricity saved per year.", unit="kW*hour", symbol="ΔE", hard_min=0.0),
            Param("energy_price", "Price of one kilowatt hour in that currency.", symbol="c_e", hard_min=0.0),
            Param(
                "other_saving",
                "Other saving per year; negative for an extra cost.",
                symbol="S_x",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            Param("years", "Years that the saving lasts.", symbol="n", hard_min=1.0, whole=True, hard_max=100.0),
            Param("interest", "Interest rate per year, as 0.06 for 6 %.", symbol="i", hard_min=0.0, hard_max=1.0),
            Param(
                "saving_escalation",
                "Yearly rise of the saving, for example with the energy price.",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="constant price",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("simple_payback", "Investment over the saving of one year, in years.", "1", "n_s"),
            Output("net_present_value", "Present value of the savings less the investment.", "1", "NPV"),
            Output(
                "discounted_payback",
                "Years until the savings with interest have paid the investment; missing if they never do.",
                "1",
                "n_d",
            ),
            Output("internal_rate", "Interest rate at which the present value is zero.", "1", "IRR"),
            Output("annual_saving", "Saving of one year at the prices of today.", "1", "S"),
            Output("largest_investment", "Investment that is just paid back within the years.", "1", "C_max"),
        ),
        formulas=(
            "S = ΔE·c_e + S_x, n_s = C_0/S",
            "x = (1 + e)/(1 + i), C_max = S·Σ_{j=1..n} x^j, NPV = C_max − C_0",
            "n_d = ln[1 − C_0·(1 − x)/(S·x)]/ln x",
            "NPV(IRR) = 0",
        ),
        assumptions=(
            "Savings come at the end of each year; the first already carries one rise.",
            "The payback with interest counts parts of a year by the same law as whole years.",
        ),
        limitations=(
            "Taxes and subsidies are not included.",
            "The internal rate is given only when the savings without interest exceed the investment.",
        ),
        sources=(PRESENT_VALUE,),
        related=(
            "mechanical/Q-1107",
            "mechanical/Q-1105",
            "mechanical/Q-9303",
        ),
        formula=_formula,
    )
)

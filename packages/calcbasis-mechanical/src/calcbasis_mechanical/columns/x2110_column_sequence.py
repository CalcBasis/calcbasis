"""mechanical/X-2110 — order of simple columns by their vapour."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, own, positive, value_error

CALC_ID = "mechanical/X-2110"


VMIN = own(
    "Least vapour of a sharp cut between neighbours, summed over a sequence",
    "The least vapour follows from the equations known by the name of Underwood, with the root between the two "
    "substances that are cut; all orders are then compared.",
)


def _least(parts, cut, q):
    """Least vapour of the column that sends the substances before cut overhead."""
    heavy, light = parts[cut][1], parts[cut - 1][1]
    goal = (1.0 - q) * sum(f for f, _ in parts)
    edge = 1e-13 * (light - heavy)
    theta = bisect(lambda t: sum(a * f / (a - t) for f, a in parts) - goal, heavy + edge, light - edge)
    return sum(a * f / (a - theta) for f, a in parts[:cut])


def _orders(parts, q):
    """(least vapour, [(vapour, distillate) of each column], first cut) of every order of cuts."""
    if len(parts) == 1:
        return [(0.0, [], 0)]
    found = []
    for cut in range(1, len(parts)):
        vapor = _least(parts, cut, q)
        column = (vapor, sum(f for f, _ in parts[:cut]))
        for one in _orders(parts[:cut], 1.0):
            for two in _orders(parts[cut:], 1.0):
                found.append((vapor + one[0] + two[0], [column, *one[1], *two[1]], cut))
    return found


def _chain(parts, q, direct):
    total = 0.0
    while len(parts) > 1:
        cut = 1 if direct else len(parts) - 1
        total += _least(parts, cut, q)
        parts, q = (parts[1:] if direct else parts[:-1]), 1.0
    return total


def _formula(v, ctx):
    parts = [(row["flow"], row["volatility"]) for row in v["components"]]
    if any(one[1] <= 1.001 * two[1] for one, two in zip(parts, parts[1:], strict=False)):
        raise value_error(
            CALC_ID, "each substance must be at least 0.1 % more volatile than the next.", "Sort from light to heavy."
        )
    orders = _orders(parts, v["feed_quality"])
    best, worst = min(orders, key=lambda o: o[0]), max(orders, key=lambda o: o[0])
    real = sum(d * (1.0 + v["reflux_factor"] * max(vapor / d - 1.0, 0.0)) for vapor, d in best[1])
    if best[0] > 0.95 * sorted(o[0] for o in orders)[1]:
        ctx.warn("close_race", "The second best order needs less than about 5 % more vapour: let other reasons decide.")
    return {
        "best_vapor": best[0],
        "best_first_cut": best[2],
        "direct_vapor": _chain(parts, v["feed_quality"], True),
        "indirect_vapor": _chain(parts, v["feed_quality"], False),
        "worst_vapor": worst[0],
        "saving": 1.0 - best[0] / worst[0],
        "sequences": len(orders),
        "best_real_vapor": real,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Order of simple columns for a mixture: total least vapour of every sequence",
        version="1.0.0",
        summary=(
            "Compares all orders in which three to five substances can be separated into pure products by simple "
            "columns, by the sum of the least vapour of the columns, and names the first cut of the best one."
        ),
        keywords=(
            "distillation sequence",
            "direct sequence",
            "indirect sequence",
            "column sequencing",
            "order of columns",
            "separation train",
            "which column first",
            "塔序",
            "精馏塔序列",
            "顺序分离流程",
            "多组分分离顺序",
            "直接序列",
            "间接序列",
        ),
        inputs=(
            Param(
                "components",
                "The substances from the lightest to the heaviest.",
                kind="table",
                min_rows=3,
                max_rows=5,
                fields=(
                    positive("flow", "Molar flow in the feed.", "kmol/h", "f_i"),
                    positive(
                        "volatility", "Relative volatility over the heaviest substance.", "1", "α_i", hard_max=10000.0
                    ),
                ),
            ),
            Param(
                "feed_quality",
                "Thermal condition of the first feed: 1 for a boiling liquid, 0 for a saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive(
                "reflux_factor",
                "Reflux over the least reflux in all columns.",
                "1",
                "f_R",
                default=1.2,
                default_reason="usual starting value",
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("best_vapor", "Sum of the least vapour of the best order.", "kmol/h", "V_o"),
            Output("best_first_cut", "Its first column cuts below this substance.", "1", "c_o"),
            Output("direct_vapor", "Sum when the lightest goes overhead first each time.", "kmol/h", "V_d"),
            Output("indirect_vapor", "Sum when the heaviest goes out at the bottom first each time.", "kmol/h", "V_h"),
            Output("worst_vapor", "Sum of the worst order.", "kmol/h", "V_w"),
            Output("saving", "Vapour that the best order saves over the worst.", "1", "s_V"),
            Output("sequences", "Number of possible orders.", "1", "n_S"),
            Output("best_real_vapor", "Vapour of the best order at the reflux factor.", "kmol/h", "V_R"),
        ),
        formulas=(
            "cut between i and j = i + 1: Σα_k·f_k/(α_k − θ) = (1 − q)·Σf_k, α_j < θ < α_i",
            "V_c = Σα_k·f_k/(α_k − θ) over the substances overhead",
            "V_o = least sum of V_c over all orders",
            "D = Σf_k overhead, R_c = V_c/D − 1",
            "V_R = Σ[1 + f_R·R_c]·D over the columns of the best order",
            "s_V = 1 − V_o/V_w",
        ),
        assumptions=(
            "Sharp cuts between neighbours, constant relative volatilities, constant molar flows.",
            "The products of a column enter the next one as boiling liquid.",
            "Pressure and temperature of the columns are not weighed: a sum of vapour stands for heat and size.",
        ),
        limitations=(
            (
                "Heat at a low temperature costs more than vapour: when a column needs refrigeration or high pressure "
                "steam, compare the costs."
            ),
            ("Substances that are corrosive, that decay or that foul are taken out first, whatever the vapour says."),
            "Columns with side draws, thermal coupling and dividing walls are not among the orders.",
        ),
        sources=(VMIN,),
        related=(
            "mechanical/X-2101",
            "mechanical/S-4011",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)

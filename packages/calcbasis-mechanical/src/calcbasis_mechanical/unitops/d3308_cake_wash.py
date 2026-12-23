"""mechanical/D-3308 — impurity left after washing a crystal or filter cake."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, one_of, positive, share

CALC_ID = "mechanical/D-3308"


def _formula(v, ctx):
    solid, held, first, clean = v["solid_mass"], v["liquor_retention"], v["liquor_impurity"], v["wash_impurity"]
    per_wash = v["wash_ratio"]
    if clean >= first:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wash liquid must be cleaner than the liquor in the cake.",
            hint="Check liquor_impurity and wash_impurity.",
        )
    left = held / (held + per_wash)
    if one_of(CALC_ID, v, ("wash_count", "wanted_impurity")) == "wash_count":
        n = v["wash_count"]
    else:
        goal = v["wanted_impurity"] / 1e6 / held
        if goal <= clean:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wash liquid itself leaves more than the wanted impurity.",
                hint="Use cleaner wash liquid or press the cake drier.",
            )
        n = 0 if goal >= first else math.ceil(math.log((goal - clean) / (first - clean)) / math.log(left) - 1e-9)
        n = max(n, 0)
    if n > 1000:
        raise CalcError("invalid_value", f"{CALC_ID}: more than 1000 washes.", hint="Use more liquid per wash.")
    last = clean + (first - clean) * left**n
    total = n * per_wash
    return {
        "washes": n,
        "final_impurity": 1e6 * held * last,
        "start_impurity": 1e6 * held * first,
        "liquor_impurity_end": last,
        "removed_share": 1.0 - last / first,
        "wash_total": total * solid,
        "dissolved_loss": total * v["product_solubility"],
        "steady_wash_impurity": 1e6 * held * (clean + (first - clean) * math.exp(-total / held)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cake washing: impurity left on the solid",
        version="1.0.0",
        summary=(
            "Impurity that stays on a filter cake or on crystals after a number of washes with mixing, or the "
            "number of washes for a wanted purity, with the wash liquid, the product it dissolves and the limit "
            "of a steady wash."
        ),
        keywords=(
            "cake washing",
            "washing crystals",
            "mother liquor removal",
            "reslurry wash",
            "wash ratio",
            "滤饼洗涤",
            "晶体洗涤",
            "母液残留",
            "打浆洗涤",
            "洗涤次数",
        ),
        inputs=(
            positive("solid_mass", "Dry solid in the cake.", "kg", "m_s"),
            positive(
                "liquor_retention",
                "Liquid that stays in the cake after each filtering, per kg of dry solid.",
                "1",
                "k_r",
            ),
            share("liquor_impurity", "Impurity in the mother liquor, by mass.", "x_0", hard_min_exclusive=True),
            positive("wash_ratio", "Wash liquid per wash, per kg of dry solid.", "1", "R_w"),
            positive(
                "wash_count",
                "Number of washes. Give this or the wanted impurity.",
                "1",
                "n",
                required=False,
                whole=True,
            ),
            positive("wanted_impurity", "Wanted impurity in the dry solid, in mg per kg.", "1", "x_g", required=False),
            Param(
                "wash_impurity",
                "Impurity in the wash liquid, by mass.",
                unit="1",
                symbol="x_w",
                required=False,
                default=0.0,
                default_reason="clean wash liquid",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "product_solubility",
                "Product that a kg of wash liquid dissolves.",
                unit="1",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="wash liquid does not dissolve the product",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("washes", "Number of washes.", "1", "n_w"),
            Output("final_impurity", "Impurity in the dry solid, in mg per kg.", "1", "x_e"),
            Output("start_impurity", "Impurity without washing, in mg per kg.", "1", "x_a"),
            Output("liquor_impurity_end", "Impurity in the last liquor, by mass.", "1", "x_n"),
            Output("removed_share", "Share of the impurity removed.", "1", "y_r"),
            Output("wash_total", "Wash liquid for all washes.", "kg", "W_t"),
            Output("dissolved_loss", "Greatest share of the product dissolved by the washes.", "1", "y_l"),
            Output(
                "steady_wash_impurity",
                "Impurity with the same liquid in a steady wash of an evenly mixed cake, in mg per kg.",
                "1",
                "x_c",
            ),
        ),
        formulas=(
            "f = k_r/(k_r + R_w)",
            "x_n = x_w + (x_0 − x_w)·fⁿ",
            "n_w = ln[(10⁻⁶·x_g/k_r − x_w)/(x_0 − x_w)]/ln f, rounded up",
            "x_e = 10⁶·k_r·x_n, x_a = 10⁶·k_r·x_0",
            "y_r = 1 − x_n/x_0",
            "W_t = n_w·R_w·m_s, y_l = n_w·R_w·s",
            "x_c = 10⁶·k_r·[x_w + (x_0 − x_w)·exp(−n_w·R_w/k_r)]",
        ),
        assumptions=(
            (
                "Each wash mixes completely with the liquid in the cake, and the cake holds the same amount of "
                "liquid after each filtering."
            ),
            ("The liquid dries on the solid with all it holds."),
        ),
        limitations=(
            ("A wash that pushes the liquor out like a piston needs less liquid. Cracks in the cake need more."),
            ("Impurity inside the crystals is not washed out."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-6001",
            "mechanical/D-3008",
            "mechanical/D-3010",
        ),
        formula=_formula,
    )
)

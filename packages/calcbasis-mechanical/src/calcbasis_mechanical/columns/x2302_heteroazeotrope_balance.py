"""mechanical/X-2302 — two columns with a decanter."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2302"


DECANTER = own(
    "Balances of two columns and a decanter",
    "Total and component balance around the plant and around each column.",
)


def _formula(v, ctx):
    feed, z, rich, lean = v["feed"], v["feed_fraction"], v["rich_phase"], v["lean_phase"]
    one, two, y1, y2 = v["product_1"], v["product_2"], v["vapor_1"], v["vapor_2"]
    if not two < lean < rich < one:
        raise value_error(CALC_ID, "the contents must rise as x_B2, x_2, x_1, x_B1.", "Component 1 is rich in x_1.")
    if not (lean < y1 < rich and lean < y2 < rich):
        raise scope_error(CALC_ID, "both vapours must lie between the two phases to split.", "Check y_1 and y_2.")
    if not two < z < one:
        raise value_error(CALC_ID, "the feed must lie between the two products.", "Check the feed.")
    first = feed if v["feed_place"] == "column_1" else 0.0
    second = feed if v["feed_place"] == "column_2" else 0.0
    b1 = feed * (z - two) / (one - two)
    b2 = feed - b1
    v1 = (b1 * (one - rich) + first * (rich - z)) / (rich - y1)
    v2 = (b2 * (lean - two) + second * (z - lean)) / (y2 - lean)
    l1, l2 = v1 + b1 - first, v2 + b2 - second
    if min(v1, v2, l1, l2) < 0.0:
        raise scope_error(CALC_ID, "a flow would be negative with the feed at this place.", "Move the feed.")
    if v["feed_place"] == "decanter" and not lean < z < rich:
        ctx.warn("feed_not_split", "The feed itself is one liquid: it may belong into a column, not the decanter.")
    return {
        "bottoms_1": b1,
        "bottoms_2": b2,
        "vapor_flow_1": v1,
        "vapor_flow_2": v2,
        "rich_flow": l1,
        "lean_flow": l2,
        "recovery_1": b1 * one / (feed * z),
        "vapor_per_feed": (v1 + v2) / feed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heterogeneous azeotrope: two columns and a decanter, balance",
        version="1.0.0",
        summary=(
            "Flows of a plant that splits a mixture with a heterogeneous azeotrope, for example butanol and "
            "water, into two pure products with two columns whose vapours go to one decanter."
        ),
        keywords=(
            "heterogeneous azeotropic distillation",
            "butanol water distillation decanter",
            "two column decanter balance",
            "heteroazeotrope",
            "非均相共沸精馏",
            "分层器 两塔 物料平衡",
            "丁醇 水 精馏",
            "共沸 分层",
        ),
        inputs=(
            positive("feed", "Feed.", "kmol/h", "F"),
            inner_fraction("feed_fraction", "Mole fraction of component 1 in the feed.", "z_F"),
            Param("feed_place", "Where the feed enters.", kind="choice", choices=("decanter", "column_1", "column_2")),
            inner_fraction(
                "rich_phase",
                "Mole fraction of component 1 in the decanter phase rich in it, which feeds column 1.",
                "x_1",
            ),
            inner_fraction(
                "lean_phase", "Mole fraction of component 1 in the other phase, which feeds column 2.", "x_2"
            ),
            inner_fraction("vapor_1", "Mole fraction of component 1 in the vapour of column 1.", "y_1"),
            inner_fraction("vapor_2", "Mole fraction of component 1 in the vapour of column 2.", "y_2"),
            fraction("product_1", "Mole fraction of component 1 in the bottoms of column 1.", "x_B1"),
            fraction("product_2", "Mole fraction of component 1 in the bottoms of column 2.", "x_B2"),
        ),
        outputs=(
            Output("bottoms_1", "Bottoms of column 1, mostly component 1.", "kmol/h", "B_1"),
            Output("bottoms_2", "Bottoms of column 2, mostly component 2.", "kmol/h", "B_2"),
            Output("vapor_flow_1", "Vapour from column 1 to the decanter.", "kmol/h", "V_1"),
            Output("vapor_flow_2", "Vapour from column 2 to the decanter.", "kmol/h", "V_2"),
            Output("rich_flow", "Rich phase from the decanter to column 1.", "kmol/h", "L_1"),
            Output("lean_flow", "Lean phase from the decanter to column 2.", "kmol/h", "L_2"),
            Output("recovery_1", "Part of component 1 that leaves in the bottoms of column 1.", "1", "φ_1"),
            Output("vapor_per_feed", "Both vapours over the feed.", "1", "r_V"),
        ),
        formulas=(
            "B_1 = F·(z_F − x_B2)/(x_B1 − x_B2), B_2 = F − B_1",
            "V_1 = [B_1·(x_B1 − x_1) + F_1·(x_1 − z_F)]/(x_1 − y_1)",
            "V_2 = [B_2·(x_2 − x_B2) + F_2·(z_F − x_2)]/(y_2 − x_2)",
            "L_1 = V_1 + B_1 − F_1, L_2 = V_2 + B_2 − F_2",
            "F_1, F_2: feed to that column, F or 0",
            "φ_1 = B_1·x_B1/(F·z_F)",
            "r_V = (V_1 + V_2)/F",
        ),
        assumptions=(
            "Both vapours are condensed completely and split into the two phases of equilibrium in the decanter.",
            "No reflux from the decanter other than the phase that feeds the column.",
        ),
        limitations=(
            (
                "The vapour flows are those of the balance; a column can need more to reach its purity with a finite "
                "number of stages."
            ),
            ("The phase contents belong to the temperature of the decanter: cooling widens the gap and saves steam."),
            "Feed the decanter when the feed itself splits into two liquids.",
        ),
        sources=(DECANTER,),
        related=(
            "mechanical/X-1213",
            "mechanical/X-2301",
            "mechanical/X-2307",
        ),
        formula=_formula,
    )
)

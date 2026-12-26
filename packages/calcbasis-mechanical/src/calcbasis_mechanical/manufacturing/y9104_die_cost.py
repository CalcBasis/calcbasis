"""mechanical/Y-9104 — cost of blanking, punching and bending dies."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_DIES, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-9104"


PUNCHING = ("punches", "punch_sizes")
BENDING = ("bends", "bend_length", "form_depth")


def _formula(v, ctx):
    area = v["blank_length"] * v["blank_width"]
    if v["die"] == "blank_punch":
        reject_unused(CALC_ID, v, BENDING, "a blanking die")
        punches, sizes = v["punches"] or 0, v["punch_sizes"] or 0
        if sizes > punches or (punches > 0 and sizes == 0):
            raise scope_error(CALC_ID, "the number of sizes does not fit the number of punches.", "Give both numbers.")
        base = 23.0 + 0.03 * area
        feature = v["punch_factor"] * punches + 0.4 * sizes
    else:
        reject_unused(CALC_ID, v, PUNCHING, "a bending die")
        need(CALC_ID, v, BENDING, "a bending die")
        base = (18.0 + 0.023 * area) * (0.9 + 0.02 * v["form_depth"])
        feature = 0.68 * v["bend_length"] + 5.8 * v["bends"]
    purchased = v["price_index"] * (120.0 + 0.36 * area)
    return {
        "die_cost": purchased + v["tool_rate"] * (base + feature),
        "set_cost": purchased,
        "base_hours": base,
        "feature_hours": feature,
        "area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cost of blanking, punching and bending dies",
        version="1.0.0",
        summary="Early estimate of the cost of a die set for blanking and punching or for bending from the size of the blank and the number of punches and bends, by the relations of Boothroyd.",
        keywords=(
            "die cost",
            "stamping tool cost",
            "blanking die",
            "bending die",
            "Boothroyd",
            "冲模成本",
            "模具费用",
            "落料模",
            "弯曲模",
        ),
        inputs=(
            Param("die", "Blanking and punching, or bending.", kind="choice", choices=("blank_punch", "bend")),
            Param("blank_length", "Length of the blank.", unit="cm", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("blank_width", "Width of the blank.", unit="cm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("punches", "Number of standard punches.", symbol="N_p", required=False, hard_min=0.0, whole=True),
            Param(
                "punch_sizes",
                "Number of different punch sizes.",
                symbol="N_d",
                required=False,
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "punch_factor",
                "Hours per punch; 2 in the cited example with round holes.",
                symbol="K_p",
                required=False,
                default=2.0,
                default_reason="cited example, round holes",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bends", "Number of bends.", symbol="N_b", required=False, hard_min=1.0, whole=True),
            Param(
                "bend_length",
                "Length of all bends together.",
                unit="cm",
                symbol="L_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "form_depth",
                "Depth of the form.",
                unit="cm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("tool_rate", "Cost of one hour of tool making.", symbol="k_t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "price_index",
                "Prices now over prices of the relation, for the die set.",
                symbol="x_p",
                required=False,
                default=1.0,
                default_reason="prices of the cited source",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("die_cost", "Cost of the die in dollars of the relation times the index.", "1", "K_D"),
            Output("set_cost", "Purchased die set.", "1", "K_s"),
            Output("base_hours", "Hours for the basic die.", "hour", "M_1"),
            Output("feature_hours", "Hours for punches or bends.", "hour", "M_2"),
            Output("area", "Area of the blank.", "cm**2", "A_u"),
        ),
        formulas=(
            "K_s = x_p·(120 + 0.36·A_u), A_u = l·b in cm²",
            "M_1 = 23 + 0.03·A_u, M_2 = K_p·N_p + 0.4·N_d (blanking and punching)",
            "M_1 = (18 + 0.023·A_u)·(0.9 + 0.02·D), M_2 = 0.68·L_b + 5.8·N_b (bending)",
            "K_D = K_s + k_t·(M_1 + M_2)",
        ),
        assumptions=(
            "One die per operation, not a progressive die.",
            "The blank has a simple outline; the relation has no part for complicated contours.",
        ),
        limitations=(
            "For a first comparison only. The prices of the die set are old dollars: set price_index.",
            "The relations were read in a homework solution that cites the book, not in the book; their ranges are not known.",
            "Progressive, deep drawing and carbide dies cost more.",
        ),
        sources=(MIT_DIES,),
        related=(
            "mechanical/Y-9102",
            "mechanical/Y-9101",
            "mechanical/Y-5001",
        ),
        formula=_formula,
    )
)

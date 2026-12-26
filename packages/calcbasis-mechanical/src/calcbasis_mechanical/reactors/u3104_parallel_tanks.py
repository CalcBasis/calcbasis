"""mechanical/U-3104 — stirred tanks side by side."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import RATE_INTEGRAL, own, positive
from ._kinetics import KINETICS, RATE_LAWS, rate_law

CALC_ID = "mechanical/U-3104"


def _formula(v, ctx):
    law = rate_law(CALC_ID, v)
    rows = v["tanks"]
    flow, volume = sum(r["flow"] for r in rows), sum(r["volume"] for r in rows)
    reached = [law.tank(law.speed * 60.0 * r["volume"] / r["flow"]) for r in rows]
    space = 60.0 * volume / flow
    return {
        "conversion": sum(r["flow"] * x for r, x in zip(rows, reached, strict=True)) / flow,
        "conversion_best": law.tank(law.speed * space),
        "flow": flow,
        "space_time": space,
        "first_flow_best": flow * rows[0]["volume"] / volume,
        "lowest_conversion": min(reached),
        "highest_conversion": max(reached),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stirred tanks in parallel: split of the feed",
        version="1.0.0",
        summary=(
            "Conversion of the mixed product of stirred tanks that share a feed, for the flows as they are and "
            "for the best split, which gives every tank the same space time."
        ),
        keywords=(
            "CSTR in parallel",
            "parallel reactors flow split",
            "feed distribution reactors",
            "equal space time",
            "并联连续釜",
            "并联反应器分流",
            "进料分配",
            "空时相等",
            "多釜并联",
        ),
        inputs=(
            Param(
                "tanks",
                "Tanks side by side.",
                kind="table",
                min_rows=2,
                max_rows=20,
                fields=(
                    positive("volume", "Liquid volume of the tank.", "m**3", "V_i"),
                    positive("flow", "Flow into the tank now.", "m**3/h", "q_i"),
                ),
            ),
            *KINETICS,
        ),
        outputs=(
            Output("conversion", "Conversion of the mixed product with the flows as given.", "1", "X"),
            Output("conversion_best", "Conversion with the best split.", "1", "X_b"),
            Output("flow", "Total flow.", "m**3/h", "q"),
            Output("space_time", "Space time of every tank with the best split.", "min", "τ_b"),
            Output(
                "first_flow_best",
                "Best flow into the first tank; the others in proportion to their volumes.",
                "m**3/h",
                "q_1b",
            ),
            Output("lowest_conversion", "Conversion in the tank with the shortest space time.", "1", "X_l"),
            Output("highest_conversion", "Conversion in the tank with the longest space time.", "1", "X_h"),
        ),
        formulas=(
            *RATE_LAWS,
            "X_i/g(X_i) = s·V_i/q_i, X = Σ(q_i·X_i)/Σq_i",
            "best split: τ_b = ΣV_i/Σq_i in every tank, q_ib = V_i/τ_b",
        ),
        assumptions=(
            "Same feed, same temperature and ideal mixing in all tanks.",
            (
                "The conversion rises ever more slowly with the space time, as it does for all rate laws here. So "
                "equal space times are best."
            ),
        ),
        limitations=(
            "Not for reactions that speed up with the conversion, such as autocatalytic or strongly heated ones.",
            "Tanks in a row reach more than the same tanks side by side if the order is above 0.",
        ),
        sources=(
            RATE_INTEGRAL,
            own(
                "Best split of a flow",
                "At the best split the last bit of flow gains the same in every tank, which holds at equal space times.",
            ),
        ),
        related=(
            "mechanical/U-3101",
            "mechanical/U-3102",
            "mechanical/U-3103",
        ),
        formula=_formula,
    )
)

"""mechanical/A-9508 — sliding and overturning of formwork (JGJ 386-2016)."""

from __future__ import annotations

from math import inf

from calcbasis import Calculation, Output, register

from ._en1999 import bad, load, passes, positive
from ._jgj import J386_NOTE, jgj386

CALC_ID = "mechanical/A-9508"


def _formula(v, ctx):
    height = v["height"]
    share = v["pump_share"]
    slab, walls = v["slab_weight"], v["wall_weight"]
    top = share * slab
    middle = v["wind_force"] + share * walls
    out = {"horizontal_force": top + middle, "added_force": share * (slab + walls)}
    out["overturning_moment"] = (top * height + middle * height / 2.0) / 1.0e3
    out["sliding_resistance"] = v["friction"] * v["bearing_weight"]
    if out["horizontal_force"] <= 0.0:
        raise bad("There is no horizontal force.", "Enter the wind force or the weights.")
    out["sliding_safety"] = out["sliding_resistance"] / out["horizontal_force"]
    out["overturning_safety"] = v["holding_moment"] / out["overturning_moment"]
    out["utilization"] = (
        1.05 / min(out["sliding_safety"], out["overturning_safety"])
        if (v["holding_moment"] > 0.0 and out["sliding_resistance"] > 0.0)
        else inf
    )
    if out["utilization"] == inf:
        raise bad("Nothing holds the formwork.", "Enter friction, bearing_weight and holding_moment above 0.")
    passes(ctx, out["utilization"], "The stability of the formwork")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium formwork: overall sliding and overturning (JGJ 386)",
        version="1.0.0",
        summary=(
            "Simplified check of the formwork of a storey against sliding and overturning under wind and "
            "the 2 % side load during pouring, by JGJ 386."
        ),
        keywords=(
            "aluminium formwork overall stability wind",
            "formwork sliding overturning safety 1.05",
            "2 percent horizontal load concrete pour",
            "铝合金模板 整体稳定 抗倾覆",
            "铝模板 抗滑移 风荷载",
        ),
        inputs=(
            load("wind_force", "Wind force on the storey, characteristic value.", "kN", "Q_w"),
            positive("height", "Height of the storey.", "mm", "h"),
            load(
                "slab_weight",
                "Weight of slabs with their formwork; 0 before pouring.",
                "kN",
                "G_1",
                default=0.0,
                default_reason="Before pouring.",
            ),
            load(
                "wall_weight",
                "Weight of concrete walls with their formwork; 0 before pouring.",
                "kN",
                "G_2",
                default=0.0,
                default_reason="Before pouring.",
            ),
            load(
                "pump_share",
                "Side load during pouring, share of the weight.",
                "1",
                "k_p",
                hard_max=0.2,
                default=0.02,
                default_reason="Value of the code.",
            ),
            load(
                "bearing_weight",
                "Weight that stands on the wall formwork: its own and what the slabs put on it.",
                "kN",
                "G_R",
            ),
            load("friction", "Friction factor on the concrete below.", "1", "μ", hard_max=1.0),
            load("holding_moment", "Sum of weight times lever arm of all wall forms.", "kN*m", "M_R"),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("sliding_safety", "Safety against sliding.", "1", "K_s"),
            Output("overturning_safety", "Safety against overturning.", "1", "K_o"),
            Output("horizontal_force", "Horizontal force.", "kN", "Q_0"),
            Output("added_force", "Part of it from the side load during pouring.", "kN", "Q_p"),
            Output("overturning_moment", "Overturning moment.", "kN*m", "M_0"),
            Output("sliding_resistance", "Friction force.", "kN", "Q_R"),
        ),
        formulas=(
            "Q_p = k_p·(G_1 + G_2), Q_0 = Q_w + Q_p",
            "M_0 = Q_w·h/2 + k_p·G_1·h + k_p·G_2·h/2",
            "Q_R = μ·G_R",
            "K_s = Q_R/Q_0 ≥ 1.05, K_o = M_R/M_0 ≥ 1.05",
            "U = 1.05/min(K_s, K_o)",
        ),
        assumptions=(
            ("Slab and wall forms are joined by hinges, and the slab forms tie all wall forms together."),
            ("Wind and side load of the walls act at half height, the side load of the slabs at the top."),
        ),
        limitations=(
            J386_NOTE,
            (
                "For homes with storeys of 2.8 to 3.3 m. Larger storeys, spans above 9 m and slabs with big "
                "openings need a full model."
            ),
            "Check both directions, before pouring (weights 0) and during pouring.",
            "The worked example of the code uses a friction factor of 0.6.",
            "Raking props and ties are not counted.",
        ),
        sources=(
            jgj386(
                "4.4.2 to 4.4.5 with commentary",
                "Simplified check of the whole formwork; horizontal load of 2 % of the weight; safety 1.05.",
            ),
        ),
        related=(
            "mechanical/L-4410",
            "mechanical/L-9202",
            "mechanical/A-9507",
        ),
        formula=_formula,
    )
)

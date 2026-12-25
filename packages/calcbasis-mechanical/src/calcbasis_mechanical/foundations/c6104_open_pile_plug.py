"""mechanical/C-6104 — Capacity of steel pipe piles and open hollow piles (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj94, positive
from ._piles import SAFETY, SCOPE, SOIL_VALUES, TESTS, layers, plug_factor, side_sum, solid

CALC_ID = "mechanical/C-6104"


def _formula(v, ctx):
    kind, d = v["pile_kind"], v["outer_size"]
    steel = kind == "steel_pipe"
    bore = v.get("inner_diameter")
    cells = v["tip_cells"]
    if steel and bore is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a steel pipe does not need inner_diameter.",
            hint="JGJ 94 uses the whole tip area of a steel pipe.",
        )
    if not steel:
        if bore is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a hollow concrete pile needs inner_diameter.",
                hint="Give the diameter of the hole.",
            )
        if bore >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hole is not smaller than the pile.",
                hint="Check outer_size and inner_diameter.",
            )
        if cells != 1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: tip_cells is for steel pipes.",
                hint="Leave tip_cells out for concrete piles.",
            )
    if cells not in (1, 2, 4, 9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the code gives plates that split the tip into 2, 4 or 9 cells.",
            hint="Use 1 for a tip without plates.",
        )
    perimeter, gross = solid("square" if kind == "hollow_square" else "round", d)
    reference = d / math.sqrt(cells) if steel else bore
    closed = v["tip"] == "closed"
    plug = 1.0 if closed else plug_factor(v["embedment"], reference)
    hole = 0.0 if steel else math.pi * bore**2 / 4.0
    working = plug * gross if steel else gross - hole + plug * hole
    side = perimeter * side_sum(v["layers"])
    tip = v["tip_resistance"] * working
    total = side + tip
    capacity = total / v["safety_factor"]
    result = {}
    if v.get("load") is not None:
        use = 100.0 * v["load"] / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the characteristic capacity.")
    return {
        "capacity": capacity,
        "ultimate_capacity": total,
        **result,
        "side_part": side,
        "tip_part": tip,
        "plug_factor": plug,
        "depth_ratio": v["embedment"] / reference,
        "working_area": working,
        "gross_area": gross,
        "full_plug_depth": 5.0 * reference,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of steel pipe piles and open hollow piles (JGJ 94)",
        version="1.0.0",
        summary="Axial capacity of a steel pipe pile or a hollow concrete pile with an open or closed tip, with the plug of soil in the tip, to JGJ 94-2008, 5.3.7 and 5.3.8.",
        keywords=(
            "steel pipe pile",
            "open ended pile",
            "soil plug",
            "plugging",
            "hollow concrete pile",
            "钢管桩",
            "敞口桩",
            "土塞效应",
            "桩端土塞效应系数",
            "空心桩",
            "空心方桩",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "pile_kind",
                "steel_pipe, or a hollow concrete pile with a round or square outside.",
                kind="choice",
                choices=("steel_pipe", "hollow_round", "hollow_square"),
            ),
            positive("outer_size", "Outer diameter, or the side of a square pile.", "m", "d"),
            positive("inner_diameter", "Diameter of the hole of a concrete pile.", "m", "d_1", False),
            Param(
                "tip",
                "Tip of the pile: open, or closed by a plate or a shoe.",
                kind="choice",
                choices=("open", "closed"),
                default="open",
                default_reason="an open tip carries less",
            ),
            Param(
                "tip_cells",
                "Cells into which plates split the open tip of a steel pipe: 2, 4 or 9.",
                symbol="n_c",
                whole=True,
                default=1.0,
                default_reason="no plates in the tip",
                hard_min=1.0,
            ),
            positive("embedment", "Depth of the tip in the bearing layer.", "m", "h_b"),
            layers("Ultimate side resistance of this layer, as for driven concrete piles."),
            positive("tip_resistance", "Ultimate tip resistance, as for driven concrete piles.", "kPa", "q_p"),
            SAFETY,
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity.", "kN", "Q_uk"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("side_part", "Part of the shaft.", "kN", "Q_s"),
            Output("tip_part", "Part of the tip.", "kN", "Q_p"),
            Output("plug_factor", "Share of the tip resistance that the plug gives.", "1", "λ_p"),
            Output(
                "depth_ratio", "Depth in the bearing layer over the diameter that counts for the plug.", "1", "h_b/d_p"
            ),
            Output("working_area", "Tip area that carries the full resistance.", "m**2", "A_w"),
            Output("gross_area", "Whole tip area with the hole.", "m**2", "A_g"),
            Output("full_plug_depth", "Depth in the bearing layer at which the plug factor reaches 0.8.", "m", "h_5"),
        ),
        formulas=(
            "Q_uk = u·Σ q_si·l_i + q_p·A_w, R_a = Q_uk/K",
            "steel pipe: A_w = λ_p·A_g, A_g = π·d²/4",
            "hollow pile: A_w = A_g − A_h + λ_p·A_h, A_h = π·d_1²/4",
            "open tip: λ_p = min(0.16·h_b/d_p, 0.8); closed tip: λ_p = 1",
            "steel pipe: d_p = d/√n_c; hollow pile: d_p = d_1",
            "h_5 = 5·d_p",
        ),
        assumptions=(
            "Friction inside the pile is part of the plug factor and is not added again.",
            "The side resistance acts on the outside of the pile only.",
        ),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            TESTS,
            "For concrete pipe piles JGJ/T 406 divides h_b by the outer diameter, which gives a smaller plug. C-6111 follows it.",
            "A closed hollow concrete pile is taken with its whole tip area, as in JGJ/T 406; JGJ 94 speaks of open ones only.",
            "The strength and the driving of the pile are not checked.",
        ),
        sources=(
            jgj94("5.3.7, 5.3.8", "Plug factors of steel pipe piles and hollow concrete piles."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity; load tests."),
        ),
        related=(
            "mechanical/C-6111",
            "mechanical/C-6101",
            "mechanical/C-6002",
        ),
        formula=_formula,
    )
)

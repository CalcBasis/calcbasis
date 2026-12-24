"""mechanical/C-6503 — Uplift of a pile and of a pile group (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj94, not_negative, positive
from ._piles import SCOPE, SOIL_VALUES, profile

CALC_ID = "mechanical/C-6503"


def _formula(v, ctx):
    d, bell, rows = v["shaft_diameter"], v.get("bell_diameter"), v["layers"]
    if bell is not None and bell < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bell is smaller than the shaft.",
            hint="Leave bell_diameter out for a straight pile.",
        )
    length = sum(r["thickness"] for r in rows)
    zone = min(v["bell_reach"] * d, length) if bell is not None else 0.0
    single = line = depth = 0.0
    for r in rows:
        t = r["thickness"]
        wide = max(depth + t - max(depth, length - zone), 0.0)  # part of the layer around the bell column
        q = r["uplift_factor"] * r["side_resistance"]
        single += math.pi * q * ((t - wide) * d + (wide * bell if bell is not None else 0.0))
        line += q * t
        depth += t
    soil = v.get("soil_unit_weight")
    own = v["pile_unit_weight"] * math.pi * d**2 / 4.0 * length
    if bell is not None:
        if soil is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a pile with a bell needs soil_unit_weight.",
                hint="The bell also lifts the soil above it.",
            )
        own += soil * math.pi * (bell**2 - d**2) / 4.0 * zone
    limit = single / 2.0 + own
    capacity, result = limit, {}
    sizes = (v.get("pile_count"), v.get("group_length"), v.get("group_width"))
    if any(x is not None for x in sizes):
        if None in sizes or soil is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the group needs pile_count, group_length, group_width and soil_unit_weight.",
                hint="Leave the three group inputs out for a single pile.",
            )
        count, a, b = sizes
        block = 2.0 * (a + b) * line / count
        block_weight = soil * a * b * length / count
        block_limit = block / 2.0 + block_weight
        capacity = min(limit, block_limit)
        result = {"block_limit": block_limit, "block_resistance": block, "block_weight": block_weight}
    if v.get("load") is not None:
        use = 100.0 * v["load"] / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The uplift load is {use:.4g} % of the capacity.")
    return {
        "capacity": capacity,
        "pile_limit": limit,
        "pile_resistance": single,
        "pile_weight": own,
        **result,
        "length": length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Uplift of a pile and of a pile group (JGJ 94)",
        version="1.0.0",
        summary="Characteristic uplift resistance of a straight or belled pile for pulling out alone and for lifting the whole block, to JGJ 94-2008, 5.4.5 and 5.4.6.",
        keywords=(
            "uplift pile",
            "tension pile",
            "pullout",
            "belled pile",
            "pile group uplift",
            "抗拔桩",
            "抗拔承载力",
            "抗拔系数",
            "整体破坏",
            "非整体破坏",
            "扩底桩",
            "上拔力",
            "JGJ 94",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "m", "d"),
            positive("bell_diameter", "Diameter of the bell.", "m", "D", False),
            positive(
                "bell_reach",
                "Height of the soil column above the toe that moves with the bell, over the diameter of the shaft: 4 to 10.",
                "1",
                "k_b",
                default=4.0,
                default_reason="lowest value of JGJ 94-2008, Table 5.4.6-1",
                hard_max=10.0,
            ),
            profile(
                not_negative("side_resistance", "Ultimate side resistance in compression.", "kPa", "q_si"),
                positive("uplift_factor", "Uplift factor of Table 5.4.6-2.", "1", "λ_i", hard_max=1.0),
                reach="from the head of the pile down to its toe",
            ),
            positive(
                "pile_unit_weight",
                "Unit weight of the pile, less the uplift of ground water.",
                "kN/m**3",
                "γ_p",
                default=15.0,
                default_reason="concrete of 25 kN/m³ below the water table",
            ),
            positive(
                "soil_unit_weight",
                "Mean unit weight of the soil, the buoyant one below the water table. Needed for a bell and for a group.",
                "kN/m**3",
                "γ_s",
                False,
            ),
            Param("pile_count", "Number of piles in the group.", symbol="n", whole=True, required=False, hard_min=2.0),
            positive("group_length", "Outer length of the group.", "m", "A", False),
            positive("group_width", "Outer width of the group.", "m", "B", False),
            positive("load", "Characteristic uplift load on one pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Largest characteristic uplift load on one pile.", "kN", "N_a"),
            Output("utilization", "Load over this capacity.", "percent", "η"),
            Output("pile_limit", "Limit when the pile pulls out alone.", "kN", "N_1"),
            Output("block_limit", "Limit when the whole block lifts.", "kN", "N_2"),
            Output("pile_resistance", "Ultimate uplift resistance of the pile alone.", "kN", "T_uk"),
            Output("block_resistance", "Ultimate side resistance of the block for one pile.", "kN", "T_gk"),
            Output("pile_weight", "Weight of the pile, with the soil above a bell.", "kN", "G_p"),
            Output("block_weight", "Weight of the block for one pile.", "kN", "G_gp"),
            Output("length", "Length of the pile.", "m", "l"),
        ),
        formulas=(
            "N_a = min(N_1, N_2), N_1 = T_uk/2 + G_p, N_2 = T_gk/2 + G_gp",
            "T_uk = Σ λ_i·q_si·u_i·l_i",
            "u_i = π·D within k_b·d above the toe of a belled pile, otherwise π·d",
            "T_gk = 2·(A + B)·Σ λ_i·q_si·l_i/n",
            "G_p = γ_p·π·d²/4·l, with a bell + γ_s·π·(D² − d²)/4·k_b·d",
            "G_gp = γ_s·A·B·l/n",
            "η = N_k/N_a",
        ),
        assumptions=(
            "Piles in the block weigh as much as the soil, on the safe side.",
            "The extra concrete of the bell is not counted.",
        ),
        limitations=(
            SCOPE,
            "Table 5.4.6-2 gives for λ: sand 0.50 to 0.70, clay and silt 0.70 to 0.80. Take the small value when the pile is shorter than 20 diameters.",
            SOIL_VALUES,
            "For important buildings the resistance must come from uplift tests (GB 55003-2021, 5.2.7).",
            "The bars in the pile, its crack width and the anchorage in the cap are separate checks.",
        ),
        sources=(
            jgj94("5.4.5", "Checks for the pile alone and for the block."),
            jgj94("5.4.6, Tables 5.4.6-1 and 5.4.6-2", "Uplift resistance, perimeter of a bell and uplift factors."),
            gb55003("5.2.7", "Uplift must be checked, with load tests."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6507",
            "mechanical/C-6208",
            "mechanical/C-6002",
        ),
        formula=_formula,
    )
)

"""mechanical/C-6501 — Negative skin friction on a pile (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj94, not_negative, positive, zero
from ._piles import SAFETY, SCOPE, TESTS, UNIT_WEIGHT, overburden, profile

CALC_ID = "mechanical/C-6501"
_RATIO = {"clay_silt": (0.5, 0.6), "dense_sand": (0.7, 0.8), "gravel": (0.9, 0.9), "rock": (1.0, 1.0)}


def _split(rows, depth):
    """Layers above and below a depth."""
    above, below, top = [], [], 0.0
    for r in rows:
        part = min(max(depth - top, 0.0), r["thickness"])
        if part > 1e-9:
            above.append({**r, "thickness": part})
        if r["thickness"] - part > 1e-9:
            below.append({**r, "thickness": r["thickness"] - part})
        top += r["thickness"]
    return above, below


def _formula(v, ctx):
    d, rows, soft = v["pile_diameter"], v["layers"], v["soft_depth"]
    length = sum(r["thickness"] for r in rows)
    if soft > length * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the settling soil reaches deeper than the layers.",
            hint="The layers must go down to the tip of the pile.",
        )
    rule = v["bearing_layer"]
    if v.get("neutral_depth") is not None:
        neutral = v["neutral_depth"]
        if neutral > soft * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the neutral point lies below the soil that settles.",
                hint="Check neutral_depth and soft_depth.",
            )
    else:
        neutral = _RATIO[rule][1] * soft
        if v["loess"] == "yes" and rule != "rock":
            neutral *= 1.1
        neutral *= v["settlement_factor"]
    above, below = _split(rows, neutral)
    perimeter = math.pi * d
    drag = mean_friction = mean_weight = 0.0
    group = 1.0
    if above:
        stresses, _ = overburden(above, v["ground_pressure"])
        line = sum(
            min(r["negative_factor"] * s, r["side_resistance"]) * r["thickness"]
            for r, s in zip(above, stresses, strict=True)
        )
        mean_friction = line / neutral
        mean_weight = sum(r["unit_weight"] * r["thickness"] for r in above) / neutral
        sx, sy = v.get("spacing_x"), v.get("spacing_y")
        if (sx is None) != (sy is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the group effect needs spacing_x and spacing_y.",
                hint="Leave both out for a single pile.",
            )
        if sx is not None:
            group = min(sx * sy / (perimeter * (mean_friction / mean_weight + d / 4.0)), 1.0)
        drag = group * perimeter * line
    side = perimeter * sum(r["side_resistance"] * r["thickness"] for r in below)
    tip = v["tip_resistance"] * math.pi * d**2 / 4.0
    capacity = (side + tip) / v["safety_factor"]
    result = {}
    if v.get("load") is not None:
        if capacity <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing below the neutral point holds the pile.",
                hint="Give tip_resistance, or layers below the neutral point.",
            )
        counted = v["load"] + (drag if v["pile_action"] == "end_bearing" else 0.0)
        use = 100.0 * counted / capacity
        result = {"utilization": use, "largest_axial_load": v["load"] + drag}
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the capacity below the neutral point.")
    return {
        "drag_load": drag,
        "neutral_depth_used": neutral,
        "capacity": capacity,
        **result,
        "mean_friction": mean_friction,
        "group_factor": group,
        "side_below": side,
        "tip_part": tip,
        "length": length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Negative skin friction on a pile (JGJ 94)",
        version="1.0.0",
        summary="Depth of the neutral point, downdrag load with the group effect, and the check of a pile in soil that settles more than the pile, to JGJ 94-2008, 5.4.3 and 5.4.4.",
        keywords=(
            "negative skin friction",
            "downdrag",
            "dragload",
            "neutral point",
            "settling soil",
            "soft soil",
            "fill",
            "负摩阻力",
            "下拉荷载",
            "中性点",
            "桩周土沉降",
            "土沉降给桩增加的力",
            "大面积堆载",
            "欠固结土",
            "湿陷性黄土",
            "JGJ 94",
        ),
        inputs=(
            positive("pile_diameter", "Diameter of the pile.", "m", "d"),
            profile(
                UNIT_WEIGHT,
                not_negative("negative_factor", "Factor of the negative friction, Table 5.4.4-1.", "1", "ξ_i"),
                not_negative(
                    "side_resistance", "Ultimate side resistance. It also caps the negative friction.", "kPa", "q_si"
                ),
                reach="from the ground (inner piles: from the underside of the cap) down to the tip",
            ),
            positive("soft_depth", "Depth of the bottom of the soil that settles.", "m", "l_0"),
            Param(
                "bearing_layer",
                "Soil below the settling soil: clay_silt, dense_sand (medium dense or denser), gravel, or rock.",
                kind="choice",
                choices=("clay_silt", "dense_sand", "gravel", "rock"),
            ),
            not_negative(
                "neutral_depth",
                "Depth of the neutral point, when it comes from a settlement calculation.",
                "m",
                "l_n0",
                False,
            ),
            Param(
                "loess",
                "Does the pile pass through loess that collapses under its own weight? The neutral point is then 10 % deeper.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="other soils",
            ),
            positive(
                "settlement_factor",
                "Factor of 0.4 to 0.8 when the soil settles less than 20 mm.",
                "1",
                "k_s",
                default=1.0,
                default_reason="the soil settles more than 20 mm",
                hard_max=1.0,
            ),
            zero("ground_pressure", "Load on the ground over a wide area.", "kPa", "p", "no load on the ground"),
            positive("spacing_x", "Distance of the piles in a group along x.", "m", "s_ax", False),
            positive("spacing_y", "Distance of the piles in a group along y.", "m", "s_ay", False),
            not_negative("tip_resistance", "Ultimate tip resistance.", "kPa", "q_p"),
            SAFETY,
            Param(
                "pile_action",
                "friction: the pile settles, and the soil above the neutral point just does not help. end_bearing: the downdrag is a load too.",
                kind="choice",
                choices=("friction", "end_bearing"),
                default="end_bearing",
                default_reason="it is the safer of the two checks",
            ),
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("drag_load", "Downdrag load on the pile.", "kN", "Q_gn"),
            Output("neutral_depth_used", "Depth of the neutral point.", "m", "l_n"),
            Output("capacity", "Characteristic capacity of the part below the neutral point.", "kN", "R_a"),
            Output("utilization", "Load over this capacity.", "percent", "η"),
            Output("largest_axial_load", "Axial load in the pile at the neutral point.", "kN", "N_max"),
            Output("mean_friction", "Mean negative friction above the neutral point.", "kPa", "q_n"),
            Output("group_factor", "Group effect of the negative friction.", "1", "η_n"),
            Output("side_below", "Side resistance below the neutral point.", "kN", "Q_sk"),
            Output("tip_part", "Tip resistance.", "kN", "Q_pk"),
            Output("length", "Length of the pile in the soil.", "m", "l"),
        ),
        formulas=(
            "q_ni = min(ξ_i·σ_i, q_si), σ_i = p + σ_γi in the middle of layer i",
            "Q_gn = η_n·π·d·Σ q_ni·l_i, layers above l_n",
            "η_n = s_ax·s_ay/(π·d·(q_n/γ_m + d/4)) ≤ 1, single pile: η_n = 1",
            "l_n = k_s·r·l_0, r: clay, silt 0.6; dense sand 0.8; gravel 0.9; rock 1.0",
            "loess: l_n·1.1, not on rock",
            "R_a = (π·d·Σ q_si·l_i + q_p·π·d²/4)/K, layers below l_n",
            "friction pile: η = N_k/R_a",
            "end-bearing pile: η = (N_k + Q_gn)/R_a, N_max = N_k + Q_gn",
        ),
        assumptions=(
            "The upper value of Table 5.4.4-2 is used where it gives a range (0.5 to 0.6 and 0.7 to 0.8), on the safe side. Give neutral_depth for another value.",
            "q_n and γ_m are means over the depth above the neutral point.",
        ),
        limitations=(
            SCOPE,
            "Table 5.4.4-1 gives for ξ: saturated soft soil 0.15 to 0.25, clay and silt 0.25 to 0.40, sand 0.35 to 0.50, collapsing loess 0.20 to 0.35.",
            "Take the larger values for piles that push the soil aside and the smaller ones for bored piles.",
            "A friction pile that must meet a strict settlement limit needs a settlement check with the downdrag as a load.",
            "When the soil and the pile settle at the same time, l_n is zero. Then use C-6101.",
            TESTS,
        ),
        sources=(
            jgj94("5.4.3", "Checks of friction piles and end-bearing piles."),
            jgj94("5.4.4, Tables 5.4.4-1 and 5.4.4-2", "Negative friction, group effect and neutral point."),
            gb55003("5.2.9", "When negative friction must be counted."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6002",
            "mechanical/C-6503",
        ),
        formula=_formula,
    )
)

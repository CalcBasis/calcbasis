"""mechanical/C-9104 — Foundation of a solar panel support against uplift, sliding and tipping."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj94, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-9104"
SCOPE = "Statics of one post or of one block. The pile follows JGJ 94-2008; wind loads come from the load code."


def _formula(v, ctx):
    pull, push = v["uplift"], v["horizontal_load"]
    if v["kind"] == "pile":
        d, rows = v["diameter"], v["layers"]
        if d is None or not rows:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a pile needs diameter and layers.",
                hint="The layers start at the ground and end at the tip.",
            )
        around, rest, grip, length = math.pi * d, v["loose_depth"], 0.0, 0.0
        for r in rows:
            counted = max(r["thickness"] - rest, 0.0)
            rest = max(rest - r["thickness"], 0.0)
            grip += r["uplift_factor"] * r["side_resistance"] * around * counted
            length += r["thickness"]
        held = grip / 2.0 + v["weight"]
        if held <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing holds the pile.",
                hint="Give the friction of the layers or the weight of the pile.",
            )
        use = 100.0 * pull / held
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("pulled_out", f"The uplift uses {use:.4g} % of the pile. Make it longer.")
        if push > 0.0:
            ctx.warn("check_push", "The horizontal load bends the pile. Check it with C-6606 or C-6601.")
        return {"utilization": use, "uplift_capacity": held, "friction": grip, "pile_length": length}
    b, weight = v["width"], v["weight"] + v["soil_weight"]
    if b is None or weight <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a block needs width and weight.",
            hint="The width counts along the horizontal load.",
        )
    if v["post_offset"] > b / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the post stands beside the block.",
            hint="post_offset counts from the middle of the block.",
        )
    down = weight - pull
    result = {"net_load": down}
    uses = [100.0 * v["uplift_safety"] * pull / weight]
    if pull > 0.0:
        result["uplift_ratio"] = weight / pull
        if uses[0] > 100.0 * (1.0 + 1e-9):
            ctx.warn("lifts", f"The weight is {weight / pull:.4g} times the uplift, below {v['uplift_safety']:g}.")
    if push > 0.0:
        if v["friction"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: sliding needs friction.",
                hint="Friction factor between the base and the soil (GB 50007, Table 6.7.5-2).",
            )
        hold = v["friction"] * max(down, 0.0) + v["soil_push"]
        result["sliding_ratio"] = hold / push
        uses.append(130.0 * push / hold if hold > 0.0 else 1e6)
        if hold < 1.3 * push * (1.0 - 1e-9):
            ctx.warn("slides", f"The safety against sliding is {hold / push:.4g}, below 1.3.")
    turning = push * v["push_height"] + v["moment"] + pull * (b / 2.0 + v["post_offset"])
    if turning > 0.0:
        ratio = weight * b / 2.0 / turning
        result["tipping_ratio"] = ratio
        uses.append(160.0 / ratio)
        if ratio < 1.6 * (1.0 - 1e-9):
            ctx.warn("tips", f"The safety against tipping is {ratio:.4g}, below 1.6.")
    if down > 0.0:
        e = (push * v["push_height"] + v["moment"] + pull * v["post_offset"]) / down
        result["eccentricity"] = e
        if e > b / 6.0 * (1.0 + 1e-9):
            ctx.warn("partial_contact", f"The base lifts off at one edge: the resultant is {e:.4g} m from the middle.")
    return {"utilization": max(uses), **result}


register(
    Calculation(
        id=CALC_ID,
        name="Foundation of a solar panel support against uplift, sliding and tipping",
        version="1.0.0",
        summary="Short pile or strip and block footing below the post of a ground-mounted solar array: pull of the wind against friction and weight, sliding and tipping, from statics and JGJ 94 for the pile.",
        keywords=(
            "大风 光伏板 拔起来",
            "wind pulls solar panels out of the ground",
            "solar panel foundation",
            "photovoltaic support",
            "PV rack",
            "ground mount",
            "short pile",
            "ballast block",
            "strip footing",
            "wind uplift",
            "sliding",
            "overturning",
            "光伏支架基础",
            "光伏桩基",
            "短桩抗拔",
            "条形基础",
            "配重块",
            "独立基础",
            "抗滑移",
            "抗倾覆",
            "风吸力",
        ),
        inputs=(
            Param(
                "kind",
                "pile for a short pile below each post, block for a strip or a block.",
                kind="choice",
                choices=("pile", "block"),
            ),
            not_negative("uplift", "Characteristic uplift of the post, or of all posts on the block.", "kN", "T_k"),
            zero("horizontal_load", "Characteristic horizontal load.", "kN", "H_k", "uplift alone"),
            zero(
                "push_height",
                "Height of the horizontal load above the base of the block.",
                "m",
                "z_H",
                "the load acts at the base",
            ),
            zero(
                "moment",
                "Moment at the foot of the post, in the sense of the horizontal load.",
                "kN*m",
                "M_k",
                "the post is hinged at its foot",
            ),
            zero(
                "weight",
                "Weight of the pile or of the block. Below water take the weight less buoyancy.",
                "kN",
                "G_k",
                "left out",
            ),
            zero("soil_weight", "Weight of the soil on the block.", "kN", "G_s", "no soil on the block"),
            positive("diameter", "Diameter of the pile.", "m", "d", False),
            Param(
                "layers",
                "Soil layers along the pile from the ground to the tip.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "side_resistance",
                        "Characteristic ultimate side resistance q_sik.",
                        unit="kPa",
                        symbol="q_sik",
                        hard_min=0.0,
                    ),
                    Param(
                        "uplift_factor",
                        "Factor for uplift: 0.5 to 0.7 in sand, 0.7 to 0.8 in clay and silt (JGJ 94, Table 5.4.6-2).",
                        unit="1",
                        symbol="λ_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            zero(
                "loose_depth",
                "Depth from the ground over which frost, drying or digging loosens the soil.",
                "m",
                "l_0",
                "the soil holds up to the ground",
            ),
            positive("width", "Width of the block along the horizontal load.", "m", "b", False),
            zero(
                "post_offset",
                "Distance of the post from the middle of the block, away from the edge over which it tips.",
                "m",
                "e_p",
                "post in the middle",
            ),
            positive("friction", "Friction factor between block and soil.", "1", "μ", False),
            zero(
                "soil_push", "Resistance of the soil in front of the block.", "kN", "E_p", "left out, on the safe side"
            ),
            positive(
                "uplift_safety",
                "Safety factor for weight over uplift.",
                "1",
                "K_u",
                default=1.6,
                default_reason="the value for tipping of GB 50007, 6.7.5, as no code names one for these blocks",
            ),
        ),
        outputs=(
            Output("utilization", "Largest use of all checks.", "percent", "η"),
            Output("uplift_capacity", "Uplift that the pile may take.", "kN", "R_u"),
            Output("friction", "Ultimate friction of the pile in uplift.", "kN", "T_uk"),
            Output("pile_length", "Length of the pile in the ground.", "m", "L"),
            Output("uplift_ratio", "Weight over uplift.", "1", "F_u"),
            Output("sliding_ratio", "Safety against sliding.", "1", "F_s"),
            Output("tipping_ratio", "Safety against tipping.", "1", "F_t"),
            Output("net_load", "Load that is left on the soil.", "kN", "N"),
            Output("eccentricity", "Distance of the resultant from the middle of the base.", "m", "e"),
        ),
        formulas=(
            "T_k ≤ T_uk/2 + G_p, T_uk = Σ λ_i·q_sik·π·d·l_i (pile)",
            "F_u = G/T_k ≥ K_u (block)",
            "F_s = (μ·(G − T_k) + E_p)/H_k ≥ 1.3",
            "F_t = G·b/2/(H_k·z_H + M_k + T_k·(b/2 + e_p)) ≥ 1.6",
            "e = (H_k·z_H + M_k + T_k·e_p)/(G − T_k)",
        ),
        assumptions=(
            "Loads are characteristic values for the same moment in time.",
            "The block tips over the edge that the horizontal load points to.",
            "The factors 1.3 and 1.6 are those of GB 50007, 6.7.5, for retaining walls.",
        ),
        limitations=(
            SCOPE,
            "Pull tests on site are usual for short piles; the friction near the ground changes with the season.",
            "JGJ 94 is written for longer piles. Frost can lift short piles (C-6504).",
            "The support itself is a steel structure and has its own checks.",
            "Soil pressure and bending of the block need their own check.",
        ),
        sources=(
            jgj94("5.4.5 and 5.4.6", "Uplift of single piles."),
            gb50007("6.7.5", "Safety factors against sliding and tipping, taken over from retaining walls."),
            statics,
        ),
        related=(
            "mechanical/C-6503",
            "mechanical/C-6504",
            "mechanical/C-2412",
            "mechanical/C-6606",
        ),
        formula=_formula,
    )
)

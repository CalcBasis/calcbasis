"""mechanical/C-6505 — Pile in collapsible loess: capacity and downdrag (GB 50025)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50025, not_negative, positive

CALC_ID = "mechanical/C-6505"
SCOPE = "Follows GB 50025-2018, 5.7, with its explanation. GB 55003-2021 overrides it where they differ."
# Table 5.7.6, kPa: collapse under own weight of 70 to 200 mm, and 200 mm or more
NEGATIVE = {"bored": (10.0, 15.0), "driven": (15.0, 20.0)}


def _formula(v, ctx):
    d, length, neutral = v["diameter"], v["pile_length"], v["loess_depth"]
    u, area = math.pi * d, math.pi * d**2 / 4.0
    if neutral >= length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pile ends in the collapsible loess.",
            hint="loess_depth counts from the head of the pile. The tip must stand in soil that does not collapse.",
        )
    tip, below = v["tip_resistance"] * area, v["side_resistance"] * u * (length - neutral)
    result, drag = {"tip_part": tip, "side_part": below}, 0.0
    if v["site"] == "self_weight":
        q = v["negative_friction"]
        if q is None:
            fall = v["self_weight_collapse"]
            if fall is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: give negative_friction or self_weight_collapse.",
                    hint="The table needs the collapse of the ground under its own weight (C-9201).",
                )
            if fall < 70.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: a collapse of {fall:.4g} mm under own weight does not make a self-weight site.",
                    hint="From 70 mm on the site counts as one. Below, set site to other.",
                )
            q = NEGATIVE[v["pile_kind"]][1 if fall >= 200.0 else 0]
        drag = u * q * neutral
        capacity = tip + below - drag
        result |= {"used_negative_friction": q, "downdrag": drag}
        sx, sy, gamma = v["spacing_x"], v["spacing_y"], v["unit_weight"]
        if any(x is not None for x in (sx, sy, gamma)):
            if None in (sx, sy, gamma):
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the group needs spacing_x, spacing_y and unit_weight.",
                    hint="unit_weight is the mean saturated unit weight above the neutral plane.",
                )
            factor = min(sx * sy / (math.pi * d * (2.0 * q / gamma + d / 4.0)), 1.0)
            result |= {"group_factor": factor, "group_downdrag": 2.0 * factor * drag}
        else:
            result |= {"group_factor": 1.0, "group_downdrag": 2.0 * drag}
    else:
        soaked = v["soaked_side_resistance"]
        if soaked is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the loess on this site carries friction and needs soaked_side_resistance.",
                hint="Take the value for the saturated soil; 0 leaves it out.",
            )
        upper = soaked * u * neutral
        result["loess_part"] = upper
        capacity = tip + below + upper
    if capacity <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the negative friction is larger than the resistance.",
            hint="Use a longer or thicker pile, or treat the loess first.",
        )
    result["capacity"] = capacity
    if neutral >= 10.0 * (1.0 - 1e-9):
        ctx.warn(
            "soaked_test",
            "For 10 m or more of collapsible loess below the base the standard asks for a load test with soaked ground.",
        )
    index = (v["void_ratio"], v["specific_gravity"], v["liquid_limit"], v["plastic_limit"])
    if any(x is not None for x in index):
        if None in index:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the liquidity index needs void_ratio, specific_gravity, liquid_limit and plastic_limit.",
                hint="Give all four or none.",
            )
        e, ds, wl, wp = index
        if wl <= wp:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the liquid limit must be above the plastic limit.",
                hint="Both in percent.",
            )
        result["soaked_index"] = (100.0 * 0.85 * e / ds - wp) / (wl - wp)
    if v["load"] is not None:
        use = 100.0 * v["load"] / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the capacity.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile in collapsible loess: capacity and downdrag (GB 50025)",
        version="1.0.0",
        summary="Characteristic capacity of a pile in collapsible loess, with negative friction where the loess collapses under its own weight, the downdrag of a pile in a group, and the liquidity index of the soaked soil, to GB 50025-2018, 5.7.",
        keywords=(
            "黄土遇水下沉",
            "桩 黄土",
            "wet loess sinks around a pile",
            "collapsible loess",
            "loess",
            "negative skin friction",
            "downdrag",
            "neutral plane",
            "pile capacity",
            "pile group",
            "soaked soil",
            "liquidity index",
            "湿陷性黄土",
            "自重湿陷性黄土",
            "负摩阻力",
            "中性点",
            "下拉荷载",
            "单桩竖向承载力特征值",
            "饱和状态液性指数",
            "GB 50025",
        ),
        inputs=(
            Param(
                "site",
                "self_weight: the soaked loess collapses under its own weight (70 mm or more). other: it collapses only under added load.",
                kind="choice",
                choices=("self_weight", "other"),
            ),
            positive("diameter", "Diameter of the pile.", "m", "d"),
            positive("pile_length", "Length of the pile.", "m", "l"),
            positive(
                "loess_depth",
                "Depth of the bottom of the collapsible loess below the pile head. On a self_weight site: depth of the neutral plane, usually the bottom of the loess that collapses under its own weight.",
                "m",
                "z",
            ),
            not_negative(
                "tip_resistance",
                "Characteristic tip resistance, half of the ultimate one, for soaked soil.",
                "kPa",
                "q_pa",
            ),
            not_negative(
                "side_resistance",
                "Mean characteristic side resistance below loess_depth, for soaked soil.",
                "kPa",
                "q_sa",
            ),
            not_negative(
                "soaked_side_resistance",
                "other: mean characteristic side resistance of the soaked loess.",
                "kPa",
                "q_ss",
                False,
            ),
            positive(
                "negative_friction",
                "self_weight: mean characteristic negative friction from tests.",
                "kPa",
                "q_n",
                False,
            ),
            not_negative(
                "self_weight_collapse",
                "self_weight, without negative_friction: collapse of the ground under its own weight.",
                "mm",
                "Δ_zs",
                False,
            ),
            Param(
                "pile_kind",
                "self_weight, without negative_friction: bored or dug pile, or driven precast pile that presses the soil.",
                kind="choice",
                choices=("bored", "driven"),
                default="driven",
                default_reason="gives the larger negative friction",
            ),
            positive("spacing_x", "Distance of the piles in a group, first direction.", "m", "s_ax", False),
            positive("spacing_y", "Distance of the piles in a group, second direction.", "m", "s_ay", False),
            positive(
                "unit_weight",
                "Mean saturated unit weight of the soil above the neutral plane.",
                "kN/m**3",
                "γ_s",
                False,
            ),
            positive("void_ratio", "Void ratio, for the soaked liquidity index.", "1", "e", False),
            positive("specific_gravity", "Specific gravity of the grains.", "1", "d_s", False),
            Param(
                "liquid_limit",
                "Liquid limit.",
                unit="percent",
                symbol="w_L",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "plastic_limit",
                "Plastic limit.",
                unit="percent",
                symbol="w_P",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity of the pile.", "kN", "R_a"),
            Output("utilization", "Load over the capacity.", "percent", "η"),
            Output("tip_part", "Part of the tip.", "kN", "Q_p"),
            Output("side_part", "Friction below the collapsible loess.", "kN", "Q_s"),
            Output("loess_part", "other: friction of the soaked loess.", "kN", "Q_l"),
            Output("downdrag", "self_weight: characteristic negative friction force.", "kN", "Q_n"),
            Output("used_negative_friction", "Negative friction used.", "kPa", "q_nu"),
            Output("group_factor", "Factor for the group.", "1", "η_n"),
            Output("group_downdrag", "Downdrag of one pile for the settlement calculation.", "kN", "Q_g"),
            Output("soaked_index", "Liquidity index of the soaked soil, to look up the resistances.", "1", "I_L"),
        ),
        formulas=(
            "Q_p = q_pa·π·d²/4, Q_s = π·d·q_sa·(l − z)",
            "self_weight: Q_n = π·d·q_nu·z, R_a = Q_p + Q_s − Q_n",
            "other: Q_l = π·d·q_ss·z, R_a = Q_p + Q_s + Q_l",
            "Q_g = 2·η_n·Q_n, η_n = s_ax·s_ay/(π·d·(2·q_nu/γ_s + d/4)) ≤ 1",
            "I_L = (0.85·e/d_s − w_P)/(w_L − w_P)",
        ),
        assumptions=(
            "The soaked state governs, with a degree of saturation of 85 %.",
            "Characteristic resistances are half of the ultimate ones.",
        ),
        limitations=(
            SCOPE,
            "GB 55003-2021, 5.2.5, asks for static load tests of piles. The formula is for the first design or where a soaked test is hardly possible.",
            "Table 5.7.6 gives 10 and 15 kPa for bored piles, 15 and 20 kPa for driven piles, for a collapse under own weight below 200 mm and from 200 mm.",
            "The depth of the neutral plane can be smaller than the loess layer; tests or the settlement of pile and soil show it (5.7.6).",
            "The factor 2 in the downdrag turns the characteristic value into the ultimate one.",
        ),
        sources=(
            gb50025(
                "5.7.4 to 5.7.7, Table 5.7.6, with the explanation of 5.7.4",
                "Capacity, negative friction, group factor and liquidity index.",
            ),
        ),
        related=(
            "mechanical/C-6501",
            "mechanical/C-9201",
            "mechanical/C-9202",
        ),
        formula=_formula,
    )
)

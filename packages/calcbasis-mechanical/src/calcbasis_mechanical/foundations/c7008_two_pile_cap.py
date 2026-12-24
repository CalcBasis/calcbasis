"""mechanical/C-7008 — Pile cap on two piles as a deep beam (JGJ 94 and GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, above_c50, gb50010, stress_block, weak_concrete
from ._gb import jgj94, positive, zero
from ._pile_cap import COLUMN_SHAPE, NET_LOADS, SCOPE, clamp

CALC_ID = "mechanical/C-7008"
_LEAST = {"HPB300": (0.25, 0.25, 0.20), "HRB400": (0.20, 0.20, 0.15), "HRB500": (0.20, 0.15, 0.15)}


def _formula(v, ctx):
    weak_concrete(v["concrete"], v["steel"], ctx)
    square = 0.8 if v["pile_shape"] == "round" else 1.0
    pile = square * v["pile_size"] * 1000.0
    column = (0.8 if v["column_shape"] == "round" else 1.0) * v["column_x"] * 1000.0
    spacing, h, b = v["spacing"] * 1000.0, v["height"], v["cap_width"] * 1000.0
    clear = spacing - pile
    if clear <= column:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the column reaches over the piles.",
            hint="Check spacing, pile_size and column_x.",
        )
    span = 1.15 * clear
    slender = span / h
    if slender >= 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the span is {slender:.4g} times the height. From 5 on the cap is an ordinary beam.",
            hint="Use C-1403 for bending.",
        )
    h0 = 0.9 * h if slender <= 2.0 else h - v["steel_centre"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the steel lies above the cap.", hint="steel_centre and height are in mm."
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fy = STEEL[v["steel"]][1]
    moment = v["pile_load"] * 1000.0 * (spacing - column) / 2.0
    block = stress_block(v["concrete"])[0] * fc * b
    if slender < 1.0:
        arm = 0.6 * span
    else:
        share = 0.80 + 0.04 * slender
        arm = share * 0.9 * h0
        if moment / arm > block * 0.2 * h0:
            root = h0**2 - 2.0 * moment / (share * block)
            if root <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the cap is too thin for its moment.",
                    hint="Make the cap higher or wider.",
                )
            arm = share * (h0 + math.sqrt(root)) / 2.0
    by_moment = moment / (arm * fy)
    flat, side, up = _LEAST[v["steel"]]
    least = flat / 100.0 * b * h
    needed = max(by_moment, least)
    if by_moment < least:
        ctx.warn("minimum_steel_governs", f"The least steel of {flat:g} % decides, not the moment.")
    ratio = 0.25
    counted = max(slender, 2.0)
    if slender > 2.0:
        gap = (spacing - pile - column) / 2.0
        ratio = clamp(gap / h0, 0.42 * slender - 0.58, 0.92 * slender - 1.58)
    concrete = 1.75 / (ratio + 1.0) * ft * b * h0
    ties = (counted - 2.0) / 3.0 * v["tie_strength"] * v["vertical_steel"] / 1000.0 * h0
    bars = (5.0 - counted) / 6.0 * v["tie_strength"] * v["side_steel"] / 1000.0 * h0
    web = clamp(h0 / b, 4.0, 6.0)
    limit = ((10.0 + counted) + (web - 4.0) / 2.0 * -3.0) / 60.0 * above_c50(v["concrete"], 1.0, 0.8) * fc * b * h0
    capacity = min(concrete + ties + bars, limit)
    use = 100.0 * v["pile_load"] * 1000.0 / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_exceeded", f"The shear uses {use:.4g} % of the strength: make the cap higher or wider.")
    for name, value, percent in (("vertical_steel", v["vertical_steel"], up), ("side_steel", v["side_steel"], side)):
        if value < percent / 100.0 * b * 1000.0 * (1.0 - 1e-9):
            ctx.warn(
                f"little_{name}",
                f"A deep beam needs at least {percent:g} % of {name}, here {percent * 10.0 * b:.4g} mm² per metre (G.0.12).",
            )
    return {
        "steel_area": needed,
        "steel_by_moment": by_moment,
        "utilization": use,
        "shear_capacity": capacity / 1000.0,
        "moment": moment / 1e6,
        "span": span / 1000.0,
        "span_ratio": slender,
        "lever_arm": arm,
        "effective_depth": h0,
        "shear_span_ratio": ratio,
        "concrete_shear": concrete / 1000.0,
        "vertical_shear": ties / 1000.0,
        "side_shear": bars / 1000.0,
        "shear_limit": limit / 1000.0,
        "minimum_steel": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap on two piles as a deep beam (JGJ 94 and GB/T 50010)",
        version="1.0.0",
        summary="Bending steel and shear strength of a cap on two piles, treated as a deep beam as JGJ 94-2008, 4.2.3 and 5.9.7, asks, with the rules of GB/T 50010, Appendix G.",
        keywords=(
            "two-pile cap",
            "deep beam",
            "pile cap",
            "short beam",
            "shear in a deep beam",
            "两桩承台",
            "双桩承台",
            "深受弯构件",
            "深梁",
            "短梁",
            "两桩承台配筋",
            "承台梁",
            "JGJ 94",
            "GB/T 50010",
        ),
        inputs=(
            positive(
                "pile_load",
                "Design load of the more heavily loaded pile, without the weight of the cap and of the soil on it.",
                "kN",
                "N_1",
            ),
            positive("spacing", "Distance between the centres of the piles.", "m", "s_a"),
            Param(
                "pile_shape",
                "Section of the piles.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter or side of the piles.", "m", "d"),
            COLUMN_SHAPE,
            positive("column_x", "Side of the column along the cap, or its diameter.", "m", "h_c"),
            positive("height", "Height of the cap.", "mm", "h"),
            positive("cap_width", "Width of the cap.", "m", "b"),
            positive(
                "steel_centre",
                "Distance from the underside to the centre of the main steel. Below a span ratio of 2 the code sets a tenth of the height instead.",
                "mm",
                "a_s",
                default=100.0,
                default_reason="cover of 70 mm and thick bars, a common case",
            ),
            Param("concrete", "Concrete grade.", kind="choice", choices=tuple(CONCRETE), symbol="C"),
            Param(
                "steel",
                "Steel grade of the bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="usual ribbed bars",
            ),
            positive(
                "tie_strength",
                "Design strength of the stirrups and side bars.",
                "MPa",
                "f_yv",
                default=360.0,
                hard_max=360.0,
                default_reason="HRB400, the largest value for shear",
            ),
            zero(
                "vertical_steel",
                "Vertical bars (all legs of the stirrups) per metre of length.",
                "mm**2/m",
                "A_v",
                "no help from vertical bars",
            ),
            zero(
                "side_steel",
                "Horizontal side bars (both faces) per metre of height.",
                "mm**2/m",
                "A_h",
                "no help from side bars",
            ),
        ),
        outputs=(
            Output("steel_area", "Main steel at the bottom.", "mm**2", "A_s"),
            Output("steel_by_moment", "Main steel from the moment alone.", "mm**2", "A_s1"),
            Output("minimum_steel", "Least main steel.", "mm**2", "A_s0"),
            Output("utilization", "Shear over strength.", "percent", "η"),
            Output("shear_capacity", "Shear strength.", "kN", "V_R"),
            Output("moment", "Moment at the face of the column.", "kN*m", "M"),
            Output("span", "Span for the calculation.", "m", "l_0"),
            Output("span_ratio", "Span over height.", "1", "l_0/h"),
            Output("lever_arm", "Lever arm of the steel.", "mm", "z"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
            Output("shear_span_ratio", "Shear span over depth, within its limits.", "1", "λ"),
            Output("concrete_shear", "Part of the concrete.", "kN", "V_c"),
            Output("vertical_shear", "Part of the vertical bars.", "kN", "V_v"),
            Output("side_shear", "Part of the side bars.", "kN", "V_h"),
            Output("shear_limit", "Upper limit of the section.", "kN", "V_max"),
        ),
        formulas=(
            "M = N_1·(s_a − h_c)/2, l_0 = 1.15·l_n, l_n = s_a − d",
            "A_s = max(M/(f_y·z), ρ_min·b·h)",
            "z = α_d·(h_0 − 0.5·x), α_d = 0.80 + 0.04·l_0/h, x ≥ 0.2·h_0; l_0 < h: z = 0.6·l_0",
            "α_1·f_c·b·x = f_y·A_s",
            "l_0/h ≤ 2: h_0 = 0.9·h; above: h_0 = h − a_s",
            "V_R = min(V_c + V_v + V_h, V_max), V_c = 1.75/(λ + 1)·f_t·b·h_0",
            "V_v = (l_0/h − 2)/3·f_yv·A_v·h_0, V_h = (5 − l_0/h)/6·f_yv·A_h·h_0",
            "λ = 0.25 for l_0/h ≤ 2, above: λ = a/h_0, a = (s_a − d − h_c)/2",
            "0.42·l_0/h − 0.58 ≤ λ ≤ 0.92·l_0/h − 1.58",
            "V_max = (10 + l_0/h)/60·β_c·f_c·b·h_0 for h_0/b ≤ 4",
            "η = N_1/V_R",
        ),
        assumptions=(
            NET_LOADS,
            "For shear l_0/h counts as at least 2. For h_0/b from 4 to 6 the 10 in V_max falls to 7.",
            "Round piles and columns count as squares with a side of 0.8 times their diameter.",
            "A_v and A_h are steel per length. The code writes them as an area over a spacing.",
            "The least main steel is 0.20 % (HPB300 0.25 %), the value for deep beams.",
        ),
        limitations=(
            SCOPE,
            "A cap on two piles needs no punching check (5.9.7).",
            "It needs tie beams across its length (4.2.6), since it cannot carry a moment that way.",
            "Check the pressure below the column and above the piles too (C-1408).",
            "The main bars must be anchored beyond the piles (C-7010).",
        ),
        sources=(
            jgj94("4.2.3, 5.9.2, 5.9.7", "Two-pile caps as deep beams, moment at the column and span."),
            gb50010("Appendix G", "Bending, shear and least steel of deep beams."),
        ),
        related=(
            "mechanical/C-7001",
            "mechanical/C-7010",
            "mechanical/C-7105",
            "mechanical/C-1408",
        ),
        formula=_formula,
    )
)

"""mechanical/C-7010 — Pile cap details: size, embedment, bars and anchorage (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import gb50007, jgj94, positive
from ._pile_cap import RULES, SCOPE

CALC_ID = "mechanical/C-7010"


def _formula(v, ctx):
    size, bar, h = v["pile_size"], v["bar_diameter"], v["height"]
    rules = v["code"] == "jgj94"
    square = size if v["pile_shape"] == "square" else (0.8 if rules else 0.886) * size
    edge = max(size, size / 2.0 + 0.15)
    embed = 100.0 if size >= 0.8 * (1.0 - 1e-9) else 50.0
    cover = (50.0 if rules else 40.0) if v["blinding"] == "yes" else 70.0
    if rules:
        cover = max(cover, v["embedment"])
    least_bar = 12.0 if rules else 10.0
    straight = (v["edge_distance"] + square / 2.0) * 1000.0 - v["side_cover"]
    full, flat = 35.0 * bar, 25.0 * bar
    checks = (
        ("cap_too_narrow", v["least_side"] < 0.5, "The cap must be at least 500 mm wide."),
        ("cap_too_thin", h < 300.0, "The cap must be at least 300 mm high."),
        (
            "edge_too_close",
            v["edge_distance"] < edge,
            f"The centre of the outer piles must stand at least {edge:.4g} m from the edge.",
        ),
        ("little_embedment", v["embedment"] < embed, f"The pile should reach at least {embed:g} mm into the cap."),
        ("thin_bars", bar < least_bar, f"The bars must be at least {least_bar:g} mm thick."),
        ("bars_far_apart", v["bar_spacing"] > 200.0, "The bars must stand at most 200 mm apart."),
        ("little_cover", v["bottom_cover"] < cover, f"The bottom bars need a cover of at least {cover:g} mm."),
    )
    for name, failed, text in checks:
        if failed:
            ctx.warn(name, text)
    result = {
        "least_edge_distance": edge,
        "least_embedment": embed,
        "least_cover": cover,
        "anchorage_needed": full,
        "straight_length": straight,
    }
    if straight < full * (1.0 - 1e-9):
        ctx.warn(
            "bend_the_bars",
            f"The bars have {straight:.4g} mm beyond the pile, less than {full:g} mm. Bend them up by at least {10.0 * bar:g} mm.",
        )
        result["bend_length"] = 10.0 * bar
        if straight < flat * (1.0 - 1e-9):
            ctx.warn(
                "too_short_to_bend",
                f"Even with a bend the straight part must be {flat:g} mm. Use thinner bars or a longer cap.",
            )
    ratio = math.pi * bar**2 / 4.0 / (v["bar_spacing"] * h)
    result["steel_ratio"] = 100.0 * ratio
    if ratio < 0.0015 * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The steel must be at least 0.15 % of the section.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap details: size, embedment, bars and anchorage (JGJ 94)",
        version="1.0.0",
        summary="Least width, height, edge distance, pile embedment, bars, cover and anchorage of a pile cap below a column, with a check of your cap, to JGJ 94-2008, 4.2, and GB 50007-2011, 8.5.17.",
        keywords=(
            "pile cap details",
            "detailing",
            "edge distance",
            "pile embedment",
            "anchorage",
            "cover",
            "minimum thickness",
            "承台构造",
            "承台最小厚度",
            "桩嵌入承台",
            "边桩中心距",
            "承台钢筋锚固",
            "保护层",
            "35d",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            Param(
                "pile_shape",
                "Section of the piles.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter or side of the piles.", "m", "d"),
            positive("least_side", "Shorter side of the cap.", "m", "B"),
            positive("height", "Height of the cap.", "mm", "h"),
            positive(
                "edge_distance", "Distance from the centre of the outer piles to the edge of the cap.", "m", "a_e"
            ),
            positive("embedment", "Length of the pile that reaches into the cap.", "mm", "e_p"),
            positive("bar_diameter", "Diameter of the bottom bars.", "mm", "d_g"),
            positive("bar_spacing", "Spacing of the bottom bars.", "mm", "s_g"),
            positive("bottom_cover", "Concrete below the bottom bars.", "mm", "c_b"),
            positive(
                "side_cover",
                "Concrete between the end of the bars and the side of the cap.",
                "mm",
                "c_s",
                default=50.0,
                default_reason="a common cover in the ground",
            ),
            Param(
                "blinding",
                "Whether the cap stands on a layer of lean concrete.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="the usual way to build",
            ),
            RULES,
        ),
        outputs=(
            Output(
                "least_edge_distance", "Least distance from the centre of the outer piles to the edge.", "m", "a_min"
            ),
            Output("least_embedment", "Least length of the pile in the cap.", "mm", "e_min"),
            Output("least_cover", "Least cover of the bottom bars.", "mm", "c_min"),
            Output(
                "anchorage_needed", "Straight length that the bars need beyond the inner edge of the pile.", "mm", "l_a"
            ),
            Output("straight_length", "Straight length that they have.", "mm", "l_1"),
            Output("bend_length", "Least length of the bend, when the bars are too short.", "mm", "l_2"),
            Output("steel_ratio", "Steel ratio of the bars in one direction.", "percent", "ρ"),
        ),
        formulas=(
            "a_min = max(d, d/2 + 150 mm), B ≥ 500 mm, h ≥ 300 mm",
            "e_min = 50 mm, for piles from 800 mm 100 mm",
            "jgj94: c_min = 50 mm on lean concrete, else 70 mm, and at least e_p",
            "gb50007: c_min = 40 mm on lean concrete, else 70 mm",
            "l_a = 35·d_g, l_1 = a_e + d_s/2 − c_s",
            "round pile: d_s = 0.8·d (jgj94) or 0.886·d (gb50007); square: d_s = d",
            "l_1 < l_a: bend l_2 = 10·d_g and l_1 ≥ 25·d_g",
            "ρ = π·d_g²/(4·s_g·h) ≥ 0.15 %, s_g ≤ 200 mm, d_g ≥ 12 mm (gb50007: 10 mm)",
        ),
        assumptions=(
            "Only caps below single columns. Rafts and wall beams on piles have other limits.",
            "The cover for the environment may have to be larger (C-1416).",
        ),
        limitations=(
            SCOPE,
            "Bars of the piles reach 35 bar diameters into the cap. For uplift piles see C-1411.",
            "Column bars reach 35 bar diameters into the cap, or 20 and a bend (4.2.5).",
            "Caps on one or two piles need tie beams (4.2.6).",
        ),
        sources=(
            jgj94("4.2.1 to 4.2.5", "Size, bars, cover and joints of pile caps."),
            gb50007("8.5.17", "The same rules with a few other values."),
        ),
        related=(
            "mechanical/C-7001",
            "mechanical/C-7008",
            "mechanical/C-1411",
            "mechanical/C-1416",
        ),
        formula=_formula,
    )
)

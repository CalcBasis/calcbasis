"""mechanical/X-3302 — downcomers, weirs and active area of a tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, one_of, own, positive, scope_error

CALC_ID = "mechanical/X-3302"


SEGMENT = own(
    "Segments and strips of a circle",
    "Plane geometry of the column cross section; no empirical constant is used.",
)


def _formula(v, ctx):
    d, two = v["column_diameter"], v["passes"] == "2"
    sides = 2.0 if two else 1.0
    if one_of(CALC_ID, v, "downcomer_share", "weir_ratio") == "weir_ratio":
        angle = 2.0 * math.asin(v["weir_ratio"])
        share = sides * (angle - math.sin(angle)) / (2.0 * math.pi)
    else:
        share = v["downcomer_share"]
        if share >= 0.5:
            raise scope_error(CALC_ID, "the downcomers leave no active area.", "Take a smaller share.")
        angle = bisect(lambda a: a - math.sin(a) - 2.0 * math.pi * share / sides, 0.0, math.pi)
    area, side = math.pi / 4.0 * d**2, d / 2.0 * (1.0 - math.cos(angle / 2.0))
    weir = d * math.sin(angle / 2.0)
    out = {
        "column_area": area,
        "downcomer_area": share * area,
        "downcomer_ratio": share,
        "weir_length": weir,
        "side_width": side,
        "active_area": (1.0 - 2.0 * share) * area,
        "net_area": (1.0 - share) * area,
    }
    if two:
        half = bisect(lambda c: math.asin(c) + c * math.sqrt(1.0 - c * c) - math.pi / 2.0 * share, 0.0, 1.0)
        out["centre_width"] = half * d
        out["centre_weir_length"] = d * math.sqrt(1.0 - half**2)
        out["path_length"] = d / 2.0 * (1.0 - half) - side
    else:
        out["path_length"] = d - 2.0 * side
    if out["path_length"] <= 0.0 or out["active_area"] <= 0.0:
        raise scope_error(CALC_ID, "the downcomers leave no active area.", "Take smaller downcomers.")
    if v["liquid_flow"] is not None:
        out["side_weir_load"] = v["liquid_flow"] / (sides * weir)
        if two:
            out["centre_weir_load"] = v["liquid_flow"] / (2.0 * out["centre_weir_length"])
        limit = v["weir_load_limit"]
        if limit is not None and out["side_weir_load"] > limit * (1.0 + 1e-9):
            ctx.warn("weir_load", "The load of the side weirs is above your limit: take longer weirs or more passes.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray geometry: downcomer area, weir length, active area and weir load",
        version="1.0.0",
        summary=(
            "Weir length, downcomer width, active area and length of the liquid path of a tray with one or two "
            "liquid passes, from the column diameter and the share of the downcomers, with the load of the weir."
        ),
        keywords=(
            "segmental downcomer geometry",
            "weir length from downcomer area",
            "active area of a tray",
            "two pass tray layout",
            "weir loading",
            "downcomer width",
            "net area tray column",
            "弓形降液管面积",
            "堰长",
            "塔板有效面积",
            "双溢流塔板",
            "堰负荷",
            "降液管宽度",
            "液流程数",
        ),
        inputs=(
            positive("column_diameter", "Inner diameter of the column.", "m", "D"),
            inner_fraction(
                "downcomer_share",
                "Area of the downcomers that leave the tray over the area of the column.",
                "f_d",
                required=False,
            ),
            inner_fraction(
                "weir_ratio", "Length of one side weir over the diameter of the column.", "λ", required=False
            ),
            Param(
                "passes",
                "Number of liquid passes. With 2 the trays alternate between side downcomers and one centre downcomer.",
                kind="choice",
                choices=("1", "2"),
                default="1",
                default_reason="usual for small columns and liquid flows",
            ),
            positive("liquid_flow", "Volume flow of the liquid.", "m**3/h", "L", required=False),
            positive(
                "weir_load_limit", "Highest load of the weir that you allow.", "m**3/(m*hour)", "q_a", required=False
            ),
        ),
        outputs=(
            Output("column_area", "Cross section of the column.", "m**2", "A_c"),
            Output("downcomer_area", "Area of the downcomers that leave the tray.", "m**2", "A_d"),
            Output("downcomer_ratio", "This area over that of the column.", "1", "f_u"),
            Output("weir_length", "Length of one side weir.", "m", "l_w"),
            Output("side_width", "Width of one side downcomer.", "m", "w_d"),
            Output("centre_width", "Width of the centre downcomer.", "m", "w_c"),
            Output("centre_weir_length", "Length of one of the two weirs at the centre downcomer.", "m", "l_c"),
            Output("path_length", "Length of the liquid path between the downcomers.", "m", "l_p"),
            Output("active_area", "Area between the downcomers that enter and leave.", "m**2", "A_a"),
            Output("net_area", "Area open to the gas between the trays.", "m**2", "A_n"),
            Output("side_weir_load", "Liquid flow per length of the side weirs.", "m**3/(m*hour)", "q_w"),
            Output(
                "centre_weir_load",
                "Liquid flow per length of the weirs at the centre downcomer.",
                "m**3/(m*hour)",
                "q_c",
            ),
        ),
        formulas=(
            "A_c = π·D²/4",
            "one side segment: f_s = (θ − sin θ)/(2·π), l_w = D·sin(θ/2), w_d = D/2·[1 − cos(θ/2)]",
            "one pass: f_u = f_s; two passes: f_u = 2·f_s",
            "A_d = f_u·A_c, A_n = A_c − A_d, A_a = A_c − 2·A_d",
            (
                "centre downcomer of the same area: f_u = 2/π·[arcsin c + c·(1 − c²)^(1/2)], w_c = c·D, l_c = D·(1 − "
                "c²)^(1/2)"
            ),
            "one pass: l_p = D − 2·w_d; two passes: l_p = D/2 − w_c/2 − w_d",
            "q_w = L/l_w or L/(2·l_w), q_c = L/(2·l_c)",
        ),
        assumptions=(
            "Straight, upright downcomers; those that enter and those that leave have the same area.",
            ("No area is taken off for calming zones, supports and the rim: subtract them for the perforated area."),
        ),
        limitations=(
            "Sloped downcomers have a smaller area at the bottom, which gives more active area.",
            "Backup and residence time in the downcomer are checked with mechanical/S-4003.",
            "Swept-back weirs are longer than shown.",
        ),
        sources=(SEGMENT,),
        related=(
            "mechanical/S-4003",
            "mechanical/S-4001",
            "mechanical/X-3301",
            "mechanical/S-4004",
        ),
        formula=_formula,
    )
)

"""mechanical/M-6001 — length, centre distance and arc of contact of a two-pulley belt drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._drive import GEOMETRY, IS_2494, centre_distance, check_apart, check_order, exactly_one, length, positive, wraps

CALC_ID = "mechanical/M-6001"


def _formula(v, ctx):
    small, large = v["small_diameter"], v["large_diameter"]
    check_order(CALC_ID, small, large)
    crossed = v["arrangement"] == "crossed"
    if exactly_one(CALC_ID, v, "centre_distance", "belt_length") == "centre_distance":
        centre = v["centre_distance"]
        check_apart(CALC_ID, small, large, centre)
    else:
        centre = centre_distance(CALC_ID, small, large, v["belt_length"], crossed)
    wrap_small, wrap_large = wraps(small, large, centre, crossed)
    if wrap_small < math.radians(120.0) * (1.0 - 1e-12):
        ctx.warn(
            "small_wrap",
            f"The arc of contact on the small pulley is only {math.degrees(wrap_small):.4g}°. The correction factors for "
            "V-belts in IS 2494 end at 120°. Move the pulleys apart or add an idler.",
        )
    reach = large + small if crossed else large - small
    return {
        "belt_length_result": length(small, large, centre, crossed),
        "centre_distance_result": centre,
        "wrap_small": math.degrees(wrap_small),
        "wrap_large": math.degrees(wrap_large),
        "free_span": math.sqrt(centre**2 - (reach / 2.0) ** 2),
        "diameter_ratio": large / small,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Belt length, centre distance and arc of contact",
        version="1.0.0",
        summary=(
            "Geometry of a belt around two pulleys, open or crossed: belt length for a centre distance or centre "
            "distance for a belt length, the arcs of contact and the length of the free spans."
        ),
        keywords=(
            "belt length",
            "centre distance",
            "center distance",
            "arc of contact",
            "wrap angle",
            "open belt",
            "crossed belt",
            "pulley",
            "带长",
            "中心距",
            "包角",
            "开口传动",
            "交叉传动",
            "皮带长度",
        ),
        inputs=(
            positive("small_diameter", "Diameter of the small pulley at the belt line (pitch diameter).", "mm", "d"),
            positive("large_diameter", "Diameter of the large pulley at the belt line (pitch diameter).", "mm", "D"),
            positive("centre_distance", "Centre distance. Give this or the belt length.", "mm", "C", required=False),
            positive("belt_length", "Belt length at the belt line (pitch length).", "mm", "L", required=False),
            Param(
                "arrangement",
                "open: both pulleys turn the same way. crossed: the belt crosses over and the pulleys turn "
                "opposite ways.",
                kind="choice",
                choices=("open", "crossed"),
                default="open",
                default_reason="usual arrangement",
            ),
        ),
        outputs=(
            Output("belt_length_result", "Belt length.", "mm", "L"),
            Output("centre_distance_result", "Centre distance.", "mm", "C"),
            Output("wrap_small", "Arc of contact on the small pulley.", "deg", "β_1"),
            Output("wrap_large", "Arc of contact on the large pulley.", "deg", "β_2"),
            Output("free_span", "Length of one free span.", "mm", "l_f"),
            Output("diameter_ratio", "Large over small diameter, the speed ratio without slip.", "1", "i"),
        ),
        formulas=(
            "open: sin γ = (D − d)/(2·C), β_1 = 180° − 2·γ",
            "open: L = 2·C·cos γ + π·(D + d)/2 + γ·(D − d)",
            "crossed: sin γ = (D + d)/(2·C), β_1 = β_2 = 180° + 2·γ",
            "crossed: L = 2·C·cos γ + (π/2 + γ)·(D + d)",
            "l_f = C·cos γ",
        ),
        assumptions=(
            "The belt line is straight between the pulleys and follows the pitch circles.",
            "The length is that of the neutral line of the belt under working tension.",
        ),
        limitations=(
            "Two pulleys only; for more pulleys use mechanical/M-6002.",
            "Room to fit and to tighten the belt has to be added to the centre distance.",
            "The result for a length has to be matched with the standard lengths of the belt maker.",
        ),
        sources=(GEOMETRY, IS_2494),
        related=("mechanical/M-6002", "mechanical/M-6003", "mechanical/M-6103", "mechanical/M-6202"),
        formula=_formula,
    )
)

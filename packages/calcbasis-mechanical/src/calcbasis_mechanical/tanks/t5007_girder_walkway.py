"""mechanical/T-5007 — wind girder as a walkway and its supports (API 650, 5.9.4 and 5.9.5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-5007"


def _formula(v, ctx):
    ratio = v["web_width"] / v["web_thickness"]
    needed = ratio > 16.0 * (1.0 + 1e-9)
    longest = 24.0 * v["flange_width"] / 1000.0
    around = math.pi * v["diameter"]
    count = math.ceil(around / longest - 1e-9) if needed else 0
    result = {
        "supports_needed": 1.0 if needed else 0.0,
        "width_to_thickness": ratio,
        "largest_spacing": longest,
        "fewest_supports": float(count),
        "thickness_without_supports": v["web_width"] / 16.0,
    }
    if count:
        result["support_spacing"] = around / count
    if v["walkway"] == "yes":
        clear = v["web_width"] - v["shell_projection"]
        result["clear_width"] = clear
        result["distance_below_top"] = 1.1
        if clear < 710.0 * (1.0 - 1e-9):
            ctx.warn("walkway_too_narrow", f"A walkway needs 710 mm clear width; here it is {clear:.0f} mm.")
        if v["clear_at_obstacle"] is not None and v["clear_at_obstacle"] < 610.0 * (1.0 - 1e-9):
            ctx.warn("obstacle_too_wide", "Next to a local obstacle at least 610 mm have to stay clear.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 wind girder walkway and supports",
        version="1.0.0",
        summary="Tells whether a wind girder needs supports, how far apart they may be, and whether the girder is wide enough to walk on, by API 650, 5.9.4 and 5.9.5.",
        keywords=(
            "wind girder walkway",
            "stiffening ring supports spacing",
            "wind girder brackets",
            "API 650 5.9.5 supports",
            "抗风圈走道",
            "抗风圈支撑间距",
            "抗风圈托架",
        ),
        inputs=(
            DIAMETER,
            positive("web_width", "Width of the horizontal leg or web of the ring.", "mm", "b_w"),
            positive("web_thickness", "Thickness of this leg or web.", "mm", "t_w"),
            positive("flange_width", "Width of the outer flange that is pressed together.", "mm", "b_f"),
            Param(
                "walkway",
                "Is the ring used as a walkway?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="ring without access",
            ),
            Param(
                "shell_projection",
                "Width lost to the top angle and other parts along the ring.",
                unit="mm",
                symbol="b_0",
                default=0.0,
                default_reason="nothing stands on the ring",
                hard_min=0.0,
            ),
            positive(
                "clear_at_obstacle", "Clear width next to the widest single obstacle.", "mm", "b_c", required=False
            ),
        ),
        outputs=(
            Output("supports_needed", "1 if the ring needs supports, 0 if not.", "1", "i"),
            Output("width_to_thickness", "Width over thickness of the web, limit 16.", "1", "λ_w"),
            Output("largest_spacing", "Largest distance of the supports.", "m", "s_max"),
            Output("fewest_supports", "Smallest number of supports.", "1", "n"),
            Output("support_spacing", "Distance with this number.", "m", "s"),
            Output("thickness_without_supports", "Web thickness that needs no supports.", "mm", "t_0"),
            Output("clear_width", "Clear width of the walkway, at least 710 mm.", "mm", "b_n"),
            Output("distance_below_top", "Place of the walkway below the top of an open tank.", "m", "h_g"),
        ),
        formulas=(
            "λ_w = b_w/t_w, supports needed for λ_w > 16, t_0 = b_w/16",
            "s_max = 24·b_f, n = π·D/s_max rounded up, s = π·D/n",
            "b_n = b_w − b_0 ≥ 710 mm, at an obstacle ≥ 610 mm, h_g = 1100 mm without fixed roof",
        ),
        assumptions=("The supports are equally spaced around the whole tank.",),
        limitations=(
            OTHER_EDITIONS,
            "The supports also have to carry the weight of the ring and the live load on it. This can ask for a smaller distance.",
            "The section modulus of the ring is a separate check, see mechanical/T-5001 and mechanical/T-5002.",
            "The open side and the ends of a walkway need a railing. Local rules on access may ask for more width.",
        ),
        sources=(api650("5.9.4 and 5.9.5", "Rings used as walkways, and supports for rings."),),
        related=("mechanical/T-5001", "mechanical/T-5002", "mechanical/T-5004"),
        formula=_formula,
    )
)

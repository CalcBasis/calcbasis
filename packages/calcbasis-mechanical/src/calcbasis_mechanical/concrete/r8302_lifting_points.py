"""mechanical/R-8302 — Lifting points of a precast slab, wall, beam or column and its moments."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-8302"


def _formula(v, ctx):
    long, load = v["length"], v["load"]
    tilt = v["method"] == "tilted"
    best = (1.0 - math.sqrt(0.5)) * long if tilt else (math.sqrt(2.0) - 1.0) / 2.0 * long
    first = v["overhang"] if v["overhang"] is not None else best
    if first >= long / 2.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: overhang must be below half of the length.",
            hint="It is the distance from the end to the lifting point.",
        )

    def moments(a):
        """Moment over the lifting point and the largest one between the supports."""
        if tilt:
            ground = load * long * (long / 2.0 - a) / (long - a)
            return load * a * a / 2.0, ground * ground / (2.0 * load), ground
        return load * a * a / 2.0, load * (long * long / 8.0 - long * a / 2.0), load * long / 2.0

    top, span, support = moments(first)
    least = moments(best)[0]
    largest = max(top, span)
    lift = load * long - support if tilt else support
    flat = v["sling_angle"]
    result = {
        "largest_moment": largest,
        "point_moment": top,
        "span_moment": span,
        "point_force": lift,
        "best_overhang": best,
        "best_moment": least,
        "excess": 100.0 * (largest / least - 1.0),
        "used_overhang": first,
    }
    if tilt:
        result["ground_force"] = support
    else:
        result["thrust"] = lift / math.tan(math.radians(flat)) if flat < 90.0 else 0.0
    if largest > 1.5 * least:
        ctx.warn(
            "poor_position",
            "The largest moment is more than 1.5 times the one at the best place. Move the lifting points.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lifting points of a precast slab, wall, beam or column and its moments",
        version="1.0.0",
        summary="Moments of a straight member under its own weight, lifted at two points or tilted up with one end on the ground, the best place for the lifting points and the moments there, from statics.",
        keywords=(
            "lifting points",
            "pick-up points",
            "tilt-up",
            "precast",
            "handling moment",
            "吊点位置",
            "起吊弯矩",
            "翻身",
            "预制柱",
            "预制墙板",
        ),
        inputs=(
            Param(
                "method",
                "two_points for a member lifted level at two points or two rows, tilted for one lifting point or row while the other end stays on the ground.",
                kind="choice",
                choices=("two_points", "tilted"),
            ),
            positive("length", "Length of the member.", "m", "l"),
            positive("load", "Weight per metre with the dynamic factor (mechanical/R-8301).", "kN/m", "q"),
            positive(
                "overhang", "Distance from the end to the lifting point. Left out: the best place.", "m", "a", False
            ),
            Param(
                "sling_angle",
                "Angle between the slings and the horizontal, for two points.",
                unit="deg",
                symbol="β",
                default=90.0,
                default_reason="vertical slings or a spreader beam",
                hard_min=45.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("largest_moment", "Largest moment.", "kN*m", "M_m"),
            Output("point_moment", "Moment at the lifting point, tension on the top.", "kN*m", "M_a"),
            Output("span_moment", "Largest moment between the supports, tension on the bottom.", "kN*m", "M_f"),
            Output("point_force", "Upward force at one lifting point.", "kN", "F_v"),
            Output("ground_force", "Force on the ground.", "kN", "F_g"),
            Output("thrust", "Pressure along the member from sloping slings.", "kN", "N_h"),
            Output("best_overhang", "Best distance of the lifting points from the ends.", "m", "a_b"),
            Output("best_moment", "Largest moment at the best place.", "kN*m", "M_b"),
            Output("excess", "How much larger the moment is than at the best place.", "percent", "δ"),
            Output("used_overhang", "Distance that was used.", "m", "a_u"),
        ),
        formulas=(
            "M_a = q·a²/2",
            "Two points: M_f = q·(l²/8 − l·a/2), F_v = q·l/2, a_b = (√2 − 1)/2·l = 0.207·l, M_b = 0.0214·q·l²",
            "Tilted: F_g = q·l·(l/2 − a)/(l − a), M_f = F_g²/(2·q), F_v = q·l − F_g",
            "Tilted: a_b = (1 − 1/√2)·l = 0.293·l, M_b = 0.0429·q·l²",
            "N_h = F_v/tan β",
        ),
        assumptions=(
            "The weight is even along the member, and the member is lifted slowly.",
            "The tilted member is still almost level. Its moments become smaller as it rises.",
            "At the best place the moment at the lifting point equals the one in the span.",
        ),
        limitations=(
            "The best place fits members with the same strength on both faces. A member with more steel on one face, or with an opening, has another best place.",
            "A wide panel also bends across, between the lifting points of one row. Check that direction in the same way.",
            "The slings pull at the top face, which adds a small moment that is not counted.",
            "A slender beam can tip sideways while it hangs (mechanical/G-9308 for steel).",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-8301",
            "mechanical/R-8303",
            "mechanical/C-6809",
            "mechanical/C-4509",
        ),
        formula=_formula,
    )
)

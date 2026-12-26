"""mechanical/Y-2106 — effective cutting diameter of a ball nose cutter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, scope_error, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-2106"


def _formula(v, ctx):
    d, depth, tilt = v["diameter"], v["depth_of_cut"], math.radians(v["tilt_angle"])
    if depth > d / 2.0:
        raise scope_error(
            CALC_ID, "the depth is more than the radius of the ball.", "The shank then cuts at full diameter."
        )
    theta = 2.0 * math.asin(math.sqrt(depth / d))
    ratio = 1.0 if tilt + theta >= math.pi / 2.0 else math.sin(tilt + theta)
    out = {"effective_diameter": d * ratio, "contact_angle": math.degrees(theta), "diameter_ratio": ratio}
    if v["tilt_angle"] == 0.0:
        ctx.warn(
            "tip_in_cut",
            "The tip of the ball stands in the cut, where the cutting speed is zero; tilt the axis if you can.",
        )
    if v["cutting_speed"] is not None:
        n = spindle_speed(v["cutting_speed"], d * ratio)
        limit = v["highest_speed"]
        if limit is not None and n > limit * (1.0 + 1e-12):
            ctx.warn(
                "speed_limited", "The machine cannot turn that fast; the cutting speed stays below the wanted one."
            )
            n = limit
        out |= {"spindle_speed": n, "cutting_speed": surface_speed(n, d * ratio)}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective cutting diameter of a ball nose cutter",
        version="1.0.0",
        summary="Diameter at which a ball nose cutter really cuts at a small depth, with or without a tilted axis, the spindle speed for a wanted cutting speed there, and the speed that is lost when the nominal diameter is used.",
        keywords=(
            "ball nose effective diameter",
            "ball end mill cutting speed",
            "effective cutting speed",
            "tilted ball nose",
            "球头刀有效直径",
            "球头铣刀线速度",
            "有效切削速度",
            "倾斜加工",
        ),
        inputs=(
            Param(
                "diameter",
                "Nominal diameter of the ball.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_of_cut",
                "Depth of cut, measured square to the surface; at most half the diameter.",
                unit="mm",
                symbol="a_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tilt_angle",
                "Angle between the tool axis and the normal of the surface, tilted so that the tip leaves the cut.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="axis square to the surface",
                hard_max=90.0,
                hard_min=0.0,
            ),
            Param(
                "cutting_speed",
                "Wanted cutting speed at the effective diameter.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_speed",
                "Highest spindle speed of the machine.",
                unit="rpm",
                symbol="n_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_diameter", "Largest diameter in the cut.", "mm", "D_e"),
            Output("contact_angle", "Angle from the lowest point of the ball to the upper end of the cut.", "deg", "θ"),
            Output(
                "diameter_ratio",
                "Effective over nominal diameter; also the share of the cutting speed that is left if the spindle is set for the nominal diameter.",
                "1",
                "r_D",
            ),
            Output("spindle_speed", "Spindle speed for the wanted cutting speed.", "rpm", "n"),
            Output("cutting_speed", "Cutting speed reached at the effective diameter.", "m/min", "v_e"),
        ),
        formulas=(
            "θ = arccos(1 − 2·a_p/D)",
            "D_e = D·sin(β + θ), or D if β + θ ≥ 90°",
            "D_e = 2·√(a_p·(D − a_p)) for β = 0",
            "n = min(1000·v_c/(π·D_e); n_max)",
        ),
        assumptions=("The surface is flat over the size of the cut.",),
        limitations=(
            "The mean diameter over the cut is smaller than the effective one given, which is the largest.",
            "On a strongly curved surface the contact angle differs.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/Y-1001",
            "mechanical/Y-2107",
        ),
        formula=_formula,
    )
)

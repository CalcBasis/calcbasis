"""mechanical/K-7106 — storm lashings of a rail crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7106"


def _formula(v, ctx):
    weight = v["mass"] * GRAVITY
    wind, span = v["wind_force"], v["support_distance"]
    slope = math.radians(v["rope_angle"])
    safe = v["safety"]
    tip = wind * v["wind_height"]
    hold = weight * v["center_distance"]
    lever = span * math.sin(slope) + v["rope_height"] * math.cos(slope)
    if lever <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a level rope fixed at the height of the rail has no lever arm against tipping.",
            hint="Give rope_height, or a rope_angle above zero.",
        )
    for_tip = max(0.0, (safe * tip - hold) / lever)
    grip = v["friction"]
    for_slide = max(0.0, (safe * wind - grip * weight) / (math.cos(slope) + grip * math.sin(slope)))
    need = max(for_tip, for_slide)
    each = need / v["ropes"]
    result = {
        "tipping_moment": tip,
        "holding_moment": hold,
        "force_tipping": for_tip,
        "force_sliding": for_slide,
        "rope_force": each,
        "anchor_uplift": each * math.sin(slope),
        "anchor_pull": each * math.cos(slope),
        "lee_load": weight + need * math.sin(slope) - (hold + need * lever - safe * tip) / span,
        "tipping_safety": hold / tip,
        "sliding_safety": grip * weight / wind,
    }
    if v["breaking_force"] is not None:
        if each > 0.0:
            result["rope_safety"] = v["breaking_force"] / each
    if need <= 0.0:
        ctx.warn("no_lashing_needed", "Weight and friction alone hold the crane with this safety.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storm lashing of a crane: rope and anchor forces",
        version="1.0.1",
        summary="Force that sloping ropes or rods need so that a parked crane neither tips nor slides in a storm, with the uplift and pull on the ground anchors.",
        keywords=(
            "crane storm tie down",
            "crane lashing force hurricane",
            "storm anchor uplift crane",
            "gantry crane tie down rope",
            "起重机 防风 拉索 系固",
            "防风拉索 拉力 角度",
            "台风 门机 锚定 拉索",
        ),
        inputs=(
            positive("mass", "Mass of the parked crane, without load.", "t", "m"),
            positive("center_distance", "Its center from the tipping edge on the sheltered side.", "m", "x_S"),
            positive("support_distance", "Distance between the supports in the direction of the wind.", "m", "B"),
            positive("wind_force", "Storm wind force on the crane.", "kN", "W"),
            positive("wind_height", "Height of this force above the rail.", "m", "h_W"),
            Param(
                "rope_angle",
                "Angle of the ropes above the ground.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=90.0,
            ),
            optional_zero(
                "rope_height",
                "Height where the ropes are fixed to the crane, above the rail.",
                "m",
                "h_a",
                "at the rail",
            ),
            Param("ropes", "Ropes on the windward side that share the force.", symbol="n", hard_min=1.0, hard_max=50.0),
            Param(
                "friction",
                "Friction between braked wheels or clamps and the rail, as a share of the weight.",
                symbol="μ",
                default=0.0,
                default_reason="none, on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param("safety", "Safety factor on the wind, from your code.", symbol="ν", hard_min=1.0, hard_max=5.0),
            positive("breaking_force", "Breaking force of one rope or rod.", "kN", "F_B", required=False),
        ),
        outputs=(
            Output("tipping_moment", "Tipping moment of the wind.", "kN*m", "M_W"),
            Output("holding_moment", "Holding moment of the weight.", "kN*m", "M_G"),
            Output("force_tipping", "Force of all ropes against tipping.", "kN", "F_K"),
            Output("force_sliding", "Force of all ropes against sliding.", "kN", "F_S"),
            Output("rope_force", "Force of one rope.", "kN", "F"),
            Output("anchor_uplift", "Uplift on its anchor.", "kN", "F_V"),
            Output("anchor_pull", "Horizontal pull on its anchor.", "kN", "F_H"),
            Output("lee_load", "Load on the sheltered supports at ν times the wind.", "kN", "R"),
            Output("tipping_safety", "Safety against tipping without ropes.", "1", "ν_K"),
            Output("sliding_safety", "Safety against sliding without ropes.", "1", "ν_S"),
            Output("rope_safety", "Breaking force over rope force.", "1", "ν_B"),
        ),
        formulas=(
            "M_W = W·h_W, M_G = m·g·x_S",
            "F_K = (ν·M_W − M_G)/(B·sin β + h_a·cos β), not below zero",
            "F_S = (ν·W − μ·m·g)/(cos β + μ·sin β), not below zero",
            "F = max(F_K, F_S)/n, F_V = F·sin β, F_H = F·cos β",
            "R = m·g + n·F_V − (M_G + n·F·(B·sin β + h_a·cos β) − ν·M_W)/B, ν_K = M_G/M_W, ν_S = μ·m·g/W",
        ),
        assumptions=(
            "The ropes are fixed to the windward supports and run outward and down to the ground, in the direction of the wind.",
            "All ropes of one side pull evenly. This needs turnbuckles or the same length and slack.",
        ),
        limitations=(
            "Wind can come from any side, so both sides and both directions need ropes.",
            "Slack ropes let the crane move first, and the jerk then gives a much larger force.",
            "Anchors, lugs and the crane at the fixing points need their own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7101", "mechanical/K-7002", "mechanical/K-7001", "mechanical/K-1402"),
        formula=_formula,
    )
)

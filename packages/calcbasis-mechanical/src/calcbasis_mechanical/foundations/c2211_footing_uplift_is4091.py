"""mechanical/C-2211 — Uplift of a footing by the cone of earth (IS 4091)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import WATER, WATER_DEPTH
from ._gb import is4091, not_negative, positive

CALC_ID = "mechanical/C-2211"
SCOPE = "Follows IS 4091:1979 for towers and poles. A newer edition may differ."
ANGLES = {"cohesive": 30.0, "non_cohesive": 20.0}


def _frustum(b, length, height, slope):
    """Volume above a rectangle b by length whose sides open by slope for each unit of height."""
    return height * (b * length + (b + length) * height * slope + 4.0 / 3.0 * (height * slope) ** 2)


def _formula(v, ctx):
    b, length, depth, gamma = v["width"], v["length"], v["depth"], v["unit_weight"]
    angle = v["cone_angle"] if v["cone_angle"] is not None else ANGLES[v["soil"]]
    if angle > ANGLES[v["soil"]] + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the standard allows no more than {ANGLES[v['soil']]:.0f}° for this soil.",
            hint="Leave cone_angle out, or give a smaller angle.",
        )
    slope = math.tan(math.radians(angle))
    volume = _frustum(b, length, depth, slope)
    if v["concrete_volume"] >= volume:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the footing is larger than the body of earth above its base.",
            hint="concrete_volume is the part of the footing below the ground.",
        )
    water = v["water_depth"]
    wet = 0.0
    if water is not None and water < depth:
        if gamma <= WATER:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: soil below water must weigh more than water.",
                hint="unit_weight is the total unit weight.",
            )
        wet = _frustum(b, length, depth - water, slope)
    soil = gamma * (volume - v["concrete_volume"]) - WATER * wet
    safety = 1.0 if v["undercut"] == "yes" else 1.5
    if soil <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: buoyancy takes away the whole weight of the earth.",
            hint="Check concrete_volume, the unit weight and the water table.",
        )
    capacity = (v["footing_weight"] + soil) / safety
    use = 100.0 * v["uplift"] / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "uplift_too_high",
            "The uplift is above what the footing and the earth on it can hold. Go deeper or make the pad wider.",
        )
    return {
        "allowable_uplift": capacity,
        "utilization": use,
        "soil_weight": soil,
        "earth_volume": volume,
        "safety_factor": safety,
        "used_angle": angle,
        "top_width": b + 2.0 * depth * slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Uplift of a footing by the cone of earth (IS 4091)",
        version="1.0.0",
        summary="Uplift that a pad footing can resist by its weight and the earth on it inside planes at 20° or 30°, for towers and poles, to IS 4091:1979.",
        keywords=(
            "wind pull tower footing out of the ground",
            "pull out of the ground",
            "footing uplift",
            "earth cone method",
            "transmission tower foundation",
            "undercut footing",
            "frustum of earth",
            "IS 4091",
            "IS 11233",
            "基础抗拔",
            "土锥法",
            "输电塔基础上拔",
            "掏挖基础",
            "印度规范抗拔",
        ),
        inputs=(
            positive("uplift", "Uplift on the footing.", "kN", "T"),
            positive("width", "Width of the pad at its base.", "m", "B"),
            positive("length", "Length of the pad at its base.", "m", "L"),
            positive("depth", "Depth of the base below the ground.", "m", "D"),
            positive("footing_weight", "Weight of the footing in air.", "kN", "W_f"),
            not_negative("concrete_volume", "Volume of the footing below the ground.", "m**3", "V_c"),
            positive("unit_weight", "Total unit weight of the earth.", "kN/m**3", "γ"),
            Param(
                "soil",
                "cohesive: average firm clay, 30°. non_cohesive: sand and gravel, 20°.",
                kind="choice",
                choices=("cohesive", "non_cohesive"),
            ),
            Param(
                "undercut",
                "yes: the pad is cast against undisturbed soil below an undercut, so that the soil shears upward.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="the larger safety factor",
            ),
            Param(
                "cone_angle",
                "Angle of the side planes to the vertical, if less than the angle of the standard is wanted.",
                unit="deg",
                symbol="θ_u",
                required=False,
                hard_min=0.0,
                hard_max=30.0,
            ),
            WATER_DEPTH,
        ),
        outputs=(
            Output("allowable_uplift", "Uplift that the footing can take.", "kN", "T_a"),
            Output("utilization", "Uplift over this value.", "percent", "η"),
            Output(
                "soil_weight",
                "Weight of the earth, less the buoyancy of earth and footing below the water table.",
                "kN",
                "W_s",
            ),
            Output("earth_volume", "Volume of the frustum with the footing in it.", "m**3", "V_e"),
            Output("safety_factor", "Safety factor of the standard.", "1", "F_S"),
            Output("used_angle", "Angle of the side planes to the vertical.", "deg", "θ"),
            Output("top_width", "Width of the earth body at the ground.", "m", "B_t"),
        ),
        formulas=(
            "T_a = (W_f + W_s)/F_S, η = T/T_a",
            "F_S = 1.5, with an undercut 1.0",
            "V_e = D·(B·L + (B + L)·D·t + 4/3·(D·t)²), t = tan θ",
            "W_s = γ·(V_e − V_c) − γ_w·V_e(D − D_w)",
            "θ = 30° cohesive, 20° non-cohesive",
        ),
        assumptions=(
            "The earth above the base moves up with the pad between flat side planes.",
            "The backfill is as heavy as the unit weight given.",
        ),
        limitations=(
            SCOPE,
            "The standard writes 30° as an upper bound; loose backfill needs a smaller angle.",
            "Overturning together with uplift needs the check of 5.1.5.",
            "Cones of footings close together overlap; count the shared earth once.",
            "GB 50135 uses another angle and critical depths, see mechanical/C-2407.",
        ),
        sources=(
            is4091("5.1.3, 5.1.3.1 to 5.1.3.4", "Angles of the earth body, safety factors and submerged weight."),
        ),
        related=(
            "mechanical/C-2407",
            "mechanical/C-2408",
            "mechanical/C-2412",
            "mechanical/C-2409",
        ),
        formula=_formula,
    )
)

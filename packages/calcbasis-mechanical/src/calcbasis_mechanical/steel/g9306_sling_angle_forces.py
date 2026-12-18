"""mechanical/G-9306 — sling leg tension and the compression it puts into the lifted member."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9306"

STATICS = Source(
    title="Statics of a two-leg bridle sling with the hook above the centre of gravity",
    license_status="public_domain",
    note="Vertical shares by moments about the lifting points; leg tension = vertical share / sin(angle to the "
    "horizontal); the horizontal components of the two legs are equal and compress the lifted member "
    "between the lifting points.",
)


def _formula(v, ctx):
    weight = v["load"] * v["dynamic_factor"]
    a, b = v["distance_a"], v["distance_b"]
    if v.get("hook_height") is not None and v.get("angle_a") is not None:
        raise CalcError(
            "invalid_value",
            "Both hook_height and angle_a are given.",
            hint="Give one of them: the height of the hook above the lifting points, or the angle of leg A.",
        )
    if v.get("hook_height") is not None:
        height = v["hook_height"]
    elif v.get("angle_a") is not None:
        height = a * math.tan(math.radians(v["angle_a"]))
    else:
        raise CalcError(
            "missing_input",
            "Neither hook_height nor angle_a is given.",
            hint="Give the height of the hook above the lifting points, or the angle of leg A to the horizontal.",
        )
    share_a = weight * b / (a + b)
    share_b = weight * a / (a + b)
    angle_a = math.degrees(math.atan2(height, a))
    angle_b = math.degrees(math.atan2(height, b))
    tension_a = share_a * math.hypot(a, height) / height
    tension_b = share_b * math.hypot(b, height) / height
    thrust = weight * a * b / ((a + b) * height)
    if min(angle_a, angle_b) < 30.0 - 1e-9:
        ctx.warn(
            "flat_sling_angle",
            f"A leg is at {min(angle_a, angle_b):.1f}° to the horizontal. Below about 30° the leg tension and "
            "the compression in the lifted member rise very quickly; use longer slings or a spreader beam.",
        )
    return {
        "tension_a": tension_a,
        "tension_b": tension_b,
        "max_tension": max(tension_a, tension_b),
        "member_compression": thrust,
        "angle_a_result": angle_a,
        "angle_b": angle_b,
        "included_angle": 180.0 - angle_a - angle_b,
        "tension_factor": max(tension_a, tension_b) / (weight / 2.0),
        "vertical_share_a": share_a,
        "vertical_share_b": share_b,
        "leg_length_a": math.hypot(a, height),
        "leg_length_b": math.hypot(b, height),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sling leg tension and compression in the lifted member",
        version="1.0.0",
        summary=(
            "Forces in a two-leg lift with the hook above the centre of gravity: tension in each sling leg, "
            "the angle of each leg, and the axial compression the inclined legs put into the lifted beam or "
            "spreader between the lifting points. The centre of gravity need not be midway between the "
            "lifting points. Takes the hook height or one leg angle, and a dynamic factor on the weight."
        ),
        keywords=(
            "sling angle",
            "sling leg tension",
            "lifting point force",
            "bridle sling",
            "spreader beam compression",
            "sling angle factor",
            "吊索夹角",
            "吊索拉力",
            "吊点力",
            "吊装",
            "吊梁轴压力",
        ),
        inputs=(
            Param(
                "load",
                "Weight lifted, including rigging below the hook.",
                unit="kN",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance_a",
                "Horizontal distance from the centre of gravity to lifting point A.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance_b",
                "Horizontal distance from the centre of gravity to lifting point B, on the other side.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hook_height",
                "Height of the hook above the line through the lifting points. Give this or angle_a.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "angle_a",
                "Angle of leg A to the horizontal. Give this or hook_height.",
                unit="deg",
                symbol="θ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
                required=False,
            ),
            Param(
                "dynamic_factor",
                "Factor on the weight for dynamic effects during lifting.",
                symbol="φ",
                hard_min=1.0,
                default=1.0,
                default_reason="1.0 gives the static forces; the dynamic allowance depends on the crane, the "
                "lifting speed and the governing standard, so it is left to the user.",
            ),
        ),
        outputs=(
            Output("tension_a", "Tension in sling leg A.", "kN", "T_a"),
            Output("tension_b", "Tension in sling leg B.", "kN", "T_b"),
            Output("max_tension", "Larger of the two leg tensions.", "kN", "T_max"),
            Output(
                "member_compression", "Axial compression in the lifted member between the lifting points.", "kN", "H"
            ),
            Output("angle_a_result", "Angle of leg A to the horizontal.", "deg", "θ_a"),
            Output("angle_b", "Angle of leg B to the horizontal.", "deg", "θ_b"),
            Output("included_angle", "Angle between the two legs at the hook.", "deg", "β"),
            Output("tension_factor", "Largest leg tension divided by half the factored weight.", "1", "k"),
            Output("vertical_share_a", "Vertical force at lifting point A.", "kN", "V_a", intermediate=True),
            Output("vertical_share_b", "Vertical force at lifting point B.", "kN", "V_b", intermediate=True),
            Output("leg_length_a", "Length of leg A from lifting point to hook.", "mm", intermediate=True),
            Output("leg_length_b", "Length of leg B from lifting point to hook.", "mm", intermediate=True),
        ),
        formulas=(
            "V_a = φ·W·b/(a + b)",
            "V_b = φ·W·a/(a + b)",
            "T_a = V_a/sin θ_a",
            "T_b = V_b/sin θ_b",
            "H = φ·W·a·b/((a + b)·h)",
        ),
        assumptions=(
            "The load hangs freely with the hook vertically above its centre of gravity, and the two legs and "
            "the centre of gravity lie in one vertical plane.",
            "tan θ_a = h/a and tan θ_b = h/b.",
            "The lifting points are at the level of the member's axis; if they are above or below it, the "
            "horizontal force also bends the member.",
        ),
        limitations=(
            "Slings of three or more legs, where the share of each leg is statically indeterminate, are not "
            "covered; for the vertical shares of several lifting points use G-9307.",
            "The capacity of the slings, shackles and lifting lugs, and the buckling check of the lifted "
            "member under the compression, are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9307",),
        formula=_formula,
    )
)

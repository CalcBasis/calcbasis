"""mechanical/M-8003 — profile of a disc cam with a translating roller or flat follower."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._cam import (
    ANGLE,
    CONTACT,
    DIRECTION,
    LAW,
    LIFT,
    MOTION,
    OFFSET,
    POSITION,
    path_radius,
    position_of,
    stroke_of,
    translating,
)
from ._drive import positive

CALC_ID = "mechanical/M-8003"


def _formula(v, ctx):
    x = position_of(CALC_ID, v)
    stroke = stroke_of(v)
    s, s1, s2, _ = stroke.at(x)
    turned = v["position_offset"] + v["position"]
    theta = math.radians(turned)
    flat = v["follower"] == "flat"
    if flat:
        if v["roller_diameter"] is not None or v["offset"]:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: a flat follower has no roller, and its offset does not change the cam.",
                hint="Leave out roller_diameter and offset, or choose follower = roller.",
            )
        radius = v["base_diameter"] / 2.0
        point = (s1, radius + s)
        rho = radius + s + s2
        lowest = -stroke.highest(lambda state, _: -(radius + state[0] + state[2]))[0]
        result = {
            "profile_curvature": rho,
            "smallest_curvature": lowest,
            "contact_offset": s1,
            "face_width": 2.0 * stroke.highest(lambda state, _: abs(state[1]))[0],
        }
        if lowest <= 0.0:
            ctx.warn("undercut", "The cam is undercut: its flank would have a point. Use a larger base circle.")
    else:
        if v["roller_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the diameter of the roller is missing.",
                hint="Give roller_diameter, or choose follower = flat.",
            )
        roller, e = v["roller_diameter"] / 2.0, v["offset"]
        prime = v["base_diameter"] / 2.0 + roller
        if abs(e) >= prime:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the follower passes beside the cam.",
                hint=f"The offset has to be less than {prime:g} mm.",
            )
        start = math.sqrt(prime**2 - e**2)

        def radius_at(state, _=0.0):
            return path_radius(*translating(e, start + state[0], state[1], state[2]), 1.0)

        y = start + s
        path, _ = translating(e, y, s1, s2)
        size = math.hypot(*path)
        point = (e + roller * path[1] / size, y - roller * path[0] / size)
        rho = radius_at((s, s1, s2))
        steepest, at = stroke.highest(lambda state, _: abs(state[1] - e) / (start + state[0]))
        # sharpest convex place: largest 1/ρ
        sharp, _ = stroke.highest(lambda state, _: 1.0 / radius_at(state))
        result = {
            "pressure_angle": math.degrees(math.atan2(s1 - e, y)),
            "largest_pressure_angle": math.degrees(math.atan(steepest)),
            "largest_angle_position": at * v["cam_angle"],
            "pitch_x": e * math.cos(theta) + y * math.sin(theta),
            "pitch_y": y * math.cos(theta) - e * math.sin(theta),
        }
        if math.isfinite(rho):
            result["profile_curvature"] = rho - roller
        if sharp > 0.0:
            result["smallest_curvature"] = 1.0 / sharp - roller
            if 1.0 / sharp <= roller * (1.0 + 1e-9):
                ctx.warn("undercut", "The roller is too large for the sharpest place, so the cam is undercut there.")
        if result["largest_pressure_angle"] > 30.0:
            ctx.warn(
                "steep_cam",
                f"The pressure angle reaches {result['largest_pressure_angle']:.3g}°. Above about 30° a sliding follower can jam.",
            )
    result.update(
        displacement=s,
        profile_x=point[0] * math.cos(theta) + point[1] * math.sin(theta),
        profile_y=point[1] * math.cos(theta) - point[0] * math.sin(theta),
        profile_radius=math.hypot(*point),
        profile_angle=turned + math.degrees(math.atan2(point[0], point[1])),
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Disc cam profile, translating follower",
        version="1.0.0",
        summary=(
            "Points of a disc cam for a translating follower with roller or flat face, with pressure angle, radius of curvature and "
            "a check for undercutting."
        ),
        keywords=(
            "cam profile",
            "plate cam",
            "disc cam",
            "roller follower",
            "flat-faced follower",
            "cam coordinates",
            "凸轮廓线",
            "盘形凸轮",
            "滚子从动件",
            "平底从动件",
            "凸轮轮廓坐标",
        ),
        inputs=(
            Param(
                "follower",
                "roller: follower with a roller. flat: flat face square to the motion.",
                kind="choice",
                choices=("roller", "flat"),
                default="roller",
                default_reason="most common",
            ),
            LAW,
            LIFT,
            ANGLE,
            DIRECTION,
            POSITION,
            positive(
                "base_diameter", "Diameter of the base circle, the smallest circle on the cam itself.", "mm", "D_b"
            ),
            positive("roller_diameter", "Diameter of the roller.", "mm", "D_r", required=False),
            OFFSET,
            Param(
                "position_offset",
                "Cam angle at which this stroke starts, for a cam with several strokes.",
                unit="deg",
                symbol="φ_0",
                default=0.0,
                default_reason="stroke starts at zero",
                hard_min=-360.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("displacement", "Lift at this position.", "mm", "s"),
            Output("profile_x", "Point on the cam, across the follower at the start.", "mm", "x_c"),
            Output("profile_y", "Point on the cam, along the follower at the start.", "mm", "y_c"),
            Output("profile_radius", "Distance of this point from the cam centre.", "mm", "r_c"),
            Output("profile_angle", "Angle of this point from the y axis, against the rotation.", "deg", "ψ_c"),
            Output("pitch_x", "Centre of the roller, across.", "mm", "x_p"),
            Output("pitch_y", "Centre of the roller, along.", "mm", "y_p"),
            Output("pressure_angle", "Pressure angle; negative if it leans to the other side.", "deg", "α"),
            Output("largest_pressure_angle", "Largest pressure angle in the stroke.", "deg", "α_max"),
            Output("largest_angle_position", "Cam angle at which it occurs.", "deg", "φ_α"),
            Output("profile_curvature", "Radius of curvature of the cam here; negative if hollow.", "mm", "ρ_c"),
            Output("smallest_curvature", "Smallest convex radius of the cam in the stroke.", "mm", "ρ_min"),
            Output("contact_offset", "Contact beside the axis of a flat follower.", "mm", "x_k"),
            Output("face_width", "Smallest diameter of the flat face for this stroke.", "mm", "w"),
        ),
        formulas=(
            "r_p = (D_b + D_r)/2, y = √(r_p² − e²) + s, θ = φ_0 + φ",
            "tan α = (s' − e)/y, L = √(y² + (s' − e)²), with s' = ds/dφ, s'' = d²s/dφ²",
            "ρ = L³/(y·(y − s'') + (s' − e)·(2·s' − e)), ρ_c = ρ − D_r/2",
            "roller: x_1 = e + D_r·(s' − e)/(2·L), y_1 = y − D_r·y/(2·L)",
            "flat face: x_1 = x_k = s', y_1 = D_b/2 + s, ρ_c = D_b/2 + s + s''",
            "flat face: w = 2·max |s'|",
            "x_c = x_1·cos θ + y_1·sin θ, y_c = y_1·cos θ − x_1·sin θ",
            "x_p = e·cos θ + y·sin θ, y_p = y·cos θ − e·sin θ",
            "r_c = √(x_1² + y_1²), ψ_c = θ + arctan(x_1/y_1)",
        ),
        assumptions=(
            "The cam turns counterclockwise and is drawn at the start of its rotation; the follower points along y.",
            "For the other sense of rotation mirror the points at the y axis.",
        ),
        limitations=(
            "One rise or return per run. Run it for several positions to get the whole profile.",
            "Between the strokes the cam follows circular arcs around its centre.",
        ),
        sources=(MOTION, CONTACT),
        related=("mechanical/M-8001", "mechanical/M-8004", "mechanical/M-8005", "mechanical/M-8006"),
        formula=_formula,
    )
)

"""mechanical/M-8004 — profile of a disc cam with a roller on a swinging arm."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._cam import ANGLE, CONTACT, DIRECTION, LAW, MOTION, POSITION, path_radius, position_of, stroke_of
from ._drive import positive

CALC_ID = "mechanical/M-8004"


def _formula(v, ctx):
    x = position_of(CALC_ID, v)
    arm, centre, roller = v["arm_length"], v["centre_distance"], v["roller_diameter"] / 2.0
    prime = v["base_diameter"] / 2.0 + roller
    if not abs(centre - arm) < prime < centre + arm:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the roller cannot reach the base circle with this arm.",
            hint=f"(D_b + D_r)/2 has to lie between {abs(centre - arm):g} and {centre + arm:g} mm.",
        )
    start = math.acos((arm**2 + centre**2 - prime**2) / (2.0 * arm * centre))
    if start + math.radians(v["swing_angle"]) >= math.pi:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the arm would swing past the line through pivot and cam centre.",
            hint=f"swing_angle has to stay below {180.0 - math.degrees(start):.4g}°.",
        )
    turn = 1.0 if v["rotation"] == "away" else -1.0
    stroke = stroke_of(v, "swing_angle")
    unit = math.pi / 180.0

    def contact(state):
        """Roller centre, path of it around the held cam and its change, pressure angle, radius of curvature."""
        swing, w1, w2 = start + state[0] * unit, state[1] * unit, state[2] * unit
        s, c = math.sin(swing), math.cos(swing)
        place = (centre - arm * c, arm * s)
        moved = (arm * w1 * s, arm * w1 * c)
        path = (moved[0] + turn * place[1], moved[1] - turn * place[0])
        gain = (arm * (w2 * s + w1**2 * c), arm * (w2 * c - w1**2 * s))
        bend = (
            gain[0] + 2.0 * turn * moved[1] - place[0],
            gain[1] - 2.0 * turn * moved[0] - place[1],
        )
        size = math.hypot(*path)
        # along the arm the path has to be free of force: angle between contact normal and motion of the roller
        along = (path[0] * -c + path[1] * s) / size
        alpha = math.degrees(math.acos(min(abs(along), 1.0)))
        return place, (path[0] / size, path[1] / size), alpha, path_radius(path, bend, turn)

    state = stroke.at(x)
    place, tangent, alpha, rho = contact(state)
    point = (place[0] + roller * turn * tangent[1], place[1] - roller * turn * tangent[0])
    turned = v["position_offset"] + v["position"]
    theta = turn * math.radians(turned)

    def held(p):
        return p[0] * math.cos(theta) + p[1] * math.sin(theta), p[1] * math.cos(theta) - p[0] * math.sin(theta)

    steepest, at = stroke.highest(lambda state, _: contact(state)[2])
    sharp, _ = stroke.highest(lambda state, _: 1.0 / contact(state)[3])
    x_c, y_c = held(point)
    x_p, y_p = held(place)
    result = {
        "arm_angle": math.degrees(start) + state[0],
        "start_angle": math.degrees(start),
        "displacement": state[0],
        "profile_x": x_c,
        "profile_y": y_c,
        "profile_radius": math.hypot(*point),
        "pitch_x": x_p,
        "pitch_y": y_p,
        "pressure_angle": alpha,
        "largest_pressure_angle": steepest,
        "largest_angle_position": at * v["cam_angle"],
    }
    if math.isfinite(rho):
        result["profile_curvature"] = rho - roller
    if sharp > 0.0:
        result["smallest_curvature"] = 1.0 / sharp - roller
        if 1.0 / sharp <= roller * (1.0 + 1e-9):
            ctx.warn("undercut", "The roller is too large for the sharpest place, so the cam is undercut there.")
    if steepest > 45.0:
        ctx.warn(
            "steep_cam",
            f"The pressure angle reaches {steepest:.3g}°. Above about 45° the forces on the pivot grow fast.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Disc cam profile, swinging roller arm",
        version="1.0.0",
        summary=(
            "Points of a disc cam for a roller on a swinging arm, with pressure angle, radius of curvature and a check for "
            "undercutting."
        ),
        keywords=(
            "oscillating follower",
            "swinging follower cam",
            "rocker arm cam",
            "roller lever",
            "摆动从动件",
            "摆杆凸轮",
            "摆动滚子从动件",
        ),
        inputs=(
            LAW,
            positive("swing_angle", "Swing of the arm in this stroke.", "deg", "ψ_h", hard_max=180.0),
            ANGLE,
            DIRECTION,
            POSITION,
            positive(
                "base_diameter", "Diameter of the base circle, the smallest circle on the cam itself.", "mm", "D_b"
            ),
            positive("roller_diameter", "Diameter of the roller.", "mm", "D_r"),
            positive("arm_length", "Length of the arm from its pivot to the roller centre.", "mm", "l"),
            positive("centre_distance", "Distance from the pivot to the cam centre.", "mm", "a"),
            Param(
                "rotation",
                "Direction in which the cam surface under the roller runs. away: from the pivot. toward: to the pivot.",
                kind="choice",
                choices=("away", "toward"),
                default="away",
                default_reason="the arm is pulled, not pushed",
            ),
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
            Output("displacement", "Swing from the lowest position.", "deg", "ψ_s"),
            Output("arm_angle", "Angle between arm and line from pivot to cam centre.", "deg", "ψ"),
            Output("start_angle", "The same angle on the base circle.", "deg", "ψ_0"),
            Output("profile_x", "Point on the cam, along the line to the pivot at the start.", "mm", "x_c"),
            Output("profile_y", "Point on the cam, square to it on the side of the roller.", "mm", "y_c"),
            Output("profile_radius", "Distance of this point from the cam centre.", "mm", "r_c"),
            Output("pitch_x", "Centre of the roller, along.", "mm", "x_p"),
            Output("pitch_y", "Centre of the roller, across.", "mm", "y_p"),
            Output("pressure_angle", "Pressure angle, without sign.", "deg", "α"),
            Output("largest_pressure_angle", "Largest pressure angle in the stroke.", "deg", "α_max"),
            Output("largest_angle_position", "Cam angle at which it occurs.", "deg", "φ_α"),
            Output("profile_curvature", "Radius of curvature of the cam here; negative if hollow.", "mm", "ρ_c"),
            Output("smallest_curvature", "Smallest convex radius of the cam in the stroke.", "mm", "ρ_min"),
        ),
        formulas=(
            "cos ψ_0 = (l² + a² − r_p²)/(2·a·l), r_p = (D_b + D_r)/2, ψ = ψ_0 + ψ_s(φ)",
            "x_1 = a − l·cos ψ, y_1 = l·sin ψ, with ψ' = dψ/dφ and ψ'' = d²ψ/dφ²",
            "k = 1 for away, k = −1 for toward",
            "t_x = l·ψ'·sin ψ + k·y_1, t_y = l·ψ'·cos ψ − k·x_1, L = √(t_x² + t_y²)",
            "cos α = |t_y·sin ψ − t_x·cos ψ|/L",
            "b_x = l·(ψ''·sin ψ + ψ'²·cos ψ) + 2·k·l·ψ'·cos ψ − x_1",
            "b_y = l·(ψ''·cos ψ − ψ'²·sin ψ) − 2·k·l·ψ'·sin ψ − y_1",
            "ρ_c = k·L³/(t_y·b_x − t_x·b_y) − D_r/2",
            "x_2 = x_1 + k·D_r·t_y/(2·L), y_2 = y_1 − k·D_r·t_x/(2·L), θ = k·(φ_0 + φ)",
            "x_c = x_2·cos θ + y_2·sin θ, y_c = y_2·cos θ − x_2·sin θ",
            "x_p = x_1·cos θ + y_1·sin θ, y_p = y_1·cos θ − x_1·sin θ",
        ),
        assumptions=("The x axis points from the cam centre to the pivot at the start of the rotation.",),
        limitations=("One swing per run. Run it for several positions to get the whole profile.",),
        sources=(MOTION, CONTACT),
        related=("mechanical/M-8001", "mechanical/M-8003", "mechanical/M-8007"),
        formula=_formula,
    )
)

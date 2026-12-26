"""mechanical/Z-4401 — discharge trajectory from the head pulley of a belt conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SLOPE, THROW, G, belt_code

CALC_ID = "mechanical/Z-4401"


def _flight(speed, radius, slope, drop):
    """Angle in radians, distance, speed, direction and time for one edge of the stream."""
    ratio = speed**2 / (G * radius)
    angle = math.acos(ratio) if ratio < math.cos(slope) else -slope
    across, down = speed * math.cos(angle), speed * math.sin(angle)
    fall = radius * math.cos(angle) + drop
    end = math.sqrt(down**2 + 2.0 * G * fall)
    # both forms of the root are exact; this one keeps its digits when the belt points down
    time = 2.0 * fall / (down + end) if down >= 0.0 else (end - down) / G
    return angle, radius * math.sin(angle) + across * time, math.hypot(across, end), math.atan2(end, across), time


def _formula(v, ctx):
    radius = (v["pulley_diameter"] / 2.0 + v["belt_thickness"]) / 1000.0
    slope = math.radians(v["slope"])
    angle, distance, speed, direction, time = _flight(v["speed"], radius, slope, v["drop"])
    outer = radius + v["load_depth"] / 1000.0
    top = _flight(v["speed"] * outer / radius, outer, slope, v["drop"])
    return {
        "separation_angle": math.degrees(angle),
        "distance": distance,
        "impact_speed": speed,
        "impact_angle": math.degrees(direction),
        "flight_time": time,
        "upper_separation_angle": math.degrees(top[0]),
        "upper_distance": top[1],
        "upper_impact_speed": top[2],
        "speed_ratio": v["speed"] ** 2 / (G * radius),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Discharge trajectory from the head pulley of a belt conveyor",
        version="1.0.0",
        summary="Where the material leaves the head pulley, and the horizontal distance, speed and direction of the lower and upper edge of the stream at a depth below the pulley.",
        keywords=(
            "discharge trajectory",
            "head pulley",
            "angle of separation",
            "material throw",
            "chute design",
            "卸料轨迹",
            "抛料轨迹",
            "头部滚筒",
            "脱离角",
            "落料点",
            "溜槽设计",
        ),
        inputs=(
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pulley_diameter",
                "Diameter of the head pulley with its lagging.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_thickness",
                "Thickness of the belt.",
                unit="mm",
                symbol="t",
                required=False,
                default=25.0,
                default_reason="approximate value of the code",
                hard_min=0.0,
            ),
            SLOPE,
            Param(
                "load_depth",
                "Depth of the material on the belt, for the upper edge of the stream.",
                unit="mm",
                symbol="H_1",
                required=False,
                default=0.0,
                default_reason="lower edge only",
                hard_min=0.0,
            ),
            Param("drop", "Depth below the centre of the pulley.", unit="m", symbol="h", hard_min=0.0),
        ),
        outputs=(
            Output(
                "separation_angle",
                "Angle past the top of the pulley where the lower edge leaves; negative before the top.",
                "deg",
                "θ",
            ),
            Output("distance", "Distance of the lower edge in front of the pulley centre at this depth.", "m", "x"),
            Output("impact_speed", "Speed of the lower edge there.", "m/s", "V_h"),
            Output("impact_angle", "Direction there, below the level.", "deg", "γ"),
            Output("flight_time", "Time of flight of the lower edge.", "s", "t_f"),
            Output("upper_separation_angle", "Angle where the upper edge leaves.", "deg", "θ_u"),
            Output("upper_distance", "Distance of the upper edge at this depth.", "m", "x_u"),
            Output("upper_impact_speed", "Speed of the upper edge there.", "m/s", "V_hu"),
            Output(
                "speed_ratio",
                "Square of the speed over g and the radius; at 1 or more the material leaves at once on a level belt.",
                "1",
                "K_c",
            ),
        ),
        formulas=(
            "r = D/2 + t, K_c = V²/(g·r)",
            "θ = arccos K_c if K_c < cos δ, else θ = −δ",
            "x = r·sin θ + V·cos θ·t_f, r·cos θ + h = V·sin θ·t_f + g·t_f²/2",
            "V_h² = V² + 2·g·(r·cos θ + h), cos γ = V·cos θ/V_h",
            "upper edge: r_u = r + H_1, V_u = V·r_u/r",
        ),
        assumptions=(
            "The material does not stick to the belt, and air does not slow it down.",
            "The upper edge turns with the pulley at the same angular speed as the belt.",
        ),
        limitations=(
            "Sticky or wet material leaves later; light and dusty material spreads.",
            "The code lets a rising belt throw at once only if K_c reaches 1. Between cos δ and 1 this page already lets it leave where the belt meets the pulley, since gravity across the belt is only g·cos δ there.",
            "With a slow belt the material slides on the pulley before it leaves, which is not included.",
        ),
        sources=(
            belt_code(
                "Clause 8.13.4 and annex J, equations 68 and 69",
                "Read for the point of separation, the free fall from the tangent and the upper edge. Its table of ordinates serves as a verification case.",
            ),
            THROW,
        ),
        related=(
            "mechanical/Z-2006",
            "mechanical/Z-2001",
            "mechanical/Z-2008",
        ),
        formula=_formula,
    )
)

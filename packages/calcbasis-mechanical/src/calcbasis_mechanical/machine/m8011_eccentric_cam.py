"""mechanical/M-8011 — circular eccentric driving a flat or roller follower."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._cam import SPEED
from ._drive import positive
from ._motion import RPM

CALC_ID = "mechanical/M-8011"

ECCENTRIC = Source(
    title="Kinematics of a circular eccentric",
    license_status="own_derivation",
    note="A flat face stays one disc radius above the centre of the disc, which gives a pure sine motion. With a roller the "
    "distance between the centres of disc and roller is constant, as in a slider crank with that distance as the rod.",
)


def _formula(v, ctx):
    e, radius = v["eccentricity"], v["disc_diameter"] / 2.0
    omega, phi = v["speed"] * RPM, math.radians(v["position"])
    sin, cos = math.sin(phi), math.cos(phi)
    if v["roller_diameter"] is None:
        lift, first, second = e * (1.0 - cos), e * sin, e * cos
        alpha, bottom, top, speed = 0.0, e, -e, e
    else:
        rod = radius + v["roller_diameter"] / 2.0
        if e >= rod:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the shaft lies outside the path of the roller.",
                hint=f"eccentricity has to stay below {rod:g} mm.",
            )
        root = math.sqrt(rod**2 - (e * sin) ** 2)
        lift = root - e * cos - (rod - e)
        first = e * sin - e**2 * sin * cos / root
        second = e * cos - e**2 * (cos**2 - sin**2) / root - (e**2 * sin * cos) ** 2 / root**3
        alpha = math.degrees(math.asin(e * sin / rod))
        bottom, top = e * (1.0 - e / rod), -e * (1.0 + e / rod)
        # largest speed: rod square to the arm would be the slider crank rule of thumb; here it is searched
        speed = _largest(
            lambda a: e * math.sin(a) * (1.0 - e * math.cos(a) / math.sqrt(rod**2 - (e * math.sin(a)) ** 2))
        )
        result_angle = math.degrees(math.asin(e / rod))
    result = {
        "displacement": lift,
        "velocity": first * omega / 1000.0,
        "acceleration": second * omega**2 / 1000.0,
        "lift": 2.0 * e,
        "largest_velocity": speed * omega / 1000.0,
        "bottom_acceleration": bottom * omega**2 / 1000.0,
        "top_acceleration": top * omega**2 / 1000.0,
    }
    if v["roller_diameter"] is not None:
        result["pressure_angle"] = alpha
        result["largest_pressure_angle"] = result_angle
        if result_angle > 30.0:
            ctx.warn(
                "steep_cam",
                f"The pressure angle reaches {result_angle:.3g}°. Above about 30° a sliding follower can jam.",
            )
    if e >= radius:
        ctx.warn(
            "shaft_outside",
            "The eccentricity is larger than the disc radius, so the disc does not surround the shaft centre.",
        )
    if v["follower_force"] is not None:
        result["torque"] = v["follower_force"] * first / 1000.0
    return result


def _largest(value) -> float:
    low, high = 0.0, math.pi
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(100):
        a, b = high - ratio * (high - low), low + ratio * (high - low)
        low, high = (low, b) if value(a) >= value(b) else (a, high)
    return value((low + high) / 2.0)


register(
    Calculation(
        id=CALC_ID,
        name="Eccentric disc as a cam",
        version="1.0.0",
        summary=(
            "Lift, speed, acceleration, pressure angle and torque of a circular eccentric that drives a follower with a flat face or "
            "a roller."
        ),
        keywords=(
            "eccentric cam",
            "eccentric drive",
            "circular cam",
            "偏心轮",
            "偏心轮机构",
            "偏心凸轮",
        ),
        inputs=(
            positive("eccentricity", "Distance from the shaft to the centre of the disc.", "mm", "e"),
            positive("disc_diameter", "Diameter of the disc.", "mm", "D"),
            positive(
                "roller_diameter", "Diameter of the roller. Leave out for a flat face.", "mm", "D_r", required=False
            ),
            Param(
                "position",
                "Angle of the shaft from the lowest position of the follower.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=360.0,
            ),
            SPEED,
            positive("follower_force", "Force along the follower at this position.", "N", "F", required=False),
        ),
        outputs=(
            Output("displacement", "Lift from the lowest position.", "mm", "s"),
            Output("velocity", "Speed of the follower, positive away from the shaft.", "m/s", "v"),
            Output("acceleration", "Acceleration of the follower.", "m/s**2", "a"),
            Output("lift", "Whole lift.", "mm", "h"),
            Output("largest_velocity", "Largest speed.", "m/s", "v_max"),
            Output("bottom_acceleration", "Acceleration at the lowest position.", "m/s**2", "a_u"),
            Output("top_acceleration", "Acceleration at the highest position.", "m/s**2", "a_o"),
            Output("pressure_angle", "Pressure angle at this position; negative on the way back.", "deg", "α"),
            Output("largest_pressure_angle", "Largest pressure angle.", "deg", "α_max"),
            Output("torque", "Torque on the shaft at this position, without friction.", "N*m", "T"),
        ),
        formulas=(
            "flat face: s = e·(1 − cos φ), v = e·ω·sin φ, a = e·ω²·cos φ",
            "roller: L = (D + D_r)/2, w = √(L² − e²·sin² φ), s = w − e·cos φ − (L − e)",
            "v = e·ω·sin φ·(1 − e·cos φ/w)",
            "a = ω²·(e·cos φ − e²·cos(2·φ)/w − e⁴·sin² φ·cos² φ/w³)",
            "h = 2·e, a_u = e·ω²·(1 − e/L), a_o = −e·ω²·(1 + e/L), with e/L = 0 for a flat face",
            "sin α = e·sin φ/L, sin α_max = e/L, T = F·v/ω, ω = π·n/30",
        ),
        assumptions=("The follower points at the shaft centre and stays in contact.",),
        limitations=(
            "Friction between a flat face and the disc adds torque and wears one spot unless the follower turns.",
        ),
        sources=(ECCENTRIC,),
        related=("mechanical/M-8001", "mechanical/M-8008", "mechanical/M-8007"),
        formula=_formula,
    )
)

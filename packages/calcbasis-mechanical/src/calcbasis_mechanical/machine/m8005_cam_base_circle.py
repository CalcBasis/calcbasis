"""mechanical/M-8005 — smallest base circle and best offset for a limited pressure angle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._cam import CONTACT, LAWS, LIFT, MOTION, Stroke
from ._drive import positive

CALC_ID = "mechanical/M-8005"


def _formula(v, ctx):
    roller = v["roller_diameter"] / 2.0
    lift = v["lift"]
    rise = Stroke(v["motion_law"], lift, math.radians(v["cam_angle"]))
    tan_rise = math.tan(math.radians(v["allowable_angle"]))
    back = None
    if v["return_angle"] is not None:
        if v["cam_angle"] + v["return_angle"] > 360.0 * (1.0 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: rise and return together take more than one turn.",
                hint="cam_angle and return_angle have to stay below 360° together.",
            )
        back = Stroke(v["return_law"] or v["motion_law"], lift, math.radians(v["return_angle"]), True)
        tan_back = math.tan(math.radians(v["allowable_return_angle"] or v["allowable_angle"]))
    elif v["return_law"] is not None or v["allowable_return_angle"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the cam angle of the return is missing.",
            hint="Give return_angle, or leave out the other values of the return.",
        )

    # the start height y_0 has to reach the lines a − k·e (rise) and b + q·e (return)
    a, k = rise.highest(lambda state, _: state[1] / tan_rise - state[0])[0], 1.0 / tan_rise
    b, q = -math.inf, 0.0
    if back is not None:
        b, q = back.highest(lambda state, _: -state[1] / tan_back - state[0])[0], 1.0 / tan_back

    def prime(e: float) -> float:
        return math.hypot(max(a - k * e, b + q * e, 0.0), e)

    result = {}
    if v["offset"] is not None:
        offset = v["offset"]
    elif back is None:
        offset = 0.0
    else:
        places = [0.0, (a - b) / (k + q), a * k / (1.0 + k * k), -b * q / (1.0 + q * q), a / k, -b / q]
        offset = min(places, key=lambda e: (prime(e), abs(e)))
        result["centred_base_diameter"] = 2.0 * (prime(0.0) - roller)
    needed = prime(offset)
    base = 2.0 * (needed - roller)
    if base <= 0.0:
        ctx.warn(
            "any_base_circle",
            "The pressure angle allows a base circle smaller than the roller. The shaft and the curvature decide the size.",
        )
        base = 0.0
    used = v["base_diameter"]
    result.update(
        needed_base_diameter=base,
        used_offset=offset,
        needed_pitch_radius=needed,
    )
    if used is not None:
        pitch = used / 2.0 + roller
        if pitch <= abs(offset):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the follower passes beside the base circle.",
                hint="Use a larger base_diameter or a smaller offset.",
            )
        y0 = math.sqrt(pitch**2 - offset**2)
        angle, at = rise.highest(lambda state, _: (state[1] - offset) / (y0 + state[0]))
        result["rise_angle"] = math.degrees(math.atan(angle))
        result["rise_angle_position"] = at * v["cam_angle"]
        steep = result["rise_angle"] > v["allowable_angle"] * (1.0 + 1e-9)
        if back is not None:
            angle, _ = back.highest(lambda state, _: (offset - state[1]) / (y0 + state[0]))
            result["return_pressure_angle"] = math.degrees(math.atan(angle))
            steep = steep or angle > tan_back * (1.0 + 1e-9)
        if steep:
            ctx.warn("angle_too_large", "With this base circle the pressure angle is above the allowable one.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cam base circle for a pressure angle",
        version="1.0.0",
        summary=(
            "Smallest base circle of a disc cam that keeps the pressure angle of a roller follower within its limit, with the best "
            "offset of the follower."
        ),
        keywords=(
            "cam pressure angle",
            "base circle",
            "cam size",
            "follower offset",
            "凸轮压力角",
            "基圆半径",
            "许用压力角",
            "从动件偏距",
        ),
        inputs=(
            Param(
                "motion_law",
                "Law of motion of the rise.",
                kind="choice",
                choices=LAWS,
                default="cycloidal",
                default_reason="no step in the acceleration",
            ),
            LIFT,
            positive("cam_angle", "Cam angle of the rise.", "deg", "β", hard_max=360.0),
            positive(
                "allowable_angle", "Allowable pressure angle in the rise; often 30°.", "deg", "α_zul", hard_max=80.0
            ),
            positive("roller_diameter", "Diameter of the roller.", "mm", "D_r"),
            Param(
                "return_law",
                "Law of motion of the return. Leave out to use the same one.",
                kind="choice",
                choices=LAWS,
                required=False,
            ),
            positive("return_angle", "Cam angle of the return.", "deg", "β_2", required=False, hard_max=360.0),
            positive(
                "allowable_return_angle",
                "Allowable pressure angle in the return. Leave out to use the same one.",
                "deg",
                "α_2zul",
                required=False,
                hard_max=80.0,
            ),
            Param(
                "offset",
                "Distance of the line of motion from the cam centre, positive on the side that lowers the angle in the rise. "
                "Leave out: with a return the best one is found, without it is zero.",
                unit="mm",
                symbol="e",
                required=False,
            ),
            positive("base_diameter", "Diameter of a chosen base circle, to check it.", "mm", "D_b", required=False),
        ),
        outputs=(
            Output("needed_base_diameter", "Smallest diameter of the base circle.", "mm", "D_bmin"),
            Output("used_offset", "Offset for it.", "mm", "e"),
            Output("centred_base_diameter", "Smallest base circle without offset.", "mm", "D_b0"),
            Output("needed_pitch_radius", "Smallest distance of the roller centre from the cam centre.", "mm", "r_p"),
            Output("rise_angle", "Largest pressure angle in the rise with the chosen base circle.", "deg", "α_1"),
            Output("rise_angle_position", "Cam angle at which it occurs.", "deg", "φ_α"),
            Output("return_pressure_angle", "Largest pressure angle in the return with it.", "deg", "α_2"),
        ),
        formulas=(
            "rise: tan α = (s' − e)/(y_0 + s), return: tan α = (e − s')/(y_0 + s), s' = ds/dφ",
            "y_0 ≥ max((s' − e)/tan α_zul − s) over the rise",
            "y_0 ≥ max((e − s')/tan α_2zul − s) over the return",
            "r_p = √(y_0² + e²), D_bmin = 2·r_p − D_r",
            "best e: the one with the smallest r_p",
        ),
        assumptions=(
            "The follower moves in a straight line. During the rise the cam pushes, during the return it holds back.",
        ),
        limitations=(
            "The strength of the shaft and the hub and the curvature (mechanical/M-8006) can ask for a larger cam.",
            "Often the return may have a larger angle, since the spring and not the cam drives it.",
        ),
        sources=(CONTACT, MOTION),
        related=("mechanical/M-8003", "mechanical/M-8006", "mechanical/M-8001"),
        formula=_formula,
    )
)

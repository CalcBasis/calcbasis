"""mechanical/Z-9201 — emergency pull cord and stopping distance of a conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CORD, STOPPING

CALC_ID = "mechanical/Z-9201"


def _formula(v, ctx):
    gap, travel = 1000.0 * v["eye_spacing"], v["switch_travel"]
    aside = math.sqrt(travel * (2.0 * gap + travel)) / 2.0
    force = 4.0 * v["trip_tension"] * aside / (gap + travel)
    strain = v["expansion"] * v["temperature_change"]
    speed, slow = v["speed"], v["deceleration"]
    out = {
        "sideways_pull": aside,
        "hand_force": force,
        "thermal_change": 1000.0 * strain * v["cord_length"],
        "travel_used": 1000.0 * strain * v["cord_length"] / travel,
        "stopping_time": v["response_time"] + speed / slow,
        "stopping_distance": speed * v["response_time"] + speed**2 / (2.0 * slow),
    }
    if strain > 0.0:
        out["longest_cord"] = travel / (1000.0 * strain)
    if out["travel_used"] > 1.0 + 1e-9:
        ctx.warn(
            "cord_too_long", "Temperature alone uses up the travel: the switch trips by itself or no longer trips."
        )
    if v["allowed_force"] is not None and force > v["allowed_force"] * (1.0 + 1e-9):
        ctx.warn("force_too_high", "The hand force is above the allowed one.")
    if v["allowed_pull"] is not None and aside > v["allowed_pull"] * (1.0 + 1e-9):
        ctx.warn("pull_too_long", "The cord must be pulled further aside than allowed: set the eyes closer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Emergency pull cord and stopping distance of a conveyor",
        version="1.0.0",
        summary="Sideways pull and hand force that trip a pull cord switch, the cord length at which temperature alone uses up the switch travel, and the distance a conveyor runs before it stands.",
        keywords=(
            "emergency stop",
            "pull cord switch",
            "rope pull switch",
            "stopping distance",
            "actuating force",
            "急停",
            "拉绳开关",
            "拉线开关",
            "停机距离",
            "动作力",
        ),
        inputs=(
            Param(
                "eye_spacing",
                "Distance between two eyes that carry the cord.",
                unit="m",
                symbol="s_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "switch_travel",
                "Travel of the switch from its set position to the trip point.",
                unit="mm",
                symbol="x_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trip_tension",
                "Tension in the cord at the trip point.",
                unit="N",
                symbol="T_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cord_length",
                "Length of cord on one switch.",
                unit="m",
                symbol="L_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_change",
                "Greatest change of temperature against the setting.",
                unit="K",
                symbol="ΔT",
                hard_min=0.0,
            ),
            Param("expansion", "Expansion of the cord less that of the frame.", unit="1/K", symbol="a", hard_min=0.0),
            Param("speed", "Speed of the conveyor.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("response_time", "Time from the trip to the start of braking.", unit="s", symbol="t_r", hard_min=0.0),
            Param(
                "deceleration",
                "Deceleration of the conveyor, for example from mechanical/Z-3104.",
                unit="m/s**2",
                symbol="a_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_force",
                "Greatest allowed hand force.",
                unit="N",
                symbol="F_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_pull",
                "Greatest allowed sideways travel of the cord.",
                unit="mm",
                symbol="y_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("sideways_pull", "Sideways travel of the cord at mid spacing that trips the switch.", "mm", "y"),
            Output("hand_force", "Hand force at the trip point.", "N", "F_h"),
            Output("thermal_change", "Change in length of the cord by temperature.", "mm", "Δl"),
            Output("travel_used", "This change over the switch travel.", "1", "u_T"),
            Output("longest_cord", "Cord length at which temperature uses up the whole travel.", "m", "L_max"),
            Output("stopping_time", "Time until the conveyor stands.", "s", "t_s"),
            Output("stopping_distance", "Distance until it stands.", "m", "s_b"),
        ),
        formulas=(
            "y = √(((s_e + x_s)² − s_e²)/4)",
            "F_h = 4·T_c·y/(s_e + x_s)",
            "L_max = x_s/(a·dT)",
            "s_b = v·t_r + v²/(2·a_b)",
        ),
        assumptions=(
            "The cord is pulled aside midway between two eyes and slides through them without friction.",
            "The cord itself does not stretch, and its far end is fixed.",
        ),
        limitations=(
            "Friction in the eyes and stretch of a long cord add to pull and force: test every switch at its far end.",
            "Safety standards and the maker set the allowed force, pull and cord length. They are not given here.",
        ),
        sources=(
            CORD,
            STOPPING,
        ),
        related=(
            "mechanical/Z-3104",
            "mechanical/Z-3106",
        ),
        formula=_formula,
    )
)

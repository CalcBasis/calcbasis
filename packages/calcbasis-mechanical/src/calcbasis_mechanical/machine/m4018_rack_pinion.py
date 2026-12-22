"""mechanical/M-4018 — geometry and motion of a rack and pinion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._drive import positive
from ._gear import ADDENDUM, HELIX, INVOLUTE, ISO_53, MODULE, PRESSURE, TEETH, gear, shift

CALC_ID = "mechanical/M-4018"


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    tip = g.d + 2.0 * g.m_n * (v["addendum_coefficient"] + g.x)
    pitch_line = g.d / 2.0 * math.sin(g.alpha_t)  # from the base circle to the pitch point
    if tip > g.d_b:
        recess = math.sqrt(tip**2 - g.d_b**2) / 2.0 - pitch_line
    else:
        recess = 0.0
    approach = g.m_n * (v["addendum_coefficient"] - g.x) / math.sin(g.alpha_t)
    if approach > pitch_line * (1.0 + 1e-9):
        ctx.warn(
            "interference",
            "The tip of the rack reaches below the base circle of the pinion: more teeth or a larger profile shift of "
            "the pinion is needed.",
        )
        approach = pitch_line
    contact = (recess + approach) / (math.pi * g.d_b / g.z)
    if contact < 1.0 - 1e-9 and g.beta == 0.0:
        ctx.warn("contact_lost", "Fewer than one pair of teeth is in contact on average; the drive loses contact.")
    centre = g.d / 2.0 + g.x * g.m_n
    result = {
        "travel_per_turn": math.pi * g.d,
        "axis_to_datum_line": centre,
        "reference_diameter": g.d,
        "tip_diameter": tip,
        "transverse_contact_ratio": contact,
    }
    if v["rack_height"] is not None:
        result["mounting_distance"] = centre + v["rack_height"]
    if v["pinion_speed"] is not None:
        result["rack_speed"] = math.pi * g.d * v["pinion_speed"] / 60.0 / 1000.0
    if v["torque"] is not None:
        result["rack_force"] = 2000.0 * v["torque"] / g.d
    if v["travel"] is not None:
        result["pinion_turns"] = v["travel"] / (math.pi * g.d)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rack and pinion geometry, travel and force",
        version="1.0.0",
        summary=(
            "Travel of a rack for one turn of the pinion, mounting distance with profile shift, contact ratio, and rack "
            "speed and force from pinion speed and torque."
        ),
        keywords=(
            "rack and pinion",
            "gear rack",
            "travel per revolution",
            "rack speed",
            "rack force",
            "mounting distance rack",
            "齿条",
            "齿轮齿条",
            "每转行程",
            "齿条速度",
            "安装距离",
        ),
        inputs=(
            MODULE,
            TEETH,
            HELIX,
            PRESSURE,
            shift(of="the pinion"),
            ADDENDUM,
            positive("rack_height", "Height of the rack from its back to the datum line.", "mm", "h_0", required=False),
            positive("pinion_speed", "Speed of the pinion.", "rpm", "n", required=False),
            Param("torque", "Torque on the pinion.", unit="N*m", symbol="T", required=False, hard_min=0.0),
            Param("travel", "Travel wanted.", unit="mm", symbol="s", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("travel_per_turn", "Travel of the rack for one turn of the pinion.", "mm", "s_1"),
            Output("axis_to_datum_line", "Distance from the pinion axis to the datum line of the rack.", "mm", "a"),
            Output("mounting_distance", "Distance from the pinion axis to the back of the rack.", "mm", "a_0"),
            Output("reference_diameter", "Reference diameter of the pinion.", "mm", "d"),
            Output("tip_diameter", "Tip diameter of the pinion.", "mm", "d_a"),
            Output("transverse_contact_ratio", "Transverse contact ratio.", "1", "ε_α"),
            Output("rack_speed", "Speed of the rack.", "m/s", "v"),
            Output("rack_force", "Force that moves the rack, without losses.", "N", "F_t"),
            Output("pinion_turns", "Turns of the pinion for the travel.", "1", "N"),
        ),
        formulas=(
            "d = z·m_n/cos β, s_1 = π·d",
            "a = d/2 + x·m_n, a_0 = a + h_0",
            "g_α = √(d_a² − d_b²)/2 − (d/2)·sin α_t + m_n·(h_a* − x)/sin α_t",
            "ε_α = g_α·z/(π·d_b)",
            "v = π·d·n, F_t = 2·T/d",
        ),
        assumptions=(
            "The rack moves at right angles to the pinion axis; pinion and rack have the same helix angle.",
            "The rack rolls on the reference circle, also with profile shift, so the shift does not change the travel.",
        ),
        limitations=(
            "Backlash, pitch errors and losses are not counted.",
            "Bending and contact strength of the teeth are not checked.",
        ),
        sources=(INVOLUTE, ISO_53),
        related=("mechanical/M-4003", "mechanical/M-4201", "mechanical/M-2001"),
        formula=_formula,
    )
)

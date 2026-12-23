"""mechanical/K-6001 — outrigger loads of a mobile crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-6001"
CORNERS = ((1, 1), (1, -1), (-1, 1), (-1, -1))  # front left, front right, rear left, rear right


def reactions(weight: float, mx: float, my: float, length: float, width: float) -> tuple[list[float], bool]:
    """Loads (kN) of a rigid frame on four equal feet, mx along and my across; True if one foot is lifted.

    An empty list means that the crane tips.
    """
    loads = [weight / 4.0 + i * mx / (2.0 * length) + j * my / (2.0 * width) for i, j in CORNERS]
    low = min(range(4), key=loads.__getitem__)
    if loads[low] >= -1e-9 * weight:
        return [max(load, 0.0) for load in loads], False
    # The lifted foot carries nothing. Its share goes with alternating sign to the others.
    share = -loads[low]
    i0, j0 = CORNERS[low]
    loads = [load + share * i * j * i0 * j0 for load, (i, j) in zip(loads, CORNERS, strict=True)]
    loads[low] = 0.0
    return (loads, True) if min(loads) >= -1e-9 * weight else ([], True)


def _formula(v, ctx):
    length, width = v["base_length"], v["base_width"]
    fixed, turning, load = v["carrier_mass"], v["upper_mass"], v["load_mass"]
    weight = (fixed + turning + load) * GRAVITY
    along = (fixed * v["carrier_offset"] + (turning + load) * v["slew_offset"]) * GRAVITY
    swing = (load * v["load_radius"] - turning * v["upper_radius"]) * GRAVITY

    def at(angle):
        turn = math.radians(angle)
        return reactions(weight, along + swing * math.cos(turn), swing * math.sin(turn), length, width)

    if v["slew_angle"] is not None:
        angles = [v["slew_angle"]]
    else:
        angles = [k * 0.25 for k in range(721)]  # both sides are alike
    best, worst_angle, lifted, chosen = -1.0, 0.0, False, []
    for angle in angles:
        loads, up = at(angle)
        if not loads:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the crane tips over at a slew angle of {angle:.4g}°.",
                hint="Shorten the radius, extend the outriggers or add counterweight.",
            )
        lifted = lifted or up
        if max(loads) > best * (1.0 + 1e-12):
            best, worst_angle, chosen = max(loads), angle, loads
    if lifted:
        ctx.warn("foot_lifts", "One foot lifts off. The other three carry the crane.")
    return {
        "largest_load": best,
        "worst_angle": worst_angle,
        "front_left": chosen[0],
        "front_right": chosen[1],
        "rear_left": chosen[2],
        "rear_right": chosen[3],
        "total_weight": weight,
        "share": 100.0 * best / weight,
        "moment": swing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Outrigger loads of a mobile crane",
        version="1.0.0",
        summary="Load on each of the four outrigger feet of a mobile crane at a slew angle, or the largest foot load over a full turn, also when one foot lifts off.",
        keywords=(
            "outrigger load mobile crane",
            "outrigger reaction force",
            "crane pad load",
            "maximum outrigger force slewing",
            "truck crane support reaction",
            "支腿反力",
            "汽车起重机支腿压力",
            "支腿最大反力",
        ),
        inputs=(
            positive("base_length", "Distance of the feet along the carrier.", "m", "L"),
            positive("base_width", "Distance of the feet across the carrier.", "m", "B"),
            positive("carrier_mass", "Mass that does not turn: carrier and outriggers.", "t", "m_c"),
            Param(
                "carrier_offset",
                "Centre of the carrier mass, forward of the middle of the feet.",
                unit="m",
                symbol="x_c",
                default=0.0,
                default_reason="in the middle",
            ),
            positive("upper_mass", "Mass that turns: upper works, boom and counterweight.", "t", "m_u"),
            Param(
                "upper_radius",
                "Centre of the turning mass, behind the slew axis. Negative if it lies on the side of the load.",
                unit="m",
                symbol="r_u",
            ),
            Param(
                "slew_offset",
                "Slew axis forward of the middle of the feet.",
                unit="m",
                symbol="x_s",
                default=0.0,
                default_reason="in the middle",
            ),
            positive("load_mass", "Load with hook block and lifting gear.", "t", "m_Q"),
            positive("load_radius", "Distance of the load from the slew axis.", "m", "r"),
            Param(
                "slew_angle",
                "Direction of the boom: 0 over the front, 90 over the left side. Empty: worst direction.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-360.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("largest_load", "Largest foot load.", "kN", "R_max"),
            Output("worst_angle", "Slew angle of this load.", "deg", "φ_w"),
            Output("front_left", "Front left foot at this angle.", "kN", "R_1"),
            Output("front_right", "Front right foot at this angle.", "kN", "R_2"),
            Output("rear_left", "Rear left foot at this angle.", "kN", "R_3"),
            Output("rear_right", "Rear right foot at this angle.", "kN", "R_4"),
            Output("total_weight", "Weight of crane and load.", "kN", "W"),
            Output("share", "Largest foot load over the total weight.", "percent", "κ"),
            Output("moment", "Moment of load and turning mass about the slew axis.", "kN*m", "M"),
        ),
        formulas=(
            "W = (m_c + m_u + m_Q)·g, M = (m_Q·r − m_u·r_u)·g",
            "M_x = (m_c·x_c + (m_u + m_Q)·x_s)·g + M·cos φ, M_y = M·sin φ",
            "R = W/4 ± M_x/(2·L) ± M_y/(2·B)",
            "If one R is negative: it becomes 0, the feet beside it lose its amount and the opposite foot gets it",
            "κ = R_max/W",
        ),
        assumptions=(
            "The frame is rigid, the four feet are equal, stand level and at the corners of a rectangle.",
            "Without a slew angle the page tries every quarter of a degree from 0° to 180°. The other side is the same.",
        ),
        limitations=(
            "The frame of a real crane twists, so a foot near the boom can carry more. Tables or software of the maker go first.",
            "Static loads only. Add wind and the dynamic effect of hoisting and slewing.",
            "Soft ground under one foot moves load to the others.",
            "This page does not replace the load chart or a stability check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6004", "mechanical/K-7003"),
        formula=_formula,
    )
)

"""mechanical/M-4011 — sliding speed and specific sliding of a gear pair."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._drive import positive
from ._gear import INVOLUTE, MESH, mesh

CALC_ID = "mechanical/M-4011"


def _formula(v, ctx):
    m = mesh(CALC_ID, v)
    if max(m.reach_1, m.reach_2) >= m.line * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: contact reaches the base circle of a gear, where the specific sliding has no limit.",
            hint="Use smaller tip diameters or a profile shift; mechanical/M-4007 shows the interference.",
        )
    ratio = m.second.z / m.first.z
    # Radii of curvature of the pinion and of the gear flank at the start (A) and at the end (E) of contact.
    start = (m.line - m.reach_2, m.reach_2)
    end = (m.reach_1, m.line - m.reach_1)
    result = {
        "pinion_sliding_start": 1.0 - start[1] / (ratio * start[0]),
        "gear_sliding_start": 1.0 - ratio * start[0] / start[1],
        "pinion_sliding_end": 1.0 - end[1] / (ratio * end[0]),
        "gear_sliding_end": 1.0 - ratio * end[0] / end[1],
    }
    result["largest_sliding"] = max(abs(x) for x in result.values())
    if v["pinion_speed"] is not None:
        omega = 2.0 * math.pi * v["pinion_speed"] / 60.0
        pitch = m.first.d_b / 2.0 * math.tan(m.alpha_wt)
        result["sliding_speed_start"] = omega * (1.0 + 1.0 / ratio) * (pitch - start[0]) / 1000.0
        result["sliding_speed_end"] = omega * (1.0 + 1.0 / ratio) * (end[0] - pitch) / 1000.0
        result["pitch_line_speed"] = omega * m.a / (1.0 + ratio) / 1000.0
    result["curvature_pinion_start"] = start[0]
    result["curvature_gear_end"] = end[1]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sliding speed and specific sliding of gears",
        version="1.0.0",
        summary=(
            "Specific sliding of the pinion and gear flank at the start and at the end of contact, and the sliding speed "
            "there, for external spur and helical gears."
        ),
        keywords=(
            "specific sliding",
            "sliding velocity gear teeth",
            "slide roll ratio gear",
            "balanced sliding",
            "scuffing",
            "滑动率",
            "滑动速度",
            "齿面滑动",
            "等滑动率",
        ),
        inputs=(
            *MESH,
            positive(
                "pinion_speed",
                "Speed of the pinion. Leave out if only the ratios are wanted.",
                "rpm",
                "n_1",
                required=False,
            ),
        ),
        outputs=(
            Output("pinion_sliding_start", "Specific sliding of the pinion root, start of contact.", "1", "ζ_A1"),
            Output("gear_sliding_start", "Specific sliding of the gear tip, start of contact.", "1", "ζ_A2"),
            Output("pinion_sliding_end", "Specific sliding of the pinion tip, end of contact.", "1", "ζ_E1"),
            Output("gear_sliding_end", "Specific sliding of the gear root, end of contact.", "1", "ζ_E2"),
            Output("largest_sliding", "Largest amount of the four values.", "1", "ζ_max"),
            Output("sliding_speed_start", "Sliding speed at the start of contact.", "m/s", "v_gA"),
            Output("sliding_speed_end", "Sliding speed at the end of contact.", "m/s", "v_gE"),
            Output("pitch_line_speed", "Pitch line speed.", "m/s", "v"),
            Output(
                "curvature_pinion_start",
                "Radius of curvature of the pinion flank at the start of contact.",
                "mm",
                "ρ_A1",
                intermediate=True,
            ),
            Output(
                "curvature_gear_end",
                "Radius of curvature of the gear flank at the end of contact.",
                "mm",
                "ρ_E2",
                intermediate=True,
            ),
        ),
        formulas=(
            "ρ_A2 = √(d_a2² − d_b2²)/2, ρ_A1 = a·sin α_wt − ρ_A2",
            "ρ_E1 = √(d_a1² − d_b1²)/2, ρ_E2 = a·sin α_wt − ρ_E1",
            "ζ_1 = 1 − ρ_2/(u·ρ_1), ζ_2 = 1 − u·ρ_1/ρ_2",
            "v_g = ω_1·(1 + 1/u)·g, g = distance from the pitch point",
        ),
        assumptions=(
            "The pinion drives: contact starts at its root and ends at its tip.",
            "Specific sliding is the sliding speed over the speed of the flank along its own surface.",
        ),
        limitations=(
            "Geometry only; a scuffing check needs load, oil and surface as well.",
            "External gears with parallel axes.",
        ),
        sources=(INVOLUTE,),
        related=("mechanical/M-4006", "mechanical/M-4007", "mechanical/M-1414"),
        formula=_formula,
    )
)

"""mechanical/K-5108 — counterweight of a tower crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5108"


def _formula(v, ctx):
    front = v["jib_mass"] * v["jib_centre"] + v["trolley_mass"] * v["trolley_near"]
    back = v["counter_jib_mass"] * v["counter_jib_centre"]
    loaded = v["jib_mass"] * v["jib_centre"] + (v["trolley_mass"] + v["load_mass"]) * v["load_radius"]
    arm = v["counterweight_radius"]
    ideal = ((front + loaded) / 2.0 - back) / arm
    used = max(ideal, 0.0)
    count = None
    if v["counterweight_mass"] is not None:
        used = v["counterweight_mass"]
    elif v["block_mass"] is not None:
        count = math.floor(used / v["block_mass"] + 0.5)
        used = count * v["block_mass"]
    forward = (loaded - back - used * arm) * GRAVITY
    backward = (back + used * arm - front) * GRAVITY
    worst = max(abs(forward), abs(backward))
    if ideal < 0.0:
        ctx.warn("no_counterweight", "The counter jib alone is heavier than needed. No counterweight can balance this.")
    out = {
        "ideal_mass": ideal,
        "used_mass": used,
        "moment_forward": forward,
        "moment_backward": backward,
        "largest_moment": worst,
        "best_moment": (loaded - front) * GRAVITY / 2.0,
        "load_moment": v["load_mass"] * v["load_radius"] * GRAVITY,
    }
    if count is not None:
        out["block_count"] = float(count)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane counterweight and mast moment",
        version="1.0.0",
        summary="Counterweight that gives the mast of a tower crane the same moment with and without load, and the moments forward and backward for a chosen weight.",
        keywords=(
            "tower crane counterweight",
            "counter jib ballast",
            "balance moment tower crane mast",
            "unloaded backward moment",
            "平衡重 塔吊",
            "平衡臂 配重",
            "塔身 前倾 后倾 弯矩",
        ),
        inputs=(
            positive("jib_mass", "Mass of the jib with its ties.", "t", "m_j"),
            positive("jib_centre", "Centre of mass of the jib in front of the slew axis.", "m", "x_j"),
            positive("load_mass", "Load at the radius with the largest load moment.", "t", "m_Q"),
            positive("load_radius", "This radius, from the slew axis.", "m", "R"),
            optional_zero("trolley_mass", "Mass of trolley and hook block.", "t", "m_t", "not counted"),
            optional_zero(
                "trolley_near", "Smallest radius of the empty trolley.", "m", "x_t", "trolley at the slew axis"
            ),
            optional_zero(
                "counter_jib_mass",
                "Mass of the counter jib with winches, without the weight.",
                "t",
                "m_g",
                "not counted",
            ),
            optional_zero(
                "counter_jib_centre", "Centre of this mass behind the slew axis.", "m", "x_g", "at the slew axis"
            ),
            positive("counterweight_radius", "Counterweight behind the slew axis.", "m", "x_c"),
            positive(
                "counterweight_mass", "Chosen counterweight. Empty: the page uses its own.", "t", "m_c", required=False
            ),
            positive(
                "block_mass",
                "Mass of one block. The page then takes the nearest number of whole blocks.",
                "t",
                "m_b",
                required=False,
            ),
        ),
        outputs=(
            Output("ideal_mass", "Counterweight for equal moments.", "t", "m_opt"),
            Output("used_mass", "Counterweight in the moments below.", "t", "m_u"),
            Output("block_count", "Number of blocks.", "1", "n"),
            Output("moment_forward", "Moment of the mast with load, forward.", "kN*m", "M_1"),
            Output("moment_backward", "Moment of the mast without load, backward.", "kN*m", "M_2"),
            Output("largest_moment", "Larger of the two by amount.", "kN*m", "M_max"),
            Output("best_moment", "Smallest value that the larger moment can have.", "kN*m", "M_opt"),
            Output("load_moment", "Moment of the load alone.", "kN*m", "M_Q"),
        ),
        formulas=(
            "S_0 = m_j·x_j + m_t·x_t, S_1 = m_j·x_j + (m_t + m_Q)·R, S_g = m_g·x_g",
            "m_opt = ((S_0 + S_1)/2 − S_g)/x_c, M_opt = g·(S_1 − S_0)/2",
            "M_1 = g·(S_1 − S_g − m_u·x_c), M_2 = g·(S_g + m_u·x_c − S_0)",
            "M_max = max(|M_1|, |M_2|), M_Q = g·m_Q·R",
        ),
        assumptions=(
            "All masses hang in the plane of the jib and count from the slew axis.",
            "Without load the empty trolley stands at its smallest radius.",
        ),
        limitations=(
            "Loads at rest. Hoisting, wind and slewing add to the moments.",
            "Out of service the wind often blows from behind onto the free turning jib. Check this case as well before you fix the weight.",
            "The maker sets the counterweight for each jib length. Never change it on a real crane by this page.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5101", "mechanical/K-7002", "mechanical/K-5009"),
        formula=_formula,
    )
)

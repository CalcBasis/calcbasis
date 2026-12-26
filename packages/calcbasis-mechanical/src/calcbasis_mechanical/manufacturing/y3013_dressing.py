"""mechanical/Y-3013 — dressing overlap and roughness of the wheel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, one_of, scope_error

CALC_ID = "mechanical/Y-3013"


def _formula(v, ctx):
    radius, depth = v["tip_radius"], v["dressing_depth"] / 1000.0
    if depth > radius:
        raise scope_error(CALC_ID, "the depth is larger than the tip radius.", "Give the depth in micrometres.")
    width = 2.0 * math.sqrt(depth * (2.0 * radius - depth))
    if one_of(CALC_ID, v, ("dressing_feed", "wanted_overlap")) == "dressing_feed":
        lead = v["dressing_feed"] / v["wheel_speed"]
    else:
        lead = width / v["wanted_overlap"]
    if lead > width * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the overlap is below one: parts of the wheel are not dressed.", "Feed slower.")
    out = {
        "feed_rate": lead * v["wheel_speed"],
        "lead": lead,
        "active_width": width,
        "overlap": width / lead,
        "roughness": 1000.0 * lead**2 / 4.0 / (radius + math.sqrt(max(0.0, radius**2 - lead**2 / 4.0))),
    }
    if v["wheel_width"] is not None:
        out["time"] = 60.0 * v["passes"] * v["wheel_width"] / out["feed_rate"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dressing overlap and roughness of the wheel",
        version="1.0.0",
        summary="Dressing lead, overlap ratio and the roughness that a dressing diamond leaves on the wheel from the feed, the depth and the tip radius, and the feed for a wanted overlap.",
        keywords=(
            "dressing",
            "overlap ratio",
            "dressing lead",
            "diamond dresser",
            "wheel roughness",
            "砂轮修整",
            "重叠比",
            "修整导程",
            "金刚石笔",
        ),
        inputs=(
            Param(
                "wheel_speed",
                "Speed of the wheel while it is dressed.",
                unit="rpm",
                symbol="n_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tip_radius",
                "Radius of the diamond tip.",
                unit="mm",
                symbol="r_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dressing_depth",
                "Depth of one dressing pass.",
                unit="um",
                symbol="a_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dressing_feed",
                "Feed rate of the dresser.",
                unit="mm/min",
                symbol="v_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_overlap",
                "Overlap ratio wanted, to get the feed.",
                symbol="U_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_width",
                "Width of the wheel, for the time.",
                unit="mm",
                symbol="b_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "passes",
                "Dressing passes.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="one pass",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("feed_rate", "Feed rate of the dresser.", "mm/min", "v_r"),
            Output("lead", "Dressing lead per turn of the wheel.", "mm", "f_d"),
            Output("active_width", "Width of the diamond in the cut.", "mm", "b_d"),
            Output("overlap", "Overlap ratio.", "1", "U_d"),
            Output("roughness", "Height of the ridges on the wheel from the lead.", "um", "R_d"),
            Output("time", "Dressing time.", "s", "t_d"),
        ),
        formulas=(
            "f_d = v_d/n_s",
            "b_d = 2·√(2·r_d·a_d − a_d²)",
            "U_d = b_d/f_d",
            "R_d = r_d − √(r_d² − f_d²/4)",
            "t_d = i·b_s/v_d",
        ),
        assumptions=("The tip of the diamond is round and unworn.",),
        limitations=(
            "Grains break out of the wheel, so its real surface is rougher than these ridges.",
            "A worn flat on the diamond raises the overlap and closes the wheel.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/Y-3001",
            "mechanical/Y-3009",
        ),
        formula=_formula,
    )
)

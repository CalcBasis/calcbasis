"""mechanical/Y-1107 — chip thickness and force split from the entering angle."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_FORCES, SHAPE, edge_angle

CALC_ID = "mechanical/Y-1107"


def _formula(v, ctx):
    kappa = math.radians(v["edge_angle"])
    s = math.sin(kappa)
    out = {
        "chip_thickness": v["feed"] * s,
        "chip_width": v["depth_of_cut"] / s,
        "chip_area": v["depth_of_cut"] * v["feed"],
    }
    if v["thrust_force"] is not None:
        out["feed_force"] = v["thrust_force"] * s
        out["passive_force"] = v["thrust_force"] * math.cos(kappa) if v["edge_angle"] < 90.0 else 0.0
    if v["wanted_thickness"] is not None:
        out["feed_for_thickness"] = v["wanted_thickness"] / s
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chip thickness and force split from the entering angle",
        version="1.0.0",
        summary="Thickness and width of the uncut chip from depth, feed and the entering angle of the edge, the split of the thrust into feed and passive force, and the feed that keeps a wanted chip thickness.",
        keywords=(
            "entering angle",
            "lead angle",
            "approach angle",
            "chip thinning",
            "uncut chip thickness",
            "主偏角",
            "切削厚度",
            "切削宽度",
            "背向力",
            "进给力",
        ),
        inputs=(
            Param("depth_of_cut", "Depth of cut.", unit="mm", symbol="a_p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "feed",
                "Feed per turn in turning, or per tooth in milling.",
                unit="mm",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            edge_angle(),
            Param(
                "thrust_force",
                "Force square to the cutting speed and to the edge, to split it.",
                unit="N",
                symbol="F_t",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wanted_thickness",
                "Chip thickness to keep, for the feed.",
                unit="mm",
                symbol="h_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("chip_thickness", "Uncut chip thickness.", "mm", "h"),
            Output("chip_width", "Length of edge in the cut.", "mm", "b"),
            Output("chip_area", "Area of cut.", "mm**2", "A"),
            Output("feed_force", "Part of the thrust along the feed.", "N", "F_f"),
            Output("passive_force", "Part of the thrust square to the feed, which bends the work.", "N", "F_p"),
            Output("feed_for_thickness", "Feed that gives the wanted chip thickness.", "mm", "f_w"),
        ),
        formulas=(
            "h = f·sin κ, b = a_p/sin κ",
            "A = a_p·f = b·h",
            "F_f = F_t·sin κ, F_p = F_t·cos κ",
            "f_w = h_w/sin κ",
        ),
        assumptions=("The edge is straight over the whole depth; the nose radius is small against the depth.",),
        limitations=(
            "With a depth below the nose radius the angle of the edge has no effect; the nose alone cuts.",
            "In milling the thickness also changes over the arc of contact, see mechanical/Y-2101.",
        ),
        sources=(
            SHAPE,
            NPTEL_FORCES,
        ),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-2001",
            "mechanical/Y-2101",
        ),
        formula=_formula,
    )
)

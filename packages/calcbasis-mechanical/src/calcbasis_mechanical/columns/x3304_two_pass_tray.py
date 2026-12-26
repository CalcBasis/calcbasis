"""mechanical/X-3304 — areas of a two-pass tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import bisect, inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-3304"


PASSES = own(
    "Segments and strips of a circle",
    "Area of a circular segment for the side downcomers and of a strip through the centre for the middle one.",
)


def _segment(share):
    """Half of the angle of a segment that has this share of the circle."""
    return 0.5 * bisect(lambda t: t - math.sin(t) - 2.0 * math.pi * share, 0.0, 2.0 * math.pi)


def _formula(v, ctx):
    d, side, centre = v["diameter"], v["side_share"], v["centre_share"]
    active = 1.0 - 2.0 * side - centre
    half = _segment(side)
    strip = 0.5 * bisect(lambda t: t + math.sin(t) - math.pi * centre, 0.0, math.pi)
    width, middle = d / 2.0 * (1.0 - math.cos(half)), d * math.sin(strip)
    path = (d - 2.0 * width - middle) / 2.0
    if active <= 0.0 or path <= 0.0:
        raise scope_error(CALC_ID, "the downcomers leave no active area.", "Make them smaller.")
    out = {
        "side_width": width,
        "side_weir": d * math.sin(half),
        "centre_width": middle,
        "centre_weir": d * math.cos(strip),
        "path_length": path,
        "active_area": math.pi / 4.0 * d**2 * active,
        "active_share": active,
    }
    flow = v["liquid_flow"]
    if flow is not None:
        out["side_load"] = flow / 2.0 / out["side_weir"]
        out["centre_load"] = flow / 2.0 / out["centre_weir"]
        out["single_load"] = flow / (d * math.sin(_segment(centre)))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-pass tray: downcomers, weirs, flow path and active area",
        version="1.0.0",
        summary=(
            "Widths of the side and centre downcomers of a tray with two liquid passes, the lengths of their "
            "weirs, the flow path, the active area, and the weir load compared with a single pass."
        ),
        keywords=(
            "two-pass tray geometry",
            "double pass tray",
            "centre downcomer width",
            "multipass tray active area",
            "weir load two passes",
            "双溢流 塔板",
            "双流型塔板",
            "中间降液管 宽度",
            "多溢流 塔板 面积分配",
            "溢流强度 双溢流",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the column.", "m", "D"),
            inner_fraction("side_share", "Area of each of the two side downcomers over that of the column.", "f_s"),
            inner_fraction("centre_share", "Area of the centre downcomer over that of the column.", "f_c"),
            positive("liquid_flow", "Liquid flow of the tray.", "m**3/h", "Q_L", required=False),
        ),
        outputs=(
            Output("side_width", "Width of a side downcomer.", "m", "b_s"),
            Output("side_weir", "Length of a side weir.", "m", "l_s"),
            Output("centre_width", "Width of the centre downcomer.", "m", "b_c"),
            Output("centre_weir", "Length of each of the two centre weirs.", "m", "l_c"),
            Output("path_length", "Length of the flow path of each half.", "m", "l_F"),
            Output("active_area", "Active area of the tray.", "m**2", "A_a"),
            Output("active_share", "Active area over that of the column.", "1", "f_a"),
            Output("side_load", "Liquid over the length of a side weir.", "m**3/(m*h)", "q_s"),
            Output("centre_load", "Liquid over the length of a centre weir.", "m**3/(m*h)", "q_c"),
            Output(
                "single_load",
                "Weir load of a single pass with one downcomer of the area of the centre one.",
                "m**3/(m*h)",
                "q_1",
            ),
        ),
        formulas=(
            "side: θ − sin θ = 2·π·f_s, b_s = D/2·(1 − cos(θ/2)), l_s = D·sin(θ/2)",
            "centre: φ + sin φ = π·f_c, b_c = D·sin(φ/2), l_c = D·cos(φ/2)",
            "l_F = (D − 2·b_s − b_c)/2",
            "A_a = π/4·D²·(1 − 2·f_s − f_c), f_a = 1 − 2·f_s − f_c",
            "q_s = Q_L/(2·l_s), q_c = Q_L/(2·l_c)",
            "q_1 = Q_L/l_1, with l_1 from f_c as for a side downcomer",
        ),
        assumptions=(
            "Straight, vertical downcomers with weirs along their edges.",
            "Under each downcomer nothing is active, on every tray; the liquid splits evenly.",
        ),
        limitations=(
            (
                "Trays with side and with centre downcomers follow each other: both have the same areas here, but "
                "different weirs."
            ),
            "Rims and calming zones still have to be taken off.",
            "A very short path costs tray efficiency.",
        ),
        sources=(PASSES,),
        related=(
            "mechanical/S-4001",
            "mechanical/X-3302",
            "mechanical/X-3303",
            "mechanical/X-3305",
        ),
        formula=_formula,
    )
)

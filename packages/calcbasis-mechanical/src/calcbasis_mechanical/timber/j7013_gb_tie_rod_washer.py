"""mechanical/J-7013 — steel tie rod and square washer on timber (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-7013"


def _formula(v, ctx):
    count = int(v["rods"])
    each = 1000.0 * v["force"] / count
    use = each / ((0.85 if count == 2 else 1.0) * v["thread_area"] * v["rod_strength"])
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The rods are too thin.")
    if v["diameter"] < 12.0:
        ctx.warn("thin_rod", "The standard advises rods of at least 12 mm.")
    area = each / v["bearing_strength"]
    return {
        "utilization": use,
        "washer_area": area,
        "washer_side": math.sqrt(area + math.pi * v["diameter"] ** 2 / 4.0),
        "washer_thickness": math.sqrt(each / (2.0 * v["washer_strength"])),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steel tie rod and square washer on timber (GB 50005)",
        version="1.0.0",
        summary="Tension in the thread of one or two round steel rods, and the size and thickness of the square washer that bears on timber.",
        keywords=(
            "tie rod",
            "washer",
            "plate washer",
            "anchor",
            "圆钢拉杆",
            "钢垫板",
            "拉力螺栓",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "force",
                "Design tension in all rods together.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rods",
                "Number of rods side by side. Two share the force unevenly, so their strength falls to 0.85.",
                kind="choice",
                choices=("1", "2"),
                required=False,
                default="1",
                default_reason="one rod",
            ),
            Param(
                "diameter",
                "Diameter of the rod.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "thread_area",
                "Stress area of one rod in the thread, for example 157 mm² for M16 and 245 mm² for M20.",
                unit="mm**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rod_strength",
                "Design tensile strength of the rod or bolt from GB 50017.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Design bearing strength of the timber below the washer, at the angle between the rod and the grain, from mechanical/J-5003.",
                unit="MPa",
                symbol="f_cα",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "washer_strength",
                "Design bending strength of the steel of the washer.",
                unit="MPa",
                symbol="f_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization of the rods in the thread.", "1", "U"),
            Output("washer_area", "Contact area that each washer needs.", "mm**2", "A_w"),
            Output("washer_side", "Side of a square washer with that area around the hole.", "mm", "b"),
            Output("washer_thickness", "Least thickness of the washer.", "mm", "t_w"),
        ),
        formulas=(
            "N ≤ k·n·A_e·f_t, k = 1 (one rod), 0.85 (two rods)",
            "A_w = N/(n·f_cα), b = √(A_w + π·d²/4)",
            "t_w = √(N/(2·n·f_s))",
        ),
        assumptions=(
            "The hole in the washer is taken as wide as the rod. The standard gives only the contact area.",
            "The washer is square and bends along a line through its centre.",
        ),
        limitations=(
            GB_SCOPE,
            "Washers of other shapes need their own check.",
            "Bolts that only clamp follow simple rules: 0.3 diameters thick and 3.5 diameters wide.",
        ),
        sources=(gb50005("7.1.8, 7.1.9, 7.1.12", "Equations 7.1.8-1 and 7.1.8-2 and the factor for two rods."),),
        related=(
            "mechanical/J-5003",
            "mechanical/J-7003",
        ),
        formula=_formula,
    )
)

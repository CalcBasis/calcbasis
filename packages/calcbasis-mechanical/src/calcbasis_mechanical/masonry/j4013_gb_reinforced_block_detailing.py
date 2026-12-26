"""mechanical/J-4013 — least bars and edge members of reinforced block walls in earthquakes (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, gb55007

CALC_ID = "mechanical/J-4013"


_BARS = {  # Tables 10.5.9-1 and 10.5.9-2: horizontal and vertical %, general and strengthened; distance; diameter
    "1": ((0.13, 0.15), (0.15, 0.15), 400.0, 8.0),
    "2": ((0.13, 0.13), (0.13, 0.13), 600.0, 8.0),
    "3": ((0.11, 0.13), (0.11, 0.13), 600.0, 8.0),
    "4": ((0.10, 0.10), (0.10, 0.10), 600.0, 6.0),
}
_EDGE = {"1": (18.0, 20.0, 8.0), "2": (16.0, 18.0, 6.0), "3": (14.0, 16.0, 6.0), "4": (12.0, 14.0, 6.0)}


def _formula(v, ctx):
    level, strong, thick = v["wall_class"], v["zone"] == "strengthened", v["wall_thickness"]
    horizontal, vertical, apart, thin = _BARS[level]
    least_h, least_v = horizontal[strong] / 100.0, vertical[strong] / 100.0
    if v["intensity"] == "9":
        least_v = max(least_v, 0.002)
    layers = min(apart, 400.0) if strong else apart
    share_h = v["horizontal_count"] * math.pi * v["horizontal_diameter"] ** 2 / 4.0 / (thick * v["horizontal_spacing"])
    share_v = math.pi * v["vertical_diameter"] ** 2 / 4.0 / (thick * v["vertical_spacing"])
    used = max(
        least_h / share_h,
        least_v / share_v,
        v["horizontal_spacing"] / layers,
        v["vertical_spacing"] / apart,
        thin / v["horizontal_diameter"],
        12.0 / v["vertical_diameter"],
    )
    if used > 1.0 + 1e-9:
        ctx.warn(
            "not_enough", "At least one rule for the bars is not met. Compare the ratios, distances and diameters."
        )
    if v["vertical_diameter"] > 25.0 * (1.0 + 1e-9):
        ctx.warn("thick_bar", "Vertical bars should be at most 25 mm thick.")
    if strong and v["vertical_spacing"] > 400.0 * (1.0 + 1e-9):
        ctx.warn("closer_bars", "In the strengthened zone the vertical bars should stand closer than the table allows.")
    return {
        "horizontal_ratio": share_h,
        "vertical_ratio": share_v,
        "least_horizontal_ratio": least_h,
        "least_vertical_ratio": least_v,
        "utilization": used,
        "largest_horizontal_spacing": layers,
        "largest_vertical_spacing": apart,
        "edge_cavities": 4 if v["edge"] == "junction" else 3,
        "edge_diameter": _EDGE[level][1 if strong else 0],
        "tie_diameter": _EDGE[level][2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Least bars and edge members of reinforced block walls in earthquakes (GB 50003)",
        version="1.0.0",
        summary="Check of the horizontal and vertical bars of a reinforced block wall against the least steel of its seismic class, and the bars that its edge members need.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "seismic wall",
            "minimum reinforcement",
            "edge member",
            "boundary element",
            "抗震墙",
            "最小配筋率",
            "边缘构件",
            "分布钢筋",
            "抗震等级",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "wall_class",
                "Seismic class of the wall, 1 to 4 (GB 50003, Table 10.1.6).",
                kind="choice",
                choices=("1", "2", "3", "4"),
            ),
            Param(
                "zone",
                "strengthened: bottom zone, at least two storeys and a sixth of the height of the building; also the top storey for the distances. general: elsewhere.",
                kind="choice",
                choices=("strengthened", "general"),
            ),
            Param(
                "intensity",
                "Seismic intensity of the site.",
                kind="choice",
                choices=("6", "7", "8", "9"),
                required=False,
                default="7",
                default_reason="common case",
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="b",
                required=False,
                default=190.0,
                default_reason="blocks of 190 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "horizontal_diameter",
                "Diameter of the horizontal bars.",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "horizontal_count",
                "Bars in one layer.",
                symbol="n_h",
                required=False,
                default=2,
                default_reason="two bars in each layer",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "horizontal_spacing",
                "Vertical distance of the layers.",
                unit="mm",
                symbol="s_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_diameter",
                "Diameter of the vertical bars.",
                unit="mm",
                symbol="d_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_spacing",
                "Distance of the vertical bars, one in each cavity.",
                unit="mm",
                symbol="s_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge",
                "Kind of the edge of the wall. end: free end. corner: L. junction: T.",
                kind="choice",
                choices=("end", "corner", "junction"),
                required=False,
                default="end",
                default_reason="free end",
            ),
        ),
        outputs=(
            Output("horizontal_ratio", "Horizontal bars over the section.", "1", "ρ_h"),
            Output("vertical_ratio", "Vertical bars over the section.", "1", "ρ_v"),
            Output("least_horizontal_ratio", "Least horizontal steel.", "1", "ρ_hm"),
            Output("least_vertical_ratio", "Least vertical steel.", "1", "ρ_vm"),
            Output(
                "utilization",
                "Largest of all ratios of required to given steel, distance and diameter. Enough up to 1.",
                "1",
                "u",
            ),
            Output("largest_horizontal_spacing", "Largest distance of the horizontal layers.", "mm", "s_hm"),
            Output("largest_vertical_spacing", "Largest distance of the vertical bars.", "mm", "s_vm"),
            Output("edge_cavities", "Cavities of the edge member with bars.", "1", "n_e"),
            Output("edge_diameter", "Least diameter of the bar in each of these cavities.", "mm", "d_e"),
            Output(
                "tie_diameter", "Least diameter of the ties around the edge member, at most 200 mm apart.", "mm", "d_t"
            ),
        ),
        formulas=(
            "ρ_h = n_h·π·d_h²/4/(b·s_h) ≥ ρ_hm, ρ_v = π·d_v²/4/(b·s_v) ≥ ρ_vm",
            "ρ_hm, ρ_vm, distances and diameters: Tables 10.5.9-1 and 10.5.9-2",
            "intensity 9: ρ_vm = 0.2 %",
            "edge member: 3 cavities at an end or corner, 4 at a junction, Table 10.5.10",
        ),
        assumptions=(
            "The horizontal bars lie in grouted channels, usually two in each, tied together by bars of 6 mm at most 400 mm apart.",
        ),
        limitations=(
            SCOPE,
            "Edge members are needed in the strengthened zone and wherever the axial force is above 0.4 of the strength.",
            "For an edge member of concrete the table asks for four bars instead; that case is not covered.",
            "GB 55007-2021, 4.4.3, asks for at least 0.1 % in both directions, which every value here meets.",
            "GB 55007, 4.4.2, also asks for horizontal bars of at least 8 mm in pairs, so 6 mm in class 4 is only the value of the older table.",
        ),
        sources=(
            gb50003("10.5.9, 10.5.10", "Tables 10.5.9-1, 10.5.9-2 and 10.5.10 with their notes."),
            gb55007("4.4.2, 4.4.3", "Pairs of horizontal bars of at least 8 mm, and 0.1 % of steel."),
        ),
        related=(
            "mechanical/J-3307",
            "mechanical/J-4010",
            "mechanical/J-4011",
        ),
        formula=_formula,
    )
)

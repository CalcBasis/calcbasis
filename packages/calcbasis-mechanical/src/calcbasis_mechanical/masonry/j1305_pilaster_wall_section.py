"""mechanical/J-1305 — section of a wall with pilasters: flange width and equivalent thickness (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, missing, wrong

CALC_ID = "mechanical/J-1305"


def _formula(v, ctx):
    wall, rib, depth = v["wall_thickness"], v["pilaster_width"], v["total_depth"]
    if depth <= wall:
        raise wrong(CALC_ID, "the pilaster does not stand out of the wall.", "total_depth contains the wall.")
    spacing = 1000.0 * v["pilaster_spacing"]
    pier = None if v["pier_width"] is None else 1000.0 * v["pier_width"]
    if v["building"] == "footing":
        flange = spacing
    elif v["building"] == "several" and pier is not None:
        flange = min(pier, spacing)
    else:
        if v["wall_height"] is None:
            raise missing(CALC_ID, "the flange width grows with the height of the wall.", "Give wall_height.")
        flange = min(rib + 2000.0 * v["wall_height"] / 3.0, spacing)
        if pier is not None:
            flange = min(flange, pier)
    if flange < rib:
        raise wrong(CALC_ID, "the masonry is narrower than the pilaster.", "Check pier_width and pilaster_spacing.")
    stem = depth - wall
    area = flange * wall + rib * stem
    flat = (flange * wall**2 / 2.0 + rib * stem * (wall + stem / 2.0)) / area
    second = (
        flange * wall**3 / 12.0
        + flange * wall * (flat - wall / 2.0) ** 2
        + rib * stem**3 / 12.0
        + rib * stem * (wall + stem / 2.0 - flat) ** 2
    )
    radius = math.sqrt(second / area)
    return {
        "flange_width": flange,
        "area": area / 1e6,
        "flange_distance": flat,
        "pilaster_distance": depth - flat,
        "second_moment": second,
        "radius": radius,
        "equivalent_thickness": 3.5 * radius,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Section of a wall with pilasters: flange width and equivalent thickness (GB 50003)",
        version="1.0.0",
        summary="Flange width that a masonry wall with pilasters may count, with the area, centre, second moment, radius of gyration and equivalent thickness of the T section.",
        keywords=(
            "pilaster",
            "flange width",
            "equivalent thickness",
            "T section",
            "radius of gyration",
            "masonry wall",
            "带壁柱墙",
            "翼缘宽度",
            "折算厚度",
            "回转半径",
            "窗间墙",
            "3.5i",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "building",
                "several: building of several storeys. single: single storey building. footing: strip footing below the wall.",
                kind="choice",
                choices=("several", "single", "footing"),
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="h_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilaster_width", "Width of the pilaster.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "total_depth",
                "Depth of the pilaster together with the wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilaster_spacing",
                "Distance between the axes of the pilasters.",
                unit="m",
                symbol="l_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Height of the storey, or of the wall in a single storey building.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_width",
                "Width of the masonry between two windows, if the wall has openings.",
                unit="m",
                symbol="b_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flange_width", "Flange width that counts.", "mm", "b_f"),
            Output("area", "Area of the T section.", "m**2", "A"),
            Output("flange_distance", "Distance from its centre to the flat face of the wall.", "mm", "y_1"),
            Output("pilaster_distance", "Distance from its centre to the face of the pilaster.", "mm", "y_2"),
            Output("second_moment", "Second moment of area.", "mm**4", "I"),
            Output("radius", "Radius of gyration.", "mm", "i"),
            Output("equivalent_thickness", "Thickness of the plain wall that is as slender.", "mm", "h_T"),
        ),
        formulas=(
            "several storeys: b_f = b_w with openings, else b + 2·H/3 ≤ l_p",
            "single storey: b_f = b + 2·H/3 ≤ b_w and l_p; footing: b_f = l_p",
            "h_T = 3.5·i, i = √(I/A)",
        ),
        assumptions=(
            "The pilaster stands in the middle of the flange, on one side of the wall.",
            "With windows the pier between them is not counted wider than the distance of the pilasters.",
        ),
        limitations=(
            SCOPE,
            "Corners of buildings follow 4.2.9 and are not covered.",
            "The factor 3.5 is the approximation of the code for √12.",
        ),
        sources=(gb50003("4.2.8, 5.1.2", "Flange width in the three cases, and h_T = 3.5·i."),),
        related=(
            "mechanical/J-1402",
            "mechanical/J-2003",
            "mechanical/J-1301",
        ),
        formula=_formula,
    )
)
